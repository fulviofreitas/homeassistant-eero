"""Scheduled pause and profile actions, and the Scheduled pauses sensor.

One network with two profiles: "Kids", configured as entities, and "Adults",
not configured. Every action reads profiles and pauses fresh, so the routes
below are what eero would answer at the time of the action.
"""

from __future__ import annotations

from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry
import pytest

from custom_components.eero.const import (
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

from custom_components.eero.const import CONF_MISCELLANEOUS, CONF_NETWORKS
from eero.exceptions import EeroAPIException

from conftest import NETWORK_ID, NETWORK_URL, entry_data, network_envelope

WIRED_MAC = "aa:bb:cc:dd:ee:01"
WIRED_URL = f"{NETWORK_URL}/devices/aabbccddee01"
WIRELESS_MAC = "aa:bb:cc:dd:ee:02"
WIRELESS_URL = f"{NETWORK_URL}/devices/aabbccddee02"
KIDS_URL = f"{NETWORK_URL}/profiles/111"
ADULTS_URL = f"{NETWORK_URL}/profiles/222"
PAUSE_URL = f"{KIDS_URL}/schedules/s1"

WIRED = {
    "url": WIRED_URL,
    "mac": WIRED_MAC,
    "ip": "192.0.2.10",
    "wireless": False,
    "nickname": "Office printer",
    "paused": False,
}
WIRELESS = {
    "url": WIRELESS_URL,
    "mac": WIRELESS_MAC,
    "ip": "192.0.2.20",
    "wireless": True,
    "nickname": "Tablet",
    "paused": False,
}


def profiles(kids_devices=None, adults_devices=None) -> list[dict]:
    kids = {"url": KIDS_URL, "name": "Kids", "paused": False}
    adults = {"url": ADULTS_URL, "name": "Adults", "paused": False}
    if kids_devices is not None:
        kids["devices"] = kids_devices
    if adults_devices is not None:
        adults["devices"] = adults_devices
    return [kids, adults]


HOMEWORK = {
    "url": PAUSE_URL,
    "name": "Homework",
    "days": ["Monday", "Tuesday"],
    "start": "16:00",
    "end": "18:00",
    "enabled": True,
}
RESERVATION = {
    "url": f"{NETWORK_URL}/reservations/r1",
    "ip": "192.0.2.10",
    "mac": WIRED_MAC,
    "description": "Office printer",
    "public_static_ip": False,
}
FORWARD = {
    "url": f"{NETWORK_URL}/forwards/f1",
    "ip": "192.0.2.10",
    "client_port": 8080,
    "gateway_port": 8080,
    "protocol": "tcp",
    "description": "Home server",
    "enabled": True,
}


@pytest.fixture
async def sdk(hass, sdk_factory):
    sdk = sdk_factory(
        {
            "networks.get_network": network_envelope(
                resources={
                    "settings": f"{NETWORK_URL}/settings",
                    "profiles": f"{NETWORK_URL}/profiles",
                }
            ),
            "devices.get_devices": [WIRED, WIRELESS],
            "profiles.get_profiles": profiles(
                kids_devices=[{"url": WIRED_URL, "mac": WIRED_MAC}], adults_devices=[]
            ),
            "schedule.get_schedules": [HOMEWORK],
            "blacklist.get_blacklist": [],
            "reservations.get_reservations": [RESERVATION],
            "forwards.get_forwards": [FORWARD],
            "dns.get_dns_settings": {
                "dns": {"mode": "automatic"},
                "ipv6": {"name_servers": {"mode": "automatic"}},
            },
            **{
                write: {}
                for write in (
                    "profiles.create_profile",
                    "profiles.rename_profile",
                    "profiles.delete_profile",
                    "devices.pause_device",
                    "blacklist.add_to_blacklist",
                    "blacklist.remove_from_blacklist",
                    "reservations.update_reservation",
                    "forwards.update_forward",
                    "schedule.create_schedule",
                    "schedule.update_schedule",
                    "schedule.delete_schedule",
                )
            },
        }
    )
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=3,
        minor_version=0,
        data=entry_data(
            **{
                CONF_RESOURCES: {
                    NETWORK_ID: {
                        CONF_BACKUP_NETWORKS: [],
                        CONF_EEROS: [],
                        CONF_PROFILES: ["111"],
                        CONF_WIRED_CLIENTS: [],
                        CONF_WIRED_CLIENTS_FILTER: CONF_FILTER_EXCLUDE,
                        CONF_WIRELESS_CLIENTS: [],
                        CONF_WIRELESS_CLIENTS_FILTER: CONF_FILTER_INCLUDE,
                    }
                }
            }
        ),
        options={},
        unique_id="someone@example.com",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    sdk.calls.clear()
    return sdk


WRITE_METHODS = {
    "set_profile_devices",
    "create_profile",
    "rename_profile",
    "delete_profile",
    "pause_device",
    "add_to_blacklist",
    "remove_from_blacklist",
    "update_reservation",
    "update_forward",
    "create_schedule",
    "update_schedule",
    "delete_schedule",
}


def writes(sdk) -> list[tuple]:
    return [
        (method, args, kwargs)
        for _domain, method, args, kwargs in sdk.calls
        if method in WRITE_METHODS
    ]


async def call(hass, service: str, **fields) -> None:
    await hass.services.async_call(DOMAIN, service, fields, blocking=True)
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_the_profile_lists_its_scheduled_pauses(hass, sdk) -> None:
    """The sensor starts disabled; enabled, it lists the profile's pauses."""
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{NETWORK_ID}-111-scheduled_pause_count"
    )
    assert entity_id is not None
    assert registry.async_get(entity_id).disabled_by is er.RegistryEntryDisabler.INTEGRATION
    assert hass.states.get(entity_id) is None

    registry.async_update_entity(entity_id, disabled_by=None)
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)

    state = hass.states.get(entity_id)
    assert state.state == "1"
    assert state.attributes["schedules"] == [
        {
            "id": "s1",
            "name": "Homework",
            "days": ["Monday", "Tuesday"],
            "start": "16:00",
            "end": "18:00",
            "enabled": True,
        }
    ]


