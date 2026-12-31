# Changelog

This file covers two forks:

- **[fulviofreitas/homeassistant-eero](https://github.com/fulviofreitas/homeassistant-eero)**: 2.0.0 and later.
- **[lpleva/home-assistant-eero](https://github.com/lpleva/home-assistant-eero)**: the audited 1.9.x releases this fork is based on.

---

# fulviofreitas/homeassistant-eero

## Unreleased

## [3.0.0](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.7.4...v3.0.0) (2026-12-30)


### ⚠ BREAKING CHANGES

* The eero Beacon nightlight controls (mode, brightness, and on and off times) and the port action buttons are removed until someone confirms them on real hardware. See issue #97 to help test them.

### Features

* hold back the nightlight and port controls, and make MLO mode safer ([#98](https://github.com/fulviofreitas/homeassistant-eero/issues/98)) ([3aa98a9](https://github.com/fulviofreitas/homeassistant-eero/commit/3aa98a93c07dfe5b9517c2fb1cb49d04ea0028cd))

## [2.7.4](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.7.3...v2.7.4) (2026-12-30)


### Bug Fixes

* keep nightlight, guest network and time zone handling safe ([#95](https://github.com/fulviofreitas/homeassistant-eero/issues/95)) ([0cf8e7e](https://github.com/fulviofreitas/homeassistant-eero/commit/0cf8e7e990f0161a6693948879b5b7d32266e2fa))

## [2.7.3](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.7.2...v2.7.3) (2026-12-28)


### Bug Fixes

* add Marketplace categories and an original integration icon ([#92](https://github.com/fulviofreitas/homeassistant-eero/issues/92)) ([cab24e6](https://github.com/fulviofreitas/homeassistant-eero/commit/cab24e659cad13b80639d1c25da278a37f305009))

## [2.7.2](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.7.1...v2.7.2) (2026-12-21)


### Bug Fixes

* offer client activity metrics when a clients filter excludes ([#88](https://github.com/fulviofreitas/homeassistant-eero/issues/88)) ([d8c0c24](https://github.com/fulviofreitas/homeassistant-eero/commit/d8c0c2408d918b808032ed9d5e1e07c104789830)), closes [#80](https://github.com/fulviofreitas/homeassistant-eero/issues/80)

## [2.7.1](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.7.0...v2.7.1) (2026-12-21)


### Bug Fixes

* stop importing UNDEFINED, which Home Assistant 2026.12 deprecates ([#86](https://github.com/fulviofreitas/homeassistant-eero/issues/86)) ([68f1fbc](https://github.com/fulviofreitas/homeassistant-eero/commit/68f1fbc6814df95edc7c0d225c69e2150680c7b7)), closes [#81](https://github.com/fulviofreitas/homeassistant-eero/issues/81)

## [2.7.0](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.6.2...v2.7.0) (2026-12-21)


### Features

* **sensor:** add mesh topology sensors for eero nodes ([#82](https://github.com/fulviofreitas/homeassistant-eero/issues/82)) ([51538ce](https://github.com/fulviofreitas/homeassistant-eero/commit/51538ceec7c007396e05c3f225c74a1e3b4dde7d)), closes [#79](https://github.com/fulviofreitas/homeassistant-eero/issues/79)

## [2.6.2](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.6.1...v2.6.2) (2026-12-19)


### Bug Fixes

* stop using APIs Home Assistant 2026.12 deprecates, and test it in CI ([#77](https://github.com/fulviofreitas/homeassistant-eero/issues/77)) ([9f1aa1e](https://github.com/fulviofreitas/homeassistant-eero/commit/9f1aa1e2c47f90775158cf987f7f4e25ece5a875))

## [2.6.1](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.6.0...v2.6.1) (2026-12-18)


### Bug Fixes

* **entity:** pass via_device_id to DeviceInfo instead of setting it by key ([#75](https://github.com/fulviofreitas/homeassistant-eero/issues/75)) ([f7332c9](https://github.com/fulviofreitas/homeassistant-eero/commit/f7332c95b38dd816f31d9761f26644e2fafb4fe3))

## [2.6.0](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.5.0...v2.6.0) (2026-12-17)


### Features

* **services:** manage profiles and scheduled pauses ([#72](https://github.com/fulviofreitas/homeassistant-eero/issues/72)) ([87cd017](https://github.com/fulviofreitas/homeassistant-eero/commit/87cd017be39de11e45f88cbc2b1fe0bd595cd903))
* **services:** move, pause or block any device ([#66](https://github.com/fulviofreitas/homeassistant-eero/issues/66)) ([e1b8e1f](https://github.com/fulviofreitas/homeassistant-eero/commit/e1b8e1f3ce178cdc5c91b045b1663b3424b6989e))
* **services:** update a DHCP reservation or port forward ([#67](https://github.com/fulviofreitas/homeassistant-eero/issues/67)) ([d4ca0ee](https://github.com/fulviofreitas/homeassistant-eero/commit/d4ca0ee0a39fb652f7a4d4e0141016a098ef9fe9))


### Bug Fixes

* follow-ups from the reviews of [#66](https://github.com/fulviofreitas/homeassistant-eero/issues/66), [#71](https://github.com/fulviofreitas/homeassistant-eero/issues/71) and [#72](https://github.com/fulviofreitas/homeassistant-eero/issues/72) ([#74](https://github.com/fulviofreitas/homeassistant-eero/issues/74)) ([28d5267](https://github.com/fulviofreitas/homeassistant-eero/commit/28d5267084a1c9c6fd72314bda7fb7b42947e195))


### Performance

* **setup:** don't hold up startup for the hourly and daily tiers ([#71](https://github.com/fulviofreitas/homeassistant-eero/issues/71)) ([550c90e](https://github.com/fulviofreitas/homeassistant-eero/commit/550c90ed31fd0795c42bea6b4081889cb5442c71))

## [2.5.0](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.4.1...v2.5.0) (2026-12-08)


### Features

* **services:** set a client's nickname and device type ([#60](https://github.com/fulviofreitas/homeassistant-eero/issues/60)) ([e4f6820](https://github.com/fulviofreitas/homeassistant-eero/commit/e4f68204c74fad61110483b79cee54af32e48b83))

## [2.4.1](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.4.0...v2.4.1) (2026-12-08)


### Bug Fixes

* **select:** move a device between profiles by writing only the profile it joins ([#59](https://github.com/fulviofreitas/homeassistant-eero/issues/59)) ([f418eda](https://github.com/fulviofreitas/homeassistant-eero/commit/f418eda468bf606874d57886b4b261128696071f))
* **select:** refuse an ambiguous profile name and test the move read-back ([#62](https://github.com/fulviofreitas/homeassistant-eero/issues/62)) ([d51d003](https://github.com/fulviofreitas/homeassistant-eero/commit/d51d003f01c3ee42788046711d9d4d9079003c27))


### Documentation

* add documentation site and retire the wiki ([c9796e2](https://github.com/fulviofreitas/homeassistant-eero/commit/c9796e2a94e833d4308715a8fd7b6e953ee4a11c))
* make the documentation site the single source of user docs ([a1dbc4b](https://github.com/fulviofreitas/homeassistant-eero/commit/a1dbc4b92436821f5d78a4d3ea2f7b78ad48fb0e))

## [2.4.0](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.3.4...v2.4.0) (2026-12-04)


### Features

* **diagnostics:** show the client filter behavior per network ([9bdd044](https://github.com/fulviofreitas/homeassistant-eero/commit/9bdd04461d040f18268b43a110f1cf0f7ddc3a0c)), closes [#55](https://github.com/fulviofreitas/homeassistant-eero/issues/55)


### Bug Fixes

* **api:** retry setup when a selected Eero network returns no data ([#35](https://github.com/fulviofreitas/homeassistant-eero/issues/35)) ([3349599](https://github.com/fulviofreitas/homeassistant-eero/commit/3349599677d89a1b165dced4f00a1b1061ee1bbd))
* **diagnostics:** protect Eero exports and read Ethernet port status ([#41](https://github.com/fulviofreitas/homeassistant-eero/issues/41)) ([45c9104](https://github.com/fulviofreitas/homeassistant-eero/commit/45c91042900f743afbac71e7bd002df874b8ac5a))
* **migration:** preserve selected legacy Eero clients on upgrade ([#36](https://github.com/fulviofreitas/homeassistant-eero/issues/36)) ([64e15e4](https://github.com/fulviofreitas/homeassistant-eero/commit/64e15e40a8f17137dbf4541e79f851d29a9956ba))
* **sensor:** list reservation and port-forward IDs on their count sensors ([342b2f6](https://github.com/fulviofreitas/homeassistant-eero/commit/342b2f67e6f5b7381c1cde1ae9280c8f02c55768)), closes [#53](https://github.com/fulviofreitas/homeassistant-eero/issues/53)

### Changes

- Repairs warnings now use network numbers instead of eero network IDs, to
  keep the IDs out of diagnostics downloads. Warnings you had ignored may
  appear once more after updating; ignore them again to hide them.

## [2.3.4](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.3.3...v2.3.4) (2026-12-04)


### Bug Fixes

* **deps:** update eero-api to 8.5.3 ([#47](https://github.com/fulviofreitas/homeassistant-eero/issues/47)) ([97d2049](https://github.com/fulviofreitas/homeassistant-eero/commit/97d2049f45ec39dfdcfe0aefcb6bdcc2e7ee758c))

## [2.3.3](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.3.2...v2.3.3) (2026-12-03)


### Bug Fixes

* **deps:** update eero-api to 8.5.2 ([#44](https://github.com/fulviofreitas/homeassistant-eero/issues/44)) ([70a9358](https://github.com/fulviofreitas/homeassistant-eero/commit/70a9358ffc915ce465b75773d91601f807692f30))

## [2.3.2](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.3.1...v2.3.2) (2026-12-01)


### Bug Fixes

* **api:** treat any 403 on an optional read as not readable ([#39](https://github.com/fulviofreitas/homeassistant-eero/issues/39)) ([011e23a](https://github.com/fulviofreitas/homeassistant-eero/commit/011e23a80c1cb791268594f8b22a4614ffca78fd))

## [2.3.1](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.3.0...v2.3.1) (2026-12-01)


### Bug Fixes

* **api:** skip backup reads that time out instead of failing the tier ([#31](https://github.com/fulviofreitas/homeassistant-eero/issues/31)) ([373e2a8](https://github.com/fulviofreitas/homeassistant-eero/commit/373e2a857f002cb76fb33a17a50bd601787f780b)), closes [#30](https://github.com/fulviofreitas/homeassistant-eero/issues/30)

## [2.3.0](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.2.2...v2.3.0) (2026-12-01)


### Features

* **config-flow:** change the eero account from Reconfigure ([#32](https://github.com/fulviofreitas/homeassistant-eero/issues/32)) ([06c0836](https://github.com/fulviofreitas/homeassistant-eero/commit/06c0836260e45983c1dfd650f644ddc666b696df))

- **Reconfigure** is now a menu with two items: **Polling settings** (the
  previous Reconfigure form, unchanged) and **Change account**. Change
  account moves the entry to a different eero account: enter the new login
  and the code eero sends. Devices, entities, their names and history are
  kept. The new account must be an admin of the configured networks. If it
  sees none of them, or is already set up as another entry, the change is
  refused and nothing changes. If it sees only some, a confirmation names
  the networks it cannot see; they stay configured but become unavailable.
  The previous account is not signed out. Re-authentication still requires
  the same account, and its error now points to Reconfigure > Change
  account.

### Fixes

- A session token saved by re-authentication or Change account could be
  overwritten by the running integration's own token write-back if a poll
  was in flight. The write-back now happens only while the entry still holds
  the token the running integration knew.
- Re-authentication and Reconfigure no longer ask Home Assistant for a
  second reload when the entry's update listener already reloads it. That
  request is deprecated and breaks in Home Assistant 2026.12.

## [2.2.2](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.2.1...v2.2.2) (2026-10-23)


### Bug Fixes

* point manifest and docs at the renamed repository ([5e32abe](https://github.com/fulviofreitas/homeassistant-eero/commit/5e32abebc35d799b782e14e921ea4e86177519d7))


### Documentation

* **readme:** add My Home Assistant HACS and setup buttons ([2849646](https://github.com/fulviofreitas/homeassistant-eero/commit/28496461835bef247bd6a06e346ea882829934bb))

## [2.2.1](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.2.0...v2.2.1) (2026-10-20)


### Bug Fixes

* **init:** keep devices another configured network still wants ([620ef05](https://github.com/fulviofreitas/homeassistant-eero/commit/620ef052648a98cc8ecf588c48675ba2e9731f0c))
* **services:** match target_network and target_profile IDs as strings ([56a174d](https://github.com/fulviofreitas/homeassistant-eero/commit/56a174d549e91656fc62d15d93c6a649db59d1a7))

- With two or more networks configured, setup no longer removes each
  network's eeros, profiles, backup networks and clients from the device
  registry. A device was dropped as soon as one network did not list it; it
  is now dropped only when no configured network wants it. A client one
  network excludes stays while another network includes it. With one
  network nothing changes.
- Actions targeted at a network by its ID now reach it. The ID was turned
  into a number and never matched, so the action did nothing and reported
  no error; naming the network worked. The same applied to `target_profile`
  IDs in `eero.set_blocked_apps`, and to a network or profile whose name is
  only digits.

## [2.2.0](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.1.2...v2.2.0) (2026-10-20)

### Features

- **WAN download and WAN upload sensors** on the network device: the
  network's live throughput in Mbit/s, two decimals, built on eero's usage
  burst. While one of them is enabled the integration requests a burst once
  a minute and reads the device list about 12 seconds later, then sums the
  live usage of the connected devices (deduplicated by MAC address). A
  reading expires after 90 seconds, after which the sensors are unavailable
  rather than 0; a connected device with no usable usage makes the total
  unknown. Attributes: the next burst the API allows, and the number of
  devices summed. Disabled by default, since they cost two extra requests per
  minute per network; not created on a network in bridge mode. A failed burst
  keeps the last reading until it expires; a network that refuses the burst
  raises a Repairs issue and is not asked again until the integration is
  reloaded.

### Changes

- Requires `eero-api` 8.4.1 (was 8.4.0), where the burst request is
  live-verified and no longer logs a warning.
- The per-client **Download Rate** and **Upload Rate** sensors read the same
  per-device `usage` block the burst refreshes. Until now that block was
  stale or zero, because nothing ever requested a burst; once a network's
  WAN download or WAN upload sensor is enabled, the burst runs every minute
  and these sensors show live values on each fast poll (the next poll after
  a burst, at the polling interval). With the WAN sensors disabled they
  behave as before.

## [2.1.2](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.1.1...v2.1.2) (2026-10-19)

### Changes

- Requires `eero-api` 8.4.0 (was 8.3.0). The client Internet Backup switch,
  the IPv6 Upstream switch, the network and profile Ad Block switches, the
  Block Malware switch and the per-eero data usage read now use eero-api's
  own methods for them; the requests sent to eero are unchanged. The profile
  content filters, Smart Queue Management and Thread switches keep sending
  their own requests until eero-api has verified methods for them.

## [2.1.1](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.1.0...v2.1.1) (2026-10-12)

### Fixes

- The network's Connected Clients and Connected Guest Clients sensors showed
  0 unless a wired or wireless client entity was configured, and each eero's
  Connected Clients sensor had an empty `clients` attribute. The device list
  they count from is now read on every poll, which adds one request per
  network per scan interval. Profile and eero client counts were already
  correct.

## [2.1.0](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.0.1...v2.1.0) (2026-10-12)

### Changes

- Requires `eero-api` 8.3.0 (was 8.0.6). The account read, the Preferred
  Update Time select and the 5 GHz pause switch now use eero-api's own
  methods for them; the requests sent to eero are unchanged.
- After a rate limit, the integration waits at least as long as the eero API
  asks (its `Retry-After` header), up to one hour, before polling again.
  Without the header, the backoff is as before.

### Internal

- A contract test runs every control and the main reads through the real
  eero-api and checks the exact request each one sends, so an eero-api
  upgrade that changes a request is caught before release.

## [2.0.1](https://github.com/fulviofreitas/homeassistant-eero/compare/v2.0.0...v2.0.1) (2026-10-09)

### Fixes

- Setup no longer fails when Home Assistant's device registry holds an eero
  device without a model, for example one registered for a port while its
  eero was unavailable.

### Internal

- The whole integration is type-checked in mypy's strict mode. No behaviour
  change is intended.

## [2.0.0](https://github.com/fulviofreitas/homeassistant-eero/releases/tag/v2.0.0) (2026-10-09)

The integration now uses the [`eero-api`](https://pypi.org/project/eero-api/)
package instead of its own `requests` client, and splits polling into three
tiers. Entity unique IDs are unchanged, so entities, history and automations
carry over.

### Breaking changes

- Requires Home Assistant **2026.8.0** or later. Releases since 1.9.1 already
  needed it, but `hacs.json` still said 2025.2.0.
- Requires `eero-api==8.0.6`, which Home Assistant installs. It pulls in
  `keyring`, which is never used: the session token stays in the config entry.
- The request timeout option is capped at 30 seconds, the SDK's own limit.
  Higher stored values are clamped.
- Activity sensors refresh hourly. Thread, backup network and firmware data
  refresh daily, and right after you change them from Home Assistant.

### Polling

- Three tiers:
  - **Fast**, at your polling interval: network, clients, profiles, eeros.
  - **Hourly**: insights and data usage.
  - **Daily**: Thread, backup networks, entitlements, firmware updates.
- Fewer requests. With 3 networks and 10 profiles, a fast poll makes 9
  requests, where a 1.9.3 poll made 23.
- On a rate limit, each tier doubles its interval, up to 15 minutes, and goes
  back to normal after the next successful poll.
- Only the fast tier has to succeed for the integration to load. A failing
  hourly or daily tier makes only its own entities unavailable, and retries
  within 5 to 15 minutes instead of waiting for its next hourly or daily poll.
- A configured network that no longer exists, or that the account lost access
  to, is skipped with a Repairs issue. The other networks keep working.
- All I/O is async on Home Assistant's shared HTTP session, with no executor
  threads.

### Fixes

- Activity sensors now send their time window as query parameters. The old
  request was rejected by the API, so sensors that showed nothing may now show
  values.
- Profile ad-block, threat and scan sensors read the profile's own data.
- Choosing "schedule" as the Beacon nightlight mode no longer crashes.
- On a Sunday, the weekly activity sensors no longer report the previous week.
- The status light and guest network switches use the request format the SDK
  has verified against a real network.
- DNS caching uses the network's DNS settings object.

### Behaviour

- Setting an entity to the state it already has sends nothing. Some eero
  writes reboot every eero on the network, so repeats are skipped.
- **Changing DNS reboots every eero a few minutes later.** This applies to the
  DNS caching switch and to the custom DNS action.
- Premium entities follow the network's eero Plus entitlements. A feature the
  account can't use raises a Repairs issue instead of failing the poll.
- A failed action shows a readable, translated error. An expired session
  starts re-authentication.
- An unknown switch state shows as unknown, not off.
- The options flow works even when the integration failed to load, so you can
  deselect a network that is gone.
- New config flow error: `cannot_connect`, when the account's networks can't
  be read after login.
- `eero.set_blocked_apps` is always available and applies to every loaded
  eero entry.

### New entities

- **Clients**: block/unblock switch, and a select to move the client to a
  profile. The select is only offered where profiles are configured.
- **New clients** get their entities as they join, without reloading. The
  include/exclude filter is respected.
- **Profiles**: bedtime switch, plus weekday and weekend start and end times.
- **Guest network**: name text entity, and a write-only password text entity.
  The password is never shown as state.
- **Network**: power saving and fast transition switches, and an MLO mode
  select where the network supports it.
- **Network diagnostics**: reservation count, port forward count and DNS mode
  sensors.
- **Eero ports**: connection status and speed sensors per port, and port
  action buttons. The buttons are disabled by default.
- **Optional activity metrics**, off by default:
  - unprofiled-device and per-eero daily data usage;
  - an app events entity;
  - an unread-notifications sensor.

  Events appear up to an hour late. Past events are not replayed after a
  restart.
- Passpoint is not supported: there is no way to read its current state.
- The MLO, port and power saving entities use response formats that haven't
  been checked against a real network yet.

### New actions

- `eero.create_reservation` and `eero.delete_reservation`.
- `eero.create_port_forward` and `eero.delete_port_forward`.
- `eero.set_custom_dns`. This reboots the mesh. It sends at most one write,
  and only for address families that actually change.

### Configuration and translations

- **Reconfigure** changes the polling interval, request timeout and response
  logging directly.
- Every config flow field has a description.
- Entity names come from translations. Brazilian Portuguese (`pt-BR`) is
  added. English names and existing entity IDs are unchanged.

### Also in this release

- Config entry diagnostics, with tokens, passwords, keys and contact details
  redacted.
- The integration ships its own icon, so Home Assistant and HACS show it.
- The README documents setup, every option, entity and action, examples,
  limitations and troubleshooting.
- The manifest's code owner, documentation and issue tracker point at this
  fork.
- CI checks every change with lint, hassfest, HACS validation, tests and type
  checks. Tests run on Home Assistant 2026.8 and 2026.10.
- Releases, including the `eero.zip` that HACS installs, are cut by
  release-please from conventional commits.

---

# lpleva/home-assistant-eero

## 1.9.3

- The Advanced options step is always offered: polling interval, timeout and
  saved responses. It used to need Home Assistant's "advanced mode".

## 1.9.2

- Wired or wireless clients that the eero no longer reports as connected can
  be deleted from the device page. A deleted client comes back if it
  reconnects.

## 1.9.1

- Release notes load again. The allowed hosts now include `eeroassets.com`,
  where the firmware manifest lives.
- Child devices link to their network with `via_device_id` instead of the
  deprecated `via_device`.

## 1.9.0

A security and reliability release from a full code audit of the integration.

### Security

- Saved responses go to `.storage/eero_responses`. Login exchanges are never
  saved, and tokens, Wi-Fi passwords and Thread keys are redacted.
- API errors no longer write response bodies to the log. Those bodies
  contained the Wi-Fi password and Thread credentials.
- The Thread switch no longer exposes the Thread keys as attributes, and the
  guest network switch no longer exposes the guest password.
- Release notes are only fetched over https from eero's own hosts.
- The login identifier and verification code are no longer logged.

### Reliability

- An expired session starts re-authentication instead of looping on refresh
  requests. A refreshed token is saved to the config entry, and saving it
  does not reload the integration.
- A failed poll makes entities unavailable instead of freezing their last
  values.
- Every request has a timeout.
- Missing fields in API responses no longer break setup: no Thread, no backup
  capability, no updates block, no timezone.
- A resource that disappears is reported as missing. It no longer attaches to
  the wrong device.
- Data usage, status light, firmware, signal and update-hour entities cope
  with missing or unexpected values.
- An empty account response counts as a failed poll, not an account with no
  networks.
- Rate limits are reported. Release notes are cached.
- The polling floor is 60 seconds and the default 300 seconds.

### Behaviour and naming

- Entities use `has_entity_name`. Friendly names are built from the device
  name; this changes generated entity IDs for new installs.
- The QR-code image entities and their two unmaintained dependencies are
  removed.
- Device tracker attributes `ip`, `mac` and `host_name` are restored. Wireless
  clients also report band, channel and channel width.
- `light.turn_on` with the lowest brightness no longer turns the light off.
- Re-authentication refuses a different account.
