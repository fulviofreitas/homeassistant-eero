"""The Home Assistant test harness, from whichever package is installed.

Home Assistant publishes its own test package, pytest-homeassistant, from
2026.11.0; pytest-homeassistant-custom-component stopped at 2026.10.4. CI
tests versions on both sides of that line (the minimum in hacs.json is older
than 2026.11), so the tests import the helpers from here. Once the minimum
reaches 2026.11, import from pytest_homeassistant directly and drop this.
"""

from __future__ import annotations

try:
    from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed
except ImportError:  # Home Assistant 2026.10 and older
    from pytest_homeassistant_custom_component.common import (
        MockConfigEntry,
        async_fire_time_changed,
    )

__all__ = ["MockConfigEntry", "async_fire_time_changed"]
