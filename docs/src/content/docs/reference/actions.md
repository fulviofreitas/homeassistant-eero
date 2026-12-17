---
title: Actions
description: Reference for the 19 eero actions, set blocked apps, create, update, and delete DHCP reservations, create, update, and delete port forwards, set custom DNS, set a device's nickname, type, and profile, or pause or block it, and manage profiles and their scheduled pauses, with every field, its type and default, a complete YAML example, skip and refresh behavior, and the exact error messages.
---

The integration adds 19 actions in the `eero` domain. Each action is available as soon as the integration is installed. Each one runs on every loaded config entry, and skips an entry that is not loaded. Use them in automations, scripts, or **Developer tools** > **Actions**.

The field descriptions below come from the integration's `services.yaml` and `strings.json`. The first six actions define no selectors, so the UI shows plain text inputs for their fields. `eero.update_reservation` and `eero.update_port_forward` use text, number, and boolean selectors. `eero.set_device_nickname`, `eero.set_device_type`, `eero.set_device_profile`, `eero.pause_device`, and `eero.block_device` use device, entity, text, select, and boolean selectors. The six profile and scheduled pause actions use text, select, time, and boolean selectors.

## Common behavior

These rules apply to all 19 actions, except where the sections for the five device actions, `eero.set_device_nickname`, `eero.set_device_type`, `eero.set_device_profile`, `eero.pause_device`, and `eero.block_device`, and [Profiles and scheduled pauses](#profiles-and-scheduled-pauses), say otherwise: those act on one device or profile, and fail when none matches.

- **Targets.** `target_network` takes one network name or ID, or a list of them. A network matches when its numeric ID or its exact name, which is case-sensitive, equals the value. The nickname and the city shown in the setup flow do not match.
- **Empty list.** An empty list passes validation and matches every network. This also applies to fields marked required. Do not rely on an empty list to target a specific network.
- **No match.** A value that matches no network does nothing and does not raise an error. The action still requests a refresh.
- **Partial failures.** Each target is tried, even when an earlier target fails. When every target has finished, the action raises one error. If any target had an expired session, the error is `auth_failed`, and the integration starts re-authentication. Otherwise the error is `api_error`, and its text joins the individual error messages with `; `.
- **Refresh.** `eero.set_blocked_apps`, `eero.set_device_nickname`, `eero.set_device_type`, `eero.set_device_profile`, `eero.pause_device`, and the three profile actions refresh the fast tier. `eero.block_device` refreshes both tiers. The other ten actions refresh the daily tier. The refresh runs even when nothing was sent, except for the five device actions, which skip it when the device already has the value, and `eero.rename_profile`, which skips it when the profile already has the name. An action that fails before it writes anything, such as one that finds no profile, doesn't refresh. The **DNS mode** sensor and the **Local DNS Caching** switch read the fast tier, so after `eero.set_custom_dns` they update on the next fast poll.
- **Return data.** No action returns data.
- **Retries.** Home Assistant does not retry a failed action. Do not retry a write in a loop or on a schedule.

<span class="api-tag api-tag--write">write</span> marks every action on this page as one that changes the network. <span class="api-tag api-tag--reboot">restarts mesh</span> marks `eero.set_custom_dns`, the only action that restarts every eero.

## `eero.set_blocked_apps`

<span class="api-tag api-tag--write">write</span>

Sets the list of blocked apps for each matching profile. The list you give replaces the profile's current list, so an empty list unblocks every supported app. The integration does not check for eero Plus before it calls the eero API. If the API rejects the call, you see the `api_error` message.

The action affects only the profiles that are selected in the resources step for each entry and that match `target_profile`. It always sends the list, because it does not compare it with the current one. It refreshes the fast tier.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `blocked_apps` | List of strings. A single string is accepted. | Yes | None | None (plain input) | Apps to block. Each value must be one of the values in the list below. An empty list unblocks all supported apps. |
| `target_profile` | List of strings | No | All configured profiles | None (plain input) | Name or ID of each profile to change. |
| `target_network` | List of strings | No | All networks | None (plain input) | Name or ID of each network that holds the profiles. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.set_blocked_apps
data:
  blocked_apps:
    - tiktok
    - roblox
  target_profile: Kids
  target_network: Home
```

<details>
<summary>Valid blocked_apps values</summary>

The integration accepts 72 values. They are case-sensitive, and `last.fm` contains a dot.

- `activision_blizzard`
- `alibaba`
- `amazon`
- `amazon_video`
- `apple`
- `apple_itunes`
- `audible`
- `badoo`
- `blizzard`
- `bytedance`
- `cbs`
- `clash_of_clans`
- `clash_royale`
- `costco`
- `craigslist`
- `discord`
- `disney`
- `disney_plus`
- `disqus`
- `ebay`
- `electronic_arts`
- `epic_games`
- `etsy`
- `facebook`
- `facebook_messenger`
- `gmail`
- `google_hangouts`
- `google_voice`
- `hbo`
- `hulu`
- `iheartradio`
- `instagram`
- `kik`
- `last.fm`
- `linkedin`
- `microsoft_outlook`
- `microsoft_teams`
- `minecraft`
- `netflix`
- `nintendo`
- `okcupid`
- `pandora`
- `pinterest`
- `playstation`
- `plex`
- `reddit`
- `roblox`
- `signal`
- `skype`
- `slack`
- `snapchat`
- `soundcloud`
- `spotify`
- `steam`
- `stream`
- `target`
- `ticketmaster`
- `tiktok`
- `tinder`
- `tumblr`
- `twitch`
- `twitter`
- `ubisoft`
- `vimeo`
- `walmart`
- `wechat`
- `whatsapp`
- `xbox`
- `xbox_live`
- `yahoo_mail`
- `youtube`
- `zoom_video`

</details>

**Errors**

- `auth_failed`: "The eero session has expired. Sign in again from the integration page."
- `api_error`: "The eero API rejected the request: {error}"
- A value outside the list fails validation. Home Assistant reports it as invalid data, and the integration does not translate that message.

## `eero.create_reservation`

<span class="api-tag api-tag--write">write</span>

Creates a DHCP reservation on each matching network. The integration checks the reservations it read in the last daily poll. If a reservation with the same IP address and the same MAC address already exists, it sends nothing for that network. The MAC address comparison is exact, so its letter case and separators must match the value the API reports. The integration does not check that the IP address is valid.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `target_network` | List of strings | Yes | None | None (plain input) | Name or ID of each network that gets the reservation. |
| `ip` | String | Yes | None | None (plain input) | The reserved IP address. |
| `mac` | String | Yes | None | None (plain input) | The device's MAC address. |
| `description` | String | No | Not sent | None (plain input) | A label for the reservation. |
| `public_static_ip` | Boolean | No | Not sent | None (plain input) | Whether the reservation also gets a public static IP. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.create_reservation
data:
  target_network: Home
  ip: 192.0.2.50
  mac: "00:00:5e:00:53:01"
  description: Office printer
  public_static_ip: false
```

**Errors:** the same two errors as `eero.set_blocked_apps`: `auth_failed` and `api_error`.

## `eero.delete_reservation`

<span class="api-tag api-tag--write">write</span>

Deletes a DHCP reservation by its ID from each matching network. The integration does not check whether the reservation exists, so it always sends the request.

Use the reservation's ID, not an IP address. The `reservations` attribute of the network's **Reservations** sensor maps each ID to its description, for example `1234567: Office printer`. The `services.yaml` example suggests an IP address is also accepted. The integration treats the value as an ID only.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `target_network` | List of strings | Yes | None | None (plain input) | Name or ID of each network that holds the reservation. |
| `reservation` | String | Yes | None | None (plain input) | The reservation's ID. |
| `delete_forwards` | Boolean | No | Not sent | None (plain input) | Whether to also delete the port forwards that point at this reservation's IP address. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.delete_reservation
data:
  target_network: Home
  reservation: "1234567"
  delete_forwards: true
```

**Errors:** the same two errors as `eero.set_blocked_apps`: `auth_failed` and `api_error`.

## `eero.create_port_forward`

<span class="api-tag api-tag--write">write</span>

Creates a port forward on each matching network. If the daily poll shows a forward with the same IP address, client port, gateway port, and protocol, the integration sends nothing for that network. The port fields accept 1 to 65535, and the integration does not check that the protocol is `tcp` or `udp`.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `target_network` | List of strings | Yes | None | None (plain input) | Name or ID of each network that gets the forward. |
| `ip` | String | Yes | None | None (plain input) | The internal IP address to forward to. |
| `client_port` | Integer, 1 to 65535 | Yes | None | None (plain input) | The internal port to forward to. |
| `gateway_port` | Integer, 1 to 65535 | Yes | None | None (plain input) | The external port to forward from. |
| `protocol` | String | Yes | None | None (plain input) | The protocol, such as `tcp` or `udp`. |
| `description` | String | No | Not sent | None (plain input) | A label for the forward. |
| `enabled` | Boolean | No | `true` | None (plain input) | Whether the forward is active. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.create_port_forward
data:
  target_network: Home
  ip: 192.0.2.50
  client_port: 8080
  gateway_port: 8080
  protocol: tcp
  description: Home server
  enabled: true
```

**Errors:** the same two errors as `eero.set_blocked_apps`: `auth_failed` and `api_error`.

## `eero.delete_port_forward`

<span class="api-tag api-tag--write">write</span>

Deletes a port forward by its ID from each matching network. The integration does not check whether the forward exists, so it always sends the request.

The forward's ID is the key of the `forwards` attribute of the network's **Port forwards** sensor. The attribute maps each ID to its description.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `target_network` | List of strings | Yes | None | None (plain input) | Name or ID of each network that holds the forward. |
| `forward` | String | Yes | None | None (plain input) | The forward's ID. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.delete_port_forward
data:
  target_network: Home
  forward: "7654321"
```

**Errors:** the same two errors as `eero.set_blocked_apps`: `auth_failed` and `api_error`.

## `eero.update_reservation`

<span class="api-tag api-tag--write">write</span>

Changes one DHCP reservation, found by its ID, on each matching network. Fields you leave out keep their value. The integration handles the call in this order:

1. It reads the network's reservations from eero, not from the last daily poll. When no reservation has the ID, nothing is written to that network. A network without the ID is not an error while another targeted network has it; when none has it, the action fails with the not-found error below once every network has been tried.
2. It sends nothing when the reservation already has every value you gave.
3. It sends the reservation whole: every field it has, with your changes on top. eero-api passes the body through unchanged, and whether eero's update merges or replaces the entry is not documented, so a field you leave out is sent with its current value.
4. It reads the reservation back, up to three times, two seconds apart. eero can answer a write it does not apply, and eero-api has not confirmed this write against a live network, so the read-back is what shows the change took. If eero still reports the old values, the network fails with `api_error`.
5. It refreshes the daily tier.

MAC addresses, IP addresses, protocols, ports, and on/off fields are compared and sent in one form: a MAC address as lowercase pairs separated by colons, such as `00:00:5e:00:53:01`, a protocol in lowercase, an IP address as Python's `ipaddress` writes it, ports as integers, and `public_static_ip` and `enabled` as booleans. A value in another letter case, with other separators, or stored as text therefore counts as the same value. A MAC address must have exactly 12 hex digits, with `:`, `-` or `.` as separators.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `target_network` | List of strings | Yes | None | Text | Name or ID of each network that holds the reservation. |
| `reservation` | String | Yes | None | Text | The reservation's ID, from the `reservations` attribute of the **Reservations** sensor. |
| `ip` | String | At least one of `ip`, `mac`, `description`, `public_static_ip` | Unchanged | Text | The new reserved IP address. |
| `mac` | String | | Unchanged | Text | The new MAC address, in any notation. |
| `description` | String | | Unchanged | Text | The new label. |
| `public_static_ip` | Boolean | | Unchanged | Boolean | Whether the reservation also gets a public static IP. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.update_reservation
data:
  target_network: Home
  reservation: "1234567"
  ip: 192.0.2.51
```

**Errors:**

- `No DHCP reservation with ID <reservation> on <network>.` when the ID is not found on any targeted network. Another network's `api_error` or `auth_failed` is raised instead, when there is one.
- `api_error` with `eero accepted the reservation update but still reports the old values` when the read-back never shows the change.
- `api_error` with `eero accepted the reservation update but no longer lists reservation <reservation>` when the reservation is gone on the read-back.
- `auth_failed`, as for `eero.set_blocked_apps`.
- A call without any of the four value fields fails validation.

## `eero.update_port_forward`

<span class="api-tag api-tag--write">write</span>

Changes one port forward, found by its ID, in the same way as [`eero.update_reservation`](#eeroupdate_reservation): read fresh, skipped when nothing changes, sent whole, read back, and followed by a daily refresh.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `target_network` | List of strings | Yes | None | Text | Name or ID of each network that holds the forward. |
| `forward` | String | Yes | None | Text | The forward's ID, from the `forwards` attribute of the **Port forwards** sensor. |
| `ip` | String | At least one of `ip`, `client_port`, `gateway_port`, `protocol`, `description`, `enabled` | Unchanged | Text | The new internal IP address. |
| `client_port` | Integer, 1 to 65535 | | Unchanged | Number, 1 to 65535 | The new internal port. |
| `gateway_port` | Integer, 1 to 65535 | | Unchanged | Number, 1 to 65535 | The new external port. |
| `protocol` | String | | Unchanged | Text | The new protocol, such as `tcp` or `udp`. |
| `description` | String | | Unchanged | Text | The new label. |
| `enabled` | Boolean | | Unchanged | Boolean | Whether the forward is active. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.update_port_forward
data:
  target_network: Home
  forward: "7654321"
  enabled: false
```

**Errors:** as for `eero.update_reservation`, with these messages: `No port forward with ID <forward> on <network>.` and `eero accepted the forward update but still reports the old values`.

## `eero.set_custom_dns`

<span class="api-tag api-tag--write">write</span> <span class="api-tag api-tag--reboot">restarts mesh</span>

:::caution[Restarts the mesh]
Every DNS write reboots every eero on the network a few minutes after the change. Devices can lose their connection while the mesh restarts. The action sends at most one write per network, and it sends nothing when the network already has the requested settings. Do not retry this action in a loop or on a schedule.
:::

Sets the custom DNS servers for each matching network, or switches the network back to automatic DNS. The integration handles each network in this order:

1. It reads the DNS settings the network already has.
2. If `automatic` is `true`, it ignores `ipv4` and `ipv6`. It sends nothing when both address families are already automatic. Otherwise it sends one write that switches to automatic.
3. Otherwise, it compares each supplied address family with the current custom servers. The comparison ignores the order of the servers and treats IPv6 addresses in their full and compressed forms as equal. A family that already matches is not sent. The addresses of the families that changed go in one write. A family you do not supply is left unchanged.
4. If nothing changed, it sends nothing. If the call has neither `ipv4`, `ipv6`, nor `automatic: true`, the action does nothing.
5. It refreshes the daily tier.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `target_network` | List of strings | Yes | None | None (plain input) | Name or ID of each network to change. |
| `ipv4` | List of strings | No | Not sent | None (plain input) | IPv4 DNS server addresses. A family you do not supply is left unchanged. |
| `ipv6` | List of strings | No | Not sent | None (plain input) | IPv6 DNS server addresses. A family you do not supply is left unchanged. |
| `automatic` | Boolean | No | `false` | None (plain input) | Switches both address families back to automatic (ISP-provided) DNS. Ignores `ipv4` and `ipv6`. |

Write each address as its own list item. The `services.yaml` example shows one comma-separated string. The integration does not split strings on commas, so that string is sent as one address.

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.set_custom_dns
data:
  target_network: Home
  ipv4:
    - 192.0.2.53
    - 192.0.2.54
  ipv6:
    - "2001:db8::53"
```

To switch back to automatic DNS:

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.set_custom_dns
data:
  target_network: Home
  automatic: true
```

**Errors:** the same two errors as `eero.set_blocked_apps`: `auth_failed` and `api_error`.

## `eero.set_device_nickname`

<span class="api-tag api-tag--write">write</span>

Sets the name the eero app shows for one device on the network. The integration handles the call in this order:

1. It finds the device. Name it with any of `mac`, `ip`, `device_id`, or `entity_id`; at least one is required. When several are given, the device must match all of them. Every device the network reports is searched, including devices that have no entities in Home Assistant, so a device that has just joined can be named right away.
2. It fails without writing when no device matches, or when more than one does. eero keeps the last IP address of an offline device, so an IP address alone can match two devices.
3. It sends nothing when the device already has the name. Leading and trailing spaces are removed from `nickname` first.
4. It writes the name and refreshes the fast tier.

`device_id` can be the eero client's own device, or any Home Assistant device that lists the client's MAC address, such as an ESPHome node. When the client has a device of its own in Home Assistant, the action renames that device too, unless you renamed the device in Home Assistant yourself. Its entity IDs don't change.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `nickname` | String, at least one character | Yes | None | Text | The new name. |
| `mac` | String | No | Not used | Text | The device's MAC address, in any notation. |
| `ip` | String | No | Not used | Text | The device's current IP address. |
| `device_id` | String | No | Not used | Device | A Home Assistant device: an eero client, or any device that lists the client's MAC address. |
| `entity_id` | String | No | Not used | Entity | An entity of the device, instead of the device itself. |
| `target_network` | List of strings | No | All networks | Text | Name or ID of each network to look for the device on. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.set_device_nickname
data:
  mac: "00:00:5e:00:53:10"
  nickname: Office printer
```

**Errors:**

- `No device on the eero network matches <device>.` when no device matches.
- `<count> devices on the eero networks match <device>; also give a MAC address or a target network.` when more than one device matches.
- `<entity_id> does not belong to a device.` when `entity_id` has no device.
- `auth_failed` and `api_error`, as for `eero.set_blocked_apps`.

## `eero.set_device_type`

<span class="api-tag api-tag--write">write</span>

Sets the type the eero app shows for one device, which sets its category and icon. The device is found as for [`eero.set_device_nickname`](#eeroset_device_nickname), with the same errors. Nothing is sent when the device already has the type. The action refreshes the fast tier.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `device_type` | String | Yes | None | Select | The new type. Valid values: `air_conditioner`, `air_purifier`, `alarm_system`, `audio`, `bed`, `cable_box`, `car`, `coffee_maker`, `desktop_computer`, `digital_assistant`, `door_bell`, `door_lock`, `e_reader`, `exercise_bike`, `fan`, `game_console`, `garage_door`, `generic`, `hard_drive`, `hub`, `laptop_computer`, `light`, `media_streamer`, `network_equipment`, `oven`, `pet_device`, `phone`, `plug`, `printer`, `refrigerator`, `remote`, `scale`, `security_camera`, `smoke_detector`, `sprinkler`, `tablet`, `television`, `thermostat`, `toaster`, `vacuum`, `washer_dryer`, `watch`. |
| `mac`, `ip`, `device_id`, `entity_id`, `target_network` | | No | | | As for `eero.set_device_nickname`. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.set_device_type
data:
  ip: 192.0.2.10
  device_type: printer
```

## `eero.set_device_profile`

<span class="api-tag api-tag--write">write</span>

Moves one device into a profile. The device is found as for [`eero.set_device_nickname`](#eeroset_device_nickname), with the same errors, so it can be any device on the network, including one that has no entities. The integration handles the call in this order:

1. It reads the network's profiles from eero, with their device lists. A profile is changed by sending its whole device list, so the action fails without writing when the profiles cannot be read.
2. It finds the profile by its ID, or else by its name, without regard to case. When no profile matches, or more than one has the name, it fails without writing.
3. It sends nothing, and does not refresh, when the device is already in that profile, and in no other.
4. It writes only the profile the device joins. A device has one profile, so eero takes it out of the old one, as with the device's **Profile** select.
5. It reads the profiles back, up to three times, two seconds apart, and fails if the device is not in the new profile, or is still in the old one.
6. It refreshes the fast tier.

A device cannot be taken out of every profile. eero refuses the write that drops a device from a profile's list, so `none`, `unassigned`, an empty value, and `null` are refused with that reason; move the device into another profile instead. A profile that is actually named `none` or `unassigned` is that profile.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `profile` | String | Yes | None | Text | The profile's name or ID. |
| `mac`, `ip`, `device_id`, `entity_id`, `target_network` | | No | | | As for `eero.set_device_nickname`; at least one of `mac`, `ip`, `device_id`, `entity_id` is required. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.set_device_profile
data:
  mac: "00:00:5e:00:53:10"
  profile: Kids
```

**Errors:** the errors of `eero.set_device_nickname`, and:

- `eero does not let a device be taken out of every profile from Home Assistant. Move it into another profile instead.` for `none`, `unassigned`, an empty value, or `null`.
- `No eero profile matches <profile>.` when no profile matches.
- `<count> eero profiles are named <profile>; give the profile's ID, or rename one in the eero app.` when more than one profile has the name.
- `api_error` when eero does not apply the move.

## `eero.pause_device`

<span class="api-tag api-tag--write">write</span>

Pauses or resumes one device's internet access, like the device's **Paused** switch. The device stays connected to the network. The device is found as for [`eero.set_device_nickname`](#eeroset_device_nickname), with the same errors. Nothing is sent when the device is already in that state. The action refreshes the fast tier.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `paused` | Boolean | Yes | None | Boolean | `true` to pause, `false` to resume. |
| `mac`, `ip`, `device_id`, `entity_id`, `target_network` | | No | | | As for `eero.set_device_nickname`. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.pause_device
data:
  ip: 192.0.2.10
  paused: true
```

## `eero.block_device`

<span class="api-tag api-tag--write">write</span>

Blocks one device from the network, or unblocks it, like the device's **Blocked** switch. The device is found as for [`eero.set_device_nickname`](#eeroset_device_nickname), with the same errors. The integration reads the block list from eero first, every time, rather than use the daily tier's copy, which can be up to a day old. Nothing is sent when the block list already shows the state you asked for. After a change the action refreshes the fast and daily tiers, as the **Blocked** switch does, since blocking changes the device list too. A blocked device stays in eero's device list, so it can be unblocked with this action.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `blocked` | Boolean | Yes | None | Boolean | `true` to block, `false` to unblock. |
| `mac`, `ip`, `device_id`, `entity_id`, `target_network` | | No | | | As for `eero.set_device_nickname`. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.block_device
data:
  mac: "00:00:5e:00:53:10"
  blocked: true
```

## Profiles and scheduled pauses

The six actions below act on one profile, found by its name or its ID, except `eero.create_profile`, which acts on each matching network. These rules apply to all six:

- **Finding the profile.** The integration reads the profiles of every matching network from eero, not from the last poll, so it finds any profile, including profiles that are not selected in the resources step. An ID match wins. Otherwise the name is compared without regard to case or surrounding spaces. `target_network` is optional and defaults to every network.
- **No guessing.** When no profile matches, or more than one does, the action fails without writing. Two profiles, or two pauses of one profile, can share a name; give the ID or a `target_network` instead.
- **Unreadable networks.** A network whose profiles cannot be read doesn't stop a search by ID, since IDs are unique. A search by name fails with that network's error instead: the unread network could have a profile of that name too, and acting on the one found would be a guess.
- **Refresh.** The three scheduled pause actions refresh the daily tier, where scheduled pauses are read. The three profile actions refresh the fast tier.

A scheduled pause named "Bedtime" on Monday to Friday, or on Saturday and Sunday, is the one the profile's Bedtime entities show and change. They find it by that name and those days, so:

- `eero.update_schedule` can change its times and turn it on or off, but refuses a new name or other days.
- `eero.delete_schedule` refuses it: turn it off with the profile's **Bedtime** switch instead.
- `eero.create_schedule` and `eero.update_schedule` refuse a second Bedtime pause on the same days.

## `eero.create_schedule`

<span class="api-tag api-tag--write">write</span>

Adds a scheduled pause to a profile: every device in the profile loses internet access on the given days between `start` and `end`. The integration reads the profile's pauses first. When one already has the same name, days, and times, it sends nothing, or, if that pause's enabled state differs from `enabled`, changes only that. The name is compared without regard to case, and the days in any order. A day given twice counts once.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `profile` | String | Yes | None | Text | The profile's name or ID. |
| `name` | String, at least one character | Yes | None | Text | The pause's name. |
| `days` | List of weekdays | Yes | None | Select, multiple | One or more of `monday`, `tuesday`, `wednesday`, `thursday`, `friday`, `saturday`, `sunday`, in any case. |
| `start` | Time | Yes | None | Time | When the pause starts, such as `"16:00"`. eero keeps pause times to the minute, so a time with seconds other than `:00` is refused. |
| `end` | Time | Yes | None | Time | When the pause ends. |
| `enabled` | Boolean | No | `true` | Boolean | Whether the pause is active. |
| `target_network` | List of strings | No | All networks | Text | Name or ID of each network to look for the profile on. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.create_schedule
data:
  profile: Kids
  name: Homework
  days: [monday, tuesday, wednesday, thursday]
  start: "16:00"
  end: "18:00"
```

**Errors:**

- `No eero profile matches <profile>.` when no profile matches.
- `<count> eero profiles are named <profile>; give the profile's ID, or rename one in the eero app.` when more than one profile matches.
- `A scheduled pause can't start and end at the same time (<time>).` when `start` and `end` are equal.
- `The profile <profile> already has a Bedtime pause on these days, which the Bedtime entities control. Change that one instead, or give this pause another name.` when the pause would be a second Bedtime pause.
- `auth_failed` and `api_error`, as for `eero.set_blocked_apps`. A network whose profiles can't be read fails a search by name with `api_error`.

## `eero.update_schedule`

<span class="api-tag api-tag--write">write</span>

Changes a scheduled pause, found by its ID or its name. eero replaces the whole pause on every change, so eero-api reads it again and sends all of its fields; a field you leave out keeps its value. That read and the write are not one step, so a change made in the eero app at the same moment can be overwritten. Nothing is sent when nothing changes.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `profile` | String | Yes | None | Text | The profile's name or ID. |
| `schedule` | String | Yes | None | Text | The pause's ID or name, from the `schedules` attribute of the profile's **Scheduled pauses** sensor, which is disabled by default. |
| `name`, `days`, `start`, `end`, `enabled` | As for `eero.create_schedule` | At least one | Unchanged | As for `eero.create_schedule` | The new values. |
| `target_network` | List of strings | No | All networks | Text | As for `eero.create_schedule`. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.update_schedule
data:
  profile: Kids
  schedule: Homework
  end: "18:30"
```

**Errors:** the errors of `eero.create_schedule`, and:

- `The profile <profile> has no scheduled pause <schedule>.` when no pause matches.
- `<count> scheduled pauses of the profile <profile> match <schedule>; give the pause's ID.` when more than one pause has the name.
- `This pause is the Bedtime of the profile <profile>, and the Bedtime entities find it by its name and days. Change its times, or turn it on or off, instead.` when the change renames a Bedtime pause or moves it to other days.

The start-and-end check applies to the pause as it would be after the change.

## `eero.delete_schedule`

<span class="api-tag api-tag--write">write</span>

Deletes a scheduled pause, found as for `eero.update_schedule`, with the same errors. A profile's Bedtime pause is refused with `This pause is the Bedtime of the profile <profile>. Turn it off with the profile's Bedtime switch instead of deleting it.`

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `profile` | String | Yes | None | Text | The profile's name or ID. |
| `schedule` | String | Yes | None | Text | The pause's ID or name. |
| `target_network` | List of strings | No | All networks | Text | As for `eero.create_schedule`. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.delete_schedule
data:
  profile: Kids
  schedule: Homework
```

## `eero.create_profile`

<span class="api-tag api-tag--write">write</span>

Creates an empty profile on each matching network. The integration reads the network's profiles first, and sends nothing to a network that already has a profile of that name, in any case. To get entities for the new profile, select it in the integration's options. The actions on this page work on it right away.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `target_network` | List of strings | Yes | None | Text | Name or ID of each network that gets the profile. |
| `name` | String, at least one character | Yes | None | Text | The profile's name. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.create_profile
data:
  target_network: Home
  name: Guests
```

**Errors:** `auth_failed` and `api_error`, as for `eero.set_blocked_apps`.

## `eero.rename_profile`

<span class="api-tag api-tag--write">write</span>

Renames a profile. Nothing is sent when the profile already has the name. A name another profile on the network already has, in any case, is refused, so that profiles can still be told apart by name. The profile's entities keep their entity IDs. When the profile is selected in the integration's options, its device in Home Assistant takes the new name at once, unless you renamed the device yourself.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `profile` | String | Yes | None | Text | The profile's name or ID. |
| `name` | String, at least one character | Yes | None | Text | The new name. |
| `target_network` | List of strings | No | All networks | Text | As for `eero.create_schedule`. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.rename_profile
data:
  profile: Kids
  name: Teens
```

**Errors:** the profile errors of `eero.create_schedule`, and `Another eero profile on this network is already named <name>.`

## `eero.delete_profile`

<span class="api-tag api-tag--write">write</span>

Deletes a profile. What eero does with the profile's devices and scheduled pauses hasn't been checked on a live network: eero-api has only confirmed deleting a profile with no devices. A profile that is selected in the integration's options is refused, so that no entity or poll still points at it: remove it from the options first.

| Field | Type | Required | Default | Selector | Description |
| --- | --- | --- | --- | --- | --- |
| `profile` | String | Yes | None | Text | The profile's name or ID. |
| `target_network` | List of strings | No | All networks | Text | As for `eero.create_schedule`. |

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.delete_profile
data:
  profile: Guests
```

**Errors:** the profile errors of `eero.create_schedule`, and `The profile <profile> is configured in the integration's options. Remove it there first, then delete it.` for a selected profile.

## Summary

| Action | Required fields | Optional fields (default) | Refresh | Skips when identical | Restarts mesh |
| --- | --- | --- | --- | --- | --- |
| `eero.set_blocked_apps` | `blocked_apps` | `target_profile` (all profiles), `target_network` (all networks) | Fast | No | No |
| `eero.create_reservation` | `target_network`, `ip`, `mac` | `description`, `public_static_ip` | Daily | Yes, when the IP and MAC match | No |
| `eero.delete_reservation` | `target_network`, `reservation` | `delete_forwards` | Daily | No | No |
| `eero.create_port_forward` | `target_network`, `ip`, `client_port`, `gateway_port`, `protocol` | `description`, `enabled` (`true`) | Daily | Yes, when the IP, ports, and protocol match | No |
| `eero.delete_port_forward` | `target_network`, `forward` | None | Daily | No | No |
| `eero.update_reservation` | `target_network`, `reservation`, and one of `ip`, `mac`, `description`, `public_static_ip` | None | Daily | Yes, when every given value matches | No |
| `eero.update_port_forward` | `target_network`, `forward`, and one of `ip`, `client_port`, `gateway_port`, `protocol`, `description`, `enabled` | None | Daily | Yes, when every given value matches | No |
| `eero.set_custom_dns` | `target_network` | `ipv4`, `ipv6`, `automatic` (`false`) | Daily | Yes, per address family, or when already automatic | Yes, a few minutes after the write |
| `eero.set_device_nickname` | `nickname`, and one of `mac`, `ip`, `device_id`, `entity_id` | `target_network` (all networks) | Fast | Yes, when the name matches | No |
| `eero.set_device_type` | `device_type`, and one of `mac`, `ip`, `device_id`, `entity_id` | `target_network` (all networks) | Fast | Yes, when the type matches | No |
| `eero.set_device_profile` | `profile`, and one of `mac`, `ip`, `device_id`, `entity_id` | `target_network` (all networks) | Fast | Yes, when the device is already in the profile | No |
| `eero.pause_device` | `paused`, and one of `mac`, `ip`, `device_id`, `entity_id` | `target_network` (all networks) | Fast | Yes, when the state matches | No |
| `eero.block_device` | `blocked`, and one of `mac`, `ip`, `device_id`, `entity_id` | `target_network` (all networks) | Fast and daily | Yes, when the block list read from eero matches | No |
| `eero.create_schedule` | `profile`, `name`, `days`, `start`, `end` | `enabled` (`true`), `target_network` (all networks) | Daily | Yes, when the name, days, and times match | No |
| `eero.update_schedule` | `profile`, `schedule`, and one of `name`, `days`, `start`, `end`, `enabled` | `target_network` (all networks) | Daily | Yes, when nothing changes | No |
| `eero.delete_schedule` | `profile`, `schedule` | `target_network` (all networks) | Daily | No | No |
| `eero.create_profile` | `target_network`, `name` | None | Fast | Yes, when the network has a profile of that name | No |
| `eero.rename_profile` | `profile`, `name` | `target_network` (all networks) | Fast | Yes, when the name matches | No |
| `eero.delete_profile` | `profile` | `target_network` (all networks) | Fast | No | No |

The integration does not confirm whether reservation or port forward writes restart the mesh, so those actions carry only the write tag.
