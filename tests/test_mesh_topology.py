"""Mesh topology: backhaul properties on EeroDevice and MeshTopology resolution (issue #79)."""

from __future__ import annotations

from typing import Any

import pytest

from helpers import build_hub, eero_api

NETWORK_URL = "/2.2/networks/1234567"


def wan_status(
    url: str | None = None,
    location: str | None = None,
    *,
    neighbor_type: str = "EERO",
    is_wan: bool = True,
    has_carrier: bool | None = True,
    leaf_wired: bool = False,
) -> dict[str, Any]:
    """One ethernet_status entry, shaped like the live payload."""
    metadata: dict[str, Any] = {}
    if location is not None:
        metadata["location"] = location
    if url is not None:
        metadata["url"] = url
    status: dict[str, Any] = {
        "isWanPort": is_wan,
        "isLeafWiredToUpstream": leaf_wired,
        "neighbor": {"type": neighbor_type, "metadata": metadata},
    }
    if has_carrier is not None:
        status["hasCarrier"] = has_carrier
    return status


def eero_data(eero_id: str, location: str, **fields: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "url": f"/2.2/eeros/{eero_id}",
        "model": "eero 6",
        "location": location,
        "gateway": False,
        "wired": True,
        "connection_type": "WIRED",
        "mesh_quality_bars": 5,
        "wireless_upstream_node": None,
        "ethernet_status": {"statuses": []},
    }
    data.update(fields)
    return data


def wireless_data(eero_id: str, location: str, parent: Any, **fields: Any) -> dict[str, Any]:
    """A wireless eero whose wireless_upstream_node names ``parent``."""
    node = {
        "name": parent,
        "primary_mesh_radio": "6GHz",
        "node_or_proxied_node_id": 12345,
        "is_proxied_node": False,
    }
    defaults: dict[str, Any] = {
        "wired": False,
        "connection_type": "WIRELESS",
        "mesh_quality_bars": 3,
        "wireless_upstream_node": node,
    }
    return eero_data(eero_id, location, **{**defaults, **fields})


def mesh(*eeros: dict[str, Any]) -> list[Any]:
    """Build a network holding ``eeros`` and return its EeroDevice list."""
    network = eero_api.network.EeroNetwork(
        build_hub(), None, {"url": NETWORK_URL, "eeros": {"data": list(eeros)}}
    )
    return network.eeros


def single(**fields: Any) -> Any:
    """One non-gateway eero, alone in its network."""
    return mesh(eero_data("e1", "Office", **fields))[0]


GATEWAY = eero_data("g", "Living Room", gateway=True)


# --- backhaul_type ---------------------------------------------------------


def test_backhaul_type_wired_bool_wins_over_connection_type() -> None:
    assert single(wired=True, connection_type="WIRELESS").backhaul_type == "wired"
    assert single(wired=False, connection_type="WIRED").backhaul_type == "wireless"


@pytest.mark.parametrize(
    ("value", "expected"),
    [("WIRED", "wired"), ("Wireless", "wireless"), ("wired", "wired"), ("WIRELESS", "wireless")],
)
def test_backhaul_type_falls_back_to_connection_type_case_insensitively(value, expected) -> None:
    data = eero_data("e1", "Office", connection_type=value)
    del data["wired"]
    assert mesh(data)[0].backhaul_type == expected


@pytest.mark.parametrize("garbage", ["mesh", "", None, 3, ["wired"], {"a": 1}, True])
def test_backhaul_type_garbage_is_none(garbage) -> None:
    data = eero_data("e1", "Office", connection_type=garbage)
    del data["wired"]
    assert mesh(data)[0].backhaul_type is None


def test_backhaul_type_non_bool_wired_is_ignored() -> None:
    # "wired": 1 is not a bool, so connection_type decides.
    assert single(wired=1, connection_type="WIRELESS").backhaul_type == "wireless"
    assert single(wired="yes", connection_type=None).backhaul_type is None


def test_backhaul_type_missing_everything_is_none() -> None:
    data = eero_data("e1", "Office")
    del data["wired"], data["connection_type"]
    assert mesh(data)[0].backhaul_type is None


# --- mesh_connection_strength ---------------------------------------------


def test_strength_is_none_on_wired_even_though_eero_reports_five() -> None:
    eero = single(wired=True, mesh_quality_bars=5)
    assert eero.mesh_connection_strength is None


