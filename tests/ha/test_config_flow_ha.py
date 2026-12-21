"""HA-level tests for the Eero config, options, reauth and reconfigure flows."""

from __future__ import annotations

from unittest.mock import patch

from eero.exceptions import EeroAuthenticationException
from homeassistant.config_entries import SOURCE_RECONFIGURE, ConfigEntryState
from homeassistant.const import CONF_NAME, CONF_SCAN_INTERVAL
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr, entity_registry as er
import pytest
from harness import MockConfigEntry

from custom_components.eero.const import (
    CONF_ACTIVITY_CLIENTS,
    CONF_CODE,
    CONF_FILTER_EXCLUDE,
    CONF_FILTER_INCLUDE,
    CONF_LOGIN,
    CONF_NETWORKS,
    CONF_SAVE_RESPONSES,
    CONF_TIMEOUT,
    CONF_USER_TOKEN,
    CONF_WIRED_CLIENTS,
    CONF_WIRED_CLIENTS_FILTER,
    CONF_WIRELESS_CLIENTS,
    CONF_WIRELESS_CLIENTS_FILTER,
    DOMAIN,
)
from custom_components.eero.schemas import follows_clients

from conftest import NETWORK_ID, account_envelope, entry_data

OTHER_NETWORK_ID = "7654321"
NEW_LOGIN = "New.Person@example.com"
NEW_UNIQUE_ID = "new.person@example.com"


def make_entry(hass, **data_overrides) -> MockConfigEntry:
    """Create and register a VERSION 3 config entry."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=3,
        minor_version=0,
        data=entry_data(**data_overrides),
        options={},
        unique_id="someone@example.com",
    )
    entry.add_to_hass(hass)
    return entry


async def _advance_through_user_flow(hass, config_flow_sdk_factory) -> dict:
    """Drive user -> verify -> networks -> resources -> activity ->

    miscellaneous -> advanced, returning the final (create_entry) result.
    """
    config_flow_sdk_factory()

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    assert result["step_id"] == "user"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: "someone@example.com"}
    )
    assert result["step_id"] == "verify"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_CODE: "123456"}
    )
    assert result["step_id"] == "networks"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["step_id"] == "resources"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["step_id"] == "activity"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["step_id"] == "miscellaneous"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["step_id"] == "advanced"

    return await hass.config_entries.flow.async_configure(result["flow_id"], {})


async def test_user_flow_happy_path_creates_entry(hass, config_flow_sdk_factory) -> None:
    """The full user flow ends in a created entry for the one network."""
    result = await _advance_through_user_flow(hass, config_flow_sdk_factory)

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Test Account (someone@example.com)"
    assert result["data"][CONF_LOGIN] == "someone@example.com"
    assert NETWORK_ID in result["data"]["networks"]


async def test_user_flow_invalid_login_shows_error(hass, config_flow_sdk_factory) -> None:
    """A login failure keeps the user on the user step with invalid_login."""
    config_flow_sdk_factory(
        {"auth.login": EeroAuthenticationException("nope")}
    )

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: "someone@example.com"}
    )

    assert result["step_id"] == "user"
    assert result["errors"] == {"base": "invalid_login"}


async def test_user_flow_invalid_code_shows_error(hass, config_flow_sdk_factory) -> None:
    """A verification failure keeps the user on the verify step with invalid_code."""
    config_flow_sdk_factory(
        {"auth.verify": EeroAuthenticationException("nope")}
    )

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: "someone@example.com"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_CODE: "123456"}
    )

    assert result["step_id"] == "verify"
    assert result["errors"] == {"base": "invalid_code"}


async def test_user_flow_aborts_when_already_configured(
    hass, config_flow_sdk_factory
) -> None:
    """A verified account matching an existing entry's unique ID aborts."""
    make_entry(hass)
    config_flow_sdk_factory()

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: "someone@example.com"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_CODE: "123456"}
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_reauth_flow_success_updates_token(hass, config_flow_sdk_factory) -> None:
    """A successful reauth writes the new token and reloads without a second reload."""
    entry = make_entry(hass)
    config_flow_sdk_factory()

    result = await entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: "someone@example.com"}
    )
    assert result["step_id"] == "reauth_verify"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_CODE: "123456"}
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert entry.data[CONF_LOGIN] == "someone@example.com"


