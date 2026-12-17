---
title: Data updates and polling
description: How the eero integration polls the eero cloud in fast, hourly, and daily tiers and an optional live usage burst, how often each tier runs, which changes refresh data right away, and how rate limits, retries, and failures change the schedule.
---

The integration reads data from the eero cloud on a schedule. eero does not push changes to Home Assistant, so a change made in the eero app appears on the next poll of the tier that holds the data. This page describes the schedule, the request cost, and what happens after a failure.

## Polling tiers

The integration polls in tiers. Each tier runs on its own schedule and reads its own data. A failure in one tier does not affect the others.

| Tier | How often | What it reads |
| --- | --- | --- |
| Fast | The polling interval: 300 seconds by default, or 60 to 600 seconds in steps of 30 | Each network, its device list (clients), its profiles, and its eeros. Most device trackers, connection states, IP addresses, rates, signal strength, counts, and most switches and selects. |
| Hourly | Every hour | The activity metrics you selected in setup or Configure. |
| Daily | Every 24 hours | The client block list, bedtime schedules, content filter settings, DHCP reservations, port forwards, 802.11r fast transition, eero ports, Thread, eero Plus entitlements, backup networks and backup internet, and firmware updates with their release notes. |
| Live usage burst | Every 60 seconds, only while a WAN download or WAN upload sensor is enabled | The network's live throughput. |

The fast tier makes at most four requests for each network, and usually two or three. The hourly and daily tiers make requests only for the data you selected or configured. A network whose activity metrics are all unselected makes no hourly requests.

Some reads are optional. When eero answers that a feature is not present on a network, the integration skips that read without failing the poll. If eero says the feature needs eero Plus or is not available, a Repairs issue names the feature. For the backup network reads, a timeout also skips the reads, and the integration writes a warning to the log. The other tiers keep working.

### Request cost of activity metrics

Each activity metric costs one request per hourly poll, with one exception: a per-profile metric costs one request for each configured profile.

| Metric scope | Requests per hourly poll |
| --- | --- |
| Network | One for each selected metric |
| Eeros | One for each selected metric |
| Clients | One for each selected metric |
| Profiles | One for each selected metric, for each configured profile |

Selecting a network-level metric under Profiles or Clients still makes its requests, but it creates no entity. Only the network device gets entities for Unprofiled Data Usage Day, Eeros Data Usage Summary Day, App Events, and Unread Notifications.

:::tip[Reduce the request load]
- Raise the polling interval in **Reconfigure** > **Polling settings**. A longer interval makes fewer requests.
- Select fewer activity metrics. Per-profile metrics are the most expensive, because each profile adds a request.
- Leave the WAN download and WAN upload sensors disabled unless you use them. They are disabled by default.
:::

## Live usage burst

The WAN download and WAN upload sensors show the network's live throughput. They need a burst, which runs only while at least one of the two sensors is enabled. Each burst sends two requests per minute for each network. With both sensors disabled, the integration sends nothing.

A reading older than 90 seconds makes the sensors unavailable, rather than showing a stale value. A network that refuses the burst is not asked again until you reload the integration. A Repairs issue names the network. See [Troubleshooting](/troubleshooting/) for the Repairs issues.

The per-client Download Rate and Upload Rate sensors update on each fast poll only while a burst runs.

## Changes from Home Assistant

When you change a setting from Home Assistant, the integration refreshes the tier that holds that data right away, so the new state appears without waiting for the next poll:

- Most switches, selects, text entities, and time entities refresh the tier that holds their data, which is usually the fast tier. The Bedtime switch, the four bedtime time entities, 802.11r fast transition, Thread Enabled, and Auto-Join Enabled refresh the daily tier.
- The Blocked switch of a client, the content filter switches, and the network's Backup Internet Enabled switch refresh both the fast and daily tiers.
- The `eero.set_blocked_apps` action refreshes the fast tier. The reservation, port forward, and custom DNS actions refresh the daily tier.

Some changes do not refresh right away. Their state appears on the next poll of their tier:

- The Local DNS Caching switch, which also restarts every eero a few minutes later.
- The IPv6 Enabled switch.
- The MLO mode select.
- The Reboot, Run Speed Test, and Run Internet Backup Test buttons.
- The firmware update install.

After `eero.set_custom_dns` runs, the DNS mode sensor and the Local DNS Caching switch update on the next fast poll, because they read the fast tier.

### Skipped writes

A change that matches the current state is not sent. For example, turning on a switch that is already on sends nothing. The same applies to:

- Reservations with the same IP address and MAC address as an existing one.
- Port forwards with the same IP address, ports, and protocol as an existing one.
- Custom DNS settings that already match, for each address family separately. A custom DNS write that changes nothing is not sent, because each DNS write restarts every eero.
- A guest network password that matches the stored password.

The `eero.set_blocked_apps` action always sends its request, because it replaces the whole list.

## Rate limits and retries

eero limits how many requests an account can make. When a tier is rate-limited or fails, the integration changes its schedule as follows.

| Tier | Next poll after a rate limit | Next poll after another failure |
| --- | --- | --- |
| Fast | The interval doubles on each limited poll, up to 15 minutes. If the API's `Retry-After` value is longer, the next poll waits that long, up to one hour. | The normal interval. |
| Hourly and daily | 5 minutes, then 10, then 15 minutes. If the API's `Retry-After` value is longer, the next poll waits that long, up to one hour. | 5 minutes, then 10, then 15 minutes. |

The retry steps for the hourly and daily tiers never wait longer than the tier's normal interval.

The live usage burst is different. After a rate limit, its next burst for that network waits at least 60 seconds, or longer if `Retry-After` asks for it. The one-hour cap does not apply to the burst.

After the next successful poll, each tier returns to its normal interval. The rate-limit message shows the number of seconds until the next poll:

> Rate limited by the eero API; the next poll is in 900 seconds.

While a tier is failing, its entities are unavailable. They recover on the next successful poll.

## Setup and failures

- **Setup:** the fast tier must succeed for the integration to load. If the fast tier fails, Home Assistant retries setup later. If the stored session has expired, the integration starts reauthentication.
- **Hourly and daily tiers at setup:** setup waits only for the fast tier. The hourly and daily tiers are read for the first time right after setup, in the background, so Home Assistant's startup does not wait for them. Until that first read arrives, their entities are unavailable, and the entities that need one of their values, such as a client's **Blocked** switch, are added when it arrives. Neither ever shows a guessed state: a blocked client is never shown as unblocked while the block list is being read. A failure does not stop setup. The entities of that tier stay unavailable until its next successful poll.
- **Requests in parallel:** each tier reads its networks, and the independent reads of each network, at the same time, with at most four of a poll's requests in flight for the account. When one read fails, the poll's other reads are cancelled, so an expired session or a rate limit isn't answered with more requests. A change made from Home Assistant doesn't wait behind a poll.
- **Failed polls:** entities of the failing tier become unavailable. The integration does not show stale values.
- **Expired session:** the integration starts reauthentication. See [Reconfigure](/configuration/reconfigure/#sign-in-again).

## New devices

- **Clients:** with the exclude filter, a client that joins the network gets its entities on the next fast poll, without a reload. With the include filter, only the clients you selected get entities.
- **eero ports:** a new port appears after the next daily poll, or after a daily refresh that a write triggers.
- **eero Plus:** when a network becomes entitled to eero Plus, its eero Plus entities appear without a reload, on the next daily poll, which reads the entitlements. When the entitlements can't be read, the integration goes by the network's eero Plus status instead, and they appear on the next fast poll. After a restart, eero Plus entities are added once the daily tier's first read arrives.

## Next steps

- [Setup walkthrough](/configuration/setup/): the polling settings in the advanced options step.
- [Reconfigure](/configuration/reconfigure/): change the polling interval and timeout.
- [Troubleshooting](/troubleshooting/): entities are unavailable, or the log shows rate limiting.