async def test_create_schedule(hass, sdk) -> None:
    await call(
        hass,
        "create_schedule",
        profile="Kids",
        name="School night",
        days=["Sunday", "monday"],
        start="21:00",
        end="06:30",
    )

    assert writes(sdk) == [
        (
            "create_schedule",
            (NETWORK_ID, "111"),
            {
                "name": "School night",
                "days": ["Sunday", "Monday"],
                "start": "21:00",
                "end": "06:30",
                "enabled": True,
            },
        )
    ]


async def test_an_identical_schedule_is_not_created_again(hass, sdk) -> None:
    await call(
        hass,
        "create_schedule",
        profile="Kids",
        name="homework",
        days=["tuesday", "monday"],
        start="16:00",
        end="18:00",
    )

    assert writes(sdk) == []


async def test_an_unknown_day_is_refused(hass, sdk) -> None:
    with pytest.raises(Exception, match="days"):
        await call(
            hass,
            "create_schedule",
            profile="Kids",
            name="X",
            days=["Funday"],
            start="16:00",
            end="18:00",
        )


async def test_update_schedule_by_name(hass, sdk) -> None:
    await call(hass, "update_schedule", profile="Kids", schedule="Homework", end="18:30")

    assert writes(sdk) == [("update_schedule", (HOMEWORK,), {"end": "18:30"})]


async def test_update_schedule_by_id_with_nothing_changed(hass, sdk) -> None:
    await call(
        hass,
        "update_schedule",
        profile="111",
        schedule="s1",
        days=["tuesday", "Monday"],
        enabled=True,
    )

    assert writes(sdk) == []


async def test_delete_schedule(hass, sdk) -> None:
    await call(hass, "delete_schedule", profile="Kids", schedule="s1")

    assert writes(sdk) == [("delete_schedule", (HOMEWORK,), {})]


async def test_an_unknown_schedule_is_refused(hass, sdk) -> None:
    with pytest.raises(ServiceValidationError) as raised:
        await call(hass, "delete_schedule", profile="Kids", schedule="Chores")

    assert raised.value.translation_key == "schedule_not_found"