async def test_reauth_flow_wrong_account_aborts(hass, config_flow_sdk_factory) -> None:
    """A code verified against a different account aborts wrong_account."""
    entry = make_entry(hass)
    config_flow_sdk_factory({"account.get_account": account_envelope(log_id="someone-else")})

    result = await entry.start_reauth_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: "someone@example.com"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_CODE: "123456"}
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "wrong_account"


async def test_reconfigure_flow_success_updates_data_and_options(
    hass, sdk_factory
) -> None:
    """Reconfigure writes the new values to both data and options."""
    sdk_factory()
    entry = make_entry(hass, **{CONF_SCAN_INTERVAL: 300, CONF_TIMEOUT: 30})
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)

    result = await entry.start_reconfigure_flow(hass)
    assert result["step_id"] == "reconfigure"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"next_step_id": "reconfigure_polling"}
    )
    assert result["step_id"] == "reconfigure_polling"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_SAVE_RESPONSES: True, CONF_SCAN_INTERVAL: 120, CONF_TIMEOUT: 20},
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert entry.data[CONF_SCAN_INTERVAL] == 120
    assert entry.data[CONF_TIMEOUT] == 20
    assert entry.options[CONF_SCAN_INTERVAL] == 120
    assert entry.options[CONF_TIMEOUT] == 20
    assert entry.options[CONF_SAVE_RESPONSES] is True


async def test_reconfigure_flow_validation_error(hass, sdk_factory) -> None:
    """A timeout that is not shorter than the scan interval is rejected.

    MIN_SCAN_INTERVAL (60) is above MAX_TIMEOUT (30), so the NumberSelector
    bounds alone can never produce invalid input through async_configure's
    schema validation; the flow handler is invoked directly to exercise the
    invalid_scan_interval_timeout branch itself.
    """
    sdk_factory()
    entry = make_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)

    result = await entry.start_reconfigure_flow(hass)
    assert result["step_id"] == "reconfigure"

    flow = hass.config_entries.flow._progress[result["flow_id"]]
    assert flow.source == SOURCE_RECONFIGURE
    result = await flow.async_step_reconfigure_polling(
        {CONF_SAVE_RESPONSES: False, CONF_SCAN_INTERVAL: 60, CONF_TIMEOUT: 60}
    )

    assert result["step_id"] == "reconfigure_polling"
    assert result["errors"] == {"base": "invalid_scan_interval_timeout"}


async def test_reconfigure_overrides_an_existing_options_value(hass, sdk_factory) -> None:
    """An options override set by a prior options-flow run is itself overwritten."""
    sdk_factory()
    entry = make_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)

    hass.config_entries.async_update_entry(
        entry, options={**entry.options, CONF_SCAN_INTERVAL: 500, CONF_TIMEOUT: 25}
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    result = await entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"next_step_id": "reconfigure_polling"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_SAVE_RESPONSES: False, CONF_SCAN_INTERVAL: 180, CONF_TIMEOUT: 15},
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["reason"] == "reconfigure_successful"
    assert entry.options[CONF_SCAN_INTERVAL] == 180
    assert entry.options[CONF_TIMEOUT] == 15


async def test_options_flow_runs_when_the_entry_is_not_loaded(
    hass, config_flow_sdk_factory
) -> None:
    """An entry that failed to load can still open options (to drop a gone network)."""
    sdk = config_flow_sdk_factory()
    entry = make_entry(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)

    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "networks"
    assert sdk.auth.token == "OLD-TOKEN"


async def test_options_flow_happy_path_updates_entry(hass, sdk_factory) -> None:
    """The options flow runs end to end and writes the new values to options."""
    sdk_factory(
        {
            "devices.get_devices": [],
            "profiles.get_profiles": [],
            "account.get_account": account_envelope(),
        }
    )
    entry = make_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["step_id"] == "networks"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {}
    )
    assert result["step_id"] == "resources"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {}
    )
    assert result["step_id"] == "activity"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {}
    )
    assert result["step_id"] == "miscellaneous"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {}
    )
    assert result["step_id"] == "advanced"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {CONF_SAVE_RESPONSES: True, CONF_SCAN_INTERVAL: 180, CONF_TIMEOUT: 15},
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options[CONF_SCAN_INTERVAL] == 180
    assert entry.options[CONF_TIMEOUT] == 15
    assert entry.options[CONF_SAVE_RESPONSES] is True


