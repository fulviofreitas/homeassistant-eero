---
title: Migration and upgrades
description: How to upgrade homeassistant-eero through the Marketplace or HACS, what happens to existing config entries, and the breaking changes, renamed or removed items, and required actions for each release from 2.4.0 back to 1.9.0, newest first, taken from the project changelog.
---

This page lists what changed in each release that affects an existing installation, newest first. The full history is in the [changelog](https://github.com/fulviofreitas/homeassistant-eero/blob/main/CHANGELOG.md). Version numbers in this page refer to the integration's `manifest.json` version.

## Upgrade the integration

Check that your Home Assistant version is 2026.8.0 or later. The integration requires it.

On Home Assistant 2026.11 or later:

1. Go to **Settings** > **Updates** and open the **eero** update.
2. Install the update, and then restart Home Assistant.

On an earlier version, with HACS:

1. In HACS, open **eero**. HACS shows an update when a new release is available.
2. Select **Download** (or **Update**), and then restart Home Assistant.

If you installed the integration with HACS and then update Home Assistant to 2026.11 or later, the Marketplace takes it over. You do not need to install it again.

The integration upgrades each config entry when it sets up. An entry from data version 1 gets its per-network resource selections rebuilt from the device registry. An entry from data version 2 gets its per-network miscellaneous options built from the former flat options. An entry with a data version newer than 3 does not load.

## Upgrade notes by release

### 3.0.0

- **Removed:** the eero Beacon nightlight controls (mode, brightness, and on and off times) and the port action buttons. Nobody has confirmed on real hardware that they work as intended. Their entities are deleted when you upgrade, so update any automation or dashboard that uses them. The port sensors stay.
- **You can help:** if you have a Beacon or an eero with PoE ports, [issue #97](https://github.com/fulviofreitas/homeassistant-eero/issues/97) has a short test. A confirmed control comes back in a later release.
- **MLO mode:** the select is created disabled on new installations, because changing it restarts every eero. An existing one keeps its current setting. If eero refuses a mode, Home Assistant now shows an error that says so.

### 2.4.0 (2026-12-04)

- **Action needed to hide warnings:** Repairs issue IDs changed. A Repairs warning you ignored before this release can reappear. Ignore it again to hide it.
- Diagnostics show the client filter behavior for each network.
- The count sensors for reservations and port forwards list the IDs in the `reservations` and `forwards` attributes.
- Setup retries when a selected network returns no data.
- Selected legacy clients are kept on upgrade.

### 2.3.4 and 2.3.3 (2026-12-04 and 2026-12-03)

- Update of the `eero-api` package to 8.5.2, then to 8.5.3. No action is needed.

### 2.3.2 (2026-12-01)

- Any 403 response on an optional read is treated as "not readable on this network". It no longer raises a Repairs issue.

### 2.3.1 (2026-12-01)

- A backup read that times out is skipped, so the daily tier still succeeds.

### 2.3.0 (2026-12-01)

- **Action needed:** **Reconfigure** is now a menu with two items. **Polling settings** holds the former Reconfigure form, unchanged. Open it to change the polling interval, the polling timeout, or the response saving.
- **New:** **Change account** moves the entry to a different eero account. Devices, entities, and history are kept.
- Re-authentication still requires the same account. Its error now points to **Reconfigure** > **Change account**.
- Fixed: a session token saved by re-authentication or Change account could be overwritten by a poll that was in flight.

### 2.2.2 (2026-10-23)

- The manifest and the documentation point at the renamed repository.

### 2.2.1 (2026-10-20)

- Setup no longer removes a device that another configured network still wants. This matters when you have two or more networks.
- Fixed: actions that targeted a network by its ID did nothing and reported no error. They now reach the network. The same fix applies to profile IDs in `eero.set_blocked_apps`, and to networks or profiles whose names are only digits. If you worked around the problem by using names, nothing changes.

### 2.2.0 (2026-10-20)

- **New:** the WAN download and WAN upload sensors on the network device. They are disabled by default, because they cost two extra requests a minute for each network while enabled.
- **Behavior change:** the Download Rate and Upload Rate sensors on each client become live only while a network's WAN sensor is enabled. With the WAN sensors disabled, they behave as before.
- Requires `eero-api` 8.4.1.

### 2.1.2 (2026-10-19)

- Requires `eero-api` 8.4.0. The requests the integration sends are unchanged.

### 2.1.1 (2026-10-12)

- Fixed: the network's Connected Clients and Connected Guest Clients sensors showed 0 unless a client entity was configured.
- **Behavior change:** the device list is read on every poll. That adds one request for each network at each scan interval.

### 2.1.0 (2026-10-12)

- Requires `eero-api` 8.3.0.
- **Behavior change:** after a rate limit, the integration waits at least as long as the eero API's `Retry-After` header asks, up to one hour.

### 2.0.1 (2026-10-09)

- Fixed: setup no longer fails when the device registry holds an eero device without a model.

### 2.0.0 (2026-10-09)

This release moved the integration to the `eero-api` package and split polling into three tiers. Entity unique IDs are unchanged, so entities, history, and automations carry over.

**Breaking changes:**

- Requires Home Assistant 2026.8.0 or later. Releases since 1.9.1 already needed it, but `hacs.json` still stated 2025.2.0.
- Requires `eero-api` 8.0.6, which installs the `keyring` package. The integration does not use `keyring`, and the session token stays in the config entry.
- The polling timeout is capped at 30 seconds, the limit of the SDK. A higher stored value is clamped.
- Activity sensors refresh hourly. Thread, backup network, and firmware data refresh daily, and right after you change them from Home Assistant.

**Behavior changes:**

- Setting an entity to its current state sends nothing.
- Changing DNS reboots every eero a few minutes later. This applies to the Local DNS Caching switch and the `eero.set_custom_dns` action.
- eero Plus entities follow the network's entitlements.
- An unknown switch state shows as `unknown`, not as off.
- The options flow works even when the integration failed to load.
- A failed action shows a translated error. An expired session starts re-authentication.
- `eero.set_blocked_apps` is always available, and it applies to every loaded entry.
- The setup flow has a new error, `cannot_connect`.

**New entities:** the client Blocked switch and Profile select; the profile Bedtime switch and its four time entities; the guest network name text and the write-only guest password text; the network Power saving and 802.11r fast transition switches and the MLO mode select; the Reservations, Port forwards, and DNS mode sensors; per-port sensors, and port action buttons that are disabled by default. The optional entities, off by default, are the Unprofiled data usage sensor, the Eeros data usage summary sensor (daily data usage summed across the eeros), the App events event entity, and the Unread notifications binary sensor.

**New actions:** `eero.create_reservation`, `eero.delete_reservation`, `eero.create_port_forward`, `eero.delete_port_forward`, and `eero.set_custom_dns`.

**Required action:** none for the entity IDs. Review any automation that depends on the behavior changes above, such as an automation that expected an unknown switch to read as off.

### 1.9.3 (lpleva fork)

- The Advanced options step is always offered. It no longer needs Home Assistant's advanced mode.

### 1.9.2 (lpleva fork)

- Wired or wireless clients that the eero no longer reports as connected can be deleted from their device page. A deleted client returns if it reconnects.

### 1.9.1 (lpleva fork)

- Release notes load again. Child devices link to their network with `via_device_id` instead of the deprecated `via_device`.

### 1.9.0 (lpleva fork)

This release was a security and reliability audit. It has these changes that affect an existing installation:

- **Removed:** the QR-code image entities and their two dependencies. Update any automation or dashboard that uses them.
- **Entity IDs:** entities use `has_entity_name`. The CHANGELOG says this changes the generated entity IDs for new installs. It does not say that existing entities are renamed.
- **Removed attributes:** the Thread switch no longer exposes the Thread keys, and the guest network switch no longer exposes the guest password.
- **Restored attributes:** the device tracker attributes `ip`, `mac`, and `host_name` are back. Wireless clients also report band, channel, and channel width.
- **Polling:** the polling floor is 60 seconds, and the default is 300 seconds.
- **Behavior:** `light.turn_on` with the lowest brightness no longer turns the light off, and re-authentication refuses a different account.

## Renamed and removed items

| Release | Item | Change | Action |
| --- | --- | --- | --- |
| 1.9.0 | QR-code image entities | Removed | Update automations and dashboards that used them. |
| 1.9.0 | Entity IDs for new installs | Changed by `has_entity_name` | None for existing entities. |
| 2.0.0 | Polling timeout option | Capped at 30 seconds | None. A higher stored value is clamped. |
| 2.3.0 | Reconfigure form | Now the **Polling settings** item in a menu | Open **Reconfigure** > **Polling settings** to change those settings. |
| 2.4.0 | Repairs issue IDs | Changed | Ignore a warning again if you want it hidden. |

The CHANGELOG records no renamed entities in the 2.x releases. It states that English names and existing entity IDs are unchanged in 2.0.0.

## Moving from the upstream integrations

This fork carries on [lpleva/home-assistant-eero](https://github.com/lpleva/home-assistant-eero), which is an audited fork of [schmittx/home-assistant-eero](https://github.com/schmittx/home-assistant-eero) taken at version 1.8.1. It keeps the same unique IDs and upgrades the existing setup when it first loads. If you replace only the files, your entities, history, and automations carry over.

All three integrations use the domain `eero`, and Home Assistant can hold only one integration for each domain. Replace the version you have. Don't run two side by side.

Before you start, [create a backup](https://www.home-assistant.io/common-tasks/general/#backups), and check that your Home Assistant version is 2026.8.0 or later.

### With HACS, before Home Assistant 2026.11

This way keeps your setup, so use it if you can. If you plan to update to Home Assistant 2026.11 or later, switch first and update afterward.

:::caution[Keep the eero entry]
Don't delete eero in **Settings** > **Devices & services**. That entry is what keeps your entities and history.
:::

1. In HACS, remove the `schmittx` or `lpleva` repository. This deletes only its files.
2. Add this repository to HACS and download it. See [Installation](/installation/).
3. Restart Home Assistant.

A user [confirmed these steps](https://github.com/fulviofreitas/homeassistant-eero/issues/23) when moving from `schmittx` 1.8.1.

If you copied the files by hand, keep the eero entry too. Replace the `custom_components/eero` folder with the one from this integration, and then restart Home Assistant.

### With the Marketplace, on Home Assistant 2026.11 or later

While the `schmittx` or `lpleva` version is installed, the Marketplace refuses to install this one. It also can't uninstall an integration that is still set up, so this way starts over.

:::caution[Deletes devices and entities]
These steps delete the eero devices and entities, so you can lose the names and areas you gave them. Note the entity IDs that your automations and dashboards use.
:::

1. Go to **Settings** > **Marketplace** and open the page of the eero integration you have installed.
2. Open the menu (three dots), select **Uninstall**, and then select **Delete and uninstall**.
3. Restart Home Assistant.
4. [Install this integration](/installation/), and then [add it again](/getting-started/quick-start/).

### After the move

- The QR-code image entities no longer exist. Update any automation or dashboard that used them.
- The polling timeout is capped at 30 seconds. If you had a higher value, the settings form asks you to lower it.
- If you started over, check that the entity IDs match the ones your automations and dashboards use.
