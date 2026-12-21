---
title: eero gateway or extender entities
description: Every entity the integration creates for a selected eero gateway or extender, including per-port sensors, the disabled-by-default port action buttons, firmware update behavior, and which writes restart the whole mesh.
---

Each selected eero gets a device. With the network name prefix option on, the device is named after the network and the eero's location, for example `Home Office` for an eero named `Office` on the network `Home`. Entity IDs follow the pattern `<platform>.home_office_<entity name>`, so the Status Light is `light.home_office_status_light`.

A standard eero has 8 entities. Activity metrics, per-port entities, and port action buttons add more. The eero Beacon page covers the extra entities on a Beacon, which also has everything on this page. See [Entities overview](/reference/entities/overview/) for the gates, the naming options, and the tag legend.

- **Tiers.** The fast tier is the polling interval. The hourly tier reads activity metrics. The daily tier reads port connections and firmware target versions.
- **Categories.** Sensors and port sensors are `diagnostic`. The light, button, and update entities are `config`.

## Lights

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Status Light | `light.home_office_status_light` | none | fast | <span class="api-tag api-tag--write">write</span> | Brightness color mode. The state comes from the eero's LED. The brightness is shown from 0 to 255, converted from the eero's 0 to 100. Turning on without a brightness turns the LED on. Turning off turns it off. A low brightness still turns the light on, because the integration sends at least 1 percent. |

## Buttons

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Reboot | `button.home_office_reboot` | none | fast | <span class="api-tag api-tag--write">write</span> | Restart device class. Reboots this eero only. The integration does not refresh after you press it. Config category. |

:::caution[Disconnects clients]
Pressing **Reboot** restarts only this eero, not the whole mesh. Clients connected through this eero lose their connection while it restarts.
:::

### Port action buttons

Port action buttons are created for each action that a port offers in the eero API. Each button runs an action on one port, then requests a refresh of the daily tier. The buttons are <span class="api-tag api-tag--disabled">disabled by default</span> and use the `config` category, because the actions are disruptive. An action can cut power to a port, disable its data or Power over Ethernet, or disable the port itself.

:::caution[Disruptive]
Port action buttons change the port immediately. Enable one only when you know what the action does to the devices on that port. The integration never enables them for you.
:::

| Entity name | Entity ID for port 1 | Action sent | Icon |
| --- | --- | --- | --- |
| Enable port {port_number} data | `button.home_office_enable_port_1_data` | `ENABLE_DATA` | `mdi:ethernet` |
| Disable port {port_number} data | `button.home_office_disable_port_1_data` | `DISABLE_DATA` | `mdi:ethernet-off` |
| Enable port {port_number} PoE | `button.home_office_enable_port_1_poe` | `ENABLE_POE` | `mdi:power-plug` |
| Disable port {port_number} PoE | `button.home_office_disable_port_1_poe` | `DISABLE_POE` | `mdi:power-plug-off` |
| Enable port {port_number} | `button.home_office_enable_port_1` | `ENABLE_PORT` | `mdi:ethernet` |
| Disable port {port_number} | `button.home_office_disable_port_1` | `DISABLE_PORT` | `mdi:ethernet-off` |
| Restart port {port_number} power | `button.home_office_restart_port_1_power` | `RESTART_POWER` | `mdi:restart` |
| Enable port {port_number} security | `button.home_office_enable_port_1_security` | `ENABLE_PORT_SECURITY` | `mdi:shield-lock` |
| Disable port {port_number} security | `button.home_office_disable_port_1_security` | `DISABLE_PORT_SECURITY` | `mdi:shield-off` |

The port number replaces `{port_number}`. A port gets only the buttons for the actions it offers. Each button's unique ID is `NID-EEROID-port_<n>_action_<action>` in lowercase.