@pytest.mark.parametrize(
    ("wired_filter", "wireless_filter", "offered"),
    [
        (CONF_FILTER_INCLUDE, CONF_FILTER_INCLUDE, False),
        (CONF_FILTER_EXCLUDE, CONF_FILTER_INCLUDE, True),
        (CONF_FILTER_INCLUDE, CONF_FILTER_EXCLUDE, True),
        (CONF_FILTER_EXCLUDE, CONF_FILTER_EXCLUDE, True),
    ],
)
async def test_options_flow_offers_client_activity_when_a_filter_excludes(
    hass, sdk_factory, wired_filter: str, wireless_filter: str, offered: bool
) -> None:
    """Exclude with an empty list follows every client: offer their activity.

    The include filter with empty lists follows no client, so the clients
    field stays hidden there (#80).
    """
    sdk_factory(
        {
            "devices.get_devices": [],
            "profiles.get_profiles": [],
            "account.get_account": account_envelope(),
        }
    )
    entry = make_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {})
    assert result["step_id"] == "resources"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_WIRED_CLIENTS: [],
            CONF_WIRED_CLIENTS_FILTER: wired_filter,
            CONF_WIRELESS_CLIENTS: [],
            CONF_WIRELESS_CLIENTS_FILTER: wireless_filter,
        },
    )
    assert result["step_id"] == "activity"
    fields = {str(key) for key in result["data_schema"].schema}
    assert (CONF_ACTIVITY_CLIENTS in fields) is offered


@pytest.mark.parametrize(
    ("resources", "expected"),
    [
        # Entries stored before the filters existed: include, by default.
        ({CONF_WIRED_CLIENTS: [], CONF_WIRELESS_CLIENTS: []}, False),
        ({CONF_WIRED_CLIENTS: ["1"], CONF_WIRELESS_CLIENTS: []}, True),
        ({CONF_WIRED_CLIENTS: [], CONF_WIRELESS_CLIENTS: ["2"]}, True),
        (
            {
                CONF_WIRED_CLIENTS: ["1"],
                CONF_WIRED_CLIENTS_FILTER: CONF_FILTER_EXCLUDE,
                CONF_WIRELESS_CLIENTS: [],
                CONF_WIRELESS_CLIENTS_FILTER: CONF_FILTER_INCLUDE,
            },
            True,
        ),
    ],
)
def test_follows_clients(resources: dict, expected: bool) -> None:
    """A listed client, or any exclude filter, means clients get entities."""
    assert follows_clients(resources) is expected


# -- change account ---------------------------------------------------------


def new_account(**overrides) -> dict:
    """The /account body of a different account that sees the same network."""
    return account_envelope(**{"log_id": NEW_LOGIN, "name": "New Account", **overrides})


def networks_of(*network_ids: str) -> dict:
    """An /account "networks" value listing the given network IDs."""
    return {"data": [{"url": f"/2.2/networks/{i}"} for i in network_ids]}


async def _setup(hass, entry) -> None:
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert entry.state is ConfigEntryState.LOADED


async def _to_account_verify(hass, entry, login: str = NEW_LOGIN) -> dict:
    """Drive the menu and the login step, returning the verify-step form."""
    result = await entry.start_reconfigure_flow(hass)
    assert result["type"] is FlowResultType.MENU
    assert result["step_id"] == "reconfigure"
    assert result["menu_options"] == ["reconfigure_polling", "reconfigure_account"]

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"next_step_id": "reconfigure_account"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reconfigure_account"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: login}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reconfigure_account_verify"
    assert result["description_placeholders"] == {"login": login}
    return result


async def _verify(hass, result) -> dict:
    return await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_CODE: "123456"}
    )


def _registry_snapshot(hass, entry) -> tuple[set, set]:
    entities = {
        (e.entity_id, e.unique_id)
        for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    }
    devices = {
        frozenset(d.identifiers)
        for d in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    }
    return entities, devices


def _identity(entry) -> tuple:
    return (entry.unique_id, entry.title, dict(entry.data), dict(entry.options))


