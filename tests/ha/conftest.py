"""Shared fixtures for the HA-dependent Eero tests (Python 3.14 only)."""

from __future__ import annotations

import logging
from pathlib import Path
import re
import sys

import pytest

# The test harness (pytest-homeassistant from Home Assistant 2026.11,
# pytest-homeassistant-custom-component before) registers itself via a
# pytest11 entry point, so it does not need listing in pytest_plugins here
# (which pytest only allows in a top-level conftest anyway). Helpers are
# imported through harness.py, which picks whichever is installed.

# How Home Assistant names this integration when it reports deprecated API
# usage: "Detected that custom integration 'eero' calls ..." (frame) and
# "... Please report it to the author of the 'eero' custom integration"
# (deprecated constants).
_DEPRECATION_REPORT = re.compile(r"custom integration 'eero'|'eero' custom integration")


class _ImportTimeReports(logging.Handler):
    """Collect the reports logged while test modules are imported.

    A deprecated name imported at module level (from homeassistant... import
    X) is reported once, when the module is first imported: during
    collection, before any test runs, so caplog never sees it.
    """

    def __init__(self) -> None:
        super().__init__(logging.WARNING)
        self.reports: set[str] = set()

    def emit(self, record: logging.LogRecord) -> None:
        if _DEPRECATION_REPORT.search(message := record.getMessage()):
            self.reports.add(message)


# Installed before the integration is first imported, just below.
_IMPORT_TIME_REPORTS = _ImportTimeReports()
logging.getLogger().addHandler(_IMPORT_TIME_REPORTS)


def pytest_collection_finish(session: pytest.Session) -> None:
    """Stop the run if importing the integration or its tests reported it."""
    logging.getLogger().removeHandler(_IMPORT_TIME_REPORTS)
    if reports := sorted(_IMPORT_TIME_REPORTS.reports):
        pytest.exit(
            "Deprecated API usage reported at import:\n" + "\n".join(reports),
            returncode=1,
        )


# tests/helpers.py (FakeSDK, FakeHTTPSession) lives one directory up; pytest
# only puts tests/ha on sys.path for modules under this directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from helpers import FakeSDK  # noqa: E402

from custom_components.eero.const import (  # noqa: E402
    CONF_ACTIVITY,
    CONF_BACKUP_NETWORKS,
    CONF_CONSIDER_HOME,
    CONF_EEROS,
    CONF_FILTER_INCLUDE,
    CONF_MISCELLANEOUS,
    CONF_NETWORKS,
    CONF_PREFIX_NETWORK_NAME,
    CONF_PROFILES,
    CONF_RESOURCES,
    CONF_SAVE_RESPONSES,
    CONF_SUFFIX_CONNECTION_TYPE,
    CONF_USER_TOKEN,
    CONF_WIRED_CLIENTS,
    CONF_WIRED_CLIENTS_FILTER,
    CONF_WIRELESS_CLIENTS,
    CONF_WIRELESS_CLIENTS_FILTER,
)