@pytest.mark.parametrize("bars", [0, 1, 3, 5])
def test_strength_on_wireless(bars) -> None:
    eero = mesh(wireless_data("w", "Kitchen", "Office", mesh_quality_bars=bars))[0]
    assert eero.mesh_connection_strength == bars


@pytest.mark.parametrize("bars", [True, False, -1, 6, 99, "3", 3.0, None, [3]])
def test_strength_rejects_bool_out_of_range_and_non_int(bars) -> None:
    eero = mesh(wireless_data("w", "Kitchen", "Office", mesh_quality_bars=bars))[0]
    assert eero.mesh_connection_strength is None


def test_strength_missing_field_is_none() -> None:
    data = wireless_data("w", "Kitchen", "Office")
    del data["mesh_quality_bars"]
    assert mesh(data)[0].mesh_connection_strength is None


def test_strength_unknown_backhaul_is_none() -> None:
    data = eero_data("e1", "Office", mesh_quality_bars=4)
    del data["wired"], data["connection_type"]
    assert mesh(data)[0].mesh_connection_strength is None


# --- backhaul_radio --------------------------------------------------------


def test_backhaul_radio_only_on_wireless() -> None:
    wireless = mesh(wireless_data("w", "Kitchen", "Office"))[0]
    assert wireless.backhaul_radio == "6GHz"
    # A wired node never reports a radio, even if the block is present.
    wired = single(
        wired=True,
        wireless_upstream_node={"name": "X", "primary_mesh_radio": "5GHz"},
    )
    assert wired.backhaul_radio is None


@pytest.mark.parametrize("radio", [None, "", 5, ["6GHz"]])
def test_backhaul_radio_odd_values_are_none(radio) -> None:
    data = wireless_data("w", "Kitchen", "Office")
    data["wireless_upstream_node"]["primary_mesh_radio"] = radio
    assert mesh(data)[0].backhaul_radio is None


# --- wired resolution ------------------------------------------------------


def test_all_wired_mesh_resolves_parent_by_url() -> None:
    gateway, child = mesh(
        GATEWAY,
        eero_data(
            "c",
            "Garage",
            ethernet_status={"statuses": [wan_status(url="/2.2/eeros/g", location="Living Room")]},
        ),
    )
    assert child.upstream_eero is gateway
    assert child.upstream_node == "Living Room"
    assert child.upstream_url == "/2.2/eeros/g"
    assert child.upstream_name == "Living Room"


def test_wired_url_wins_over_a_conflicting_location() -> None:
    _gateway, other, child = mesh(
        GATEWAY,
        eero_data("o", "Den"),
        eero_data(
            "c",
            "Garage",
            ethernet_status={"statuses": [wan_status(url="/2.2/eeros/o", location="Living Room")]},
        ),
    )
    assert child.upstream_eero is other
    assert child.upstream_node == "Den"


def test_wired_resolves_by_location_when_url_missing() -> None:
    gateway, child = mesh(
        GATEWAY,
        eero_data(
            "c", "Garage", ethernet_status={"statuses": [wan_status(location="Living Room")]}
        ),
    )
    assert child.upstream_url is None
    assert child.upstream_eero is gateway


def test_wired_resolves_by_location_when_url_matches_nothing() -> None:
    gateway, child = mesh(
        GATEWAY,
        eero_data(
            "c",
            "Garage",
            ethernet_status={
                "statuses": [wan_status(url="/2.2/eeros/zzz", location="Living Room")]
            },
        ),
    )
    assert child.upstream_eero is gateway


def test_wired_with_leaf_wired_to_upstream_false_still_resolves() -> None:
    gateway, child = mesh(
        GATEWAY,
        eero_data(
            "c",
            "Garage",
            ethernet_status={"statuses": [wan_status(url="/2.2/eeros/g", leaf_wired=False)]},
        ),
    )
    assert child.upstream_eero is gateway


def test_wired_has_carrier_missing_still_resolves() -> None:
    gateway, child = mesh(
        GATEWAY,
        eero_data(
            "c",
            "Garage",
            ethernet_status={"statuses": [wan_status(url="/2.2/eeros/g", has_carrier=None)]},
        ),
    )
    assert child.upstream_eero is gateway


