---
title: Setup walkthrough
description: Every step of the eero integration setup flow in order, with the exact field labels, defaults, limits, units, the steps that appear per network, and the error and abort messages you can see.
---

Setup adds an eero account to Home Assistant and chooses what the integration creates for it. This page lists each step in the order you see it, with its fields, defaults, and limits. To set up the integration for the first time, follow the [quick start](/getting-started/quick-start/).

Setup asks about each selected network in turn. The resources, activity, and miscellaneous steps repeat for each network you select.

## Steps at a glance

| Order | Step title | Shown |
| --- | --- | --- |
| 1 | Login to Eero account | Once |
| 2 | Verify Eero account | Once |
| 3 | Select Eero networks | Once |
| 4 | Select network resources | Once per selected network |
| 5 | Select activity metrics | Once per selected network |
| 6 | Miscellaneous options | Once per selected network |
| 7 | Advanced options | Once |

Each per-network step shows the network's name in its description, as `Network: Home`, for example.

## Login to Eero account

Enter the account's login. The integration asks eero to send a one-time code to it. No password is requested.

| Field | Label | Required | Notes |
| --- | --- | --- | --- |
| `login` | Login (email or SMS phone number) | Yes | An email address, or a phone number with its country code, such as `+15555550100`. |

If eero does not accept the login, the form shows the error **Invalid login**.

## Verify Eero account

Enter the code that eero sent to the login.

| Field | Label | Required | Notes |
| --- | --- | --- | --- |
| `code` | Verification code | Yes | A number. The step's description names the login that received the code. |

If the code is not accepted, the form shows **Invalid code**.

After the code is accepted, the integration reads the networks on the account. This can take a while on an account with many networks. If an entry for the same eero account already exists, setup stops. See [Errors and abort messages](#errors-and-abort-messages).

## Select Eero networks

Choose the networks on the account to add.

| Field | Label | Default | Notes |
| --- | --- | --- | --- |
| `networks` | Networks | Every network on the account | A dropdown. Each network appears once, even when the account owns it and also administers it through eero Multi-Admin. Unselected networks are not added. |

Each network's name in the dropdown can include its nickname and location, such as `Home "Main house" (Example City, Example Region)`. The integration uses the plain network name for devices and for the `target_network` field of actions.

## Select network resources

This step appears once for each selected network. It chooses the eeros, profiles, and clients that get a device.

| Field | Label | Default | Options or behavior |
| --- | --- | --- | --- |
| `eeros` | Eero devices | Every eero | Eeros are listed by their location name. |
| `profiles` | Profiles | Every profile | Profiles are listed by name. |
| `wired_clients` | Wired clients | None | Listed as `name (MAC address)`. With **Include selected**, these get entities. With **Exclude selected**, these are left out. |
| `wired_clients_filter` | Wired clients filter behavior | **Include selected** | **Include selected**: only the selected wired clients get entities. **Exclude selected**: every wired client gets entities, except the selected ones. |
| `wireless_clients` | Wireless clients | None | Same format as wired clients. |
| `wireless_clients_filter` | Wireless clients filter behavior | **Include selected** | Same two options as the wired filter, for wireless clients. |
| `backup_networks` | Backup Networks | Every backup network | Shown only on a network with eero Plus. |

With **Include selected** and no clients selected, no client gets an entity. With **Exclude selected** and no clients selected, every client gets entities, including clients that join later. See [Quick start](/getting-started/quick-start/#track-every-client) for the steps.

## Select activity metrics

This step appears once for each selected network. Every field is optional, and none is selected by default. Each selected metric adds sensors and makes extra requests to eero. See [Data updates and polling](/configuration/data-updates/) for the request cost.

| Field | Label | Shown when | Options |
| --- | --- | --- | --- |
| `network` | Network | Always | Network-wide metrics. |
| `eeros` | Eero devices | At least one eero is selected | Per-eero data usage. |
| `profiles` | Profiles | At least one profile is selected | Per-profile metrics. |
| `clients` | Clients | At least one client is selected in the list | Per-client metrics. |

The options offered depend on whether the network has eero Plus:

- **Without eero Plus:** Data Usage (Week), Unprofiled Data Usage Day, Eeros Data Usage Summary Day, App Events, and Unread Notifications.
- **With eero Plus:** the options above, plus Data Usage (Day), Data Usage (Month), Ad Blocks (Day), Ad Blocks (Week), Ad Blocks (Month), Scans (Day), Scans (Week), Scans (Month), Threat Blocks (Day), Threat Blocks (Week), and Threat Blocks (Month).

The Clients field appears only when at least one wired or wireless client is in the selected list of **Select network resources**. With an **Exclude selected** filter and no clients selected, the field is hidden, even though every client gets entities.

Unprofiled Data Usage Day, Eeros Data Usage Summary Day, App Events, and Unread Notifications produce an entity only on the network device. Selecting them under profiles or clients still makes the requests, without creating entities.

## Miscellaneous options

This step appears once for each selected network.

| Field | Label | Default | Limits |
| --- | --- | --- | --- |
| `consider_home` | Consider home interval (applicable to device tracker entities only) | 0 minutes | 0 to 30 minutes, in steps of 1 minute. |
| `prefix_network_name` | Add network name as a prefix for all non-network entities | On | Adds the network name in front of device names, such as `Home Kids`. |
| `suffix_connection_type` | Add connection type (wired or wireless) as a suffix for all client devices and entities | On | Adds `(Wired)` or `(Wireless)` to client device names. |

The consider home interval controls how long a device tracker stays `home` after the device stops being connected. See [Track presence](/guides/presence/).

## Advanced options

This step appears once, after the per-network steps.

| Field | Label | Default | Limits |
| --- | --- | --- | --- |
| `save_responses` | Save redacted server responses to .storage/eero_responses | Off | On or off. See [Diagnostics for bug reports](/guides/bug-reports/). |
| `scan_interval` | Polling interval | 300 seconds | 60 to 600 seconds, in steps of 30 seconds. |
| `timeout` | Polling timeout | 30 seconds | 10 to 30 seconds, in steps of 5 seconds. |

The polling interval sets how often the fast tier runs. The timeout is how long the integration waits for eero before it gives up on a request. The polling timeout must be less than the polling interval. The field limits already keep the timeout below the interval, so you do not normally see that error. See [Data updates and polling](/configuration/data-updates/).

After you select **Submit** on this step, setup creates the entry.

## Errors and abort messages

These messages appear during setup. The text is exactly as shown in Home Assistant.

| Message | Where it appears | Meaning |
| --- | --- | --- |
| Invalid login | Login step (form error) | eero did not accept the login. |
| Invalid code | Verify step (form error) | eero did not accept the verification code. |
| Polling timeout should be set less than scan interval in order to avoid potential problems. | Advanced options (form error) | The polling timeout is not less than the polling interval. The field limits make this hard to trigger. |
| The desired network is already configured | Abort | An entry for this eero account already exists. The text says "network", but the check is per account. |
| Could not read the account's networks from the eero API. Try again later. | Abort | The integration could not read the networks after the code was accepted. |
| A setup or account change for this account is already in progress | Abort | Another setup or account change for the same account is running. |

For the messages that appear when you change an entry after setup, see [Reconfigure](/configuration/reconfigure/).

## Next steps

- [Options flow](/configuration/options/): change the networks, resources, and settings after setup.
- [Data updates and polling](/configuration/data-updates/): what each polling interval refreshes.
- [Quick start](/getting-started/quick-start/): add the integration and find your first entities.
