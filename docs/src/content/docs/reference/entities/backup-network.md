---
title: Backup network entities
description: The two entities the integration creates for each eero Plus backup network, the Status sensor and the Auto-Join Enabled switch, with their entity ID pattern, attributes, tier, and the eero Plus and selection rules that decide which backup networks appear.
---

A backup network is another network on your eero account that can back up the selected network over the internet. The integration creates one device for each backup network you select. The device is named after the backup network's SSID, with the network name prefix in front when that option is on, for example `Home <ssid>`. Its model is `Backup Network`. Each backup network has 2 entities, and both read the daily tier.

The gates are:

- **eero Plus.** Backup networks exist only on a network with an eero Plus subscription. The **Backup Networks** option appears in the resources step only for such a network.
- **Capability.** The integration reads backup networks only when the selected network reports the backup access point capability with all of its requirements met.
- **Selection.** Only the backup networks you select in the resources step get a device. The default is all of them.

The entity IDs follow the pattern `<platform>.home_<ssid>_<entity name>`. Replace `<ssid>` with the SSID in lowercase, with spaces and punctuation replaced by underscores. The naming pattern is described in [Entities overview](/reference/entities/overview/).

## Sensors

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Status | `sensor.home_<ssid>_status` | `checked`, `failure_reason` (only while the state is `failure`) | daily | eero Plus | The raw connectivity status of the backup network. `checked` is the time of the last check. `failure_reason` is in lowercase. The value `network_not_found` is displayed as "Network not found". Diagnostic. |

## Switches

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Auto-Join Enabled | `switch.home_<ssid>_auto_join_enabled` | none | daily | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--plus">eero Plus</span> | Turns the backup access point on or off. The write also re-sends the backup network's SSID and password. Config category. |

If a backup read times out, the daily tier skips that read and logs a warning, so the rest of the daily data still updates.
