"""Eero API."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable
from typing import Any

from eero.const import API_ENDPOINT

from .const import STATE_ACTIVE, STATE_TRIALING

# The SDK resolves a relative path against .../2.2, so a path the API itself
# returned ("/2.2/networks/1/...", "/2.3/...") has to be made absolute on the
# same host, or it would become ".../2.2/2.2/networks/1/...". The host has to
# match exactly: the SDK only attaches the session token to its own host.
API_HOST = API_ENDPOINT.rsplit("/2.2", 1)[0]


def api_url(path: str) -> str:
    """Return an absolute API URL for a path the API returned."""
    if path.startswith(("http://", "https://")):
        return path
    return f"{API_HOST}/{path.lstrip('/')}"


def sum_data_usage(resource: Any, key: str) -> int | None:
    """Return total bytes for a (download, upload) pair.

    Returns None when neither direction is reported: a period that has just
    rolled over has no series yet, and None + None is not a sum.
    """
    down, up = getattr(resource, key)
    if down is None and up is None:
        return None
    return (down or 0) + (up or 0)


def backup_access_point_ok(capable: bool | None, requirements: dict[str, Any] | None) -> bool:
    """Backup access point OK."""
    return bool(capable) and all(bool(value) for value in (requirements or {}).values())


def premium_ok(capable: bool | None, status: str | None) -> bool:
    """Premium OK."""
    return all(
        [
            capable,
            status in [STATE_ACTIVE, STATE_TRIALING],
        ]
    )


def dns_policies_enabled(network: dict[str, Any]) -> bool:
    """Whether the network's DNS-policy subsystem is switched on.

    ``premium_dns.dns_policies_enabled`` is the switch. It is not
    ``capabilities.<name>.capable``, which only says the feature is offered
    (eero-api 8.5.0 corrected docstrings that placed ``capable`` under
    ``premium_dns``).
    """
    premium_dns = network.get("premium_dns")
    return isinstance(premium_dns, dict) and premium_dns.get("dns_policies_enabled") is True


def premium_enabled(network: dict[str, Any], features: Any) -> bool:
    """Whether the network is entitled to eero Plus features.

    Decided from the entitlements read when there is one: an empty feature
    list means no subscription. When entitlements could not be read, fall
    back to the premium_status field on the network envelope.
    """
    if isinstance(features, dict) and isinstance(features.get("features"), list):
        return bool(features["features"])
    return premium_ok(
        capable=(network.get("capabilities") or {}).get("premium", {}).get("capable"),
        status=network.get("premium_status"),
    )


async def gather_in_order(*reads: Awaitable[Any]) -> list[Any]:
    """Await reads together; return their results in order.

    Every read runs to the end, as one after the other did, and the first
    failure in argument order is raised, not an ExceptionGroup, so callers
    keep catching the SDK's own exceptions.
    """
    results = await asyncio.gather(*reads, return_exceptions=True)
    for result in results:
        if isinstance(result, BaseException):
            raise result
    return results