## Sensors

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Status | `sensor.home_office_status` | none | fast | none | The eero's raw status string. Diagnostic. |
| Connected Clients | `sensor.home_office_connected_clients` | `clients` | fast | none | Unit `clients`, measurement. The `clients` attribute lists the names of the clients connected through this eero, sorted. Diagnostic. |
| Backhaul Type | `sensor.home_office_backhaul_type` | none | fast | none | Enum `wired` or `wireless`, from the eero's own `wired` flag (else its connection type). Unknown when the eero reports neither. On the gateway it reflects the gateway's own `wired` flag, which describes its link to the modem, not a mesh backhaul. Diagnostic. |
| Mesh Connection Strength | `sensor.home_office_mesh_connection_strength` | none | fast | none | Unit `bars`, measurement, 0 to 5. Unknown on the gateway and on a wired backhaul, because eero reports 5 bars there too. Diagnostic. |
| Upstream Node | `sensor.home_office_upstream_node` | `upstream_eero_id`, `backhaul_radio`, `connection_method`, `downstream_nodes` | fast | none | The name of the eero this one connects through. Unknown on the gateway, and whenever the parent cannot be identified with certainty: the reported parent matches no other eero, more than one eero has that name, a wired eero reports no uplink to another eero, or the backhaul type is unknown. `upstream_eero_id` is the parent eero's ID. `backhaul_radio` is the band of a wireless backhaul, such as `6GHz`. `connection_method` is `wired` or `wireless`, the same value as Backhaul Type. `downstream_nodes` lists the eeros that connect through this one, sorted, one entry per eero. Diagnostic. |
| Data Usage Day | `sensor.home_office_data_usage_day` | `download`, `upload` | hourly | Activity metric `data_usage_day`; <span class="api-tag api-tag--plus">eero Plus</span> | Bytes, device class `data_size`, total increasing. The state is download plus upload. Diagnostic. |
| Data Usage Week | `sensor.home_office_data_usage_week` | `download`, `upload` | hourly | Activity metric `data_usage_week`; no eero Plus | The same as Data Usage Day, for the week. |
| Data Usage Month | `sensor.home_office_data_usage_month` | `download`, `upload` | hourly | Activity metric `data_usage_month`; <span class="api-tag api-tag--plus">eero Plus</span> | The same as Data Usage Day, for the month. |

The data usage sensors exist only when you choose their metric in the **Eero devices** field of the activity metrics step. That field appears when at least one eero is selected, and the metrics you choose apply to every selected eero.

### Port sensors

The integration creates two sensors for each port that the daily connection read lists for the eero. Ports without an interface number are ignored. A new port appears after the next daily poll.

| Entity | Entity ID for port 1 | Attributes | Tier | Details |
| --- | --- | --- | --- | --- |
| Port {port_number} connection status | `sensor.home_office_port_1_connection_status` | none | daily | String value from the port. Diagnostic. Unique ID `NID-EEROID-port_<n>_connection_status`. |
| Port {port_number} negotiated speed | `sensor.home_office_port_1_negotiated_speed` | none | daily | Unit Mbit/s, device class `data_rate`, measurement. Maps `P10` to 10, `P100` to 100, `P1000` to 1000, `P2500` to 2500, `P5000` to 5000, `P10000` to 10000, and `P25000` to 25000. Other values show `unknown`. Diagnostic. Unique ID `NID-EEROID-port_<n>_negotiated_speed`. |

:::note[Port response formats]
The port entities read eero API fields whose format is not verified against a live network. The integration accepts a plain string or an object for the connection status. Some networks might show `unknown` or no port entities.
:::

## Update

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Firmware | `update.home_office_firmware` | none (the update entity reports the installed and latest version, the release summary, the release URL, and the title) | fast and daily | <span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--reboot">restarts mesh</span> | Device class `firmware`. The installed version is the firmware version that matches this eero. The latest version is the network's target firmware from the daily tier. For an eero whose support has expired, the latest version is its installed version. The release summary lists the target firmware's features. |

:::caution[Restarts the mesh]
Installing the firmware update from any eero updates and reboots every eero on the network at once. The version and backup options are ignored. The integration does not refresh after the install.
:::

The update entity cannot install a specific firmware version. The release URL points to the eero software release notes at `https://support.eero.com/hc/en-us/articles/209636523-eero-Software-Release-Notes`.
