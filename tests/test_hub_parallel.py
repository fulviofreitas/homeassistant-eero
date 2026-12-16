"""Reads run in parallel, never more than MAX_PARALLEL_REQUESTS at once."""

from __future__ import annotations

import asyncio
from typing import Any

import pytest

from helpers import FakeDomain, FakeSDK, build_hub, eero_api

NETWORK_ID = "1234567"
NETWORK_URL = f"/2.2/networks/{NETWORK_ID}"


class SlowSDK(FakeSDK):
    """A FakeSDK whose every call takes a while and counts how many overlap."""

    def __init__(self, routes: dict[str, Any], delay: float = 0.01) -> None:
        super().__init__(routes)
        self.delay = delay
        self.in_flight = 0
        self.most_in_flight = 0

    def __getattr__(self, name: str) -> Any:
        domain = FakeDomain(self, name)
        sdk = self

        class Slow:
            def __getattr__(self, method: str) -> Any:
                call = getattr(domain, method)

                async def slow(*args: Any, **kwargs: Any) -> Any:
                    sdk.in_flight += 1
                    sdk.most_in_flight = max(sdk.most_in_flight, sdk.in_flight)
                    try:
                        await asyncio.sleep(sdk.delay)
                        return await call(*args, **kwargs)
                    finally:
                        sdk.in_flight -= 1

                return slow

        return Slow()


def daily_routes() -> dict[str, Any]:
    return {
        "blacklist.get_blacklist": [],
        "schedule.get_schedules": [],
        "reservations.get_reservations": [],
        "forwards.get_forwards": [],
        "security.get_fast_transition": {"fast_transition": False},
        "eeros.get_connections": {},
        "entitlements.get_features": {"features": []},
        "updates.get_updates": {},
    }


async def test_daily_reads_overlap_up_to_the_cap() -> None:
    """Eight profiles and eight eeros: reads overlap, at most the cap at once."""
    sdk = SlowSDK(daily_routes())
    hub = build_hub(sdk=sdk)
    profiles = [f"p{index}" for index in range(8)]
    eeros = [f"e{index}" for index in range(8)]
    config = eero_api.EeroUpdateConfig(
        profiles=profiles,
        eeros=eeros,
        get_blacklist=True,
        get_schedules=True,
        get_connections=True,
    )

    payload = await hub.fetch_daily(NETWORK_ID, {"url": NETWORK_URL}, config)

    cap = eero_api.const.MAX_PARALLEL_REQUESTS
    assert sdk.most_in_flight == cap
    assert set(payload["schedules"]) == set(profiles)
    assert set(payload["connections"]) == set(eeros)
    assert payload["blacklist"] == []


async def test_a_parallel_read_failure_is_raised_as_itself() -> None:
    """The first failure in order is raised, not an ExceptionGroup."""
    routes = daily_routes()
    routes["forwards.get_forwards"] = eero_api.EeroTimeoutException("slow")
    routes["entitlements.get_features"] = eero_api.EeroException("second")
    hub = build_hub(sdk=FakeSDK(routes))
    config = eero_api.EeroUpdateConfig(get_blacklist=True)

    with pytest.raises(eero_api.EeroTimeoutException):
        await hub.fetch_daily(NETWORK_ID, {"url": NETWORK_URL}, config)


async def test_gather_in_order_runs_every_read_to_the_end() -> None:
    finished: list[str] = []

    async def read(name: str, error: Exception | None = None) -> str:
        await asyncio.sleep(0)
        finished.append(name)
        if error is not None:
            raise error
        return name

    with pytest.raises(KeyError):
        await eero_api.util.gather_in_order(
            read("a"), read("b", KeyError("b")), read("c", ValueError("c"))
        )
    assert sorted(finished) == ["a", "b", "c"]
    assert await eero_api.util.gather_in_order(read("x"), read("y")) == ["x", "y"]
