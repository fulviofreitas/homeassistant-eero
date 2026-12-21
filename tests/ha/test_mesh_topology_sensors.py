"""Mesh topology sensors (issue #79): created per eero, with the right IDs and states."""

from __future__ import annotations

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from harness import MockConfigEntry

from custom_components.eero.const import CONF_EEROS, CONF_RESOURCES, DOMAIN, TIER_FAST

from conftest import NETWORK_ID, entry_data, network_envelope

MESH_KEYS = ("backhaul_type", "mesh_connection_strength", "upstream_node")


def eero(eero_id: str, location: str, **fields) -> dict:
    data = {
        "url": f"/2.2/eeros/{eero_id}",
        "model": "eero 6",
        "location": location,
        "gateway": False,
        "wired": True,
        "connection_type": "WIRED",
        "mesh_quality_bars": 5,
        "wireless_upstream_node": None,
        "ethernet_status": {"statuses": []},
        "status": "green",
    }
    data.update(fields)
    return data


def wired_uplink(url: str, location: str) -> dict:
    return {
        "statuses": [
            {
                "isWanPort": True,
                "hasCarrier": True,
                "isLeafWiredToUpstream": False,
                "neighbor": {"type": "EERO", "metadata": {"location": location, "url": url}},
            }
        ]
    }


def mesh_eeros() -> list[dict]:
    """Gateway -> Hall (wired) -> Attic (wireless over Hall's location)."""
    return [
        eero("g1", "Living Room", gateway=True),
        eero("h1", "Hall", ethernet_status=wired_uplink("/2.2/eeros/g1", "Living Room")),
        eero(
            "a1",
            "Attic",
            wired=False,
            connection_type="WIRELESS",
            mesh_quality_bars=3,
            wireless_upstream_node={
                "name": "Hall",
                "primary_mesh_radio": "6GHz",
                "node_or_proxied_node_id": 12345,
                "is_proxied_node": False,
            },
        ),
    ]


async def setup_mesh(hass, sdk_factory, eeros: list[dict] | None = None):
    eeros = mesh_eeros() if eeros is None else eeros
    sdk = sdk_factory(
        {
            "networks.get_network": network_envelope(eeros={"count": len(eeros), "data": eeros}),
        }
    )
    ids = [item["url"].rsplit("/", 1)[1] for item in eeros]
    data = entry_data()
    data[CONF_RESOURCES][NETWORK_ID][CONF_EEROS] = ids
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=3,
        minor_version=0,
        data=data,
        options={},
        unique_id="someone@example.com",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    return sdk, entry


def state_of(hass, eero_id: str, key: str):
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{NETWORK_ID}-{eero_id}-{key}")
    assert entity_id is not None, f"no sensor with unique ID {NETWORK_ID}-{eero_id}-{key}"
    state = hass.states.get(entity_id)
    assert state is not None
    return state


async def test_three_sensors_per_eero_with_expected_unique_ids(hass, sdk_factory) -> None:
    _sdk, entry = await setup_mesh(hass, sdk_factory)
    registry = er.async_get(hass)
    unique_ids = {
        entity.unique_id
        for entity in er.async_entries_for_config_entry(registry, entry.entry_id)
        if entity.domain == "sensor"
    }
    expected = {
        f"{NETWORK_ID}-{eero_id}-{key}" for eero_id in ("g1", "h1", "a1") for key in MESH_KEYS
    }
    assert expected <= unique_ids
    # Nothing else mesh-shaped leaks in (no network-level mesh entity).
    assert {uid for uid in unique_ids if uid.rsplit("-", 1)[-1] in MESH_KEYS} == expected


async def test_mesh_sensors_are_diagnostic_and_enabled(hass, sdk_factory) -> None:
    _sdk, entry = await setup_mesh(hass, sdk_factory)
    registry = er.async_get(hass)
    mesh_entities = [
        entity
        for entity in er.async_entries_for_config_entry(registry, entry.entry_id)
        if entity.unique_id.rsplit("-", 1)[-1] in MESH_KEYS
    ]
    assert len(mesh_entities) == 9
    for entity in mesh_entities:
        assert entity.entity_category == er.EntityCategory.DIAGNOSTIC, entity.unique_id
        assert entity.disabled_by is None, entity.unique_id


async def test_wired_gateway_states(hass, sdk_factory) -> None:
    await setup_mesh(hass, sdk_factory)

    assert state_of(hass, "g1", "backhaul_type").state == "wired"
    assert state_of(hass, "g1", "mesh_connection_strength").state == "unknown"

    upstream = state_of(hass, "g1", "upstream_node")
    assert upstream.state == "unknown"
    assert upstream.attributes["downstream_nodes"] == ["Hall"]
    assert upstream.attributes["upstream_eero_id"] is None
    assert upstream.attributes["backhaul_radio"] is None
    assert upstream.attributes["connection_method"] == "wired"


