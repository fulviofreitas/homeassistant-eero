---
title: Diagnostics
description: The exact structure of the eero integration's diagnostics download, every field it summarizes and every item it leaves out, how to download it, what Home Assistant adds to it, and what to review before you share it.
---

The integration provides a diagnostics download for each config entry. It summarizes the entry's health, its polling state, and counts for each network. It is meant for bug reports, and it leaves out your login, names, IDs, addresses, and raw API responses. For the general diagnostics feature, see the [Home Assistant diagnostics documentation](https://www.home-assistant.io/integrations/diagnostics/).

## Download the diagnostics

1. In Home Assistant, go to **Settings** > **Devices & services**, and select **eero**.
2. Open the menu (three dots) of the entry, and select **Download diagnostics**.

Home Assistant names the file with the config entry's local ID. The file is a JSON document.

## What the integration includes

The integration builds the download from counts, booleans, and numbers that it reads at runtime. It does not copy the config entry's data or options, the API responses, or any tokens. The structure is below. The values are illustrative, and the types are the part that matters.

```json
{
  "entry": {"version": 3, "minor_version": 0, "state": "loaded"},
  "settings": {"scan_interval_seconds": 300.0, "request_timeout_seconds": 30.0},
  "tiers": {
    "fast": {"last_update_success": true, "update_interval": 300.0},
    "hourly": {"last_update_success": true, "update_interval": 3600.0},
    "daily": {"last_update_success": true, "update_interval": 86400.0},
    "burst": {"last_update_success": true}
  },
  "networks": {
    "network_1": {
      "reported": true,
      "requested": {
        "clients": true,
        "profiles": 1,
        "nodes": 2,
        "activity_metrics": 0,
        "backup_access_points": false,
        "port_status": true,
        "wired_clients_filter": "include",
        "wireless_clients_filter": "exclude"
      },
      "nodes": 2,
      "clients": 12,
      "guest_clients": 0,
      "reservations": 1,
      "port_forwards": 0,
      "ports": 4,
      "ports_with_string_status": 4,
      "ports_with_object_status": 0,
      "ports_with_negotiated_speed": 4,
      "wan": {
        "refused": false,
        "reading": {"age_seconds": 20, "down_mbps": 12.5, "up_mbps": 3.1, "devices": 9}
      }
    }
  }
}
```

### Top-level sections

| Section | Contents | Empty when |
| --- | --- | --- |
| `entry` | The config entry's data version (`version`), its minor version (`minor_version`), and its state (`state`), such as `loaded`. | Never |
| `settings` | The fast tier's base interval (`scan_interval_seconds`) and the request timeout (`request_timeout_seconds`), in seconds. | `null` when the entry is not loaded |
| `tiers` | For the `fast`, `hourly`, and `daily` tiers, whether the last poll succeeded (`last_update_success`) and the current interval in seconds (`update_interval`, or `null`). For `burst`, only `last_update_success`. | `{}` when the entry is not loaded |
| `networks` | One object for each configured network, keyed `network_1`, `network_2`, and so on, in the order the config entry lists them. | `{}` when the entry is not loaded |

### Fields for each network

| Field | Type | Meaning |
| --- | --- | --- |
| `reported` | Boolean | Whether the eero API returns this network now. A configured network that the API does not report has `reported: false` and `null` counts. |
| `requested.clients` | Boolean | Whether the device list is requested. |
| `requested.profiles` | Integer | The number of configured profiles. |
| `requested.nodes` | Integer | The number of configured eeros. |
| `requested.activity_metrics` | Integer | The total number of selected activity metrics. |
| `requested.backup_access_points` | Boolean | Whether the backup access point read is requested. |
| `requested.port_status` | Boolean | Whether the eero port connections are requested. |
| `requested.wired_clients_filter` | `include` or `exclude` | The wired client filter behavior. |
| `requested.wireless_clients_filter` | `include` or `exclude` | The wireless client filter behavior. |
| `nodes` | Integer or `null` | The number of eeros the API reports. |
| `clients` | Integer or `null` | The number of clients the API reports. |
| `guest_clients` | Integer or `null` | The number of connected guest clients. |
| `reservations` | Integer or `null` | The number of DHCP reservations. |
| `port_forwards` | Integer or `null` | The number of port forwards. |
| `ports` | Integer or `null` | The number of ports across all eeros. |
| `ports_with_string_status` | Integer | The number of ports whose connection status arrived as a string. |
| `ports_with_object_status` | Integer | The number of ports whose connection status arrived as an object. |
| `ports_with_negotiated_speed` | Integer | The number of ports that report a negotiated speed. |
| `wan.refused` | Boolean | Whether the network refused the live usage burst. |
| `wan.reading` | Object or `null` | The latest WAN reading: its age in seconds (`age_seconds`), the download and upload in Mbit/s (`down_mbps`, `up_mbps`, each possibly `null`), and the number of devices summed (`devices`). |

## What the integration leaves out

The integration does not include any of the following:

- Your login (email address or phone number), your account name, or the user token.
- Network, eero, profile, or client names. The networks appear only as `network_1` and so on.
- Network, eero, profile, or client IDs.
- IP addresses and MAC addresses.
- Raw API responses.
- The entry's options, and the choices you made in the setup flow beyond the two numbers in `settings` and the counts and client filter behaviors under `requested`.

The integration also keeps the Repairs issue IDs free of network IDs. Its issues use the network's number instead.

## What Home Assistant adds

Home Assistant adds its own data to the download, outside the integration's sections. That data includes system information, and the Repairs records for the entry under `issues`. The integration does not set those keys.

A Repairs record can contain the network's name in its translation placeholders. The record's text is the issue's title and description. Check it before you share the file.

## Review before you share

Review the whole file before you attach it to a bug report or post it anywhere. The integration's sections contain no names or addresses, but the `issues` section added by Home Assistant can contain a network name.

To attach the diagnostics to a bug report, follow [Diagnostics for bug reports](/guides/bug-reports/).

## Saved API responses are different

The **Save redacted server responses to .storage/eero_responses** option writes raw API responses to `config/.storage/eero_responses/`. That is separate from the diagnostics download. The integration redacts only the values under these keys: `active_operational_dataset`, `commissioning_credential`, `master_key`, `password`, `psk`, and `user_token`. The saved files still contain MAC and IP addresses, device names, email addresses, and network names. Treat them as private, and turn the option off when you no longer need it.
