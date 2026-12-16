"""Setup waits only for the fast tier; nothing reads as unblocked meanwhile."""

from __future__ import annotations

import asyncio
from typing import Any

from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.eero.api import daily as daily_tier
from custom_components.eero.api import hourly as hourly_tier
from custom_components.eero.const import (
    CONF_ACTIVITY,
    CONF_ACTIVITY_NETWORK,
    CONF_BACKUP_NETWORKS,
    CONF_EEROS,
    CONF_FILTER_EXCLUDE,
    CONF_FILTER_INCLUDE,
    CONF_PROFILES,
    CONF_RESOURCES,
    CONF_WIRED_CLIENTS,
    CONF_WIRED_CLIENTS_FILTER,
    CONF_WIRELESS_CLIENTS,
    CONF_WIRELESS_CLIENTS_FILTER,
    DOMAIN,
)

from conftest import NETWORK_ID, NETWORK_URL, entry_data, network_envelope

MAC = "aa:bb:cc:dd:ee:ff"


def make_entry(hass: HomeAssistant, **data: Any) -> MockConfigEntry:
    resources = {
        NETWORK_ID: {
            CONF_BACKUP_NETWORKS: [],
            CONF_EEROS: [],
            CONF_PROFILES: [],
            CONF_WIRED_CLIENTS: [],
            CONF_WIRED_CLIENTS_FILTER: CONF_FILTER_EXCLUDE,
            CONF_WIRELESS_CLIENTS: [],
            CONF_WIRELESS_CLIENTS_FILTER: CONF_FILTER_INCLUDE,
        }
    }
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=3,
        minor_version=0,
        data=entry_data(**{CONF_RESOURCES: resources, **data}),
        options={},
        unique_id="someone@example.com",
    )
    entry.add_to_hass(hass)
    return entry


def gate(monkeypatch, module: Any, name: str) -> asyncio.Event:
    """Hold a tier's fetch until the returned event is set."""
    opened = asyncio.Event()
    fetch = getattr(module, name)

    async def held(*args: Any, **kwargs: Any) -> Any:
        await opened.wait()
        return await fetch(*args, **kwargs)

    monkeypatch.setattr(module, name, held)
    return opened


def entity_id(hass: HomeAssistant, key: str) -> str | None:
    return er.async_get(hass).async_get_entity_id(
        "switch", DOMAIN, f"{NETWORK_ID}-{MAC}-{key}"
    )


async def test_a_paused_or_blocked_device_never_reads_as_allowed_during_startup(
    hass, sdk_factory, monkeypatch
) -> None:
    """Setup returns while the daily read is held; no state says "allowed" meanwhile.

    The device is paused (fast tier) and blocked (daily tier's block list).
    Paused shows on as soon as setup returns. Blocked has no state until the
    block list is read, then on: never off, at any point in between.
    """
    sdk_factory(
        {
            "networks.get_network": network_envelope(),
            "devices.get_devices": [
                {
                    "url": f"{NETWORK_URL}/devices/{MAC}",
                    "mac": MAC,
                    "wireless": False,
                    "nickname": "TestClient",
                    "paused": True,
                }
            ],
            "blacklist.get_blacklist": [{"mac": MAC}],
        }
    )
    opened = gate(monkeypatch, daily_tier, "fetch_daily")
    states: list[tuple[str, str]] = []

    def record(event: Event) -> None:
        if (new := event.data.get("new_state")) is not None and new.domain == "switch":
            states.append((new.entity_id, new.state))

    hass.bus.async_listen(EVENT_STATE_CHANGED, record)
    entry = make_entry(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    # Setup is done and the daily read has not happened.
    assert not opened.is_set()
    paused = entity_id(hass, "paused")
    assert paused is not None
    assert hass.states.get(paused).state == "on"
    blocked = entity_id(hass, "blocked")
    assert blocked is None or hass.states.get(blocked).state != "off"

    opened.set()
    await hass.async_block_till_done(wait_background_tasks=True)

    blocked = entity_id(hass, "blocked")
    assert blocked is not None
    assert hass.states.get(blocked).state == "on"
    assert hass.states.get(paused).state == "on"
    assert (blocked, "off") not in states
    assert (paused, "off") not in states


async def test_a_daily_failure_after_setup_leaves_the_entry_loaded(
    hass, sdk_factory, monkeypatch
) -> None:
    """The cloud failing the daily read: loaded, and still nothing reads as unblocked."""
    from eero.exceptions import EeroException

    sdk_factory(
        {
            "devices.get_devices": [
                {"url": f"{NETWORK_URL}/devices/{MAC}", "mac": MAC, "wireless": False}
            ],
            "blacklist.get_blacklist": EeroException("cloud down"),
        }
    )
    entry = make_entry(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)

    assert entry.state.name == "LOADED"
    blocked = entity_id(hass, "blocked")
    assert blocked is None or hass.states.get(blocked).state == "unavailable"


async def test_app_events_from_before_startup_are_not_replayed(
    hass, sdk_factory, monkeypatch
) -> None:
    """The event entity is added before the hourly read; that read only primes it."""
    sdk_factory(
        {
            "events.get_app_events": {"events": [{"id": "1", "message": "old"}]},
            "notifications.has_unread": {"has_unread": False},
            "blacklist.get_blacklist": [],
        }
    )
    opened = gate(monkeypatch, hourly_tier, "fetch_hourly")
    entry = make_entry(
        hass,
        **{
            CONF_ACTIVITY: {
                NETWORK_ID: {CONF_ACTIVITY_NETWORK: ["app_events", "notifications_has_unread"]}
            }
        },
    )

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    event_id = "event.testnetwork_app_events"
    assert hass.states.get(event_id) is not None

    opened.set()
    await hass.async_block_till_done(wait_background_tasks=True)

    # Event "1" happened before startup: recorded as seen, never fired.
    assert hass.states.get(event_id).state == "unknown"