async def test_change_account_loaded_entry_keeps_registries_and_reloads(
    hass, sdk_factory, config_flow_sdk_factory
) -> None:
    """Moving a loaded entry to another account keeps its devices and entities."""
    sdk_factory()
    entry = make_entry(hass)
    await _setup(hass, entry)
    before = _registry_snapshot(hass, entry)
    assert before[0], "the entry should have entities for the comparison to mean anything"
    assert before[1]
    options_before = dict(entry.options)

    flow_sdk = config_flow_sdk_factory({"account.get_account": new_account()})
    flow_sdk.auth.token = "NEW-TOKEN"

    result = await _verify(hass, await _to_account_verify(hass, entry))
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "account_changed"
    assert entry.unique_id == NEW_UNIQUE_ID
    assert entry.title == f"New Account ({NEW_LOGIN})"
    assert entry.data[CONF_LOGIN] == NEW_LOGIN
    assert entry.data[CONF_NAME] == "New Account"
    assert entry.data[CONF_USER_TOKEN] == "NEW-TOKEN"
    assert entry.data[CONF_NETWORKS] == [NETWORK_ID]
    assert entry.options == options_before
    assert _registry_snapshot(hass, entry) == before
    assert entry.state is ConfigEntryState.LOADED


async def test_change_account_loaded_entry_reloads_with_the_new_token(
    hass, sdk_factory, config_flow_sdk_factory
) -> None:
    """The reload after a change hands the new token to the SDK (one reload)."""
    setup_sdk = sdk_factory()
    entry = make_entry(hass)
    await _setup(hass, entry)
    assert "NEW-TOKEN" not in setup_sdk.auth.tokens_set

    flow_sdk = config_flow_sdk_factory({"account.get_account": new_account()})
    flow_sdk.auth.token = "NEW-TOKEN"
    result = await _verify(hass, await _to_account_verify(hass, entry))
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["reason"] == "account_changed"
    assert entry.state is ConfigEntryState.LOADED
    assert setup_sdk.auth.tokens_set.count("NEW-TOKEN") == 1


async def test_change_account_entry_not_loaded_schedules_a_reload(
    hass, sdk_factory, config_flow_sdk_factory
) -> None:
    """An entry that is not set up has no listener, so the flow asks for the reload."""
    setup_sdk = sdk_factory()
    entry = make_entry(hass)
    assert entry.state is ConfigEntryState.NOT_LOADED
    assert not entry.update_listeners

    flow_sdk = config_flow_sdk_factory({"account.get_account": new_account()})
    flow_sdk.auth.token = "NEW-TOKEN"
    result = await _verify(hass, await _to_account_verify(hass, entry))
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["reason"] == "account_changed"
    assert entry.unique_id == NEW_UNIQUE_ID
    assert entry.title == f"New Account ({NEW_LOGIN})"
    assert entry.data[CONF_LOGIN] == NEW_LOGIN
    assert entry.data[CONF_NAME] == "New Account"
    assert entry.data[CONF_USER_TOKEN] == "NEW-TOKEN"
    # The scheduled reload set the entry up, with the new token.
    assert entry.state is ConfigEntryState.LOADED
    assert "NEW-TOKEN" in setup_sdk.auth.tokens_set


@pytest.mark.parametrize(
    ("device_kwargs", "expected"),
    [
        ({"name": "Guest Net"}, "Guest Net"),
        ({"name": "Guest Net", "name_by_user": "Cabin"}, "Cabin"),
        (None, OTHER_NETWORK_ID),
    ],
    ids=["device-name", "user-name-wins", "fallback-to-id"],
)
async def test_change_account_some_networks_missing_asks_for_confirmation(
    hass, config_flow_sdk_factory, device_kwargs, expected
) -> None:
    """Missing networks are named in the confirm step; nothing is pruned."""
    entry = make_entry(hass, **{CONF_NETWORKS: [NETWORK_ID, OTHER_NETWORK_ID]})
    if device_kwargs:
        registry = dr.async_get(hass)
        device = registry.async_get_or_create(
            config_entry_id=entry.entry_id,
            identifiers={(DOMAIN, OTHER_NETWORK_ID)},
            name=device_kwargs["name"],
        )
        if "name_by_user" in device_kwargs:
            registry.async_update_device(
                device.id, name_by_user=device_kwargs["name_by_user"]
            )
    flow_sdk = config_flow_sdk_factory(
        {"account.get_account": new_account(networks=networks_of(NETWORK_ID))}
    )
    flow_sdk.auth.token = "NEW-TOKEN"
    networks_before = list(entry.data[CONF_NETWORKS])

    with patch.object(hass.config_entries, "async_schedule_reload") as schedule:
        result = await _verify(hass, await _to_account_verify(hass, entry))

        assert result["type"] is FlowResultType.FORM
        assert result["step_id"] == "reconfigure_account_confirm"
        assert result["description_placeholders"] == {"networks": expected}
        # Nothing is written before the user confirms.
        assert entry.unique_id == "someone@example.com"
        assert entry.data[CONF_USER_TOKEN] == "OLD-TOKEN"
        schedule.assert_not_called()

        result = await hass.config_entries.flow.async_configure(result["flow_id"], {})

        assert result["type"] is FlowResultType.ABORT
        assert result["reason"] == "account_changed"
        schedule.assert_called_once_with(entry.entry_id)

    assert entry.unique_id == NEW_UNIQUE_ID
    assert entry.data[CONF_USER_TOKEN] == "NEW-TOKEN"
    assert entry.data[CONF_NETWORKS] == networks_before
    assert CONF_NETWORKS not in entry.options


