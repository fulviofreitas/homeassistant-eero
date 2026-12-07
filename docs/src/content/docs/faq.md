---
title: FAQ
description: Answers to common questions about homeassistant-eero, covering account sign-in, eero Plus features, missing or unavailable entities, polling frequency, local operation, multiple networks and accounts, mesh restarts, WAN sensors, firmware versions, tracking every device, and whether the integration is official.
---

## Accounts and sign-in

### Does the integration support Sign in with Amazon?

No. An account that signs in to eero with Amazon cannot be used. Create a separate eero account that signs in with an email address or a phone number, and add it as an admin of your network in the eero app. Then use that account in the setup flow. For [step-by-step instructions](https://github.com/schmittx/home-assistant-eero/issues/77#issuecomment-1960875926) from the earlier project, and the full list of limits, see [Known limitations](/limitations/).

### Can I use more than one network or account?

Yes, in both cases. One account can have several networks, and you choose which ones to set up in the networks step. You can also add several accounts. Each account is one config entry, and the same account cannot be added twice. To move an existing entry to a different account, use **Reconfigure** > **Change account**. See [Reconfigure](/configuration/reconfigure/).

### Does the integration work locally, without the internet?

No. The integration reads from the eero cloud API, and it has no local API and receives no pushed updates. Home Assistant needs internet access to reach the eero cloud.

### Is the integration official?

No. It is an unofficial custom integration. It is built on the community `eero-api` Python package and is maintained in its own repository. It is not published by eero.

## eero Plus

### Which features need eero Plus?

These entities and actions need an eero Plus subscription on the network:

- The ten content filter switches on each profile: Gaming, Illegal or Criminal, Chat and Messaging, Adult, Shopping, Social Media, Streaming, Violent, SafeSearch, and YouTube Restricted.
- Ad Blocking on the network and on each profile, the Ad Blocking Status sensor, and the Ad Blocks, Threat Blocks, and Scans sensors.
- Advanced Security and Dynamic DNS.
- Backup Internet Enabled, the Run Internet Backup Test button, and the backup networks with their Status sensor and Auto-Join Enabled switch.
- Allow Internet Backup on each client.
- The Data Usage Day and Data Usage Month sensors. Data Usage Week does not need Plus.

Blocking apps is an eero Plus feature, but the integration doesn't check for the subscription before it calls `eero.set_blocked_apps`. Without eero Plus, the eero API might reject the call. See [Actions](/reference/actions/#eeroset_blocked_apps).

### I have eero Plus, but some Plus entities are missing. Why?

The integration checks eero Plus when it creates entities. Most entities appear on the next fast poll. Buttons, events, and some other platforms are created only at setup, so reload the integration after you subscribe. The entity reference explains which platforms work which way. See [How devices and entities are created](/reference/entities/overview/#how-devices-and-entities-are-created).

## Entities

### Why is an entity missing?

Check these causes in order:

1. The entity needs eero Plus, and the network does not have it.
2. The entity is an activity metric, and you did not select that metric in the activity metrics step.
3. The entity is a wireless-only item, such as Signal Strength, and the client is wired.
4. The entity depends on a value the eero API does not report. Examples are MLO mode, Power saving, 802.11r fast transition, and the nightlight schedule times on a Beacon.
5. The client filter excludes the device. With the include filter, only selected clients get entities.
6. The network is in bridge mode, which means the WAN sensors are not created.

The device pages list the gate for each entity. See [Entities overview](/reference/entities/overview/).

### Why are the content filter switches unavailable?

They stay unavailable while the network's DNS-policy filtering is off. eero Plus alone is not enough. Turn on content filtering for the network in the eero app. The switches become available on the next fast poll. See [Troubleshooting](/troubleshooting/#content-filter-switches-are-unavailable).

### Why are the WAN download and WAN upload sensors disabled?

While a WAN sensor is enabled, the integration requests a live usage burst every minute. That costs two extra requests a minute for each network, so the sensors are disabled by default. The sensors are not created on a network in bridge mode. See [Network entities](/reference/entities/network/#sensors).

### Why does the guest network password show unknown?

The guest network password is write-only. The integration never reads the password back, so its state is always `unknown`. The password is never shown or logged. See [Network entities](/reference/entities/network/#text).

### How do I track every device on the network?

Set the client filter to **Exclude selected** and select nothing. Every wired and wireless client then gets a device and entities, including clients that join later. With the default **Include selected** filter, only the clients you select get entities. See [Setup walkthrough](/configuration/setup/) for the resources step, and [Options flow](/configuration/options/) to change it later.

## Updates and polling

### How often does the data update?

The fast tier, which covers the network, clients, profiles, and eeros, polls every 300 seconds by default. You can set the interval between 60 and 600 seconds in steps of 30. The hourly tier reads the activity metrics, and the daily tier reads reservations, port forwards, Thread, backup networks, eero Plus entitlements, and firmware. The WAN sensors add a burst every 60 seconds, but only while one of them is enabled. See [Data updates and polling](/configuration/data-updates/).

### Can I make the data update faster?

You can lower the polling interval to 60 seconds, but a shorter interval sends more requests to the eero API. Activity metrics add one request an hour each, and a profile metric costs one request for each profile. The API rate-limits requests, and the integration backs off when it is rate-limited. See [Data updates and polling](/configuration/data-updates/).

### Why does a change I made in Home Assistant not show right away?

After a change from Home Assistant, the tier that holds the data refreshes at once. A few writes do not refresh, so their state shows on the next poll. These include the Local DNS Caching switch, the IPv6 Enabled switch, the MLO mode select, and the buttons and firmware install. The **DNS mode** sensor and the Local DNS Caching switch read the fast tier, so after `eero.set_custom_dns` they update on the next fast poll.

## Changes that restart the mesh

### Does changing DNS restart the mesh?

Yes. Changing the **Local DNS Caching** switch, or running `eero.set_custom_dns`, reboots every eero on the network a few minutes later. A DNS write that does not change the setting is skipped. See [Network entities](/reference/entities/network/#switches) and [Actions](/reference/actions/#eeroset_custom_dns).

### Can I choose a firmware version?

No. The firmware update entity installs the network's target firmware, and it updates every eero on the network at once. The version and backup options are ignored. See [eero gateway or extender entities](/reference/entities/eero/#update).

### Which other changes can restart the mesh?

The reboot button for the whole network restarts every eero, and firmware installs do too. Several network switches and the MLO mode select might restart the mesh as well, which the integration does not confirm. The [Network entities](/reference/entities/network/) page marks each one with a caution.

## Actions

### Can I target a network by its nickname?

No. Actions match a network by its numeric ID or by its exact name. The nickname and the city shown in the setup flow are not matched. See [Actions](/reference/actions/#common-behavior).

## Other

### Where do I report a problem?

Open an issue in the [issue tracker](https://github.com/fulviofreitas/homeassistant-eero/issues), and attach the diagnostics. See [Diagnostics for bug reports](/guides/bug-reports/).
