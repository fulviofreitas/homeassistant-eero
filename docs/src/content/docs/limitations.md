---
title: Known limitations
description: What the homeassistant-eero integration can't do, and why — Amazon sign-in, cloud-only polling, delayed app events, mesh restarts on DNS changes, network-wide firmware updates, unverified API formats, Passpoint, the write-only guest password, profile removal, eero Plus features, the 30-second timeout, live WAN throughput, and the include client filter.
---

These limits come from the eero cloud API, the eero-api package, or the design of the integration. Each item links to the page with the details.

## Accounts and connectivity

- **Amazon sign-in isn't supported.** An eero account that signs in with Amazon can't be used. Create a separate eero account that signs in with an email address or a phone number, and add it as an admin of the network in the eero app. See [Prerequisites](/getting-started/prerequisites/).
- **Cloud polling only.** The integration has no local API and receives no push updates. A change made in the eero app shows up on the next poll of the tier that holds it. For daily-tier data, such as bedtime schedules, the block list, reservations, port forwards, Thread, and firmware, that can take up to a day. See [Data updates and polling](/configuration/data-updates/).
- **The polling timeout is at most 30 seconds.** eero-api gives every request a fixed 30-second total timeout and doesn't let a caller raise it, so a longer timeout could never take effect. See [Setup walkthrough](/configuration/setup/).

## Events and data

- **App events arrive up to an hour late.** The hourly tier fetches them. Events that happened before Home Assistant started, or while it was stopped, aren't replayed. See [Events](/reference/events/).
- **Some API formats aren't verified against a real network.** The port, unprofiled data usage, eeros data usage summary, client data usage, and app event entities read API fields whose shape hasn't been confirmed on live hardware. They might show unknown values or be missing on some networks. See [Network entities](/reference/entities/network/), [eero entities](/reference/entities/eero/) and [Client device entities](/reference/entities/client/).
- **Live WAN throughput is a sum of per-device usage.** The WAN download and WAN upload sensors add up the live usage that the eero cloud reports for each connected device after a usage burst. The API has no network-level figure. See [Network entities](/reference/entities/network/).

## Writes

- **Nightlight and port controls aren't available.** The integration leaves out the eero Beacon nightlight controls and the port action buttons until someone confirms them on real hardware. [Issue #97](https://github.com/fulviofreitas/homeassistant-eero/issues/97) explains how to help.
- **DNS changes restart the mesh.** The **Local DNS Caching** switch and the `eero.set_custom_dns` action cause every eero to reboot a few minutes later. See [Set custom DNS](/guides/custom-dns/).
- **MLO mode changes restart the mesh.** Every eero restarts, and the network is offline for about a minute. Some networks refuse the `single` mode. See [Network entities](/reference/entities/network/#selects).
- **Firmware updates are network-wide.** Installing from any eero's update entity updates every eero on the network. You can't choose a specific version. See [eero entities](/reference/entities/eero/).
- **The guest password is write-only.** The integration never shows or logs it, but Home Assistant records the data of the `text.set_value` call that sets it, for example in automation traces. See [Control guest Wi-Fi](/guides/guest-wifi/).
- **A device can't be taken out of every profile.** eero refuses rewriting a profile's device list without the device (`error.form.errors`), and a device-level `{"profile": null}` write had no effect. The **Profile** select therefore only moves a device between profiles. See [Client entities](/reference/entities/client/).
- **Passpoint isn't supported.** The eero API offers no way to read its current state.

## Features and devices

- **eero Plus features need the subscription.** Content filters, ad blocking, advanced security, dynamic DNS, backup networks, and most activity metrics are created only on a network with eero Plus. See [Entities overview](/reference/entities/overview/).
- **With the include filter, new devices aren't added.** Only the clients that you select get entities. To pick up new devices automatically, use the **Exclude selected** filter. See [Setup walkthrough](/configuration/setup/).

## Related

- [FAQ](/faq/)
- [Troubleshooting](/troubleshooting/)