async def test_change_account_names_several_missing_networks(
    hass, config_flow_sdk_factory
) -> None:
    """Several missing networks are listed comma-separated, in configured order."""
    third = "1111111"
    entry = make_entry(hass, **{CONF_NETWORKS: [NETWORK_ID, OTHER_NETWORK_ID, third]})
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, OTHER_NETWORK_ID)},
        name="Guest Net",
    )
    config_flow_sdk_factory(
        {"account.get_account": new_account(networks=networks_of(NETWORK_ID))}
    )

    result = await _verify(hass, await _to_account_verify(hass, entry))

    assert result["step_id"] == "reconfigure_account_confirm"
    assert result["description_placeholders"] == {"networks": f"Guest Net, {third}"}


async def test_change_account_no_shared_networks_aborts(
    hass, config_flow_sdk_factory
) -> None:
    """A new account that sees none of the configured networks is refused."""
    entry = make_entry(hass)
    config_flow_sdk_factory(
        {"account.get_account": new_account(networks=networks_of(OTHER_NETWORK_ID))}
    )
    before = _identity(entry)

    with patch.object(hass.config_entries, "async_schedule_reload") as schedule:
        result = await _verify(hass, await _to_account_verify(hass, entry))

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "no_shared_networks"
    assert _identity(entry) == before
    schedule.assert_not_called()


async def test_change_account_already_configured_elsewhere_aborts(
    hass, config_flow_sdk_factory
) -> None:
    """An account that another entry already uses is refused; both entries stay."""
    entry = make_entry(hass)
    other = MockConfigEntry(
        domain=DOMAIN,
        version=3,
        minor_version=0,
        data=entry_data(**{CONF_USER_TOKEN: "OTHER-TOKEN"}),
        options={},
        unique_id=NEW_UNIQUE_ID,
        title="Other account",
    )
    other.add_to_hass(hass)
    config_flow_sdk_factory({"account.get_account": new_account()})
    before, other_before = _identity(entry), _identity(other)

    result = await _verify(hass, await _to_account_verify(hass, entry))

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "account_already_configured"
    assert _identity(entry) == before
    assert _identity(other) == other_before


async def test_change_account_to_the_same_account_acts_as_a_relogin(
    hass, sdk_factory, config_flow_sdk_factory
) -> None:
    """Signing in as the current account is allowed and refreshes the token."""
    sdk_factory()
    entry = make_entry(hass)
    await _setup(hass, entry)
    flow_sdk = config_flow_sdk_factory()
    flow_sdk.auth.token = "NEW-TOKEN"

    result = await _verify(
        hass, await _to_account_verify(hass, entry, login="someone@example.com")
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "account_changed"
    assert entry.unique_id == "someone@example.com"
    assert entry.title == "Test Account (someone@example.com)"
    assert entry.data[CONF_USER_TOKEN] == "NEW-TOKEN"
    assert entry.state is ConfigEntryState.LOADED


async def test_change_account_invalid_login_can_be_retried(
    hass, config_flow_sdk_factory
) -> None:
    """A failing login re-shows the form with invalid_login, keeping the input."""
    flow_sdk = config_flow_sdk_factory(
        {"auth.login": EeroAuthenticationException("nope"), "account.get_account": new_account()}
    )
    entry = make_entry(hass)

    result = await entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"next_step_id": "reconfigure_account"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: NEW_LOGIN}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reconfigure_account"
    assert result["errors"] == {"base": "invalid_login"}
    assert (
        next(iter(result["data_schema"].schema)).default() == NEW_LOGIN
    ), "what was typed is kept"
    assert entry.unique_id == "someone@example.com"

    flow_sdk.set_route("auth.login", True)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: NEW_LOGIN}
    )
    assert result["step_id"] == "reconfigure_account_verify"
    with patch.object(hass.config_entries, "async_schedule_reload"):
        result = await _verify(hass, result)
    assert result["reason"] == "account_changed"
    assert entry.unique_id == NEW_UNIQUE_ID


