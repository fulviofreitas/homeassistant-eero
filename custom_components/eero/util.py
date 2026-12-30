"""The Eero integration."""

from __future__ import annotations

import logging
import re
from collections.abc import Mapping
from typing import Any

from .api.client import EeroClient
from .const import (
    CONF_FILTER_EXCLUDE,
    CONF_FILTER_INCLUDE,
    CONF_WIRED_CLIENTS,
    CONF_WIRED_CLIENTS_FILTER,
    CONF_WIRELESS_CLIENTS,
    CONF_WIRELESS_CLIENTS_FILTER,
)

_LOGGER = logging.getLogger(__name__)


def stored_setting(
    options: Mapping[str, Any], data: Mapping[str, Any], key: str, default: Any
) -> Any:
    """Return a setting of a config entry: its option, else its data, else the default."""
    return options.get(key, data.get(key, default))


#: Controls whose writes nobody has confirmed on real hardware. No entity is
#: created for them, and one left from an earlier version is removed. The code
#: behind them stays: once a control is confirmed, take its key out of here.
#: "port_action" stands for every port action button.
#: https://github.com/fulviofreitas/homeassistant-eero/issues/97
UNTESTED_CONTROLS: frozenset[str] = frozenset(
    {
        "nightlight_brightness_percentage",
        "nightlight_mode",
        "nightlight_schedule_off",
        "nightlight_schedule_on",
        "port_action",
    }
)

_PORT_ACTION_KEY = re.compile(r"port_[^-]+_action_[a-z_]+")


def is_untested_control(key: str) -> bool:
    """Return True if the control with this description key is held back."""
    if _PORT_ACTION_KEY.fullmatch(key):
        key = "port_action"
    return key in UNTESTED_CONTROLS


def resource_supports(resource: object, key: str) -> bool:
    """Return True if this resource reports the feature named by key.

    A resource type that simply does not have the property is not supported.
    A property that raises anything else is a defect in that property: log it
    and skip the entity. A bare hasattr() swallowed only AttributeError, so a
    property raising TypeError aborted the whole platform setup and no entity
    of that platform was created.
    """
    try:
        getattr(resource, key)
    except AttributeError:
        return False
    except Exception:  # noqa: BLE001  # pylint: disable=broad-exception-caught
        _LOGGER.exception(
            "Error reading %s from %s, skipping entity",
            key,
            type(resource).__name__,
        )
        return False
    return True


def client_allowed(client: EeroClient, resources: dict[str, Any]) -> bool:
    """Validate client against configuration."""
    return any(
        [
            all(
                [
                    not client.wireless,
                    client.id in resources[CONF_WIRED_CLIENTS],
                    resources[CONF_WIRED_CLIENTS_FILTER] == CONF_FILTER_INCLUDE,
                ]
            ),
            all(
                [
                    not client.wireless,
                    client.id not in resources[CONF_WIRED_CLIENTS],
                    resources[CONF_WIRED_CLIENTS_FILTER] == CONF_FILTER_EXCLUDE,
                ]
            ),
            all(
                [
                    client.wireless,
                    client.id in resources[CONF_WIRELESS_CLIENTS],
                    resources[CONF_WIRELESS_CLIENTS_FILTER] == CONF_FILTER_INCLUDE,
                ]
            ),
            all(
                [
                    client.wireless,
                    client.id not in resources[CONF_WIRELESS_CLIENTS],
                    resources[CONF_WIRELESS_CLIENTS_FILTER] == CONF_FILTER_EXCLUDE,
                ]
            ),
        ]
    )
