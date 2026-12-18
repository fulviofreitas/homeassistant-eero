"""Adds config flow for Eero integration."""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from dataclasses import replace
from typing import Any, Protocol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry, ConfigFlowResult
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import EeroAccount, EeroException, EeroHub
from .api.network import EeroNetwork
from .const import (
    CONF_ACTIVITY,
    CONF_CODE,
    CONF_LOGIN,
    CONF_MISCELLANEOUS,
    CONF_NETWORKS,
    CONF_RESOURCES,
    CONF_USER_TOKEN,
    DOMAIN,
    MAX_TIMEOUT,
)
from .schemas import (
    NO_DEFAULT,
    ActivityDefaults,
    MiscellaneousDefaults,
    PollingDefaults,
    activity_from_input,
    activity_schema,
    code_schema,
    empty_schema,
    labels,
    login_schema,
    miscellaneous_from_input,
    miscellaneous_schema,
    networks_schema,
    new_resource_defaults,
    polling_from_input,
    polling_invalid,
    polling_schema,
    resources_from_input,
    resources_schema,
    stored_activity_defaults,
    stored_miscellaneous_defaults,
    stored_polling_defaults,
    stored_resource_defaults,
)
from .util import stored_setting

_LOGGER = logging.getLogger(__name__)


class _PerNetworkFlow(Protocol):
    """What the per-network steps of the setup and the options flow read and write."""

    index: int
    user_input: dict[str, Any]
    response: EeroAccount


def _record(
    flow: _PerNetworkFlow,
    key: str,
    user_input: dict[str, Any],
    selection: Callable[[EeroNetwork, dict[str, Any]], dict[str, Any]],
) -> None:
    """Store what a submitted form selected for the network it was about."""
    target_network = flow.user_input[CONF_NETWORKS][flow.index]
    for network in flow.response.networks:
        if network.id == target_network:
            flow.user_input[key][network.id] = selection(network, user_input)
            flow.index += 1


def _advance(flow: _PerNetworkFlow, key: str) -> bool:
    """Return True once every network has had its form, else get the next one ready.

    The first network starts the step's storage off empty.
    """
    if flow.index == len(flow.user_input[CONF_NETWORKS]):
        flow.index = 0
        return True
    if flow.index == 0:
        flow.user_input[key] = {}
    return False


def _current_network(flow: _PerNetworkFlow) -> EeroNetwork | None:
    """Return the network the next form is about, or None if the account lost it."""
    target_network = flow.user_input[CONF_NETWORKS][flow.index]
    for network in flow.response.networks:
        if network.id == target_network:
            return network
    return None


class EeroConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Eero integration."""

    VERSION = 3
    MINOR_VERSION = 0

    # Set by the user and reauth steps before any later step reads them.
    api: EeroHub
    response: EeroAccount

    def __init__(self) -> None:
        """Initialize."""
        self.index = 0
        self.user_input: dict[str, Any] = {}
        self.reauth_login: str | None = None
        # Change-account state, carried from the verify step to the confirm and apply.
        self.account_login: str | None = None
        self.account_name: str | None = None
        self.account_unique_id: str | None = None
        self.missing_networks: list[str] = []

    @property
    def config_title(self) -> str:
        """Return the config title."""
        return f"{self.user_input[CONF_NAME]} ({self.user_input[CONF_LOGIN]})"

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Async step user."""
        errors: dict[str, str] = {}

        if user_input:
            self.api = EeroHub(session=async_get_clientsession(self.hass))
            try:
                await self.api.login(user_input[CONF_LOGIN])
            except (EeroException, TimeoutError) as exception:
                _LOGGER.error("Login failed: %s", type(exception).__name__)
                errors["base"] = "invalid_login"
            else:
                self.user_input[CONF_LOGIN] = user_input[CONF_LOGIN]
                return await self.async_step_verify()

        return self.async_show_form(
            step_id="user",
            data_schema=login_schema((user_input or {}).get(CONF_LOGIN, NO_DEFAULT)),
            errors=errors,
        )

    async def async_step_verify(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Async step verify."""
        errors: dict[str, str] = {}

        if user_input:
            try:
                account = await self.api.login_verify(user_input[CONF_CODE])
            except (EeroException, TimeoutError) as exception:
                _LOGGER.error("Verification failed: %s", type(exception).__name__)
                errors["base"] = "invalid_code"
            else:
                await self.async_set_unique_id(account["log_id"].lower())
                self._abort_if_unique_id_configured()
                self.user_input[CONF_NAME] = account["name"]
                self.user_input[CONF_USER_TOKEN] = self.api.user_token
                try:
                    self.response = await self.api.snapshot(account)
                except (EeroException, TimeoutError) as exception:
                    _LOGGER.error(
                        "Could not read the account's networks: %s",
                        type(exception).__name__,
                    )
                    return self.async_abort(reason="cannot_connect")
                return await self.async_step_networks()

        return self.async_show_form(
            step_id="verify",
            data_schema=code_schema((user_input or {}).get(CONF_CODE, NO_DEFAULT)),
            description_placeholders={"login": self.user_input[CONF_LOGIN]},
            errors=errors,
        )

    async def async_step_networks(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Async step networks."""
        if user_input is not None:
            self.user_input[CONF_NETWORKS] = [
                network.id
                for network in self.response.networks
                if network.name_unique in user_input[CONF_NETWORKS]
            ]
            return await self.async_step_resources()

        network_names = labels(network.name_unique for network in self.response.networks)

        return self.async_show_form(
            step_id="networks",
            data_schema=networks_schema(network_names, network_names),
        )

    async def async_step_resources(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Async step resources."""
        if user_input is not None:
            _record(self, CONF_RESOURCES, user_input, resources_from_input)
        if _advance(self, CONF_RESOURCES):
            return await self.async_step_activity()
        if (network := _current_network(self)) is None:
            return self.async_abort(reason="cannot_connect")
        return self.async_show_form(
            step_id="resources",
            data_schema=resources_schema(network, new_resource_defaults(network)),
            description_placeholders={"network": str(network.name_unique)},
        )

    async def async_step_activity(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Async step activity."""
        if user_input is not None:
            _record(
                self,
                CONF_ACTIVITY,
                user_input,
                lambda _network, form: activity_from_input(form),
            )
        if _advance(self, CONF_ACTIVITY):
            return await self.async_step_miscellaneous()
        if (network := _current_network(self)) is None:
            return self.async_abort(reason="cannot_connect")
        return self.async_show_form(
            step_id="activity",
            data_schema=activity_schema(
                network, self.user_input[CONF_RESOURCES][network.id], ActivityDefaults()
            ),
            description_placeholders={"network": str(network.name_unique)},
        )

    async def async_step_miscellaneous(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Async step miscellaneous."""
        if user_input is not None:
            _record(
                self,
                CONF_MISCELLANEOUS,
                user_input,
                lambda _network, form: miscellaneous_from_input(form),
            )
        if _advance(self, CONF_MISCELLANEOUS):
            # Always offered. The old gate on the user's HA "advanced mode" flag
            # "advanced mode" user toggle) is deprecated and removed in HA 2027.6; the
            # three fields have defaults, so the step costs a non-advanced user one click.
            return await self.async_step_advanced()
        if (network := _current_network(self)) is None:
            return self.async_abort(reason="cannot_connect")
        return self.async_show_form(
            step_id="miscellaneous",
            data_schema=miscellaneous_schema(MiscellaneousDefaults()),
            description_placeholders={"network": str(network.name_unique)},
        )

    async def async_step_advanced(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a flow initialized by the user."""
        errors: dict[str, str] = {}

        if user_input:
            if polling_invalid(user_input):
                errors["base"] = "invalid_scan_interval_timeout"
            else:
                self.user_input.update(polling_from_input(user_input))
                # Checked again: an existing entry may have been moved to
                # this account (Reconfigure, Change account) since the verify
                # step, and creating a second entry for it would replace that
                # one.
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=self.config_title, data=self.user_input
                )

        return self.async_show_form(
            step_id="advanced",
            data_schema=polling_schema(PollingDefaults()),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Offer what can be reconfigured: the polling settings or the account."""
        return self.async_show_menu(
            step_id="reconfigure",
            menu_options=["reconfigure_polling", "reconfigure_account"],
        )

    async def async_step_reconfigure_polling(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Let the user change polling interval, timeout and save-responses.

        These are the Advanced step's values. Options take precedence over
        data for them (see async_setup_entry), so a prior options flow run
        may already carry an override; writing options too (not just data)
        here ensures the new values actually take effect regardless of
        whether that override exists.
        """
        errors: dict[str, str] = {}
        reconfigure_entry = self._get_reconfigure_entry()

        if user_input:
            if polling_invalid(user_input):
                errors["base"] = "invalid_scan_interval_timeout"
            else:
                updates = polling_from_input(user_input)
                return self._update_and_abort(
                    reconfigure_entry,
                    data_updates=updates,
                    options={**reconfigure_entry.options, **updates},
                )

        defaults = stored_polling_defaults(
            reconfigure_entry.options, reconfigure_entry.data
        )
        return self.async_show_form(
            step_id="reconfigure_polling",
            data_schema=polling_schema(
                replace(defaults, timeout=min(MAX_TIMEOUT, defaults.timeout))
            ),
            errors=errors,
        )

    async def async_step_reconfigure_account(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Request a verification code for the account to move this entry to."""
        errors: dict[str, str] = {}

        if user_input:
            self.api = EeroHub(session=async_get_clientsession(self.hass))
            try:
                await self.api.login(user_input[CONF_LOGIN])
            except (EeroException, TimeoutError) as exception:
                _LOGGER.error("Login failed: %s", type(exception).__name__)
                errors["base"] = "invalid_login"
            else:
                self.account_login = user_input[CONF_LOGIN]
                return await self.async_step_reconfigure_account_verify()

        # Not pre-filled with the current login: the point is to enter another
        # one. A failed attempt keeps what was typed.
        return self.async_show_form(
            step_id="reconfigure_account",
            data_schema=login_schema((user_input or {}).get(CONF_LOGIN, NO_DEFAULT)),
            errors=errors,
        )

    async def async_step_reconfigure_account_verify(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Verify the code, then check the new account against the entry.

        Devices and entities are keyed by network, eero and client IDs, never
        by account, so moving the entry to another account keeps all of them.
        """
        errors: dict[str, str] = {}
        entry = self._get_reconfigure_entry()

        if user_input:
            try:
                account = await self.api.login_verify(user_input[CONF_CODE])
            except (EeroException, TimeoutError) as exception:
                _LOGGER.error("Verification failed: %s", type(exception).__name__)
                errors["base"] = "invalid_code"
            else:
                # Fail closed on a response without an account ID, as reauth does.
                if not (log_id := (account or {}).get("log_id")):
                    _LOGGER.error("Verification response carried no account ID")
                    errors["base"] = "invalid_code"
                else:
                    new_uid = log_id.lower()
                    # Claim the account for this flow, so a setup flow for it
                    # that is under way aborts this one (already_in_progress),
                    # and one started later is aborted itself. Without the
                    # claim, that setup flow would finish after the switch,
                    # find this entry under its account ID and replace it.
                    # Signing in again as the entry's own account is exempt:
                    # a pending reauth flow holds that ID, and must not block
                    # the manual re-login this then is.
                    await self.async_set_unique_id(
                        new_uid, raise_on_progress=new_uid != entry.unique_id
                    )
                    if self._account_is_taken(new_uid):
                        return self.async_abort(reason="account_already_configured")

                    configured = [
                        str(network_id)
                        for network_id in stored_setting(
                            entry.options, entry.data, CONF_NETWORKS, []
                        )
                    ]
                    # network_ids reads the account response the login already
                    # fetched, so no further API request is needed.
                    visible = {str(i) for i in EeroHub.network_ids(account)}
                    missing = [i for i in configured if i not in visible]
                    if configured and len(missing) == len(configured):
                        return self.async_abort(reason="no_shared_networks")

                    self.account_unique_id = new_uid
                    self.account_name = account.get("name") or self.account_login
                    self.missing_networks = missing
                    if missing:
                        return await self.async_step_reconfigure_account_confirm()
                    return self._apply_account_change()

        return self.async_show_form(
            step_id="reconfigure_account_verify",
            data_schema=code_schema((user_input or {}).get(CONF_CODE, NO_DEFAULT)),
            description_placeholders={"login": str(self.account_login)},
            errors=errors,
        )

    async def async_step_reconfigure_account_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Name the configured networks the new account cannot see, then apply.

        Nothing is pruned from the entry. The integration already copes with a
        configured network that is no longer found (its entities turn
        unavailable, a Repairs issue is raised, and Configure can deselect it),
        so leaving them configured keeps the switch reversible.
        """
        if user_input is not None:
            return self._apply_account_change()

        device_registry = dr.async_get(self.hass)
        entry_id = self._get_reconfigure_entry().entry_id
        names = []
        for network_id in self.missing_networks:
            # By identifier and entry: async_get_device is deprecated (it
            # stops working in 2027.8), as identifiers are now unique only
            # within a config entry.
            device = device_registry.async_get_device_by_identifier(
                (DOMAIN, network_id), entry_id
            )
            names.append((device and (device.name_by_user or device.name)) or network_id)

        return self.async_show_form(
            step_id="reconfigure_account_confirm",
            data_schema=empty_schema(),
            description_placeholders={"networks": ", ".join(names)},
        )

    def _account_is_taken(self, unique_id: str) -> bool:
        """Return True if another entry is already set up with this account.

        Not _abort_if_unique_id_configured: it would trip on the entry being
        reconfigured, and signing in again as its own account is allowed.
        """
        other = self.hass.config_entries.async_entry_for_domain_unique_id(
            DOMAIN, unique_id
        )
        return (
            other is not None
            and other.entry_id != self._get_reconfigure_entry().entry_id
        )

    def _apply_account_change(self) -> ConfigFlowResult:
        """Write the new account's login, name and token, and its unique ID."""
        # Checked again: the confirm form may have sat open while another
        # entry took the account.
        if self._account_is_taken(str(self.account_unique_id)):
            return self.async_abort(reason="account_already_configured")
        login = str(self.account_login)
        return self._update_and_abort(
            self._get_reconfigure_entry(),
            unique_id=self.account_unique_id,
            title=f"{self.account_name} ({login})",
            data_updates={
                CONF_LOGIN: login,
                CONF_NAME: self.account_name,
                CONF_USER_TOKEN: self.api.user_token,
            },
            reason="account_changed",
        )

    def _update_and_abort(self, entry: ConfigEntry, **updates: Any) -> ConfigFlowResult:
        """Update the entry, make sure it gets reloaded, and finish the flow.

        A loaded entry has an update listener (async_update_listener), which
        reloads it when its options or its token changed; asking Home
        Assistant for a second reload here is deprecated and breaks in
        2026.12. An entry that is not loaded (its setup failed, e.g. on an
        expired session) has no listener, so there the flow has to ask for the
        reload itself, or the new token would sit unused until a restart.
        """
        if entry.update_listeners:
            return self.async_update_and_abort(entry, **updates)
        return self.async_update_reload_and_abort(entry, **updates)

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Handle re-authentication when the Eero session can no longer be refreshed."""
        self.reauth_login = entry_data.get(CONF_LOGIN)
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Request a new verification code for the configured account."""
        errors: dict[str, str] = {}

        if user_input:
            self.api = EeroHub(session=async_get_clientsession(self.hass))
            try:
                await self.api.login(user_input[CONF_LOGIN])
            except (EeroException, TimeoutError) as exception:
                _LOGGER.error("Login failed: %s", type(exception).__name__)
                errors["base"] = "invalid_login"
            else:
                self.reauth_login = user_input[CONF_LOGIN]
                return await self.async_step_reauth_verify()

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=login_schema(self.reauth_login or NO_DEFAULT),
            errors=errors,
        )

    async def async_step_reauth_verify(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Verify the code and write the new session token to the config entry."""
        errors: dict[str, str] = {}

        if user_input:
            try:
                response = await self.api.login_verify(user_input[CONF_CODE])
            except (EeroException, TimeoutError) as exception:
                _LOGGER.error("Verification failed: %s", type(exception).__name__)
                errors["base"] = "invalid_code"
            else:
                # The initial flow treats log_id as mandatory, so its absence
                # is a broken response, not a valid one. Fail closed rather
                # than write a token in without checking the account.
                if not (log_id := (response or {}).get("log_id")):
                    _LOGGER.error("Verification response carried no account ID")
                    errors["base"] = "invalid_code"
                else:
                    await self.async_set_unique_id(log_id.lower())
                    self._abort_if_unique_id_mismatch(reason="wrong_account")
                    return self._update_and_abort(
                        self._get_reauth_entry(),
                        data_updates={
                            CONF_LOGIN: self.reauth_login,
                            CONF_USER_TOKEN: self.api.user_token,
                        },
                    )

        return self.async_show_form(
            step_id="reauth_verify",
            data_schema=code_schema(),
            description_placeholders={"login": str(self.reauth_login)},
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> EeroOptionsFlowHandler:
        """Eero options callback."""
        return EeroOptionsFlowHandler()


class EeroOptionsFlowHandler(config_entries.OptionsFlow):
    """Config flow options for Eero."""

    # Set by the init step before any later step reads them.
    api: EeroHub
    response: EeroAccount

    def __init__(self) -> None:
        """Initialize Eero options flow."""
        self.index = 0
        self.user_input: dict[str, Any] = {}

    @property
    def data(self) -> Mapping[str, Any]:
        """Return the data from a config entry."""
        return self.config_entry.data

    @property
    def options(self) -> Mapping[str, Any]:
        """Return the options from a config entry."""
        return self.config_entry.options

    def _stored(self, key: str) -> Any:
        """Return what the entry stores under key: its option, else its data, else {}."""
        return stored_setting(self.options, self.data, key, {})

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        try:
            if self.config_entry.state is config_entries.ConfigEntryState.LOADED:
                self.api = self.config_entry.runtime_data.hub
            else:
                # Not loaded, e.g. because a configured network is gone:
                # the options flow is how that network gets deselected, so
                # it must work without the running entry.
                self.api = EeroHub(session=async_get_clientsession(self.hass))
                await self.api.async_set_token(self.data[CONF_USER_TOKEN])
            self.response = await self.api.snapshot()
        except (EeroException, TimeoutError) as exception:
            _LOGGER.error(
                "Could not read the account's networks: %s", type(exception).__name__
            )
            return self.async_abort(reason="cannot_connect")
        return await self.async_step_networks()

    async def async_step_networks(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a flow initialized by the user."""
        if user_input is not None:
            self.user_input[CONF_NETWORKS] = [
                network.id
                for network in self.response.networks
                if network.name_unique in user_input[CONF_NETWORKS]
            ]
            return await self.async_step_resources()

        conf_networks = [
            network.name_unique
            for network in self.response.networks
            if network.id in self.options.get(CONF_NETWORKS, self.data[CONF_NETWORKS])
        ]
        network_names = labels(network.name_unique for network in self.response.networks)

        return self.async_show_form(
            step_id="networks",
            data_schema=networks_schema(network_names, conf_networks),
        )

    async def async_step_resources(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a flow initialized by the user."""
        if user_input is not None:
            _record(self, CONF_RESOURCES, user_input, resources_from_input)
        if _advance(self, CONF_RESOURCES):
            return await self.async_step_activity()
        if (network := _current_network(self)) is None:
            return self.async_abort(reason="cannot_connect")
        stored = self._stored(CONF_RESOURCES).get(network.id, {})
        return self.async_show_form(
            step_id="resources",
            data_schema=resources_schema(
                network, stored_resource_defaults(network, stored)
            ),
            description_placeholders={"network": str(network.name_unique)},
        )

    async def async_step_activity(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Async step activity."""
        if user_input is not None:
            _record(
                self,
                CONF_ACTIVITY,
                user_input,
                lambda _network, form: activity_from_input(form),
            )
        if _advance(self, CONF_ACTIVITY):
            return await self.async_step_miscellaneous()
        if (network := _current_network(self)) is None:
            return self.async_abort(reason="cannot_connect")
        stored = self._stored(CONF_ACTIVITY).get(network.id, {})
        return self.async_show_form(
            step_id="activity",
            data_schema=activity_schema(
                network,
                self.user_input[CONF_RESOURCES][network.id],
                stored_activity_defaults(stored),
            ),
            description_placeholders={"network": str(network.name_unique)},
        )

    async def async_step_miscellaneous(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Async step miscellaneous."""
        if user_input is not None:
            _record(
                self,
                CONF_MISCELLANEOUS,
                user_input,
                lambda _network, form: miscellaneous_from_input(form),
            )
        if _advance(self, CONF_MISCELLANEOUS):
            # Always offered. The old gate on the user's HA "advanced mode" flag
            # "advanced mode" user toggle) is deprecated and removed in HA 2027.6; the
            # three fields have defaults, so the step costs a non-advanced user one click.
            return await self.async_step_advanced()
        if (network := _current_network(self)) is None:
            return self.async_abort(reason="cannot_connect")
        stored = self._stored(CONF_MISCELLANEOUS).get(network.id, {})
        return self.async_show_form(
            step_id="miscellaneous",
            data_schema=miscellaneous_schema(stored_miscellaneous_defaults(stored)),
            description_placeholders={"network": str(network.name_unique)},
        )

    async def async_step_advanced(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a flow initialized by the user."""
        errors: dict[str, str] = {}

        if user_input:
            if polling_invalid(user_input):
                errors["base"] = "invalid_scan_interval_timeout"
            else:
                self.user_input.update(polling_from_input(user_input))
                return self.async_create_entry(title="", data=self.user_input)

        return self.async_show_form(
            step_id="advanced",
            data_schema=polling_schema(stored_polling_defaults(self.options, self.data)),
            errors=errors,
        )