async def test_change_account_login_timeout_is_invalid_login(
    hass, config_flow_sdk_factory
) -> None:
    """A timeout while requesting the code is reported like any login failure."""
    config_flow_sdk_factory({"auth.login": TimeoutError()})
    entry = make_entry(hass)

    result = await entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"next_step_id": "reconfigure_account"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: NEW_LOGIN}
    )

    assert result["step_id"] == "reconfigure_account"
    assert result["errors"] == {"base": "invalid_login"}


async def test_change_account_invalid_code_can_be_retried(
    hass, config_flow_sdk_factory
) -> None:
    """A rejected code re-shows the verify form with invalid_code, then succeeds."""
    flow_sdk = config_flow_sdk_factory(
        {"auth.verify": EeroAuthenticationException("nope"), "account.get_account": new_account()}
    )
    entry = make_entry(hass)

    result = await _verify(hass, await _to_account_verify(hass, entry))
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reconfigure_account_verify"
    assert result["errors"] == {"base": "invalid_code"}
    assert result["description_placeholders"] == {"login": NEW_LOGIN}
    assert entry.unique_id == "someone@example.com"

    flow_sdk.set_route("auth.verify", True)
    with patch.object(hass.config_entries, "async_schedule_reload"):
        result = await _verify(hass, result)
    assert result["reason"] == "account_changed"
    assert entry.unique_id == NEW_UNIQUE_ID


async def test_change_account_verify_timeout_is_invalid_code(
    hass, config_flow_sdk_factory
) -> None:
    """A timeout while verifying the code is reported as invalid_code."""
    config_flow_sdk_factory({"auth.verify": TimeoutError()})
    entry = make_entry(hass)

    result = await _verify(hass, await _to_account_verify(hass, entry))

    assert result["step_id"] == "reconfigure_account_verify"
    assert result["errors"] == {"base": "invalid_code"}


async def test_change_account_response_without_log_id_is_invalid_code(
    hass, config_flow_sdk_factory
) -> None:
    """An account response with no log_id fails closed instead of applying."""
    config_flow_sdk_factory({"account.get_account": new_account(log_id=None)})
    entry = make_entry(hass)
    before = _identity(entry)

    result = await _verify(hass, await _to_account_verify(hass, entry))

    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reconfigure_account_verify"
    assert result["errors"] == {"base": "invalid_code"}
    assert _identity(entry) == before


async def test_change_account_without_configured_networks_applies_directly(
    hass, config_flow_sdk_factory
) -> None:
    """An entry with no configured networks has nothing to be missing."""
    entry = make_entry(hass, **{CONF_NETWORKS: []})
    config_flow_sdk_factory({"account.get_account": new_account(networks=networks_of())})

    with patch.object(hass.config_entries, "async_schedule_reload"):
        result = await _verify(hass, await _to_account_verify(hass, entry))

    assert result["reason"] == "account_changed"
    assert entry.unique_id == NEW_UNIQUE_ID


async def test_change_account_account_without_name_uses_the_login(
    hass, config_flow_sdk_factory
) -> None:
    """With no account name in the response, the login names the entry."""
    entry = make_entry(hass)
    config_flow_sdk_factory({"account.get_account": new_account(name=None)})

    with patch.object(hass.config_entries, "async_schedule_reload"):
        result = await _verify(hass, await _to_account_verify(hass, entry))

    assert result["reason"] == "account_changed"
    assert entry.data[CONF_NAME] == NEW_LOGIN
    assert entry.title == f"{NEW_LOGIN} ({NEW_LOGIN})"


# -- reauth through the shared update helper ---------------------------------


async def test_reauth_loaded_entry_is_reloaded_once_by_its_listener(
    hass, sdk_factory, config_flow_sdk_factory
) -> None:
    """Reauth of a loaded entry updates the token; the update listener reloads."""
    setup_sdk = sdk_factory()
    entry = make_entry(hass)
    await _setup(hass, entry)
    assert entry.update_listeners
    flow_sdk = config_flow_sdk_factory()
    flow_sdk.auth.token = "NEW-TOKEN"

    result = await entry.start_reauth_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: "someone@example.com"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_CODE: "123456"}
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert entry.data[CONF_USER_TOKEN] == "NEW-TOKEN"
    assert entry.state is ConfigEntryState.LOADED
    assert setup_sdk.auth.tokens_set.count("NEW-TOKEN") == 1


