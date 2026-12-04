"""Privacy-preserving diagnostics for the Eero integration."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .const import (
    CONF_WIRED_CLIENTS_FILTER,
    CONF_WIRELESS_CLIENTS_FILTER,
    DEFAULT_WIRED_CLIENTS_FILTER,
    DEFAULT_WIRELESS_CLIENTS_FILTER,
    TIER_BURST,
    TIER_FAST,
)
from .coordinator import EeroConfigEntry, EeroRuntime


def _network_summaries(runtime: EeroRuntime) -> dict[str, Any]:
    """Summarize configured networks by position, including unreported ones."""
    reported = runtime.account.network_by_id
    now = dt_util.utcnow()
    summaries: dict[str, Any] = {}
    for network_id, slot in runtime.network_slots.items():
        config = runtime.update_config.get(network_id)
        network = reported.get(network_id)
        reading = (runtime.burst.data or {}).get(network_id)
        resources = runtime.resources.get(network_id) or {}
        nodes = network.eeros if network is not None else []
        ports = [port for node in nodes for port in node.ports]
        summaries[f"network_{slot}"] = {
            "reported": network is not None,
            "requested": {
                "clients": bool(config and config.get_devices),
                "profiles": len(config.profiles) if config else 0,
                "nodes": len(config.eeros) if config else 0,
                "activity_metrics": sum(map(len, config.activity.values())) if config else 0,
                "backup_access_points": bool(config and config.get_backup_access_points),
                "port_status": bool(config and config.get_connections),
                "wired_clients_filter": resources.get(
                    CONF_WIRED_CLIENTS_FILTER, DEFAULT_WIRED_CLIENTS_FILTER
                ),
                "wireless_clients_filter": resources.get(
                    CONF_WIRELESS_CLIENTS_FILTER, DEFAULT_WIRELESS_CLIENTS_FILTER
                ),
            },
            "nodes": len(nodes) if network else None,
            "clients": len(network.clients) if network else None,
            "guest_clients": network.connected_guest_clients_count if network else None,
            "reservations": network.reservation_count if network else None,
            "port_forwards": network.forward_count if network else None,
            "ports": len(ports) if network else None,
            "ports_with_string_status": sum(
                isinstance(port.get("connection_status"), str) for port in ports
            ),
            "ports_with_object_status": sum(
                isinstance(port.get("connection_status"), dict) for port in ports
            ),
            "ports_with_negotiated_speed": sum(bool(port.get("negotiated_speed")) for port in ports),
            "wan": {
                "refused": network_id in runtime.burst.refused,
                "reading": {
                    "age_seconds": max(0, int((now - reading.taken_at).total_seconds())),
                    "down_mbps": reading.total.down,
                    "up_mbps": reading.total.up,
                    "devices": reading.total.devices,
                } if reading is not None else None,
            },
        }
    return summaries


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, config_entry: EeroConfigEntry
) -> dict[str, Any]:
    """Export operational settings and health without copying user or provider data."""
    settings: dict[str, Any] | None = None
    networks: dict[str, Any] = {}
    tiers: dict[str, Any] = {}
    if config_entry.state is ConfigEntryState.LOADED:
        runtime = config_entry.runtime_data
        settings = {
            "scan_interval_seconds": runtime.coordinator(TIER_FAST).base_interval.total_seconds(),
            "request_timeout_seconds": runtime.hub.request_timeout,
        }
        networks = _network_summaries(runtime)
        for tier, coordinator in runtime.coordinators.items():
            tiers[tier] = {
                "last_update_success": coordinator.last_update_success,
                "update_interval": coordinator.update_interval.total_seconds()
                if coordinator.update_interval
                else None,
            }
        tiers[TIER_BURST] = {"last_update_success": runtime.burst.last_update_success}
    return {
        "entry": {
            "version": config_entry.version,
            "minor_version": config_entry.minor_version,
            "state": config_entry.state.value,
        },
        "settings": settings,
        "tiers": tiers,
        "networks": networks,
    }
