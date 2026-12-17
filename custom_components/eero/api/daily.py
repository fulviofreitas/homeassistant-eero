"""The daily tier: the lists, settings and hardware that rarely change.

It reads the block list, the profiles' schedules and (with the DNS-policy
subsystem on) their content filters, the DHCP reservations, the
port forwards, fast transition, the eeros' ports (connections), Thread, the
entitlements, the backup access points and backup internet, and the firmware
updates with their release notes. Which of them are read follows the update
config, the network's resources and capabilities, and the premium plan.

These change when somebody changes them, so they are polled daily and
refreshed on demand after a setter that touches them.

Module functions that take the hub, whose SDK client and transport they use.
EeroHub.fetch_daily delegates here.
"""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import TYPE_CHECKING, Any

from eero.exceptions import EeroNetworkException, EeroTimeoutException

from .util import (
    backup_access_point_ok,
    dns_policies_enabled,
    gather_in_order,
    premium_enabled,
)

if TYPE_CHECKING:
    from . import EeroHub, EeroUpdateConfig

_LOGGER = logging.getLogger(__name__)

# Transport failures that leave the backup reads out instead of failing the
# whole tier: an unanswered backup endpoint must not block setup or a poll.
_BACKUP_SKIPPABLE = (EeroTimeoutException, EeroNetworkException, TimeoutError)


async def fetch_daily(
    hub: EeroHub, network_id: str, network: dict[str, Any], config: EeroUpdateConfig
) -> dict[str, Any]:
    """Everything the daily tier reads, as one payload (see the module docstring)."""
    payload: dict[str, Any] = {}
    resources = network.get("resources") or {}
    # Independent reads run together (hub.call caps how many at once); the
    # backup reads need the entitlements, which _read_hardware stores.
    await gather_in_order(
        _read_clients(hub, network_id, config, payload),
        _read_profile_dns_policies(hub, network_id, network, config, payload),
        _read_network_settings(hub, network_id, payload),
        _read_hardware(hub, network_id, resources, config, payload),
        _read_updates(hub, network_id, network, config, payload),
    )
    await _read_backup(hub, network_id, network, config, payload)
    return payload


async def _read_each(
    ids: list[str], read: Callable[[str], Awaitable[Any]], default: Any
) -> dict[str, Any]:
    """Read one thing per ID, together; an empty answer becomes default.

    With a default of None every answer is kept as it came.
    """
    results = await gather_in_order(*(read(item) for item in ids))
    return {
        item: result if default is None else result or default
        for item, result in zip(ids, results, strict=True)
    }


async def _read_clients(
    hub: EeroHub, network_id: str, config: EeroUpdateConfig, payload: dict[str, Any]
) -> None:
    """Read what the client entities need: the block list and bedtime schedules."""
    async def blacklist() -> None:
        payload["blacklist"] = (
            await hub.call_optional(
                hub.sdk.blacklist.get_blacklist(network_id),
                f"/2.2/networks/{network_id}/blacklist",
                network_id,
                "blacklist",
            )
            or []
        )

    async def schedules() -> None:
        # "*" is only ever seen from snapshot(), which has no real profile
        # IDs to resolve schedules for. eero-api 8.4.4+ reads the profile
        # and returns its "schedule" array (the schedules collection GET
        # answers 404), so the saved-response name is the profile's path.
        payload["schedules"] = await _read_each(
            [profile_id for profile_id in config.profiles if profile_id != "*"],
            lambda profile_id: hub.call_optional(
                hub.sdk.schedule.get_schedules(network_id, profile_id),
                f"/2.2/networks/{network_id}/profiles/{profile_id}/schedule",
                network_id,
                "schedules",
            ),
            [],
        )

    await gather_in_order(
        *([blacklist()] if config.get_blacklist else []),
        *([schedules()] if config.get_schedules else []),
    )


async def _read_profile_dns_policies(
    hub: EeroHub,
    network_id: str,
    network: dict[str, Any],
    config: EeroUpdateConfig,
    payload: dict[str, Any],
) -> None:
    """Read each configured profile's DNS policies: the content-filter switches' state.

    Only when the network's DNS-policy subsystem is on: with it off the
    content-filter write may change nothing, so the switches are unavailable
    and there is nothing to read for them.
    """
    if not config.get_profiles or not dns_policies_enabled(network):
        return
    payload["profile_dns_policies"] = await _read_each(
        [profile_id for profile_id in config.profiles if profile_id != "*"],
        lambda profile_id: hub.call_optional(
            hub.sdk.dns_policies.get_profile_dns_policies(network_id, profile_id),
            f"/2.2/networks/{network_id}/dns_policies/profiles/{profile_id}",
            network_id,
            "content_filters",
        ),
        None,
    )


