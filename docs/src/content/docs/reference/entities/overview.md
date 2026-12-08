---
title: Entities overview
description: How homeassistant-eero creates devices and entities for each selected network, eero, profile, client, and backup network, how device names and entity IDs are formed, which gates apply, and what the entity reference tags mean.
---

The integration creates one device in Home Assistant for each resource you select: the network, each eero, each profile, each client device, and each backup network. Each device gets the entities that its resource supports. This page explains the rules that apply to every device. The device pages list each entity with its entity ID, attributes, tier, and tags:

- [Network](/reference/entities/network/)
- [eero gateway or extender](/reference/entities/eero/)
- [eero Beacon](/reference/entities/beacon/)
- [Profile](/reference/entities/profile/)
- [Client device](/reference/entities/client/)
- [Backup network](/reference/entities/backup-network/)

## How devices and entities are created

The integration builds entities only for the resources you select in the setup flow or in **Configure**. Within a selected resource, it skips an entity when one of these gates applies:

- **eero Plus.** The entity needs an eero Plus subscription. The integration reads the network's entitlements, or its subscription status until the daily tier has read the entitlements. If the network has any eero Plus feature, every Plus entity is created. There is no per-feature check.
- **Activity metric.** The entity is created only when you select its metric in the activity metrics step. Deselecting a metric deletes its entity the next time the integration sets up.
- **Wireless only.** The Signal Strength sensor and the wireless attributes of the Connected binary sensor and the device tracker exist only for wireless clients.
- **Profiles required.** The Profile select on a client exists only when at least one profile is selected on the network.
- **Reported value.** Some entities are created only when the eero API reports a value for them. Examples are MLO mode, Power saving, 802.11r fast transition, the client Blocked switch, the profile Bedtime switch, and the two Beacon nightlight schedule times.
- **Bridge mode.** The WAN download and WAN upload sensors are not created on a network in bridge mode.

Most other entities are created whenever the integration can read the property for the resource, even when the value is currently empty. Such an entity shows `unknown` until the API reports a value.

Entities are added in two ways:

- **Without a reload.** The binary sensor, device tracker, select, sensor, and switch platforms check on every fast poll. They add entities for clients and profiles that appear later, and they pick up eero Plus entities once a subscription starts. A client that joins the network gets its entities on the next fast poll, if the client filter allows it. New eero ports get their port entities after the next daily poll.
- **At setup only.** The button, event, light, number, text, time, and update platforms are built once when the integration sets up. The App events event entity and the Run Internet Backup Test button are in this group. If you gain eero Plus after setup, reload the integration to get the Plus-only buttons.

## Device names

Device names follow these rules:

- **Network:** the network's name exactly as the eero API reports it. The network device never gets a prefix.
- **eero:** the eero's location name, such as `Office`. With the network name prefix option on, the device is named `<network name> <eero name>`.
- **Profile:** the profile's name. The prefix option applies.
- **Client device:** the client's nickname, or its hostname, or its MAC address if neither is set. With the connection type suffix option on, the name ends in `(Wired)` or `(Wireless)`. The prefix option applies after the suffix.
- **Backup network:** the backup network's SSID. The prefix option applies.

Every device except the network device links to the network device.

The two naming options are set per network in the **Miscellaneous options** step:

- **Add network name as a prefix for all non-network entities** (on by default).
- **Add connection type (wired or wireless) as a suffix for all client devices and entities** (on by default).

The examples below use the placeholder names from this site: the network `Home`, the eero `Office`, the profile `Kids`, the wireless client `Living Room TV`, and the wired client `Game Console`.

## Entity IDs

Home Assistant builds each entity ID from the device name and the entity name. It lowercases both, replaces spaces and punctuation with underscores, and joins them with an underscore. The pattern is `<platform>.<device name>_<entity name>`. With both naming options on, the network name, the resource, and the connection type appear in the ID, for example `device_tracker.home_living_room_tv_wireless`.

| Device | Device name | Example entity IDs |
| --- | --- | --- |
| Network `Home` | `Home` | `switch.home_guest_network`, `sensor.home_connected_clients`, `button.home_reboot` |
| eero `Office` | `Home Office` | `light.home_office_status_light`, `update.home_office_firmware` |
| Profile `Kids` | `Home Kids` | `switch.home_kids_paused`, `device_tracker.home_kids` |
| Wireless client `Living Room TV` | `Home Living Room TV (Wireless)` | `device_tracker.home_living_room_tv_wireless` |
| Wired client `Game Console` | `Home Game Console (Wired)` | `switch.home_game_console_wired_blocked` |
| Backup network with SSID `<ssid>` | `Home <ssid>` | `sensor.home_<ssid>_status` |

Turning off a naming option removes its part from the ID:

- Prefix off, profile `Kids`: `switch.kids_paused`.
- Suffix off, wireless client `Living Room TV`: `device_tracker.home_living_room_tv`.

Changing a naming option does not rename entities that already exist. Home Assistant keeps the entity ID it assigned first. To change an existing ID, open the entity's settings in Home Assistant and edit its entity ID there.

