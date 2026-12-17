"""eero.update_reservation and eero.update_port_forward.

One network with one DHCP reservation and one port forward. Each update reads
the entry fresh and reads it back after the write, so the routes below are
what eero would answer at the time of the action.
"""

from __future__ import annotations

from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from pytest_homeassistant_custom_component.common import MockConfigEntry
import pytest
import voluptuous as vol

import custom_components.eero.api.const as eero_api_const
from custom_components.eero.const import DOMAIN

from conftest import NETWORK_ID, NETWORK_URL, entry_data, network_envelope

WIRED_MAC = "aa:bb:cc:dd:ee:01"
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


@pytest.fixture(autouse=True)
def no_confirm_delay(monkeypatch) -> None:
    monkeypatch.setattr(eero_api_const, "CONFIRM_DELAY", 0)


@pytest.fixture
async def sdk(hass, sdk_factory):
    sdk = sdk_factory(
        {
            "networks.get_network": network_envelope(
                resources={"settings": f"{NETWORK_URL}/settings"}
            ),
            "devices.get_devices": [],
            "reservations.get_reservations": [RESERVATION],
            "forwards.get_forwards": [FORWARD],
            "dns.get_dns_settings": {
                "dns": {"mode": "automatic"},
                "ipv6": {"name_servers": {"mode": "automatic"}},
            },
            "reservations.update_reservation": {},
            "forwards.update_forward": {},
        }
    )
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=3,
        minor_version=0,
        data=entry_data(),
        options={},
        unique_id="someone@example.com",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    # The hourly and daily tiers' first reads run in the background.
    await hass.async_block_till_done(wait_background_tasks=True)
    sdk.calls.clear()
    return sdk


WRITE_METHODS = {"update_reservation", "update_forward"}


def writes(sdk) -> list[tuple]:
    return [
        (method, args, kwargs)
        for _domain, method, args, kwargs in sdk.calls
        if method in WRITE_METHODS
    ]


async def call(hass, service: str, **fields) -> None:
    await hass.services.async_call(DOMAIN, service, fields, blocking=True)
    await hass.async_block_till_done()


async def test_update_reservation_sends_every_field_and_confirms(hass, sdk) -> None:
    moved = {**RESERVATION, "ip": "192.0.2.11"}
    sdk.set_route("reservations.get_reservations", ([RESERVATION], [moved]))

    await call(
        hass, "update_reservation", target_network=NETWORK_ID, reservation="r1", ip="192.0.2.11"
    )

    assert writes(sdk) == [
        (
            "update_reservation",
            (
                RESERVATION["url"],
                {
                    "description": "Office printer",
                    "ip": "192.0.2.11",
                    "mac": WIRED_MAC,
                    "public_static_ip": False,
                },
            ),
            {},
        )
    ]


async def test_an_update_that_does_not_read_back_is_reported(hass, sdk) -> None:
    """eero can answer 200 to a write it drops."""
    with pytest.raises(HomeAssistantError, match="still reports the old values"):
        await call(
            hass,
            "update_reservation",
            target_network=NETWORK_ID,
            reservation="r1",
            description="Lab printer",
        )

    assert len(writes(sdk)) == 1
    reads = [m for _d, m, _a, _k in sdk.calls if m == "get_reservations"]
    # The read before the write, the confirming reads, then the daily refresh.
    assert len(reads) == 1 + eero_api_const.CONFIRM_READS + 1


async def test_an_unchanged_reservation_is_not_written(hass, sdk) -> None:
    await call(
        hass,
        "update_reservation",
        target_network=NETWORK_ID,
        reservation="r1",
        description="Office printer",
    )

    assert writes(sdk) == []


async def test_an_unknown_reservation_is_reported(hass, sdk) -> None:
    """An unknown ID is a translated not-found error, and nothing is written."""
    with pytest.raises(ServiceValidationError) as raised:
        await call(
            hass, "update_reservation", target_network=NETWORK_ID, reservation="r9", ip="192.0.2.12"
        )

    assert raised.value.translation_key == "reservation_not_found"
    assert raised.value.translation_placeholders == {"reservation": "r9", "network": "TestNetwork"}
    assert writes(sdk) == []


async def test_an_unknown_forward_is_reported(hass, sdk) -> None:
    with pytest.raises(ServiceValidationError) as raised:
        await call(
            hass, "update_port_forward", target_network=NETWORK_ID, forward="f9", enabled=False
        )

    assert raised.value.translation_key == "forward_not_found"
    assert raised.value.translation_placeholders == {"forward": "f9", "network": "TestNetwork"}
    assert writes(sdk) == []


async def test_update_port_forward(hass, sdk) -> None:
    disabled = {**FORWARD, "enabled": False}
    sdk.set_route("forwards.get_forwards", ([FORWARD], [disabled]))

    await call(
        hass, "update_port_forward", target_network=NETWORK_ID, forward="f1", enabled=False
    )

    body = {key: value for key, value in disabled.items() if key != "url"}
    assert writes(sdk) == [("update_forward", (FORWARD["url"], body), {})]