@pytest.mark.parametrize(
    "status",
    [
        wan_status(url="/2.2/eeros/g", location="Living Room", has_carrier=False),
        wan_status(url="/2.2/eeros/g", location="Living Room", is_wan=False),
        wan_status(url="/2.2/eeros/g", location="Living Room", neighbor_type="DEVICE"),
        wan_status(url="/2.2/eeros/g", location="Living Room", neighbor_type="eero"),
    ],
    ids=["no-carrier", "not-wan-port", "neighbor-not-eero", "neighbor-type-case"],
)
def test_wired_uplink_that_does_not_qualify_has_no_parent(status) -> None:
    _gateway, child = mesh(
        GATEWAY, eero_data("c", "Garage", ethernet_status={"statuses": [status]})
    )
    assert child.upstream_eero is None
    assert child.upstream_node is None
    assert child.upstream_url is None
    assert child.upstream_name is None


def test_wired_picks_the_qualifying_status_among_several() -> None:
    gateway, child = mesh(
        GATEWAY,
        eero_data(
            "c",
            "Garage",
            ethernet_status={
                "statuses": [
                    wan_status(url="/2.2/eeros/zzz", is_wan=False),
                    wan_status(url="/2.2/eeros/zzz", neighbor_type="DEVICE"),
                    wan_status(url="/2.2/eeros/g", location="Living Room"),
                ]
            },
        ),
    )
    assert child.upstream_eero is gateway


def test_wired_ambiguous_location_without_url_is_none() -> None:
    _a, _b, child = mesh(
        eero_data("a", "Hall"),
        eero_data("b", "Hall"),
        eero_data("c", "Garage", ethernet_status={"statuses": [wan_status(location="Hall")]}),
    )
    assert child.upstream_eero is None
    assert child.upstream_name == "Hall"


def test_wired_never_resolves_to_itself() -> None:
    (only,) = mesh(
        eero_data(
            "c",
            "Garage",
            ethernet_status={"statuses": [wan_status(url="/2.2/eeros/c", location="Garage")]},
        )
    )
    assert only.upstream_eero is None


# --- wireless resolution ---------------------------------------------------


def test_wireless_unique_name_match() -> None:
    kitchen, node = mesh(eero_data("k", "Kitchen"), wireless_data("w", "Attic", "Kitchen"))
    assert node.upstream_eero is kitchen
    assert node.upstream_node == "Kitchen"
    assert node.upstream_name == "Kitchen"
    assert node.upstream_url is None


def test_wireless_ambiguous_name_is_none() -> None:
    _a, _b, node = mesh(
        eero_data("a", "Kitchen"), eero_data("b", "Kitchen"), wireless_data("w", "Attic", "Kitchen")
    )
    assert node.upstream_eero is None
    assert node.upstream_node is None
    assert node.upstream_name == "Kitchen"


def test_wireless_name_matching_only_itself_is_none() -> None:
    _other, node = mesh(eero_data("o", "Den"), wireless_data("w", "Attic", "Attic"))
    assert node.upstream_eero is None


def test_wireless_name_matching_nobody_is_none() -> None:
    _other, node = mesh(eero_data("o", "Den"), wireless_data("w", "Attic", "Basement"))
    assert node.upstream_eero is None


def test_wireless_ignores_a_wired_uplink_entry() -> None:
    # A wireless node's uplink is its wireless_upstream_node, not a stray WAN entry.
    _den, _kitchen, node = mesh(
        eero_data("d", "Den"),
        eero_data("k", "Kitchen"),
        wireless_data(
            "w",
            "Attic",
            "Kitchen",
            ethernet_status={"statuses": [wan_status(url="/2.2/eeros/d", location="Den")]},
        ),
    )
    assert node.upstream_node == "Kitchen"


def test_node_or_proxied_node_id_is_never_used() -> None:
    # The wireless node's name matches Den, while node_or_proxied_node_id is the
    # numeric id of a different eero (Garage, taken from its url). The name
    # decides; the id must neither win nor create a second candidate.
    node_data = wireless_data("w", "Attic", "Den")
    node_data["wireless_upstream_node"]["node_or_proxied_node_id"] = 222
    gateway, den, garage, node = mesh(
        GATEWAY,
        eero_data("111", "Den"),
        eero_data("222", "Garage"),
        node_data,
    )
    assert garage.id == "222"
    assert node.upstream_eero is den
    assert node.upstream_node == "Den"
    assert den.downstream_nodes == ["Attic"]
    assert garage.downstream_nodes == []
    assert gateway.downstream_nodes == []