async def test_two_schedules_of_one_name_are_refused(hass, sdk) -> None:
    sdk.set_route(
        "schedule.get_schedules",
        [HOMEWORK, {**HOMEWORK, "url": f"{KIDS_URL}/schedules/s2", "days": ["Friday"]}],
    )

    with pytest.raises(ServiceValidationError) as raised:
        await call(hass, "delete_schedule", profile="Kids", schedule="Homework")

    assert raised.value.translation_key == "schedule_ambiguous"
    assert writes(sdk) == []


async def test_create_profile(hass, sdk) -> None:
    await call(hass, "create_profile", target_network="TestNetwork", name="Guests")
    await call(hass, "create_profile", target_network="TestNetwork", name="kids")

    assert writes(sdk) == [("create_profile", (NETWORK_ID, "Guests"), {})]


async def test_rename_profile(hass, sdk) -> None:
    await call(hass, "rename_profile", profile="Adults", name="Grown-ups")
    await call(hass, "rename_profile", profile="Kids", name="Kids")

    assert writes(sdk) == [("rename_profile", (NETWORK_ID, "222", "Grown-ups"), {})]


async def test_delete_profile(hass, sdk) -> None:
    await call(hass, "delete_profile", profile="222")

    assert writes(sdk) == [("delete_profile", (NETWORK_ID, "222"), {})]


async def test_target_network_limits_the_profile_search(hass, sdk) -> None:
    with pytest.raises(ServiceValidationError) as raised:
        await call(hass, "delete_profile", profile="Kids", target_network="Elsewhere")

    assert raised.value.translation_key == "profile_not_found"
    assert writes(sdk) == []


async def test_a_configured_profile_is_not_deleted(hass, sdk) -> None:
    """Kids is selected in the options: its entities and polls still use it."""
    with pytest.raises(ServiceValidationError) as raised:
        await call(hass, "delete_profile", profile="Kids")

    assert raised.value.translation_key == "profile_configured"
    assert writes(sdk) == []


SECOND_ID = "7654321"