The device tracker has no entity name of its own. Its entity ID is the device name alone.

## Unique IDs

Each entity has a unique ID that does not change when you rename a device or change a naming option. The unique ID is built from the configured IDs, not from the account. In the formats below, `NID` is the network's numeric ID, `RID` is the resource's ID (eero, profile, client, or backup network), and `<key>` is the entity's key, which appears in the entity tables of each device page.

| Entity type | Unique ID format |
| --- | --- |
| Network entity | `NID-<key>` |
| Eero, profile, client, or backup network entity | `NID-RID-<key>` |
| Client or profile device tracker | `NID-RID-device_tracker` |
| Eero port sensor | `NID-EEROID-port_<n>_<field>`, where `<field>` is `connection_status` or `negotiated_speed` |
| Eero port action button | `NID-EEROID-port_<n>_action_<action>`, where `<action>` is the action name in lowercase |
| WAN download and WAN upload sensors | `NID-wan_download`, `NID-wan_upload` |

Unique IDs never contain your account login. They also stay the same when you change the account through **Reconfigure** > **Change account**, so the entities and their history carry over.

## Entity categories

Home Assistant groups entities by category:

- **Diagnostic:** binary sensors, device trackers, the event entity, sensors, and the port sensors.
- **Configuration:** buttons, lights, numbers, selects, switches, text entities, time entities, and update entities.
- **No category:** the WAN download and WAN upload sensors.

## Polling tiers

Each entity reads data from one tier. The device pages give the tier for each entity. The tiers are:

| Tier | How often it polls | What it reads |
| --- | --- | --- |
| Fast | The polling interval. The default is 300 seconds, with a range of 60 to 600 seconds in steps of 30. | Network, clients, profiles, and eeros. |
| Hourly | Every hour | Activity metrics you selected. |
| Daily | Every 24 hours | Reservations, port forwards, the client block list, content filters, bedtime schedules, 802.11r fast transition, Thread, backup networks, backup internet, eero Plus entitlements, eero ports, firmware. |
| Burst | Every 60 seconds, only while a WAN sensor is enabled | Live WAN throughput. |

Writes from Home Assistant refresh the tier that holds the changed data, so the new state appears without waiting for the next poll. A few writes do not trigger a refresh. The device pages note these. For more detail, see [Data updates and polling](/configuration/data-updates/).

## Availability

An entity is unavailable when:

- The last poll of its tier failed.
- The network or resource is no longer reported by the eero API.
- For a content filter switch, the network's DNS-policy filtering is off.

An entity whose value the API does not report shows `unknown`. A switch that shows `unknown` is not off. Writing a value to an entity that already has that value does not send a request.

## Tags

The entity and action pages use these tags:

| Tag | Meaning |
| --- | --- |
| <span class="api-tag api-tag--write">write</span> | The entity or action changes something on the network. |
| <span class="api-tag api-tag--reboot">restarts mesh</span> | The write restarts every eero on the network. Only the entities and actions the eero API or the integration code confirm are tagged this way. |
| <span class="api-tag api-tag--disabled">disabled by default</span> | The entity is created disabled. Enable it on the entity's settings page. |
| <span class="api-tag api-tag--plus">eero Plus</span> | The entity needs an eero Plus subscription. |

Two conditions appear in the notes of each entity rather than as tags:

- **Activity metric:** the entity exists only when you select its metric. The option name is given in the notes.
- **Reported value:** the entity exists only when the eero API reports a value for it.

Some writes might restart the mesh but are not confirmed to. Those entities carry a caution note, not the `restarts mesh` tag.

## Entity counts by device

These are the maximum counts for each device type. Each entity's creation conditions are listed on its device page, so the count for a device depends on its gates, the activity metrics you select, and the ports the eero reports.

| Device | Page | Maximum entities |
| --- | --- | --- |
| Network | [Network](/reference/entities/network/) | 52: binary sensor 1, button 3, event 1, select 2, sensor 28, switch 15, text 2 |
| eero gateway or extender | [eero gateway or extender](/reference/entities/eero/) | 5, plus up to 3 data usage sensors, 2 sensors for each port, and one button for each port action |
| eero Beacon | [eero Beacon](/reference/entities/beacon/) | 9 base entities (the 5 eero entities and 4 nightlight entities), plus up to 3 data usage sensors, 2 sensors for each port, and one button for each port action |
| Profile | [Profile](/reference/entities/profile/) | 34: device tracker 1, binary sensor 2, sensor 14, switch 13, time 4 |
| Client device, wired | [Client device](/reference/entities/client/) | 24: device tracker 1, binary sensor 1, sensor 16, switch 3, select 2, text 1 |
| Client device, wireless | [Client device](/reference/entities/client/) | 25: the wired entities plus Signal Strength |
| Backup network | [Backup network](/reference/entities/backup-network/) | 2: sensor 1, switch 1 |

The maximum for a client device counts the 12 activity sensors. Those sensors exist only when their metrics are selected for clients.
