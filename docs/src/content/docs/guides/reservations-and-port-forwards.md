---
title: Reservations and port forwards
description: Create, change, and delete DHCP reservations and port forwards with eero actions, find their IDs in the Reservations and Port forwards sensor attributes, and understand the skip-when-identical rule, the delete_forwards option, and when the data refreshes.
---

**Goal:** give a device a fixed address with a DHCP reservation, open a port to it with a port forward, and change or remove either one.

**Prerequisites:** the network is set up in the integration. The actions act on the networks you set up. Reservations and port forwards are read from the daily tier, so they can take up to a day to show a change made in the eero app. Changes you make from Home Assistant refresh them right away.

The examples use placeholder values: the IP address `192.0.2.50`, the MAC address `00:00:5e:00:53:01`, and the IDs `1234567` and `7654321`. Replace them with your own.

## Find the IDs

Each reservation and port forward has an ID. You need the ID to change or delete one.

1. Go to **Developer tools** > **States**.
2. In the filter, enter `sensor.home_reservations`, and open it.
3. Read the `reservations` attribute. It maps each ID to its description, for example `"1234567": Office printer`.

For port forwards, do the same with `sensor.home_port_forwards`. Its `forwards` attribute maps each ID to its description, for example `"7654321": Home server`.

To see every field before you change one, read the `reservation_list` and `forward_list` attributes of the same sensors. They list each entry in full, with its ID.

The count sensors show how many reservations and forwards exist. They are diagnostic sensors that read the daily tier.

## Create a reservation

The `eero.create_reservation` action creates a reservation for an IP address and a MAC address. If a reservation with the same IP address and MAC address already exists, the integration sends nothing.

1. Open **Developer tools** > **Actions**, and switch to YAML mode.
2. Paste the action below and run it.
3. Check that the `reservations` attribute of `sensor.home_reservations` lists the new ID.

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.create_reservation
data:
  target_network: Home
  ip: "192.0.2.50"
  mac: "00:00:5e:00:53:01"
  description: Office printer
```

The `description` field is optional. The `public_static_ip` field is also optional, and when you leave it out, the integration does not send it.

## Change a reservation

The `eero.update_reservation` action changes a reservation by its ID. Give only the fields you want to change; the others keep their value. The integration reads the reservation from eero first, sends nothing when it already has your values, and reads it back after the write. If eero still reports the old values, the action fails.

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.update_reservation
data:
  target_network: Home
  reservation: "1234567"
  ip: "192.0.2.51"
```

## Delete a reservation

The `eero.delete_reservation` action deletes a reservation by its ID. Use the ID from the `reservations` attribute, not the IP address. The action does not check first whether the reservation exists.

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.delete_reservation
data:
  target_network: Home
  reservation: "1234567"
  delete_forwards: false
```

Set `delete_forwards` to `true` to also delete the port forwards that point at the reservation's IP address. Leave it `false` to keep them. The field is optional, and it defaults to not sent.

## Create a port forward

The `eero.create_port_forward` action forwards a gateway port to a port on a device. `enabled` defaults to `true`. If a forward with the same IP address, client port, gateway port, and protocol already exists, the integration sends nothing.

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.create_port_forward
data:
  target_network: Home
  ip: "192.0.2.50"
  client_port: 8080
  gateway_port: 8080
  protocol: tcp
  description: Home server
  enabled: true
```

## Change a port forward

The `eero.update_port_forward` action changes a port forward by its ID, in the same way. For example, to turn a forward off without deleting it:

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.update_port_forward
data:
  target_network: Home
  forward: "7654321"
  enabled: false
```

## Delete a port forward

The `eero.delete_port_forward` action deletes a port forward by its ID, from the `forwards` attribute of `sensor.home_port_forwards`.

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.delete_port_forward
data:
  target_network: Home
  forward: "7654321"
```

## Use these actions in an automation

To run one of these actions on a schedule or an event, put the same `action` and `data` lines under an automation's `actions:` key. For example, the reservation action could run when a helper turns on. Each action refreshes the daily tier after it runs, so the sensors update without waiting for the next daily poll.

## Related

- [Actions reference](/reference/actions/#eerocreate_reservation): every field of the reservation and port forward actions.
- [Network entities](/reference/entities/network/): the Reservations and Port forwards sensors.
- [Data updates and polling](/configuration/data-updates/): when the daily tier runs.