async def _two_networks(hass, sdk_factory, profiles_route):
    """One entry with two networks; profiles answered by profiles_route."""
    def network_route(args, _kwargs) -> dict:
        url = f"/2.2/networks/{args[0]}"
        return network_envelope(
            url=url,
            name={NETWORK_ID: "TestNetwork", SECOND_ID: "Second"}[args[0]],
            resources={"settings": f"{url}/settings", "profiles": f"{url}/profiles"},
        )

    sdk = sdk_factory(
        {
            "networks.get_network": network_route,
            "profiles.get_profiles": profiles_route,
            "profiles.rename_profile": {},
        }
    )
    data = entry_data(**{CONF_NETWORKS: [NETWORK_ID, SECOND_ID]})
    data[CONF_RESOURCES][SECOND_ID] = data[CONF_RESOURCES][NETWORK_ID]
    data[CONF_MISCELLANEOUS][SECOND_ID] = data[CONF_MISCELLANEOUS][NETWORK_ID]
    entry = MockConfigEntry(
        domain=DOMAIN, version=3, minor_version=0, data=data,
        options={}, unique_id="someone@example.com",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    sdk.calls.clear()
    return sdk


def _second_only(args, _kwargs) -> list:
    if args[0] == NETWORK_ID:
        raise EeroAPIException(500, "profiles unreadable")
    return [{"url": f"/2.2/networks/{SECOND_ID}/profiles/333", "name": "Teens", "devices": []}]


async def test_an_unreadable_network_does_not_stop_a_search_by_id(
    hass, sdk_factory
) -> None:
    sdk = await _two_networks(hass, sdk_factory, _second_only)

    await call(hass, "rename_profile", profile="333", name="Teenagers")

    assert writes(sdk) == [("rename_profile", (SECOND_ID, "333", "Teenagers"), {})]


@pytest.mark.parametrize("service", ["rename_profile", "delete_profile"])
async def test_an_unreadable_network_stops_a_search_by_name(
    hass, sdk_factory, service
) -> None:
    """The unread network may have a Teens too: acting on the other is a guess.

    Read, both networks would have a Teens, and the name would be refused as
    ambiguous; one read failing must not turn that into a write on the other.
    """
    sdk = await _two_networks(hass, sdk_factory, _second_only)
    fields = {"name": "Teenagers"} if service == "rename_profile" else {}

    with pytest.raises(HomeAssistantError) as raised:
        await call(hass, service, profile="Teens", **fields)

    assert raised.value.translation_key == "api_error"
    assert writes(sdk) == []


async def test_with_no_match_the_unreadable_network_is_reported(hass, sdk_factory) -> None:
    sdk = await _two_networks(hass, sdk_factory, _second_only)

    with pytest.raises(HomeAssistantError) as raised:
        await call(hass, "rename_profile", profile="Kids", name="Children")

    assert raised.value.translation_key == "api_error"
    assert "profiles unreadable" in str(raised.value.translation_placeholders)
    assert writes(sdk) == []


async def test_a_pause_that_starts_when_it_ends_is_refused(hass, sdk) -> None:
    """start == end is no pause; refused on create and on update."""
    with pytest.raises(ServiceValidationError) as raised:
        await call(
            hass,
            "create_schedule",
            profile="Kids",
            name="Nothing",
            days=["monday"],
            start="16:00",
            end="16:00",
        )
    assert raised.value.translation_key == "schedule_same_start_end"

    # Homework ends at 18:00: moving its start there would leave no pause.
    with pytest.raises(ServiceValidationError) as raised:
        await call(hass, "update_schedule", profile="Kids", schedule="Homework", start="18:00")
    assert raised.value.translation_key == "schedule_same_start_end"
    assert writes(sdk) == []


async def test_a_day_given_twice_is_sent_once(hass, sdk) -> None:
    await call(
        hass,
        "create_schedule",
        profile="Kids",
        name="Chores",
        days=["monday", "Monday", "tuesday"],
        start="10:00",
        end="11:00",
    )

    assert writes(sdk)[0][2]["days"] == ["Monday", "Tuesday"]


async def test_create_over_an_identical_pause_sets_its_enabled_state(hass, sdk) -> None:
    """The same pause, asked for disabled, is disabled rather than left as is."""
    await call(
        hass,
        "create_schedule",
        profile="Kids",
        name="Homework",
        days=["monday", "tuesday"],
        start="16:00",
        end="18:00",
        enabled=False,
    )

    assert writes(sdk) == [("update_schedule", (HOMEWORK,), {"enabled": False})]


@pytest.mark.parametrize(
    "days", [["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], ["Saturday", "Sunday"]]
)
async def test_the_bedtime_pause_is_not_deleted(hass, sdk, days) -> None:
    """Bedtime belongs to the profile's Bedtime entities; turn it off there."""
    bedtime = {**HOMEWORK, "url": f"{KIDS_URL}/schedules/s9", "name": "Bedtime", "days": days}
    sdk.set_route("schedule.get_schedules", [HOMEWORK, bedtime])

    with pytest.raises(ServiceValidationError) as raised:
        await call(hass, "delete_schedule", profile="Kids", schedule="bedtime")

    assert raised.value.translation_key == "schedule_bedtime"
    assert writes(sdk) == []


async def test_a_pause_named_bedtime_on_other_days_can_be_deleted(hass, sdk) -> None:
    other = {**HOMEWORK, "name": "Bedtime", "days": ["Friday"]}
    sdk.set_route("schedule.get_schedules", [other])

    await call(hass, "delete_schedule", profile="Kids", schedule="Bedtime")

    assert writes(sdk) == [("delete_schedule", (other,), {})]


WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
BEDTIME = {
    **HOMEWORK,
    "url": f"{KIDS_URL}/schedules/s9",
    "name": "Bedtime",
    "days": WEEKDAYS,
    "start": "21:00",
    "end": "07:00",
}


@pytest.mark.parametrize(
    "change", [{"name": "Lights out"}, {"days": ["friday", "saturday", "sunday"]}]
)
async def test_the_bedtime_pause_keeps_its_name_and_days(hass, sdk, change) -> None:
    """Renamed or moved, the Bedtime entities would lose it and make another."""
    sdk.set_route("schedule.get_schedules", [HOMEWORK, BEDTIME])

    with pytest.raises(ServiceValidationError) as raised:
        await call(hass, "update_schedule", profile="Kids", schedule="s9", **change)

    assert raised.value.translation_key == "schedule_bedtime_fixed"
    assert writes(sdk) == []


async def test_the_bedtime_pause_times_can_change(hass, sdk) -> None:
    sdk.set_route("schedule.get_schedules", [HOMEWORK, BEDTIME])

    await call(
        hass,
        "update_schedule",
        profile="Kids",
        schedule="Bedtime",
        name="bedtime",
        days=list(reversed(WEEKDAYS)),
        start="21:30",
    )

    assert writes(sdk) == [
        (
            "update_schedule",
            (BEDTIME,),
            {"name": "bedtime", "days": list(reversed(WEEKDAYS)), "start": "21:30"},
        )
    ]


async def test_a_second_bedtime_is_refused(hass, sdk) -> None:
    """On create, and on an update that would make Homework a Bedtime."""
    sdk.set_route("schedule.get_schedules", [HOMEWORK, BEDTIME])

    with pytest.raises(ServiceValidationError) as raised:
        await call(
            hass,
            "create_schedule",
            profile="Kids",
            name="Bedtime",
            days=[day.lower() for day in WEEKDAYS],
            start="22:00",
            end="06:00",
        )
    assert raised.value.translation_key == "schedule_bedtime_exists"

    with pytest.raises(ServiceValidationError) as raised:
        await call(
            hass,
            "update_schedule",
            profile="Kids",
            schedule="Homework",
            name="Bedtime",
            days=WEEKDAYS,
        )
    assert raised.value.translation_key == "schedule_bedtime_exists"
    assert writes(sdk) == []


async def test_creating_the_existing_bedtime_again_is_no_second_one(hass, sdk) -> None:
    """The same name, days and times is that pause: nothing to refuse or send."""
    sdk.set_route("schedule.get_schedules", [HOMEWORK, BEDTIME])

    await call(
        hass,
        "create_schedule",
        profile="Kids",
        name="Bedtime",
        days=WEEKDAYS,
        start="21:00",
        end="07:00",
    )

    assert writes(sdk) == []


async def test_a_pause_time_with_seconds_is_refused(hass, sdk) -> None:
    """eero keeps HH:MM: 16:00:00 to 16:00:30 would have been no pause at all."""
    with pytest.raises(Exception, match="minute"):
        await call(
            hass,
            "create_schedule",
            profile="Kids",
            name="Blink",
            days=["monday"],
            start="16:00:00",
            end="16:00:30",
        )
    # The time selector always sends ":00" seconds: that is fine.
    await call(
        hass,
        "create_schedule",
        profile="Kids",
        name="Chores",
        days=["monday"],
        start="10:00:00",
        end="11:00:00",
    )
    assert writes(sdk)[0][2]["start"] == "10:00"


async def test_renaming_a_configured_profile_renames_its_device(hass, sdk) -> None:
    """The device follows at once, but a name the user gave it is kept."""
    registry = dr.async_get(hass)
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    (device,) = [
        device
        for device in dr.async_entries_for_config_entry(registry, entry.entry_id)
        if (device.name or "").endswith("Kids")
    ]

    await call(hass, "rename_profile", profile="Kids", name="Children")
    assert registry.async_get(device.id).name == device.name.replace("Kids", "Children")

    registry.async_update_device(device.id, name_by_user="My kids")
    await call(hass, "rename_profile", profile="111", name="Little ones")
    assert registry.async_get(device.id).name == device.name.replace("Kids", "Children")
    assert registry.async_get(device.id).name_by_user == "My kids"


async def test_a_rename_to_another_profiles_name_is_refused(hass, sdk) -> None:
    with pytest.raises(ServiceValidationError) as raised:
        await call(hass, "rename_profile", profile="Adults", name="kids")

    assert raised.value.translation_key == "profile_name_taken"
    assert writes(sdk) == []
    # A change of case of the profile's own name is a rename.
    await call(hass, "rename_profile", profile="Adults", name="ADULTS")
    assert writes(sdk) == [("rename_profile", (NETWORK_ID, "222", "ADULTS"), {})]
