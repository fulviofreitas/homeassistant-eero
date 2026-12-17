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

    def __init__(
        self,
        routes: dict[str, Any],
        delay: float = 0.01,
        delays: dict[str, float] | None = None,
    ) -> None:
        super().__init__(routes)
        self.delay = delay
        # Per "<domain>.<method>", overriding delay.
        self.delays = delays or {}
        self.in_flight = 0
        self.most_in_flight = 0

    def __getattr__(self, name: str) -> Any:
        domain = FakeDomain(self, name)
        sdk = self

        class Slow:
            def __getattr__(self, method: str) -> Any:
                call = getattr(domain, method)
                delay = sdk.delays.get(f"{name}.{method}", sdk.delay)

                async def slow(*args: Any, **kwargs: Any) -> Any:
                    sdk.in_flight += 1
                    sdk.most_in_flight = max(sdk.most_in_flight, sdk.in_flight)
                    try:
                        await asyncio.sleep(delay)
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


async def test_gather_in_order_cancels_the_rest_after_a_failure() -> None:
    """The first failure stops the other reads, as a sequence would have."""
    finished: list[str] = []
    cancelled: list[str] = []

    async def read(name: str, delay: float, error: Exception | None = None) -> str:
        try:
            await asyncio.sleep(delay)
        except asyncio.CancelledError:
            cancelled.append(name)
            raise
        finished.append(name)
        if error is not None:
            raise error
        return name

    with pytest.raises(KeyError):
        await eero_api.util.gather_in_order(
            read("a", 0), read("b", 0, KeyError("b")), read("c", 10)
        )
    assert finished == ["a", "b"]
    assert cancelled == ["c"]
    assert await eero_api.util.gather_in_order(read("x", 0), read("y", 0)) == ["x", "y"]
    assert await eero_api.util.gather_in_order() == []


async def test_gather_in_order_raises_the_first_failure_in_order() -> None:
    """Reads that fail together raise the first in argument order."""

    async def fail(error: Exception) -> None:
        raise error

    with pytest.raises(ValueError):
        await eero_api.util.gather_in_order(fail(ValueError("1")), fail(KeyError("2")))


@pytest.mark.parametrize(
    "error",
    [
        eero_api.EeroAuthenticationException("expired"),
        eero_api.EeroRateLimitException("slow down"),
    ],
)
async def test_a_failure_stops_the_poll_reads(error: Exception) -> None:
    """An expired session or a 429 doesn't send the rest of a poll's reads."""
    routes = daily_routes()
    routes["blacklist.get_blacklist"] = error
    sdk = SlowSDK(routes)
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

    with pytest.raises(type(error)):
        await hub.fetch_daily(NETWORK_ID, {"url": NETWORK_URL}, config)
    # The reads already out finish or are cancelled; the queued ones never go.
    sent = [call for call in sdk.calls if call[0] != "auth"]
    assert len(sent) <= eero_api.const.MAX_PARALLEL_REQUESTS


async def test_a_nested_failure_stops_the_queued_reads_of_other_groups() -> None:
    """A slot freed by a failure in one group isn't used by another group.

    The failure reaches the outer gather only after the inner one has
    cancelled its own reads. Reads of the failing group that finish with the
    failure free their slots before then, and the other group's queued reads
    (instant here) would take them and go out.
    """
    sdk = SlowSDK(
        {
            "blacklist.get_blacklist": eero_api.EeroRateLimitException("slow down"),
            "schedule.get_schedules": [],
            "eeros.get_connections": {},
        },
        delays={"eeros.get_connections": 0},
    )
    hub = build_hub(sdk=sdk)
    gather = eero_api.util.gather_in_order

    async def failing_group() -> list[Any]:
        return await gather(
            hub.call(sdk.blacklist.get_blacklist(NETWORK_ID), name="blacklist"),
            *(hub.call(sdk.schedule.get_schedules(NETWORK_ID, f"p{i}"), name="p") for i in range(3)),
        )

    async def other_group() -> list[Any]:
        return await gather(
            *(hub.call(sdk.eeros.get_connections(f"e{i}"), name="e") for i in range(8))
        )

    with pytest.raises(eero_api.EeroRateLimitException):
        await gather(failing_group(), other_group())
    assert len(sdk.calls) <= eero_api.const.MAX_PARALLEL_REQUESTS


async def test_an_isolated_failure_does_not_stop_the_poll() -> None:
    """A group the caller catches and skips leaves the rest of the poll going."""
    sdk = SlowSDK(
        {
            "backup.get_backup_internet": eero_api.EeroTimeoutException("slow"),
            "schedule.get_schedules": [],
        }
    )
    hub = build_hub(sdk=sdk)
    gather = eero_api.util.gather_in_order

    async def skipped_backup() -> str:
        try:
            await gather(
                hub.call(sdk.backup.get_backup_internet(NETWORK_ID), name="backup"),
                isolated=True,
            )
        except eero_api.EeroTimeoutException:
            return "skipped"
        return "read"

    async def later_reads() -> list[Any]:
        await asyncio.sleep(sdk.delay * 3)  # starts after the backup failed
        return await gather(
            *(hub.call(sdk.schedule.get_schedules(NETWORK_ID, f"p{i}"), name="p") for i in range(6))
        )

    backup, schedules = await gather(skipped_backup(), later_reads())
    assert backup == "skipped"
    assert schedules == [[]] * 6


async def test_a_write_does_not_wait_behind_a_poll() -> None:
    """A write goes out at once while a poll holds every slot."""
    sdk = SlowSDK({**daily_routes(), "devices.pause_device": {}}, delay=0.05)
    hub = build_hub(sdk=sdk)
    config = eero_api.EeroUpdateConfig(
        profiles=[f"p{index}" for index in range(8)],
        get_schedules=True,
    )
    poll = asyncio.ensure_future(hub.fetch_daily(NETWORK_ID, {"url": NETWORK_URL}, config))
    await asyncio.sleep(0.01)
    assert sdk.in_flight == eero_api.const.MAX_PARALLEL_REQUESTS

    started = asyncio.get_running_loop().time()
    await hub.call(sdk.devices.pause_device("net", "mac", True), name="pause")
    assert asyncio.get_running_loop().time() - started < 0.09
    assert sdk.most_in_flight == eero_api.const.MAX_PARALLEL_REQUESTS + 1
    await poll