def test_node_or_proxied_node_id_alone_never_resolves_a_parent() -> None:
    node_data = wireless_data("w", "Attic", "Nowhere")
    node_data["wireless_upstream_node"]["node_or_proxied_node_id"] = 222
    _gateway, garage, node = mesh(GATEWAY, eero_data("222", "Garage"), node_data)
    assert node.upstream_eero is None
    assert garage.downstream_nodes == []


# --- odd shapes never raise -----------------------------------------------


@pytest.mark.parametrize(
    ("node", "radio"),
    [
        (None, None),
        ([], None),
        (["Kitchen"], None),
        ("Kitchen", None),
        (7, None),
        ({}, None),
        # A radio with no name still reports the radio; only the parent is unknown.
        ({"primary_mesh_radio": "6GHz"}, "6GHz"),
        ({"name": None, "primary_mesh_radio": "5GHz"}, "5GHz"),
        ({"name": None}, None),
        ({"name": 5}, None),
        ({"name": ""}, None),
        ({"name": ["Kitchen"]}, None),
    ],
)
def test_odd_wireless_upstream_node_never_raises(node, radio) -> None:
    _kitchen, eero = mesh(
        eero_data("k", "Kitchen"),
        eero_data(
            "w", "Attic", wired=False, connection_type="WIRELESS", wireless_upstream_node=node
        ),
    )
    assert eero.upstream_eero is None
    assert eero.upstream_node is None
    assert eero.upstream_name is None
    assert eero.backhaul_radio == radio
    assert eero.downstream_nodes == []


@pytest.mark.parametrize(
    "ethernet_status",
    [
        None,
        [],
        "x",
        {},
        {"statuses": None},
        {"statuses": "x"},
        {"statuses": {}},
        {"statuses": [None, 1, "a", []]},
        {"statuses": [{}]},
        {"statuses": [{"isWanPort": True, "neighbor": None}]},
        {"statuses": [{"isWanPort": True, "neighbor": "EERO"}]},
        {"statuses": [{"isWanPort": True, "neighbor": {"type": "EERO"}}]},
        {"statuses": [{"isWanPort": True, "neighbor": {"type": "EERO", "metadata": None}}]},
        {"statuses": [{"isWanPort": True, "neighbor": {"type": "EERO", "metadata": []}}]},
        {"statuses": [{"isWanPort": True, "neighbor": {"type": "EERO", "metadata": "x"}}]},
        {
            "statuses": [
                {
                    "isWanPort": True,
                    "neighbor": {"type": "EERO", "metadata": {"url": 5, "location": 6}},
                }
            ]
        },
        {
            "statuses": [
                {
                    "isWanPort": "true",
                    "neighbor": {"type": "EERO", "metadata": {"url": "/2.2/eeros/k"}},
                }
            ]
        },
    ],
)
def test_odd_ethernet_status_never_raises(ethernet_status) -> None:
    _kitchen, eero = mesh(
        eero_data("k", "Kitchen"), eero_data("w", "Attic", ethernet_status=ethernet_status)
    )
    assert eero.upstream_eero is None
    assert eero.upstream_node is None
    assert eero.upstream_url is None
    assert eero.upstream_name is None
    assert eero.downstream_nodes == []


def test_missing_ethernet_status_key_never_raises() -> None:
    data = eero_data("w", "Attic")
    del data["ethernet_status"]
    (eero,) = mesh(data)
    assert eero.upstream_eero is None


def test_eero_with_non_string_location_is_never_a_name_match() -> None:
    gateway, node = mesh(
        eero_data("k", None, gateway=True),  # type: ignore[arg-type]
        wireless_data("w", "Attic", "Kitchen"),
    )
    assert node.upstream_eero is None
    assert gateway.downstream_nodes == []


# --- gateway ---------------------------------------------------------------


def test_gateway_has_no_upstream_even_with_a_wan_neighbor() -> None:
    gateway, other = mesh(
        eero_data(
            "g",
            "Living Room",
            gateway=True,
            ethernet_status={"statuses": [wan_status(url="/2.2/eeros/o", location="Den")]},
        ),
        eero_data("o", "Den"),
    )
    assert gateway.upstream_eero is None
    assert gateway.upstream_node is None
    assert gateway.upstream_name is None
    assert gateway.upstream_url is None
    assert other.downstream_nodes == []