async def _read_network_settings(
    hub: EeroHub, network_id: str, payload: dict[str, Any]
) -> None:
    """Read the network's reservations, port forwards and fast transition."""
    reservations, forwards, fast_transition = await gather_in_order(
        hub.call_optional(
            hub.sdk.reservations.get_reservations(network_id),
            f"/2.2/networks/{network_id}/reservations",
            network_id,
            "reservations",
        ),
        hub.call_optional(
            hub.sdk.forwards.get_forwards(network_id),
            f"/2.2/networks/{network_id}/forwards",
            network_id,
            "forwards",
        ),
        hub.call_optional(
            hub.sdk.security.get_fast_transition(network_id),
            f"/2.2/networks/{network_id}/fast_transition",
            network_id,
            "fast_transition",
        ),
    )
    payload["reservations"] = reservations or []
    payload["forwards"] = forwards or []
    payload["fast_transition"] = fast_transition


async def _read_hardware(
    hub: EeroHub,
    network_id: str,
    resources: dict[str, Any],
    config: EeroUpdateConfig,
    payload: dict[str, Any],
) -> None:
    """Read the eeros' ports, the Thread network and the entitlements."""
    async def connections() -> None:
        payload["connections"] = await _read_each(
            list(config.eeros),
            lambda eero_id: hub.call_optional(
                hub.sdk.eeros.get_connections(network_id, eero_id),
                f"/2.2/eeros/{eero_id}/connections",
                network_id,
                "connections",
            ),
            {},
        )

    async def thread() -> None:
        payload["thread"] = await hub.call_optional(
            hub.sdk.thread.get_thread(network_id),
            f"/2.2/networks/{network_id}/thread",
            network_id,
            "thread",
        )

    async def features() -> None:
        payload["features"] = await hub.call_optional(
            hub.sdk.entitlements.get_features(network_id),
            f"/2.2/entitlements/networks/{network_id}/features",
            network_id,
            "entitlements",
        )

    await gather_in_order(
        *([connections()] if config.get_connections else []),
        *([thread()] if resources.get("thread") else []),
        features(),
    )


async def _read_backup(
    hub: EeroHub,
    network_id: str,
    network: dict[str, Any],
    config: EeroUpdateConfig,
    payload: dict[str, Any],
) -> None:
    """Read the backup access points and backup internet, where offered.

    Needs the entitlements read before it, to know whether the network has
    the premium plan.
    """
    capabilities = network.get("capabilities") or {}
    backup_access_point = capabilities.get("backup_access_point") or {}
    if config.get_backup_access_points and backup_access_point_ok(
        capable=backup_access_point.get("capable"),
        requirements=backup_access_point.get("requirements"),
    ):
        if premium_enabled(network, payload["features"]):
            try:
                backup_access_points, backup_internet = await gather_in_order(
                    hub.call_optional(
                        hub.sdk.backup_access_points.list(network_id),
                        f"/2.2/networks/{network_id}/backup_access_points",
                        network_id,
                        "backup_access_points",
                    ),
                    hub.call_optional(
                        hub.sdk.backup.get_backup_internet(network_id),
                        f"/2.2/networks/{network_id}/backupinternet",
                        network_id,
                        "backup_internet",
                    ),
                    # Skipped below on a timeout: that must not stop the
                    # rest of the poll, as a failure normally would.
                    isolated=True,
                )
            except _BACKUP_SKIPPABLE as exception:
                # Leave both keys out: an empty list would read as "no backup
                # access points" rather than "not read this time".
                _LOGGER.warning(
                    "Skipping the backup access point reads: %s",
                    type(exception).__name__,
                )
                return
            payload["backup_access_points"] = backup_access_points or []
            payload["backup_internet"] = backup_internet


async def _read_updates(
    hub: EeroHub,
    network_id: str,
    network: dict[str, Any],
    config: EeroUpdateConfig,
    payload: dict[str, Any],
) -> None:
    """Read the firmware updates and, if wanted, their release notes."""
    updates = await hub.call_optional(
        hub.sdk.updates.get_updates(network_id),
        f"/2.2/networks/{network_id}/updates",
        network_id,
        "updates",
    )
    if not isinstance(updates, dict):
        updates = dict(network.get("updates") or {})
    if config.get_release_notes:
        await hub.attach_release_notes(updates)
    payload["updates"] = updates
