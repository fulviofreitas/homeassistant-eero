"""Polling tiers for the Eero integration.

One DataUpdateCoordinator per cadence, each owning its own eero-api calls:

- fast (the scan interval option): network, clients, profiles, eeros.
- hourly: insights and data usage series, which the API aggregates hourly.
- daily, and on demand after a setter that touches it: block list, schedules,
  reservations, port forwards, fast transition, eero ports, Thread, backup
  access points, backup internet, entitlements, firmware updates and their
  release notes.

A fourth coordinator, the burst one, is not a tier: while a WAN throughput
sensor is enabled it requests a live-usage burst every minute and reads the
device list 12 s later; with none enabled it sends nothing.

Entities subscribe to the coordinator of their tier. The property objects
they read (EeroNetwork, EeroClient, ...) are assembled from all three tiers'
data by EeroRuntime.account.
"""

from __future__ import annotations

import asyncio
import logging
import re
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta, tzinfo
from typing import Any

from eero.exceptions import (
    EeroAccessDeniedException,
    EeroNotFoundException,
)

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import (
    EeroAccount,
    EeroAuthenticationException,
    EeroException,
    EeroFeatureUnavailableException,
    EeroHub,
    EeroPremiumRequiredException,
    EeroRateLimitException,
    EeroUpdateConfig,
    UnavailableFeature,
    WanTotal,
    collect_unavailable,
    gather_in_order,
    wan_total,
)
from .backoff import backoff_interval, respect_retry_after
from .const import (
    BURST_INTERVAL_SECONDS,
    BURST_SETTLE_SECONDS,
    BURST_TTL_SECONDS,
    CONF_USER_TOKEN,
    DOMAIN,
    FEATURE_WAN_THROUGHPUT,
    TIER_BURST,
    TIER_DAILY,
    TIER_FAST,
    TIER_HOURLY,
)

_LOGGER = logging.getLogger(__name__)

HOURLY_INTERVAL = timedelta(hours=1)
DAILY_INTERVAL = timedelta(days=1)
# After a failed poll, the hourly and daily tiers retry this soon, doubling
# up to backoff.MAX_BACKOFF, instead of waiting out a whole hour or day with
# their entities unavailable.
SLOW_TIER_RETRY = timedelta(minutes=5)

type EeroConfigEntry = ConfigEntry[EeroRuntime]


@callback
def async_remove_legacy_issues(hass: HomeAssistant) -> None:
    """Remove obsolete Eero Repairs IDs before Core can export them."""
    # Core adds even inactive Repairs records to diagnostic downloads. Eero's
    # old issue IDs started with a local config-entry ID followed by the raw
    # network ID. Match older UUID-style IDs too, including removed entries.
    entry_ids = {entry.entry_id for entry in hass.config_entries.async_entries(DOMAIN)}
    for domain, issue_id in list(ir.async_get(hass).issues):
        prefix, _, rest = issue_id.partition("_")
        if domain == DOMAIN and "_" in rest and (
            prefix in entry_ids or re.fullmatch(r"[0-9A-HJKMNP-TV-Z]{26}|[0-9a-f]{32}", prefix, re.I)
        ):
            ir.async_delete_issue(hass, DOMAIN, issue_id)


class EeroTierCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """One polling tier: fetch every configured network, map SDK failures."""

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        runtime: EeroRuntime,
        tier: str,
        interval: timedelta,
        fetch: Callable[[str, EeroUpdateConfig], Awaitable[dict[str, Any]]],
    ) -> None:
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=f"{DOMAIN} {tier} ({config_entry.title})",
            update_interval=interval,
        )
        self.runtime = runtime
        self.tier = tier
        self.base_interval = interval
        self._fetch = fetch
        self._retrying = False

    def _after_failure(
        self, rate_limited: bool, retry_after: float | None = None
    ) -> None:
        """Pick the interval to the next attempt after a failed poll.

        The fast tier keeps its interval, stretched only by a rate limit. The
        hourly and daily tiers retry within minutes, never later than their
        normal cadence. On a rate limit, every tier also waits at least as
        long as the API's Retry-After asked, when it sent one.
        """
        if self.tier == TIER_FAST:
            if rate_limited:
                self.update_interval = respect_retry_after(
                    backoff_interval(self.update_interval, self.base_interval),
                    retry_after,
                )
            return
        retry = (
            backoff_interval(self.update_interval, SLOW_TIER_RETRY)
            if self._retrying
            else SLOW_TIER_RETRY
        )
        interval = min(retry, self.base_interval)
        if rate_limited:
            interval = respect_retry_after(interval, retry_after)
        self.update_interval = interval
        self._retrying = True

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch this tier for every configured network.

        EeroAuthenticationException starts reauth. A rate limit stretches the
        interval (doubling, up to 15 minutes, or longer when the API's
        Retry-After asks for it) until the next success. Timeouts and transport
        errors fail the poll, which makes this tier's entities unavailable.
        """
        networks = list(self.runtime.update_config.items())
        try:
            with collect_unavailable() as unavailable:
                # Every network at once; hub.call caps the requests in flight.
                results = await gather_in_order(
                    *(self._fetch(network_id, config) for network_id, config in networks)
                )
        except EeroAuthenticationException as error:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN, translation_key="auth_failed"
            ) from error
        except EeroRateLimitException as error:
            self._after_failure(rate_limited=True, retry_after=error.retry_after)
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="rate_limited",
                translation_placeholders={
                    "seconds": str(
                        int((self.update_interval or self.base_interval).total_seconds())
                    )
                },
            ) from error
        except TimeoutError as error:
            self._after_failure(rate_limited=False)
            raise UpdateFailed(
                translation_domain=DOMAIN, translation_key="timeout"
            ) from error
        except EeroException as error:
            self._after_failure(rate_limited=False)
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="api_error",
                translation_placeholders={"error": str(error)},
            ) from error
        data = {
            network_id: result
            for (network_id, _config), result in zip(networks, results, strict=True)
        }
        self.update_interval = self.base_interval
        self._retrying = False
        self.runtime.report_unavailable(self.tier, unavailable)
        if self.tier == TIER_FAST:
            await self.runtime.async_persist_token()
        return data


@dataclass(frozen=True)
class WanReading:
    """One network's live throughput, as summed after a burst."""

    total: WanTotal
    taken_at: datetime
    next_burst: str | None

    @property
    def expires_at(self) -> datetime:
        """When this reading stops being shown."""
        return self.taken_at + timedelta(seconds=BURST_TTL_SECONDS)

    def is_fresh(self, now: datetime) -> bool:
        """Return True while the reading is younger than the TTL."""
        return now < self.expires_at