NETWORK_ID = "1234567"
NETWORK_URL = f"/2.2/networks/{NETWORK_ID}"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Every test in this directory needs custom_components loadable."""
    yield


@pytest.fixture(autouse=True)
def fail_on_deprecated_api_usage(caplog):
    """Fail a test during which Home Assistant reports this integration.

    pytest-homeassistant (2026.11 and later) only logs these reports, so a
    call that stops working in a later Home Assistant would pass unnoticed.
    """
    yield
    reports = sorted(
        {
            record.getMessage()
            for phase in ("setup", "call")
            for record in caplog.get_records(phase)
            if record.levelno >= logging.WARNING
            and _DEPRECATION_REPORT.search(record.getMessage())
        }
    )
    assert not reports, "Deprecated API usage reported:\n" + "\n".join(reports)


def network_envelope(**overrides) -> dict:
    """A minimal, complete network envelope: eeros embedded, no Thread."""
    data = {
        "url": NETWORK_URL,
        "name": "TestNetwork",
        "band_steering": False,
        "eeros": {"count": 0, "data": []},
        "resources": {"settings": f"{NETWORK_URL}/settings"},
    }
    data.update(overrides)
    return data


def default_routes() -> dict:
    """SDK routes covering one full poll (fast + hourly + daily) with nothing configured."""
    return {
        "networks.get_network": network_envelope(),
        "eeros.get_eeros": [],
        "devices.get_devices": [],
        "entitlements.get_features": {"features": []},
        "updates.get_updates": {},
        "reservations.get_reservations": [],
        "forwards.get_forwards": [],
        "security.get_fast_transition": {"fast_transition": False},
    }


def account_envelope(**overrides) -> dict:
    """A minimal /account body: one network, matching NETWORK_URL/NETWORK_ID."""
    data = {
        "log_id": "someone@example.com",
        "name": "Test Account",
        "networks": {"data": [{"url": NETWORK_URL}]},
    }
    data.update(overrides)
    return data


def config_flow_routes() -> dict:
    """SDK routes covering a config/options flow snapshot() call.

    snapshot() asks for devices and profiles (on top of what default_routes()
    already covers for a plain poll) and the login/verify steps need the
    account endpoint.
    """
    return {
        **default_routes(),
        "auth.login": True,
        "auth.verify": True,
        "devices.get_devices": [],
        "profiles.get_profiles": [],
        "account.get_account": account_envelope(),
    }


def entry_data(**overrides) -> dict:
    """A VERSION 3 config entry data dict for one network, nothing configured."""
    resources = {
        NETWORK_ID: {
            CONF_BACKUP_NETWORKS: [],
            CONF_EEROS: [],
            CONF_PROFILES: [],
            CONF_WIRED_CLIENTS: [],
            CONF_WIRED_CLIENTS_FILTER: CONF_FILTER_INCLUDE,
            CONF_WIRELESS_CLIENTS: [],
            CONF_WIRELESS_CLIENTS_FILTER: CONF_FILTER_INCLUDE,
        }
    }
    miscellaneous = {
        NETWORK_ID: {
            CONF_CONSIDER_HOME: 0,
            CONF_PREFIX_NETWORK_NAME: True,
            CONF_SUFFIX_CONNECTION_TYPE: True,
        }
    }
    data = {
        CONF_USER_TOKEN: "OLD-TOKEN",
        CONF_NETWORKS: [NETWORK_ID],
        CONF_RESOURCES: resources,
        CONF_ACTIVITY: {},
        CONF_MISCELLANEOUS: miscellaneous,
        CONF_SAVE_RESPONSES: False,
    }
    data.update(overrides)
    return data


@pytest.fixture
def sdk_factory(monkeypatch):
    """Patch EeroHub construction so it uses a FakeSDK instead of the real SDK.

    Returns a function called with the routes the test needs on top of
    default_routes(); it returns the FakeSDK so the test can inspect
    sdk.calls / mutate routes.
    """
    import custom_components.eero as eero_init
    from custom_components.eero.api import EeroHub as RealEeroHub

    created: list = []

    def make(routes: dict | None = None) -> FakeSDK:
        # A test's routes override the defaults rather than replace them, so a
        # new daily-tier read only needs a default here, not in every test.
        sdk = FakeSDK({**default_routes(), **(routes or {})})
        created.append(sdk)

        def patched_hub(**kwargs):
            kwargs["sdk"] = sdk
            return RealEeroHub(**kwargs)

        monkeypatch.setattr(eero_init, "EeroHub", patched_hub)
        return sdk

    return make


@pytest.fixture
def config_flow_sdk_factory(monkeypatch):
    """Like sdk_factory, but patches config_flow.EeroHub.

    config_flow.py imports EeroHub into its own module namespace, so a
    config/options/reauth/reconfigure flow test needs its own patch target
    rather than the one sdk_factory patches for __init__.py's setup/reload
    path. Routes default to config_flow_routes() (a snapshot() call), not
    default_routes() (a plain poll).
    """
    import custom_components.eero.config_flow as eero_config_flow
    from custom_components.eero.api import EeroHub as RealEeroHub

    created: list = []

    def make(routes: dict | None = None) -> FakeSDK:
        sdk = FakeSDK({**config_flow_routes(), **(routes or {})})
        created.append(sdk)

        def patched_hub(**kwargs):
            kwargs["sdk"] = sdk
            return RealEeroHub(**kwargs)

        # config_flow also calls the static EeroHub.network_ids on the class.
        patched_hub.network_ids = RealEeroHub.network_ids
        monkeypatch.setattr(eero_config_flow, "EeroHub", patched_hub)
        return sdk

    return make


@pytest.fixture
def all_controls(monkeypatch):
    """Create the held-back controls too, so their code stays tested."""
    monkeypatch.setattr("custom_components.eero.util.UNTESTED_CONTROLS", frozenset())
