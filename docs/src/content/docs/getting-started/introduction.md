---
title: Introduction
description: What the eero integration for Home Assistant adds, which eero devices and features it supports, how it reads data from the eero cloud through eero-api, and where the project comes from.
---

The eero integration for Home Assistant (domain `eero`) adds your eero mesh Wi-Fi networks to Home Assistant. It reads your networks, eeros, profiles, and connected client devices from the eero cloud and creates a device with entities for each one. It also provides `eero.*` actions for changes that a single entity cannot make, such as blocked apps, DHCP reservations, port forwards, and custom DNS.

:::caution[Unofficial project]
This integration is not affiliated with or endorsed by eero or Amazon. It uses the eero cloud API, which eero does not document publicly and which can change without notice.
:::

## What the integration adds

Each configured network appears in Home Assistant with its own devices:

- **Network:** Connected Clients, Status, the guest network switch and text entities, band steering, UPnP, WPA3, and other network settings, a Reboot button, and more.
- **eero:** each eero as a device, with its status, connected-client count, status light, firmware update, and per-port entities where the API reports them.
- **Profile:** each profile as a device, with a device tracker, a Paused switch, and a Bedtime schedule.
- **Client device:** each selected wired or wireless device, with a device tracker, a Blocked switch, and a Profile select.
- **Backup network:** each eligible backup network, on networks with eero Plus.

For the complete list of entities, see the [entity reference](/reference/entities/overview/). For the actions, see the [actions reference](/reference/actions/).

## Supported devices and features

The integration talks to the eero cloud, not to the hardware, so it works with any eero mesh network on an eero account:

- **eero and eero Pro units**, gateways and extenders of any generation, appear as eero devices.
- **eero Beacon units** appear as eero devices too. Their nightlight controls are [not available yet](/reference/entities/beacon/#nightlight-controls).
- **eero Plus** features need an eero Plus subscription on the network. These include content filters, ad blocking, advanced security, dynamic DNS, backup networks, backup internet, and most activity metrics. Without the subscription, the dependent entities are not created, and a Repairs issue can name the feature that needs it.

Several networks on one account are supported, and so are several accounts. Each account is one config entry.

Accounts that sign in with Amazon are not supported. See [Prerequisites](/getting-started/prerequisites/) for a workaround.

## Use cases

- **Presence detection:** a device tracker for each selected device reports `home` while it is connected to the network. See [Track presence](/guides/presence/).
- **Parental controls:** pause a profile, which cuts internet access for all of its devices, at bedtime or during homework. See [Pause a profile on a schedule](/guides/pause-profiles/).
- **Blocking devices and apps:** block a client device from the network, or block apps for a profile. See [Content filters and blocked apps](/guides/content-filters/).
- **Network monitoring:** connected-client counts, per-device rates, signal strength, the last speed test, the public IP address, and data usage over time.
- **Guest access:** turn the guest network on for an event, then off again, and change its name or password. See [Control guest Wi-Fi](/guides/guest-wifi/).
- **Maintenance:** see and install eero firmware updates, choose the preferred update hour, and manage DHCP reservations, port forwards, and DNS from automations.

## How it works

The integration polls the eero cloud. eero does not push changes to Home Assistant, and the integration has no local API. Polling uses the [eero-api](https://eero-api-docs.pages.dev/) Python package, which Home Assistant installs for you. Data is read in three tiers, each on its own schedule:

- **Fast:** the network, its clients, its profiles, and its eeros, every five minutes by default.
- **Hourly:** the activity metrics you select.
- **Daily:** data that changes rarely, such as reservations, port forwards, bedtime schedules, and firmware updates.

A live usage tier runs only while a WAN sensor is enabled. The tiers, their intervals, and what happens after a failure are described in [Data updates and polling](/configuration/data-updates/).

After you change a setting from Home Assistant, the tier that holds that data is usually refreshed right away.

## Project background

The integration is the fork of a fork:

- [schmittx/home-assistant-eero](https://github.com/schmittx/home-assistant-eero) is the original integration.
- [lpleva/home-assistant-eero](https://github.com/lpleva/home-assistant-eero) is an audited fork of the original, taken at upstream version 1.8.1. It merged several upstream pull requests and fixed issues that a code audit found.
- This fork, [fulviofreitas/homeassistant-eero](https://github.com/fulviofreitas/homeassistant-eero), builds on the lpleva fork. From version 2.0.0, it talks to the eero cloud through the eero-api package, polls in three tiers, and adds the entities and actions described in this documentation.

The project's [changelog](https://github.com/fulviofreitas/homeassistant-eero/blob/main/CHANGELOG.md) records what each version changed, for this fork and for the forks it builds on.

The project also credits these projects:

- [@343max's eero-client project](https://github.com/343max/eero-client), for the basic API authentication and token refresh methods.
- [@jrlucier's eero_tracker project](https://github.com/jrlucier/eero_tracker), for the initial Home Assistant idea.

## Next steps

- [Prerequisites](/getting-started/prerequisites/): check the Home Assistant version and the account requirements.
- [Installation](/installation/): install the integration from the Marketplace, with HACS, or by hand.
- [Quick start](/getting-started/quick-start/): add the integration and find your first entities.