def test_gateway_downstream_nodes_are_sorted_and_populated() -> None:
    gateway, *_ = mesh(
        GATEWAY,
        eero_data("z", "Zed", ethernet_status={"statuses": [wan_status(url="/2.2/eeros/g")]}),
        eero_data("a", "Alpha", ethernet_status={"statuses": [wan_status(url="/2.2/eeros/g")]}),
        eero_data("m", "Mid", ethernet_status={"statuses": [wan_status(location="Living Room")]}),
    )
    assert gateway.downstream_nodes == ["Alpha", "Mid", "Zed"]


def test_downstream_nodes_keeps_one_entry_per_child() -> None:
    gateway, first, second = mesh(
        GATEWAY,
        eero_data("h1", "Hall", ethernet_status={"statuses": [wan_status(url="/2.2/eeros/g")]}),
        eero_data("h2", "Hall", ethernet_status={"statuses": [wan_status(url="/2.2/eeros/g")]}),
    )
    assert first.upstream_eero is gateway
    assert second.upstream_eero is gateway
    assert gateway.downstream_nodes == ["Hall", "Hall"]


@pytest.mark.parametrize(
    "fields",
    [{"wired": False}, {"wired": False, "connection_type": "WIRELESS"}],
    ids=["wired-false", "wireless-connection-type"],
)
def test_gateway_never_reports_mesh_strength(fields) -> None:
    gateway = mesh(eero_data("g", "Living Room", gateway=True, mesh_quality_bars=3, **fields))[0]
    assert gateway.backhaul_type == "wireless"
    assert gateway.mesh_connection_strength is None


def test_gateway_connection_type_fallback_has_no_mesh_strength() -> None:
    data = eero_data(
        "g", "Living Room", gateway=True, connection_type="WIRELESS", mesh_quality_bars=3
    )
    del data["wired"]
    assert mesh(data)[0].mesh_connection_strength is None


# --- chain -----------------------------------------------------------------


def test_chain_gateway_wired_wireless() -> None:
    gateway, a, b = mesh(
        GATEWAY,
        eero_data(
            "a",
            "Hall",
            ethernet_status={"statuses": [wan_status(url="/2.2/eeros/g", location="Living Room")]},
        ),
        wireless_data("b", "Attic", "Hall"),
    )
    assert gateway.upstream_node is None
    assert a.upstream_node == "Living Room"
    assert b.upstream_node == "Hall"
    assert a.upstream_eero is gateway
    assert b.upstream_eero is a
    assert a.upstream_eero.id == "g"
    assert b.upstream_eero.id == "a"
    assert gateway.downstream_nodes == ["Hall"]
    assert a.downstream_nodes == ["Attic"]
    assert b.downstream_nodes == []
    assert (gateway.backhaul_type, a.backhaul_type, b.backhaul_type) == (
        "wired",
        "wired",
        "wireless",
    )
    assert (a.mesh_connection_strength, b.mesh_connection_strength) == (None, 3)


# --- MeshTopology directly ------------------------------------------------


def test_topology_is_cached_on_the_network_and_consistent() -> None:
    network = eero_api.network.EeroNetwork(
        build_hub(),
        None,
        {
            "url": NETWORK_URL,
            "eeros": {"data": [GATEWAY, wireless_data("w", "Attic", "Living Room")]},
        },
    )
    topology = network.mesh_topology
    assert network.mesh_topology is topology
    gateway, node = network.eeros
    assert topology.upstream_of(node) is gateway
    assert topology.upstream_of(gateway) is None
    assert topology.downstream_of(gateway) == [node]
    assert topology.downstream_of(node) == []


def test_downstream_of_returns_a_copy() -> None:
    gateway, node = mesh(GATEWAY, wireless_data("w", "Attic", "Living Room"))
    gateway.network.mesh_topology.downstream_of(gateway).clear()
    assert gateway.network.mesh_topology.downstream_of(gateway) == [node]


def test_topology_of_an_empty_network() -> None:
    topology = eero_api.topology.MeshTopology.build([])
    assert topology.upstreams == {}
    assert topology.downstreams == {}


def test_topology_of_an_eero_outside_the_build_is_none() -> None:
    (stranger,) = mesh(eero_data("s", "Somewhere"))
    topology = eero_api.topology.MeshTopology.build([])
    assert topology.upstream_of(stranger) is None
    assert topology.downstream_of(stranger) == []