async def test_reauth_entry_not_loaded_is_reloaded_by_the_flow(
    hass, sdk_factory, config_flow_sdk_factory
) -> None:
    """Reauth of an entry whose setup failed sets it up again with the new token."""
    setup_sdk = sdk_factory()
    entry = make_entry(hass)
    flow_sdk = config_flow_sdk_factory()
    flow_sdk.auth.token = "NEW-TOKEN"

    result = await entry.start_reauth_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: "someone@example.com"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_CODE: "123456"}
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["reason"] == "reauth_successful"
    assert entry.data[CONF_USER_TOKEN] == "NEW-TOKEN"
    assert entry.state is ConfigEntryState.LOADED
    assert "NEW-TOKEN" in setup_sdk.auth.tokens_set


def _two_network_entry(hass) -> MockConfigEntry:
    """An entry the new account only half sees, so the confirm form opens."""
    return make_entry(hass, **{CONF_NETWORKS: [NETWORK_ID, OTHER_NETWORK_ID]})


async def _user_flow_to_networks(hass) -> dict:
    """Drive a setup flow past its verify step, where it claims its account."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_LOGIN: NEW_LOGIN}
    )
    return await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_CODE: "123456"}
    )


async def test_change_account_aborts_while_a_setup_flow_holds_the_account(
    hass, config_flow_sdk_factory
) -> None:
    """A setup flow under way for the new account would replace the moved entry."""
    entry = make_entry(hass)
    config_flow_sdk_factory({"account.get_account": new_account()})
    before = _identity(entry)
    setup = await _user_flow_to_networks(hass)
    assert setup["step_id"] == "networks"

    result = await _verify(hass, await _to_account_verify(hass, entry))

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_in_progress"
    assert _identity(entry) == before


async def test_setup_flow_aborts_while_a_change_account_flow_holds_the_account(
    hass, config_flow_sdk_factory
) -> None:
    """The account is claimed from the verify step on, confirm form included."""
    entry = _two_network_entry(hass)
    config_flow_sdk_factory(
        {"account.get_account": new_account(networks=networks_of(NETWORK_ID))}
    )
    confirm = await _verify(hass, await _to_account_verify(hass, entry))
    assert confirm["step_id"] == "reconfigure_account_confirm"

    result = await _user_flow_to_networks(hass)

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_in_progress"


async def test_change_account_rechecks_the_account_when_confirming(
    hass, config_flow_sdk_factory
) -> None:
    """An entry that took the account while the confirm form was open wins."""
    entry = _two_network_entry(hass)
    config_flow_sdk_factory(
        {"account.get_account": new_account(networks=networks_of(NETWORK_ID))}
    )
    confirm = await _verify(hass, await _to_account_verify(hass, entry))
    assert confirm["step_id"] == "reconfigure_account_confirm"
    before = _identity(entry)
    MockConfigEntry(
        domain=DOMAIN,
        version=3,
        minor_version=0,
        data=entry_data(**{CONF_USER_TOKEN: "OTHER-TOKEN"}),
        unique_id=NEW_UNIQUE_ID,
        title="Other account",
    ).add_to_hass(hass)

    result = await hass.config_entries.flow.async_configure(confirm["flow_id"], {})

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "account_already_configured"
    assert _identity(entry) == before


async def test_user_flow_rechecks_the_account_before_creating_the_entry(
    hass, config_flow_sdk_factory
) -> None:
    """An entry moved to the account mid-setup is not replaced by a second one."""
    config_flow_sdk_factory({"account.get_account": new_account()})
    result = await _user_flow_to_networks(hass)
    for step in ("resources", "activity", "miscellaneous", "advanced"):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
        assert result["step_id"] == step
    moved = MockConfigEntry(
        domain=DOMAIN,
        version=3,
        minor_version=0,
        data=entry_data(),
        unique_id=NEW_UNIQUE_ID,
        title="Moved here meanwhile",
    )
    moved.add_to_hass(hass)

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    assert hass.config_entries.async_entries(DOMAIN) == [moved]