class EeroBurstCoordinator(DataUpdateCoordinator[dict[str, WanReading]]):
    """Live WAN throughput: burst, settle, read, sum; one network at a time at most once a minute.

    Not an EeroTierCoordinator: a failed burst must not make the sensors
    unavailable (the last reading stands until it expires), and the 12 s
    settle between the POST and the device read has no place in a tier's
    per-network fetch. Polls only while it has listeners, which Home
    Assistant arranges: a disabled sensor never registers one. Each sensor
    registers with its network ID as context, so only networks with an
    enabled sensor are burst.
    """

    def __init__(
        self, hass: HomeAssistant, config_entry: ConfigEntry, runtime: EeroRuntime
    ) -> None:
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=f"{DOMAIN} {TIER_BURST} ({config_entry.title})",
            update_interval=timedelta(seconds=BURST_INTERVAL_SECONDS),
        )
        self.runtime = runtime
        #: Networks that refused the burst (premium or feature): no more
        #: requests until the entry is reloaded; each keeps its repair issue.
        self.refused: dict[str, UnavailableFeature] = {}
        self._next_allowed: dict[str, datetime] = {}
        self._expiry_unsub: CALLBACK_TYPE | None = None

    def reading(self, network_id: str) -> WanReading | None:
        """Return a network's current reading, fresh or not."""
        return (self.data or {}).get(network_id)

    def _targets(self, now: datetime) -> list[str]:
        """Return the networks to burst on this run."""
        networks = self.runtime.account.network_by_id
        targets: list[str] = []
        for network_id in dict.fromkeys(self.async_contexts()):
            if (
                network_id in self.refused
                or network_id in targets
                or network_id not in self.runtime.networks
                or (network := networks.get(network_id)) is None
                or not network.wan_throughput_supported
                or now < self._next_allowed.get(network_id, now)
            ):
                continue
            targets.append(network_id)
        return targets

    async def _async_update_data(self) -> dict[str, WanReading]:
        """Burst every eligible network, wait, read their devices, sum.

        A transport error on one network keeps its last reading (the
        expiry timer retires it); a premium or feature refusal retires the
        network with a repair issue; an expired session starts reauth.
        """
        now = dt_util.utcnow()
        # Expired readings are dropped here; until then a failed burst
        # leaves the last one in place.
        data = {
            network_id: reading
            for network_id, reading in (self.data or {}).items()
            if reading.is_fresh(now)
        }
        requested: list[tuple[str, str | None]] = []
        try:
            # One network after the other: a handful of requests, and a
            # failure on one is mapped on the spot.
            for network_id in self._targets(now):
                self._next_allowed[network_id] = now + timedelta(
                    seconds=BURST_INTERVAL_SECONDS
                )
                try:
                    next_burst = await self.runtime.hub.request_burst(
                        network_id, self.runtime.network_payload(network_id)
                    )
                except (EeroException, TimeoutError) as error:
                    self._handle_failure(network_id, error, now)
                    continue
                requested.append((network_id, next_burst))
            if requested:
                await asyncio.sleep(BURST_SETTLE_SECONDS)
            for network_id, next_burst in requested:
                try:
                    devices = await self.runtime.hub.get_devices(network_id)
                except (EeroException, TimeoutError) as error:
                    self._handle_failure(network_id, error, now)
                    continue
                data[network_id] = WanReading(
                    wan_total(devices), dt_util.utcnow(), next_burst
                )
        except EeroAuthenticationException as error:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN, translation_key="auth_failed"
            ) from error
        self.runtime.report_unavailable(TIER_BURST, list(self.refused.values()))
        self._arm_expiry(data)
        return data

    def _handle_failure(
        self, network_id: str, error: EeroException | TimeoutError, now: datetime
    ) -> None:
        """Map one network's failed burst or read; re-raise what ends the run.

        Only SDK errors and timeouts get here. Anything else is not caught by
        the callers and propagates unmapped.
        """
        if isinstance(error, EeroAuthenticationException):
            raise error
        if isinstance(error, EeroPremiumRequiredException):
            self.refused[network_id] = UnavailableFeature(
                network_id, FEATURE_WAN_THROUGHPUT, True
            )
        elif isinstance(
            error,
            (
                EeroFeatureUnavailableException,
                EeroAccessDeniedException,
                EeroNotFoundException,
            ),
        ):
            self.refused[network_id] = UnavailableFeature(
                network_id, FEATURE_WAN_THROUGHPUT, False
            )
        elif isinstance(error, EeroRateLimitException):
            self._next_allowed[network_id] = now + timedelta(
                seconds=max(BURST_INTERVAL_SECONDS, error.retry_after or 0)
            )
        else:
            _LOGGER.debug(
                "Live usage burst on network %s failed, keeping the last reading: %s",
                network_id,
                error,
            )

    @callback
    def _arm_expiry(self, data: dict[str, WanReading]) -> None:
        """Push state when the oldest reading expires, so it goes unavailable on time."""
        if self._expiry_unsub is not None:
            self._expiry_unsub()
            self._expiry_unsub = None
        if not data:
            return
        now = dt_util.utcnow()
        soonest = min(reading.expires_at for reading in data.values())
        delay = max((soonest - now).total_seconds(), 0) + 1

        @callback
        def _expired(_now: datetime) -> None:
            self._expiry_unsub = None
            self.async_update_listeners()

        self._expiry_unsub = async_call_later(self.hass, delay, _expired)

    async def async_shutdown(self) -> None:
        """Cancel the expiry timer along with the scheduled refresh."""
        if self._expiry_unsub is not None:
            self._expiry_unsub()
            self._expiry_unsub = None
        await super().async_shutdown()


