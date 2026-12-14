---
title: Client device entities
description: Every entity the integration creates for a selected wired or wireless client device, the differences between the two kinds, the Blocked, Paused, and Allow Internet Backup switches, the profile and device type selects, the nickname text entity, and the activity sensor gates.
---

Each selected client device gets a device. The client's name is its nickname, or else its hostname, or else its MAC address. With the connection type suffix option on, the device name ends in `(Wired)` or `(Wireless)`, and with the network name prefix option on, the network name comes first. For the wireless client `Living Room TV` on the network `Home`, the device name is `Home Living Room TV (Wireless)`, and the device tracker is `device_tracker.home_living_room_tv_wireless`. For the wired client `Game Console`, the device tracker is `device_tracker.home_game_console_wired`.

A wired client has 24 entities at most, and a wireless client has 25. The wireless client adds Signal Strength. Activity sensors count toward both totals, but only when you select their metrics for clients. Which clients get entities depends on the client filter, which is set per network for wired and wireless clients separately. See [Entities overview](/reference/entities/overview/) for the gates and the tag legend.

## Wired and wireless differences

| Item | Wired client | Wireless client |
| --- | --- | --- |
| Device model | `Client (Wired)` | `Client (Wireless)` |
| Device name ending, with the suffix option on | `(Wired)` | `(Wireless)` |
| Device tracker attributes `band`, `channel`, `channel_width_rx` | Not created | Created when the eero reports them |
| Connected binary sensor attributes | None | `bandwidth_receive`, `bandwidth_transmit`, `channel`, `operating_band` while on |
| Signal Strength sensor | Not created | Created |
| Entity count at most | 24 | 25 |

## Device tracker

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Device name only | `device_tracker.home_game_console_wired` | while connected: `connected_to`, `connection_type`, `ip`, `mac`, `host_name`, `manufacturer`, `network_name`; wireless only: `band`, `channel`, `channel_width_rx` | fast | none | Source type `router`. Diagnostic. The state is `home` while the device is connected. `connected_to` is the eero the client is connected to. The consider home interval applies. |

## Binary sensors

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Connected | `binary_sensor.home_game_console_wired_connected` | Wireless only, while on: `bandwidth_receive`, `bandwidth_transmit`, `channel`, `operating_band` | fast | none | Device class `connectivity`. Diagnostic. `operating_band` is the frequency and its unit, such as `5 GHz`. If the eero reports no frequency, the value can read `None None`. |

## Sensors

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| IP Address | `sensor.home_game_console_wired_ip_address` | none | fast | none | The client's IP address as a string. Diagnostic. |
| Last Active | `sensor.home_game_console_wired_last_active` | none | fast | none | Device class `timestamp`. Diagnostic. |
| Download Rate | `sensor.home_game_console_wired_download_rate` | none | fast | none | Unit Mbit/s, device class `data_rate`, measurement. Reads 0 when the eero reports no usage. The value is live only while a network's WAN sensor is enabled and its burst is running. Diagnostic. |
| Upload Rate | `sensor.home_game_console_wired_upload_rate` | none | fast | none | Unit Mbit/s, device class `data_rate`, measurement. The same rules as Download Rate, for upload. Diagnostic. |
| Signal Strength | `sensor.home_living_room_tv_wireless_signal_strength` | none | fast | Wireless only | Unit dBm, device class `signal_strength`, measurement. The value comes from the eero's signal string, such as `-50 dBm`. It is `unknown` when the format is unexpected. Diagnostic. |

### Activity sensors

Each activity sensor exists only when you select its metric in the activity metrics step for clients. The clients option in that step appears only when at least one wired or wireless client is in the selected list. With the exclude filter and no clients selected, the option is hidden, even though every client gets entities. All of these sensors use the hourly tier and are diagnostic.