async def test_wired_node_states(hass, sdk_factory) -> None:
    await setup_mesh(hass, sdk_factory)

    assert state_of(hass, "h1", "backhaul_type").state == "wired"
    assert state_of(hass, "h1", "mesh_connection_strength").state == "unknown"

    upstream = state_of(hass, "h1", "upstream_node")
    assert upstream.state == "Living Room"
    assert upstream.attributes["upstream_eero_id"] == "g1"
    assert upstream.attributes["backhaul_radio"] is None
    assert upstream.attributes["connection_method"] == "wired"
    assert upstream.attributes["downstream_nodes"] == ["Attic"]


async def test_wireless_node_states(hass, sdk_factory) -> None:
    await setup_mesh(hass, sdk_factory)

    assert state_of(hass, "a1", "backhaul_type").state == "wireless"

    strength = state_of(hass, "a1", "mesh_connection_strength")
    assert strength.state == "3"
    assert strength.attributes["unit_of_measurement"] == "bars"
    assert strength.attributes["state_class"] == "measurement"

    upstream = state_of(hass, "a1", "upstream_node")
    assert upstream.state == "Hall"
    assert upstream.attributes["upstream_eero_id"] == "h1"
    assert upstream.attributes["backhaul_radio"] == "6GHz"
    assert upstream.attributes["connection_method"] == "wireless"
    assert upstream.attributes["downstream_nodes"] == []


async def test_backhaul_type_is_an_enum_sensor(hass, sdk_factory) -> None:
    await setup_mesh(hass, sdk_factory)
    state = state_of(hass, "a1", "backhaul_type")
    assert state.attributes["device_class"] == "enum"
    assert state.attributes["options"] == ["wired", "wireless"]


async def test_ambiguous_parent_leaves_upstream_unknown(hass, sdk_factory) -> None:
    eeros = mesh_eeros()
    eeros.append(eero("h2", "Hall"))  # a second eero named like the Attic's parent
    await setup_mesh(hass, sdk_factory, eeros)

    upstream = state_of(hass, "a1", "upstream_node")
    assert upstream.state == "unknown"
    assert upstream.attributes["upstream_eero_id"] is None
    # The radio and method are still reported; only the parent is unresolved.
    assert upstream.attributes["backhaul_radio"] == "6GHz"
    assert upstream.attributes["connection_method"] == "wireless"
    assert state_of(hass, "a1", "mesh_connection_strength").state == "3"


async def test_eero_without_mesh_fields_reports_unknown(hass, sdk_factory) -> None:
    bare = {
        "url": "/2.2/eeros/b1",
        "model": "eero 6",
        "location": "Bare",
        "status": "green",
    }
    await setup_mesh(hass, sdk_factory, [bare])
    for key in MESH_KEYS:
        assert state_of(hass, "b1", key).state == "unknown", key


async def test_eero_devices_link_to_the_network_device_never_to_another_eero(
    hass, sdk_factory
) -> None:
    _sdk, entry = await setup_mesh(hass, sdk_factory)
    devices = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    network = next(d for d in devices if (DOMAIN, NETWORK_ID) in d.identifiers)
    eero_devices = [d for d in devices if d.id != network.id]
    assert len(eero_devices) == 3
    assert all(d.via_device_id == network.id for d in eero_devices)
    assert network.via_device_id is None


async def test_topology_follows_the_next_fast_refresh(hass, sdk_factory) -> None:
    sdk, entry = await setup_mesh(hass, sdk_factory)
    assert state_of(hass, "a1", "upstream_node").state == "Hall"
    assert state_of(hass, "h1", "upstream_node").attributes["downstream_nodes"] == ["Attic"]

    moved = mesh_eeros()
    moved[2]["wireless_upstream_node"]["name"] = "Living Room"
    sdk.set_route("networks.get_network", network_envelope(eeros={"count": 3, "data": moved}))
    await entry.runtime_data.coordinator(TIER_FAST).async_refresh()
    await hass.async_block_till_done(wait_background_tasks=True)

    attic = state_of(hass, "a1", "upstream_node")
    assert attic.state == "Living Room"
    assert attic.attributes["upstream_eero_id"] == "g1"
    assert state_of(hass, "h1", "upstream_node").attributes["downstream_nodes"] == []
    assert state_of(hass, "g1", "upstream_node").attributes["downstream_nodes"] == [
        "Attic",
        "Hall",
    ]
