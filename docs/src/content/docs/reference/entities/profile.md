---
title: Profile entities
description: Every entity the integration creates for a selected eero profile, including the device tracker, pause and bedtime schedule switches, the ten eero Plus content filter switches, blocked apps, activity sensors, and bedtime times, with their entity IDs, tiers, and gates.
---

Each selected profile gets a device. With the network name prefix option on, the device is named after the network and the profile, for example `Home Kids` for the profile `Kids` on the network `Home`. Entity IDs follow the pattern `<platform>.home_kids_<entity name>`. A profile has at most 34 entities: 1 device tracker, 2 binary sensors, 14 sensors, 13 switches, and 4 time entities. Activity metrics and the eero Plus gate reduce that count.

A profile has no status, IP address, or signal entities. See [Entities overview](/reference/entities/overview/) for the gates, the naming options, and the tag legend.

## Device tracker

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Device name only (the profile name) | `device_tracker.home_kids` | none | fast | none | Source type `router`. Diagnostic. The state is `home` while any device in the profile is connected, and `not_home` otherwise. The consider home interval applies. The tracker has no IP, MAC, or host attributes. |

## Binary sensors

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Connected | `binary_sensor.home_kids_connected` | none | fast | none | Device class `connectivity`. On when a device in the profile is connected. Diagnostic. |
| Block Apps | `binary_sensor.home_kids_block_apps` | `blocked_apps` (while on) | fast | none | On when the profile has any blocked app. The attribute is the sorted list of blocked app IDs. Diagnostic. Set the list with [`eero.set_blocked_apps`](/reference/actions/#eeroset_blocked_apps). |

## Sensors

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Connected Clients | `sensor.home_kids_connected_clients` | `clients` | fast | none | Unit `clients`, measurement. The `clients` attribute lists the sorted names of the profile's connected devices. Diagnostic. |
| Last Active | `sensor.home_kids_last_active` | none | fast | none | Device class `timestamp`. The most recent last-active time of the profile's devices. Diagnostic. |
| Scheduled pauses | `sensor.home_kids_scheduled_pauses` | `schedules` | daily | <span class="api-tag api-tag--disabled">disabled by default</span> | Unit `pauses`, measurement. How many scheduled pauses the profile has, Bedtime included. The `schedules` attribute lists each pause with `id`, `name`, `days`, `start`, `end`, and `enabled`; it is not written to the recorder's history. Unknown until the daily tier has read the profile's pauses. Diagnostic. Change the pauses with the [scheduled pause actions](/reference/actions/#profiles-and-scheduled-pauses). |

### Activity sensors

Each activity sensor exists only when you select its metric in the activity metrics step for the profile. All of them use the hourly tier and read the profile's own data. Each one costs a separate request per profile. All of them are diagnostic.

| Entity | Entity ID | Metric key | Unit and class | Attributes | Tags and gates |
| --- | --- | --- | --- | --- | --- |
| Ad Blocks Day | `sensor.home_kids_ad_blocks_day` | `adblock_day` | `ads`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Ad Blocks Week | `sensor.home_kids_ad_blocks_week` | `adblock_week` | `ads`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Ad Blocks Month | `sensor.home_kids_ad_blocks_month` | `adblock_month` | `ads`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Threat Blocks Day | `sensor.home_kids_threat_blocks_day` | `blocked_day` | `threats`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Threat Blocks Week | `sensor.home_kids_threat_blocks_week` | `blocked_week` | `threats`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Threat Blocks Month | `sensor.home_kids_threat_blocks_month` | `blocked_month` | `threats`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Scans Day | `sensor.home_kids_scans_day` | `inspected_day` | `scans`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Scans Week | `sensor.home_kids_scans_week` | `inspected_week` | `scans`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Scans Month | `sensor.home_kids_scans_month` | `inspected_month` | `scans`, total increasing | none | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Data Usage Day | `sensor.home_kids_data_usage_day` | `data_usage_day` | bytes (`data_size`), total increasing | `download`, `upload` | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |
| Data Usage Week | `sensor.home_kids_data_usage_week` | `data_usage_week` | bytes (`data_size`), total increasing | `download`, `upload` | Activity; no eero Plus |
| Data Usage Month | `sensor.home_kids_data_usage_month` | `data_usage_month` | bytes (`data_size`), total increasing | `download`, `upload` | Activity; <span class="api-tag api-tag--plus">eero Plus</span> |

## Switches

| Entity | Entity ID | Attributes | Tier (read / after write) | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Paused | `switch.home_kids_paused` | none | fast / fast | <span class="api-tag api-tag--write">write</span> | Pauses internet access for every device in the profile. |
| Bedtime | `switch.home_kids_bedtime` | none | daily / daily | <span class="api-tag api-tag--write">write</span> | Created only when the bedtime schedules read returns a value. Turning it on creates a weekday schedule (Monday to Friday) and a weekend schedule (Saturday and Sunday), each named "Bedtime" and set from 22:00 to 07:00, for whichever does not exist. It also re-enables the other. Turning it off disables the existing schedules without deleting them. Existing bedtime schedules are recognized by name, without regard to case, and by their exact days. |
| Ad Blocking | `switch.home_kids_ad_blocking` | none | fast / fast | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--plus">eero Plus</span> | Adds or removes this profile from the network's ad-block profile list. The network-wide ad blocking setting stays on while other profiles remain on the list. This switch and the network's Ad Blocking switch share the same entity key, but they have different unique IDs. |

:::caution[Pausing stops access]
Turning on **Paused** stops internet access for every device in the profile until you turn it off.
:::

### Content filter switches

The ten content filter switches are created on a network with eero Plus. They are available only while the network's DNS-policy filtering is on, which the API reports as `premium_dns.dns_policies_enabled`. If it is off, the switches stay unavailable and keep their entity IDs. Each switch is <span class="api-tag api-tag--write">write</span> and <span class="api-tag api-tag--plus">eero Plus</span>, uses the `config` category, and reads its state from the daily tier. Both the fast and daily tiers refresh after a change.

| Entity | Entity ID | Key |
| --- | --- | --- |
| Gaming Content Filter | `switch.home_kids_gaming_content_filter` | `block_gaming_content` |
| Illegal or Criminal Content Filter | `switch.home_kids_illegal_or_criminal_content_filter` | `block_illegal_content` |
| Chat and Messaging Content Filter | `switch.home_kids_chat_and_messaging_content_filter` | `block_messaging_content` |
| Adult Content Filter | `switch.home_kids_adult_content_filter` | `block_pornographic_content` |
| Shopping Content Filter | `switch.home_kids_shopping_content_filter` | `block_shopping_content` |
| Social Media Content Filter | `switch.home_kids_social_media_content_filter` | `block_social_content` |
| Streaming Content Filter | `switch.home_kids_streaming_content_filter` | `block_streaming_content` |
| Violent Content Filter | `switch.home_kids_violent_content_filter` | `block_violent_content` |
| SafeSearch Content Filter | `switch.home_kids_safesearch_content_filter` | `safe_search_enabled` |
| YouTube Restricted Content Filter | `switch.home_kids_youtube_restricted_content_filter` | `youtube_restricted` |

:::caution[Check the state after a change]
The eero API can answer a content filter write successfully without applying it. After you change a filter, check that the switch shows the new state after the re-read. In a test on two eero Max 7 and two eero Pro 6 units with firmware v7.18.4-306, eero saved all ten filters and no eero restarted.
:::

## Time

The four bedtime time entities are always created for each profile, in the `config` category. Their state is `unknown` when the profile has no bedtime schedule. Each one reads the daily tier and displays a time in `HH:MM` format. Writing a time to a schedule that does not exist creates the schedule, with 22:00 to 07:00 as the default for the other end.

| Entity | Entity ID | Format | Tier and tags |
| --- | --- | --- | --- |
| Bedtime weekday start | `time.home_kids_bedtime_weekday_start` | `HH:MM` | daily; <span class="api-tag api-tag--write">write</span> |
| Bedtime weekday end | `time.home_kids_bedtime_weekday_end` | `HH:MM` | daily; <span class="api-tag api-tag--write">write</span> |
| Bedtime weekend start | `time.home_kids_bedtime_weekend_start` | `HH:MM` | daily; <span class="api-tag api-tag--write">write</span> |
| Bedtime weekend end | `time.home_kids_bedtime_weekend_end` | `HH:MM` | daily; <span class="api-tag api-tag--write">write</span> |