@dataclass
class EeroRuntime:
    """Everything a loaded config entry holds: the hub, the tiers, the options."""

    hass: HomeAssistant
    entry: ConfigEntry
    hub: EeroHub
    update_config: dict[str, EeroUpdateConfig]
    networks: list[str]
    resources: dict[str, Any]
    activity: dict[str, Any]
    miscellaneous: dict[str, Any]
    options: dict[str, Any]
    coordinators: dict[str, EeroTierCoordinator] = field(default_factory=dict)
    burst: EeroBurstCoordinator = field(init=False)
    _account: EeroAccount | None = None
    _account_sources: (
        tuple[dict[str, Any] | None, dict[str, Any] | None, dict[str, Any] | None] | None
    ) = None
    _issues: dict[str, set[str]] = field(default_factory=dict)
    _time_zones: dict[str, tzinfo] = field(default_factory=dict)

    @property
    def network_slots(self) -> dict[str, int]:
        """Number the configured networks without exposing provider IDs."""
        network_ids = dict.fromkeys([*self.networks, *self.update_config])
        return {network_id: slot for slot, network_id in enumerate(network_ids, 1)}

    def setup_coordinators(self, scan_interval: timedelta) -> None:
        """Create one coordinator per tier."""
        hub = self.hub

        async def fast(network_id: str, config: EeroUpdateConfig) -> dict[str, Any]:
            payload = await hub.fetch_fast(network_id, config)
            await self._async_resolve_time_zone(network_id, payload.get("network") or {})
            return payload

        async def hourly(network_id: str, config: EeroUpdateConfig) -> dict[str, Any]:
            if not config.activity:
                return {}
            if not (network := self.network_payload(network_id)):
                return self.previous(TIER_HOURLY, network_id)
            return await hub.fetch_hourly(
                network_id, network, config, self.time_zone(network_id)
            )

        async def daily(network_id: str, config: EeroUpdateConfig) -> dict[str, Any]:
            if not (network := self.network_payload(network_id)):
                return self.previous(TIER_DAILY, network_id)
            return await hub.fetch_daily(network_id, network, config)

        for tier, interval, fetch in (
            (TIER_FAST, scan_interval, fast),
            (TIER_HOURLY, HOURLY_INTERVAL, hourly),
            (TIER_DAILY, DAILY_INTERVAL, daily),
        ):
            self.coordinators[tier] = EeroTierCoordinator(
                self.hass, self.entry, self, tier, interval, fetch
            )
        # Never refreshed at setup: it only runs once a WAN sensor listens.
        self.burst = EeroBurstCoordinator(self.hass, self.entry, self)
        self.entry.async_on_unload(self.burst.async_shutdown)

    async def async_first_refresh(self) -> None:
        """Refresh the fast tier; start the daily and hourly tiers behind it.

        Only the fast tier gates setup: its few requests per network are what
        the entities are built from, and the other two tiers read its network
        payload. The daily and hourly tiers (the block list, schedules,
        ports, activity series: most of the requests) are first read in the
        background, so Home Assistant's startup does not wait for them.

        Until a slow tier's first read lands, its entities are unavailable,
        and the ones that need one of its values (a client's Blocked switch,
        a profile's bedtime) are not created yet; platform setup adds them
        when the read arrives. None of them reports a guessed state, so
        nothing reads as unblocked before eero has said so. A failure in
        either tier keeps its entities unavailable until its retry; it does
        not hold the whole entry in setup-retry.
        """
        await self.coordinators[TIER_FAST].async_config_entry_first_refresh()
        self.entry.async_create_background_task(
            self.hass, self._async_slow_first_refresh(), f"{DOMAIN} first slow refresh"
        )

    async def _async_slow_first_refresh(self) -> None:
        """First read of the daily and hourly tiers, together."""
        await asyncio.gather(
            self.coordinators[TIER_DAILY].async_refresh(),
            self.coordinators[TIER_HOURLY].async_refresh(),
        )

    def previous(self, tier: str, network_id: str) -> dict[str, Any]:
        """Return a tier's last data for a network.

        Used when the fast tier has no envelope for the network to build on:
        keeping the last good data beats replacing it with an empty one.
        """
        return dict((self.coordinators[tier].data or {}).get(network_id) or {})

    def network_name(self, network_id: str) -> str:
        """Return a network's name for messages, or its ID when not known.

        A network the API no longer returns still has its device, and the
        device keeps the name.
        """
        if name := self.network_payload(network_id).get("name"):
            return str(name)
        device = dr.async_get(self.hass).async_get_device_by_identifier(
            (DOMAIN, network_id), self.entry.entry_id
        )
        if device is not None and (device.name_by_user or device.name):
            return str(device.name_by_user or device.name)
        return network_id

    def network_payload(self, network_id: str) -> dict[str, Any]:
        """Return the latest raw network envelope from the fast tier."""
        data = self.coordinators[TIER_FAST].data or {}
        return (data.get(network_id) or {}).get("network") or {}

    async def _async_resolve_time_zone(
        self, network_id: str, network: dict[str, Any]
    ) -> None:
        """Load the network's time zone, off the event loop.

        The first use of a zone reads it from disk. Every reader takes the
        loaded zone from time_zone() instead of building its own.
        """
        zone: tzinfo | None = None
        if name := (network.get("timezone") or {}).get("value"):
            try:
                zone = await dt_util.async_get_time_zone(name)
            except (TypeError, ValueError):
                zone = None
            if zone is None:
                _LOGGER.debug("Unknown time zone reported by eero; using UTC")
        self._time_zones[network_id] = zone or UTC

    def time_zone(self, network_id: str) -> tzinfo:
        """Return a network's time zone, or UTC when eero reports none."""
        return self._time_zones.get(network_id, UTC)

    @property
    def account(self) -> EeroAccount:
        """Return the property-object tree, rebuilt when any tier has new data."""
        sources = (
            self.coordinators[TIER_FAST].data,
            self.coordinators[TIER_HOURLY].data,
            self.coordinators[TIER_DAILY].data,
        )
        # Compared by identity, holding references: a coordinator replaces
        # its data dict on every refresh, and an id() of a freed dict could be
        # reused by the next one.
        previous = self._account_sources
        if (
            self._account is None
            or previous is None
            or any(a is not b for a, b in zip(sources, previous, strict=True))
        ):
            fast, hourly, daily = (data or {} for data in sources)
            self._account = self.hub.assemble(None, fast, hourly, daily)
            self._account_sources = sources
        return self._account

    def coordinator(self, tier: str) -> EeroTierCoordinator:
        """Return the coordinator of a tier."""
        return self.coordinators[tier]

    async def async_refresh_tiers(self, tiers: tuple[str, ...]) -> None:
        """Ask the given tiers for a refresh, after a setter."""
        await asyncio.gather(
            *(self.coordinators[tier].async_request_refresh() for tier in tiers)
        )

    async def async_persist_token(self) -> None:
        """Write the SDK's current session token to the entry if it changed.

        This is a compare-and-swap: the write happens only while the entry
        still holds the token this hub last knew (hub.user_token). A config
        flow (reauth, change account) may have stored a new token while a poll
        was in flight; the SDK then still reports the old hub's refreshed
        token, and writing it would clobber the flow's token before the reload
        picks it up. When the entry has moved on, leave it alone.

        The running hub already holds the token it persists, so the update
        listener sees no difference and does not reload the entry for it.
        """
        token = await self.hub.async_current_token()
        known = self.hub.user_token
        if self.entry.data.get(CONF_USER_TOKEN) != known:
            return
        if token and token != known:
            self.hub.user_token = token
            self.hass.config_entries.async_update_entry(
                self.entry, data={**self.entry.data, CONF_USER_TOKEN: token}
            )

    @callback
    def report_unavailable(
        self, tier: str, unavailable: list[UnavailableFeature]
    ) -> None:
        """Raise a repair issue per feature the account cannot read; clear the rest."""
        current: set[str] = set()
        slots = self.network_slots
        for item in unavailable:
            issue_id = f"unavailable_{self.entry.entry_id}_{slots[item.network_id]}_{item.feature}"
            current.add(issue_id)
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                issue_id,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key=(
                    "network_unavailable"
                    if item.feature == "network"
                    else "premium_required"
                    if item.premium
                    else "wan_throughput_unavailable"
                    if item.feature == FEATURE_WAN_THROUGHPUT
                    else "feature_unavailable"
                ),
                translation_placeholders={
                    "feature": item.feature,
                    "network": self.network_name(item.network_id),
                },
            )
        for issue_id in self._issues.get(tier, set()) - current:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        self._issues[tier] = current

    @callback
    def clear_issues(self) -> None:
        """Delete every repair issue this entry raised."""
        for issue_ids in self._issues.values():
            for issue_id in issue_ids:
                ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        self._issues.clear()