| Entity (wired example) | Entity ID | Metric key | Unit and class | Attributes | Tags and gates |
| --- | --- | --- | --- | --- | --- |
| Ad Blocks Day | `sensor.home_game_console_wired_ad_blocks_day` | `adblock_day` | `ads`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Ad Blocks Week | `sensor.home_game_console_wired_ad_blocks_week` | `adblock_week` | `ads`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Ad Blocks Month | `sensor.home_game_console_wired_ad_blocks_month` | `adblock_month` | `ads`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Threat Blocks Day | `sensor.home_game_console_wired_threat_blocks_day` | `blocked_day` | `threats`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Threat Blocks Week | `sensor.home_game_console_wired_threat_blocks_week` | `blocked_week` | `threats`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Threat Blocks Month | `sensor.home_game_console_wired_threat_blocks_month` | `blocked_month` | `threats`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Scans Day | `sensor.home_game_console_wired_scans_day` | `inspected_day` | `scans`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Scans Week | `sensor.home_game_console_wired_scans_week` | `inspected_week` | `scans`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Scans Month | `sensor.home_game_console_wired_scans_month` | `inspected_month` | `scans`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Data Usage Day | `sensor.home_game_console_wired_data_usage_day` | `data_usage_day` | bytes (`data_size`), total increasing | `download`, `upload` | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Data Usage Week | `sensor.home_game_console_wired_data_usage_week` | `data_usage_week` | bytes (`data_size`), total increasing | `download`, `upload` | Activity; no eero Plus |
| Data Usage Month | `sensor.home_game_console_wired_data_usage_month` | `data_usage_month` | bytes (`data_size`), total increasing | `download`, `upload` | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |

## Switches

| Entity | Entity ID | Attributes | Tier (read / after write) | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Paused | `switch.home_game_console_wired_paused` | none | fast / fast | <span class="api-tag api-tag--write">write</span> | Pauses the device's internet access. |
| Blocked | `switch.home_game_console_wired_blocked` | none | daily / fast and daily | <span class="api-tag api-tag--write">write</span> | Created only after the network's block list has been read once. That read happens only when client entities are configured. Adds or removes the device's MAC address from the network block list. Its icon changes between blocked and unblocked. |
| Allow Internet Backup | `switch.home_game_console_wired_allow_internet_backup` | none | fast / fast | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--plus">eero Plus</span> | On when the device is not denied secondary WAN access. Turning it on or off sets that access for the device. |

:::caution[Blocking removes the device]
Turning on **Blocked** removes the device from the network entirely. The device stays blocked until you turn the switch off. Turning on **Paused** stops the device's internet access. To do the same for a device that has no entities, use [`eero.block_device`](/reference/actions/#eeroblock_device) and [`eero.pause_device`](/reference/actions/#eeropause_device); to move any device into a profile, use [`eero.set_device_profile`](/reference/actions/#eeroset_device_profile).
:::

:::caution[Allow Internet Backup might restart the mesh]
**Allow Internet Backup** writes the device's secondary WAN access through eero-api's `set_device_secondary_wan_access()`. The [eero-api network settings guide](https://eero-api-docs.pages.dev/guides/network-settings/) lists that write as one that might restart every eero. Change it only when you need to, and not in a loop.
:::

## Select

| Entity | Entity ID | Options | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Profile | `select.home_game_console_wired_profile` | Every profile name on the network | fast | <span class="api-tag api-tag--write">write</span>; created only when at least one profile of the network is selected in the integration | Selecting a profile moves the device to it. There's no "no profile" option, because eero refuses taking a device out of every profile. The state is unknown while the device is in no profile. The integration refuses the change with an error when a profile's device list is unknown. |
| Device type | `select.home_game_console_wired_device_type` | Every device type that [`eero.set_device_type`](/reference/actions/#eeroset_device_type) accepts, plus the device's current type when it is not one of them | fast | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--disabled">disabled by default</span> | The type the eero app shows for the device, which sets its category and icon. Configuration entity. |

## Text

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Nickname | `text.home_game_console_wired_nickname` | none | fast | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--disabled">disabled by default</span> | The name the eero app shows for the device. Text mode, minimum length 1. Configuration entity. A new nickname also renames the Home Assistant device, unless you renamed the device in Home Assistant yourself; entity IDs don't change. See [`eero.set_device_nickname`](/reference/actions/#eeroset_device_nickname). |

## Removing a client device

A client device can be deleted from its device page in Home Assistant. Home Assistant allows the deletion only when the eero no longer reports the client as connected. The client is added back if it reconnects and the client filter allows it. See [Troubleshooting](/troubleshooting/#a-device-that-is-gone-stays-listed).