async def test_mac_ip_and_protocol_in_another_spelling_still_confirm(hass, sdk) -> None:
    """eero stores lowercase, colon-separated MACs: an uppercase one is not a mismatch."""
    moved = {**RESERVATION, "mac": "aa:bb:cc:dd:ee:09"}
    sdk.set_route("reservations.get_reservations", ([RESERVATION], [moved]))

    await call(
        hass,
        "update_reservation",
        target_network=NETWORK_ID,
        reservation="r1",
        mac="AA-BB-CC-DD-EE-09",
    )

    ((_method, (_url, body), _kwargs),) = writes(sdk)
    assert body["mac"] == "aa:bb:cc:dd:ee:09"


async def test_an_unchanged_value_in_another_spelling_is_not_written(hass, sdk) -> None:
    await call(
        hass,
        "update_reservation",
        target_network=NETWORK_ID,
        reservation="r1",
        mac=WIRED_MAC.upper(),
    )
    await call(
        hass, "update_port_forward", target_network=NETWORK_ID, forward="f1", protocol="TCP"
    )

    assert writes(sdk) == []


async def test_a_stored_value_in_another_spelling_still_confirms(hass, sdk) -> None:
    """The read-back compares canonical forms on both sides."""
    stored_upper = {**FORWARD, "protocol": "UDP"}
    sdk.set_route("forwards.get_forwards", ([FORWARD], [stored_upper]))

    await call(
        hass, "update_port_forward", target_network=NETWORK_ID, forward="f1", protocol="udp"
    )

    assert len(writes(sdk)) == 1


async def test_a_forward_that_does_not_read_back_is_reported(hass, sdk) -> None:
    with pytest.raises(HomeAssistantError, match="still reports the old values"):
        await call(
            hass, "update_port_forward", target_network=NETWORK_ID, forward="f1", enabled=False
        )

    assert len(writes(sdk)) == 1
    reads = [m for _d, m, _a, _k in sdk.calls if m == "get_forwards"]
    assert len(reads) == 1 + eero_api_const.CONFIRM_READS + 1


async def test_an_entry_gone_after_the_write_is_not_a_not_found(hass, sdk) -> None:
    """Only the read before the write means the ID is unknown."""
    sdk.set_route("reservations.get_reservations", ([RESERVATION], []))

    with pytest.raises(HomeAssistantError, match="no longer lists reservation r1") as raised:
        await call(
            hass,
            "update_reservation",
            target_network=NETWORK_ID,
            reservation="r1",
            description="Lab printer",
        )

    assert not isinstance(raised.value, ServiceValidationError)
    assert len(writes(sdk)) == 1


@pytest.mark.parametrize(
    ("service", "fields"),
    [
        ("update_reservation", {"reservation": "r1"}),
        ("update_port_forward", {"forward": "f1"}),
    ],
)
async def test_at_least_one_field_is_required(hass, sdk, service, fields) -> None:
    with pytest.raises(vol.Invalid):
        await call(hass, service, target_network=NETWORK_ID, **fields)

    assert writes(sdk) == []


@pytest.mark.parametrize("port", [0, 65536, "http"])
async def test_ports_outside_1_to_65535_are_refused(hass, sdk, port) -> None:
    with pytest.raises(vol.Invalid):
        await call(
            hass, "update_port_forward", target_network=NETWORK_ID, forward="f1", gateway_port=port
        )
    with pytest.raises(vol.Invalid):
        await call(
            hass,
            "create_port_forward",
            target_network=NETWORK_ID,
            ip="192.0.2.10",
            client_port=port,
            gateway_port=8080,
            protocol="tcp",
        )

    assert writes(sdk) == []


@pytest.mark.parametrize("mac", ["aa:bb:cc:dd:ee:ff:gg", "aa:bb:cc:dd:ee", "aa:bb:cc:dd:ee:fg"])
async def test_a_mac_needs_exactly_12_hex_digits(hass, sdk, mac) -> None:
    with pytest.raises(vol.Invalid):
        await call(
            hass, "update_reservation", target_network=NETWORK_ID, reservation="r1", mac=mac
        )

    assert writes(sdk) == []


async def test_stored_text_ports_and_booleans_still_confirm(hass, sdk) -> None:
    """eero may store "8080" and "true": they match the int and bool that were sent."""
    as_text = {**FORWARD, "client_port": "8080", "enabled": "true"}
    moved = {**as_text, "client_port": "8081", "enabled": "false"}
    sdk.set_route("forwards.get_forwards", ([as_text], [moved]))

    await call(
        hass,
        "update_port_forward",
        target_network=NETWORK_ID,
        forward="f1",
        client_port=8081,
        enabled=False,
    )

    ((_method, (_url, body), _kwargs),) = writes(sdk)
    assert body["client_port"] == 8081
    assert body["enabled"] is False


async def test_stored_text_values_equal_to_the_change_are_not_written(hass, sdk) -> None:
    as_text = {**FORWARD, "gateway_port": "8080", "enabled": "true"}
    sdk.set_route("forwards.get_forwards", [as_text])

    await call(
        hass,
        "update_port_forward",
        target_network=NETWORK_ID,
        forward="f1",
        gateway_port=8080,
        enabled=True,
    )

    assert writes(sdk) == []
