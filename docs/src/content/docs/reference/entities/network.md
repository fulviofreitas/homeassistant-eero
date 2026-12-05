---
title: Network entities
description: Every entity the integration creates for a selected eero network, with its English name, entity ID pattern, attributes, unit, tier, eero Plus and activity gates, write behavior, and mesh restart notes.
---

The network device is named after the network, for example `Home`. It has at most 52 entities. Each entity ID is built as `<platform>.home_<entity name>`, so the Guest Network switch is `switch.home_guest_network` and the Connected Clients sensor is `sensor.home_connected_clients`. The naming pattern and its options are described in [Entities overview](/reference/entities/overview/).

This page restates the rules that apply to the network device:

- **Gates.** An entity is created only when its gate is met. The gates are eero Plus, an activity metric you selected in the activity metrics step, the eero API reporting a value, and bridge mode, which hides the WAN sensors.
- **Tags.** <span class="api-tag api-tag--write">write</span> marks an entity that changes the network. <span class="api-tag api-tag--reboot">restarts mesh</span> marks a write that restarts every eero. <span class="api-tag api-tag--disabled">disabled by default</span> marks an entity that is created disabled. <span class="api-tag api-tag--plus">eero Plus</span> marks an entity that needs an eero Plus subscription.
- **Tiers.** The fast tier is the polling interval, by default 300 seconds. The hourly tier reads activity metrics. The daily tier reads reservations, port forwards, Thread, and firmware. The burst tier runs every 60 seconds only while a WAN sensor is enabled. See [Entities overview](/reference/entities/overview/#polling-tiers).

Buttons, selects, switches, and text entities have the `config` category. Binary sensors, the event entity, and sensors have the `diagnostic` category. The WAN sensors have no category.

## Binary sensors

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Unread notifications | `binary_sensor.home_unread_notifications` | none | hourly | Activity metric `notifications_has_unread`; no eero Plus | Diagnostic. Shows `unknown` until the first hourly read. |

## Buttons

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Reboot | `button.home_reboot` | none | fast | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--reboot">restarts mesh</span> | Restart device class. Reboots every eero on the network. The integration does not request a refresh after you press it. |
| Run Speed Test | `button.home_run_speed_test` | none | fast | <span class="api-tag api-tag--write">write</span> | Starts a speed test. The result appears in Download Speed and Upload Speed on a later poll. The integration does not request a refresh. |
| Run Internet Backup Test | `button.home_run_internet_backup_test` | none | fast | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--plus">eero Plus</span> | Checks the backup internet connection. Created at setup only, so reload the integration after you gain eero Plus. The integration does not request a refresh. |

:::caution[Restarts the mesh]
Pressing **Reboot** reboots every eero on the network by design. Devices lose their connection while the eeros restart.
:::

## Event

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| App events | `event.home_app_events` | `event_type`, `event_types`, and the event's data | hourly | Activity metric `app_events`; no eero Plus | Diagnostic. Fires `app_event`. The data fields come from the eero app's activity feed. See [Events](/reference/events/). |

## Selects

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| MLO mode | `select.home_mlo_mode` | none | fast | <span class="api-tag api-tag--write">write</span> | Options `disabled`, `single`, and `multi`. Created only when the network reports MLO mode capability and a valid mode. The write does not refresh the tier. |
| Preferred Update Time | `select.home_preferred_update_time` | none | fast | <span class="api-tag api-tag--write">write</span> | The hour in which eero installs firmware updates. Options are 24 one-hour windows, listed below. Writes `updates.set_preferred_update_hour` and refreshes the fast tier. |

:::caution[Might restart the mesh]
The MLO mode write might restart every eero. The code comment says it is unconfirmed and that it may reboot every eero, as the DNS write does. The MLO response format also hasn't been verified on live hardware. Change it only when a restart is acceptable.
:::

<details>
<summary>Preferred Update Time option values</summary>

| Value | Label |
| --- | --- |
| `12am_1am` | 12 AM - 1 AM |
| `1am_2am` | 1 AM - 2 AM |
| `2am_3am` | 2 AM - 3 AM |
| `3am_4am` | 3 AM - 4 AM |
| `4am_5am` | 4 AM - 5 AM |
| `5am_6am` | 5 AM - 6 AM |
| `6am_7am` | 6 AM - 7 AM |
| `7am_8am` | 7 AM - 8 AM |
| `8am_9am` | 8 AM - 9 AM |
| `9am_10am` | 9 AM - 10 AM |
| `10am_11am` | 10 AM - 11 AM |
| `11am_12pm` | 11 AM - 12 PM |
| `12pm_1pm` | 12 PM - 1 PM |
| `1pm_2pm` | 1 PM - 2 PM |
| `2pm_3pm` | 2 PM - 3 PM |
| `3pm_4pm` | 3 PM - 4 PM |
| `4pm_5pm` | 4 PM - 5 PM |
| `5pm_6pm` | 5 PM - 6 PM |
| `6pm_7pm` | 6 PM - 7 PM |
| `7pm_8pm` | 7 PM - 8 PM |
| `8pm_9pm` | 8 PM - 9 PM |
| `9pm_10pm` | 9 PM - 10 PM |
| `10pm_11pm` | 10 PM - 11 PM |
| `11pm_12am` | 11 PM - 12 AM |

</details>

## Sensors

The sensors below are always created when their gate is met, regardless of the activity metrics you selected.

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Ad Blocking Status | `sensor.home_ad_blocking_status` | none | fast | eero Plus | Enum sensor with values `disabled`, `network`, and `profile`. Shows `network` when network-wide ad blocking is on and no profile list exists, `profile` when a profile list exists, and `disabled` otherwise. Diagnostic. |
| Connected Clients | `sensor.home_connected_clients` | `computers_personal`, `entertainment`, `home`, `other` | fast | none | Unit `clients`, measurement. Counts connected clients. The attributes count them by category. Diagnostic. |
| Connected Guest Clients | `sensor.home_connected_guest_clients` | `computers_personal`, `entertainment`, `home`, `other` | fast | none | Unit `clients`, measurement. Counts connected guest clients by category. Diagnostic. |
| Public IP | `sensor.home_public_ip` | none | fast | none | The network's public IP address. Diagnostic. |
| Gateway IP | `sensor.home_gateway_ip` | `mac_address`, `name` | fast | none | The IP address of the gateway eero. The attributes give its MAC address and name. Diagnostic. |
| WAN Router IP | `sensor.home_wan_router_ip` | `subnet_mask` | fast | none | The upstream router's IP address. Diagnostic. |
| Status | `sensor.home_status` | none | fast | none | The network's raw status string from the eero API. Diagnostic. |
| DNS mode | `sensor.home_dns_mode` | none | fast | none | Enum sensor with values `custom` and `automatic`. Reads the fast tier, so after `eero.set_custom_dns` it updates on the next fast poll. Diagnostic. |
| Download Speed | `sensor.home_download_speed` | `last_updated` | fast | none | Result of the last speed test. Device class `data_rate`, measurement. The unit comes from the API: `Kbps`, `Mbps`, and `Gbps` map to the matching Home Assistant units. Other values appear as the raw string. Diagnostic. |
| Upload Speed | `sensor.home_upload_speed` | `last_updated` | fast | none | Result of the last upload test. Same unit and class as Download Speed. Diagnostic. |
| Reservations | `sensor.home_reservations` | `reservations`, `reservation_list` | daily | none | Unit `reservations`, measurement. The `reservations` attribute maps each reservation ID to its description and is labeled Reservation IDs. The `reservation_list` attribute lists every reservation in full, each with `id`, `ip`, `mac`, `description`, and `public_static_ip`, and is labeled Reservations. It holds IP and MAC addresses, so it is not written to the recorder's history. Diagnostic. Use the IDs with `eero.update_reservation` and `eero.delete_reservation`. |
| Port forwards | `sensor.home_port_forwards` | `forwards`, `forward_list` | daily | none | Unit `forwards`, measurement. The `forwards` attribute maps each forward ID to its description and is labeled Port forward IDs. The `forward_list` attribute lists every forward in full, each with `id`, `ip`, `client_port`, `gateway_port`, `protocol`, `description`, and `enabled`, and is labeled Port forwards. It is not written to the recorder's history. Diagnostic. Use the IDs with `eero.update_port_forward` and `eero.delete_port_forward`. |
| WAN download | `sensor.home_wan_download` | `next_burst`, `devices` | burst | <span class="api-tag api-tag--disabled">disabled by default</span> | Unit Mbit/s, device class `data_rate`, measurement, display precision 2. The value is the sum of the live usage of connected devices. Unavailable when no reading is less than 90 seconds old. Unknown when a connected device reported no usable usage. Not created in bridge mode. Two extra requests a minute, while enabled. |
| WAN upload | `sensor.home_wan_upload` | `next_burst`, `devices` | burst | <span class="api-tag api-tag--disabled">disabled by default</span> | The same as WAN download, for upload. |

:::note[WAN sensors]
Enable WAN download and WAN upload to start the live usage burst. The burst costs two requests a minute on the network, and it stops when both sensors are disabled. A network that refuses the burst raises a Repairs issue, and the sensors stay unavailable until the integration is reloaded.
:::

## Activity sensors

Each activity sensor exists only when you select its metric in the activity metrics step for the network. All of them use the hourly tier. Data usage sensors have a state equal to the download plus the upload bytes, and the download and upload appear as attributes. Ad Blocks, Threat Blocks, Scans, and the data usage sensors for day and month need eero Plus, which the activity step shows only on a Plus network. Data Usage Week does not need eero Plus.

| Entity | Entity ID | Metric key | Unit and class | Attributes | Tags and gates |
| --- | --- | --- | --- | --- | --- |
| Ad Blocks Day | `sensor.home_ad_blocks_day` | `adblock_day` | `ads`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Ad Blocks Week | `sensor.home_ad_blocks_week` | `adblock_week` | `ads`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Ad Blocks Month | `sensor.home_ad_blocks_month` | `adblock_month` | `ads`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Threat Blocks Day | `sensor.home_threat_blocks_day` | `blocked_day` | `threats`, total increasing | `botnet`, `domains`, `malware`, `parked`, `phishing`, `spyware` | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Threat Blocks Week | `sensor.home_threat_blocks_week` | `blocked_week` | `threats`, total increasing | `botnet`, `domains`, `malware`, `parked`, `phishing`, `spyware` | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Threat Blocks Month | `sensor.home_threat_blocks_month` | `blocked_month` | `threats`, total increasing | `botnet`, `domains`, `malware`, `parked`, `phishing`, `spyware` | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Scans Day | `sensor.home_scans_day` | `inspected_day` | `scans`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Scans Week | `sensor.home_scans_week` | `inspected_week` | `scans`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Scans Month | `sensor.home_scans_month` | `inspected_month` | `scans`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Data Usage Day | `sensor.home_data_usage_day` | `data_usage_day` | bytes (`data_size`), total increasing | `download`, `upload` | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Data Usage Week | `sensor.home_data_usage_week` | `data_usage_week` | bytes (`data_size`), total increasing | `download`, `upload` | Activity; no eero Plus |
| Data Usage Month | `sensor.home_data_usage_month` | `data_usage_month` | bytes (`data_size`), total increasing | `download`, `upload` | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Unprofiled data usage | `sensor.home_unprofiled_data_usage` | `unprofiled_data_usage_day` | bytes (`data_size`), total, reset at the start of the day in the network's time zone | none | Activity; no eero Plus |
| Eeros data usage summary | `sensor.home_eeros_data_usage_summary` | `eeros_data_usage_summary_day` | bytes (`data_size`), total, reset at the start of the day | none | Activity; no eero Plus |

All activity sensors are diagnostic. The unprofiled data usage and eeros data usage summary sensors exist on the network device only. The eero API formats for these two sensors haven't been verified on live hardware, so they might show unknown values or be missing on some networks.

## Switches

| Entity | Entity ID | Attributes | Tier (read / after write) | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Guest Network | `switch.home_guest_network` | `guest_network_name`, `connected_guest_clients` (while on) | fast / fast | <span class="api-tag api-tag--write">write</span> | Turns the guest network on or off. |
| Band Steering | `switch.home_band_steering` | none | fast / fast | <span class="api-tag api-tag--write">write</span> | Uses the network settings write. See the note below. |
| Smart Queue Management | `switch.home_smart_queue_management` | none | fast / fast | <span class="api-tag api-tag--write">write</span> | Sends `{"sqm": true}` or `{"sqm": false}`. The eero API verified that the write applies. Its test saw no restart. No restart has been confirmed for this write. |
| UPnP | `switch.home_upnp` | none | fast / fast | <span class="api-tag api-tag--write">write</span> | Uses the network settings write. See the note below. |
| WPA3 | `switch.home_wpa3` | none | fast / fast | <span class="api-tag api-tag--write">write</span> | Uses the network settings write. See the note below. |
| IPv6 Enabled | `switch.home_ipv6_enabled` | none | fast / none | <span class="api-tag api-tag--write">write</span> | Sets the IPv6 upstream setting only, not the downstream. The integration does not refresh after a write, so the state updates on the next fast poll. Uses the network settings write. |
| Local DNS Caching | `switch.home_local_dns_caching` | none | fast / none | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--reboot">restarts mesh</span> | A DNS write. Every eero reboots a few minutes after the change. The integration does not refresh after a write. See the caution below the table. |
| 5 GHz Band Paused | `switch.home_5_ghz_band_paused` | `expiration` (while on) | fast / fast | <span class="api-tag api-tag--write">write</span> | Pauses the 5 GHz band. |
| Power saving | `switch.home_power_saving` | none | fast / fast | <span class="api-tag api-tag--write">write</span> | Created only when the network reports the `power_saving` value. The code comment calls the write unconfirmed and says it might reboot every eero. |
| 802.11r fast transition | `switch.home_802_11r_fast_transition` | none | daily / daily | <span class="api-tag api-tag--write">write</span> | Created only when the daily read returns a value. The code comment calls the write unconfirmed and says it might reboot every eero. |
| Thread Enabled | `switch.home_thread_enabled` | `thread_network_name`, `channel`, `pan_id`, `extended_pan_id` (while on) | daily / daily | <span class="api-tag api-tag--write">write</span> | Enables or disables the Thread network. The integration never exposes Thread keys or credentials. Its state is `unknown` when the network has no Thread data. This is inferred from the code and not confirmed on a live network. |
| Ad Blocking | `switch.home_ad_blocking` | none | fast / fast | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--plus">eero Plus</span> | Network-wide ad blocking. |
| Advanced Security | `switch.home_advanced_security` | none | fast / fast | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--plus">eero Plus</span> | Blocks malware. |
| Dynamic DNS | `switch.home_dynamic_dns` | `domain` | fast / fast | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--plus">eero Plus</span> | Enables or disables eero's dynamic DNS. The `domain` attribute appears while the switch is on. |
| Backup Internet Enabled | `switch.home_backup_internet_enabled` | none | fast, and listens to daily / fast and daily | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--plus">eero Plus</span> | Turns backup internet on or off. The eero API has not confirmed this write on a live network. |

:::caution[Restarts the mesh]
Local DNS Caching is a DNS write. Every eero on the network reboots a few minutes after the change, and devices can lose their connection while that happens.
:::

:::caution[Might restart the mesh]
Band Steering, UPnP, WPA3, IPv6 Enabled, Power saving, and 802.11r fast transition use write paths that might restart every eero. The eero API's network settings guide confirms a restart for DHCP settings writes, but not for these switches. Change them only when a restart is acceptable.
:::

## Text

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Guest network name | `text.home_guest_network_name` | none | fast | <span class="api-tag api-tag--write">write</span> | Text mode with no limits set in the integration. The write sends the current on or off state with the new name, so renaming the guest network does not turn it on or off. |
| Guest network password | `text.home_guest_network_password` | none | fast | <span class="api-tag api-tag--write">write</span> | Password mode, minimum length 8, no maximum set. Write-only: the state is always `unknown`. The password is never shown or logged. The integration skips the write when the value matches the password the API reports. |

:::caution[Disconnects guest clients]
Changing the guest network password disconnects guest clients. The code comment notes that re-sending the same password also disconnects every guest client.
:::

:::note[Logged call data]
Home Assistant records the data of the `text.set_value` action call that sets the guest password, for example in automation traces.
:::
