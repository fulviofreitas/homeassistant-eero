"""Exercise the complete Home Assistant diagnostics download with synthetic data."""

from __future__ import annotations

from eero.exceptions import EeroNotFoundException
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.eero.const import DOMAIN

from conftest import NETWORK_ID, NETWORK_URL, entry_data, network_envelope

MISSING_NETWORK = "7654321"


async def test_diagnostics_download_excludes_provider_identifiers(
    hass, sdk_factory, hass_client, hass_client_no_auth
) -> None:
    """Core's envelope, Repairs records and filename also stay free of Eero IDs."""
    def network_for(args, _kwargs):
        if args[0] == MISSING_NETWORK:
            raise EeroNotFoundException("network", MISSING_NETWORK)
        return network_envelope(
            name="synthetic-ssid", public_ip="192.0.2.10", future_secret="synthetic-provider-secret",
        )

    sdk_factory(
        {
            "networks.get_network": network_for,
            "devices.get_devices": [
                {"url": f"{NETWORK_URL}/devices/020000001234", "mac": "02:00:00:00:12:34",
                 "hostname": "synthetic-hostname"},
            ],
            "reservations.get_reservations": [
                {"url": f"{NETWORK_URL}/reservations/8800551", "description": "synthetic-printer",
                 "ip": "192.0.2.77", "mac": "02:00:00:00:77:77"},
            ],
            "forwards.get_forwards": [
                {"url": f"{NETWORK_URL}/forwards/9900661", "description": "synthetic-forward",
                 "ip": "192.0.2.77"},
            ],
            # Exclude mode reads clients, which adds the daily block-list read.
            "blacklist.get_blacklist": [],
        }
    )
    data = entry_data(user_token="synthetic-token", login="synthetic@example.invalid")
    data["networks"] = [NETWORK_ID, MISSING_NETWORK]
    data["resources"][MISSING_NETWORK] = data["resources"][NETWORK_ID].copy()
    data["resources"][NETWORK_ID]["wired_clients_filter"] = "exclude"
    entry = MockConfigEntry(
        domain=DOMAIN, version=3, minor_version=0, data=data,
        options={"future_option": "synthetic-private-option"},
        unique_id="synthetic-account-id",
    )
    entry.add_to_hass(hass)

    # Seed a legacy issue from a previously removed config entry. Core exports
    # these records, including inactive ones, outside the integration payload.
    legacy_id = f"{'A' * 26}_{NETWORK_ID}_backup"
    ir.async_create_issue(hass, DOMAIN, legacy_id, is_fixable=False,
                          severity=ir.IssueSeverity.WARNING, translation_key="feature_unavailable")
    assert await async_setup_component(hass, "diagnostics", {})
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)

    issue_id = f"unavailable_{entry.entry_id}_2_network"
    path = f"/api/diagnostics/config_entry/{entry.entry_id}"
    anonymous = await hass_client_no_auth()
    assert (await anonymous.get(path)).status == 401
    client = await hass_client()
    response = await client.get(path)
    assert response.status == 200
    body = await response.text()
    filename = response.headers["Content-Disposition"]
    assert filename == f'attachment; filename="config_entry-eero-{entry.entry_id}.json"'
    for private_value in (
        NETWORK_ID, MISSING_NETWORK, "synthetic-token", "synthetic@example.invalid",
        "synthetic-ssid", "192.0.2.10", "synthetic-provider-secret", "02:00:00:00:12:34",
        "synthetic-hostname", "synthetic-private-option", "synthetic-account-id",
        "8800551", "9900661", "synthetic-printer", "synthetic-forward", "192.0.2.77",
        "02:00:00:00:77:77",
    ):
        assert private_value not in body
        assert private_value not in filename

    repair = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    assert repair is not None
    assert repair.translation_placeholders == {"feature": "network", "network": MISSING_NETWORK}
    assert ir.async_get(hass).async_get_issue(DOMAIN, legacy_id) is None

    export = await response.json()
    assert [issue["issue_id"] for issue in export["issues"]] == [issue_id]
    assert export["data"]["entry"] == {"version": 3, "minor_version": 0, "state": "loaded"}
    assert export["data"]["tiers"]["fast"]["last_update_success"]
    assert export["data"]["settings"]["scan_interval_seconds"] > 0
    networks = export["data"]["networks"]
    assert list(networks) == ["network_1", "network_2"]
    assert networks["network_1"]["reported"] is True
    assert networks["network_1"]["clients"] == 1
    assert networks["network_1"]["reservations"] == 1
    assert networks["network_1"]["port_forwards"] == 1
    assert networks["network_2"]["reported"] is False
    assert networks["network_1"]["requested"]["wired_clients_filter"] == "exclude"
    assert networks["network_1"]["requested"]["wireless_clients_filter"] == "include"
    assert networks["network_2"]["requested"]["wired_clients_filter"] == "include"
    assert networks["network_2"]["requested"]["wireless_clients_filter"] == "include"
