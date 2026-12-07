---
title: Dashboards and cards
description: Example Home Assistant dashboard cards for eero network controls, a profile's Paused and Bedtime controls, device presence, WAN throughput history, and firmware updates, using standard card types and the integration's entity IDs.
---

**Goal:** build a dashboard that shows the network controls, a profile's pause and bedtime controls, who is home, the network's throughput, and firmware updates.

**Prerequisites:** the integration set up with the devices and profiles you want to show. The examples use the entity IDs for a network named `Home`, a profile named `Kids`, a client named `Alex Phone`, and an eero named `Office`. Replace them with your own entity IDs.

The cards use standard Home Assistant card types. To add a card, open your dashboard, select **Edit**, add a card, and switch to the card's YAML editor. See the [Home Assistant dashboard documentation](https://www.home-assistant.io/dashboards/) for the basics.

:::note[Enable the WAN sensors first]
The WAN download and WAN upload sensors are disabled by default. Enable them in the entity's settings before you add them to a dashboard. While either sensor is enabled, the integration sends two requests per minute for the network, to read its live throughput. Leave them disabled if you do not need them.
:::

## Network controls

An entities card with the guest network, band steering, UPnP, and the connected client count:

```yaml title="Dashboard card (YAML)"
type: entities
title: Home network
entities:
  - switch.home_guest_network
  - switch.home_band_steering
  - switch.home_upnp
  - sensor.home_connected_clients
  - sensor.home_dns_mode
```

This card leaves out the network's Reboot button, which restarts every eero on the network, and the Local DNS Caching switch, which restarts every eero when you change it. Add either one only to a card that you are sure you need.

## Profile pause and bedtime

A tile card for the profile's Paused switch, and an entities card for its bedtime schedule:

```yaml title="Dashboard card (YAML)"
type: tile
entity: switch.home_kids_paused
name: Pause Kids
```

```yaml title="Dashboard card (YAML)"
type: entities
title: Kids bedtime
entities:
  - switch.home_kids_bedtime
  - time.home_kids_bedtime_weekday_start
  - time.home_kids_bedtime_weekday_end
  - time.home_kids_bedtime_weekend_start
  - time.home_kids_bedtime_weekend_end
```

:::caution[Pausing disconnects the profile]
Turning on the Paused switch cuts internet access for every device in the profile. Anyone who can use the dashboard can turn it on or off.
:::

## Who is home

A glance card shows the state of each device tracker and profile tracker:

```yaml title="Dashboard card (YAML)"
type: glance
title: Who is home
entities:
  - device_tracker.home_kids
  - device_tracker.home_alex_phone_wireless
```

## WAN throughput and clients

A history graph shows the WAN download and upload sensors, and the connected client count, over the last 24 hours. The WAN sensors need the enabled state described above.

```yaml title="Dashboard card (YAML)"
type: history-graph
title: WAN throughput and clients
hours_to_show: 24
entities:
  - entity: sensor.home_wan_download
  - entity: sensor.home_wan_upload
  - entity: sensor.home_connected_clients
```

The WAN sensors show unavailable, not zero, when there is no reading less than 90 seconds old. See [Network entities](/reference/entities/network/) for the attributes of each sensor.

## Firmware updates

An entities card with the firmware update entity of an eero. The row shows whether an update is available. Installing the update updates and restarts every eero on the network, so install it when the network can be offline for a few minutes.

```yaml title="Dashboard card (YAML)"
type: entities
title: eero firmware
entities:
  - entity: update.home_office_firmware
```

## Related

- [Recipes](/guides/recipes/): automations for the same entities.
- [Entity reference](/reference/entities/overview/): every entity and its tier.
- [Data updates and polling](/configuration/data-updates/): how often the values on a dashboard refresh.
