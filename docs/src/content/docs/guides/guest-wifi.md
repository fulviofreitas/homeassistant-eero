---
title: Control guest Wi-Fi
description: Turn the eero guest network on and off with its switch, rename it, set its password with a write-only text entity, and script these changes for an event, with the effects on connected guests.
---

**Goal:** turn the guest network on for an event and off again afterward, and change its name or password from Home Assistant.

**Prerequisites:** the network is selected in the integration, so the network device has `switch.home_guest_network`, `text.home_guest_network_name`, and `text.home_guest_network_password`. For the event example, create an input boolean helper named `guest_party` under **Settings** > **Devices & services** > **Helpers**.

:::caution[Changes disconnect guests]
Turning the guest network off disconnects every guest client. Changing the guest password disconnects every guest client too. Schedule these changes for times when guests are not using the network.
:::

## Entities

| Entity | What it does |
| --- | --- |
| `switch.home_guest_network` (**Guest Network**) | Turns the guest network on or off. While it is on, its attributes include the guest network name and the number of connected guest clients. |
| `text.home_guest_network_name` (**Guest network name**) | Sets the guest network's name. Renaming does not turn the guest network on or off. |
| `text.home_guest_network_password` (**Guest network password**) | Sets the guest password. The entity is write-only, so its state is always `unknown`. The integration never shows the password in the entity or writes it to the log. |

The password entity has a minimum length of 8 characters. If you set the same password the network already has, the integration sends nothing.

Home Assistant records the data of each `text.set_value` call that sets the password, for example in automation traces. Treat trace data as sensitive if you use this entity in an automation.

## Turn the guest network on for an event

This automation turns the guest network on when the `guest_party` helper turns on, and turns it off three hours later. Turning the helper on again restarts the three hours.

1. Create the `guest_party` input boolean helper, if you have not already.
2. Add the automation below to `automations.yaml`, or paste it without the leading `- ` into a new automation's YAML editor.
3. Turn on the helper, for example from its dashboard card, to start the event.

```yaml title="automations.yaml"
- alias: "Guest network on for a party"
  triggers:
    - trigger: state
      entity_id: input_boolean.guest_party
      to: "on"
  actions:
    - action: switch.turn_on
      target:
        entity_id: switch.home_guest_network
    - delay: "03:00:00"
    - action: switch.turn_off
      target:
        entity_id: switch.home_guest_network
  mode: restart
```

## Rename the guest network

To set the name from Developer tools, call the action in **Developer tools** > **Actions**:

```yaml title="Developer tools > Actions (YAML mode)"
action: text.set_value
target:
  entity_id: text.home_guest_network_name
data:
  value: "Home Guests"
```

## Set the guest password with a script

This script sets the guest password from a field you fill in when you run it. Passing the password through a field keeps it out of the automation's YAML.

1. Add the script to `scripts.yaml`, and reload scripts, or restart Home Assistant.
2. Run the script from **Developer tools** > **Actions** or a script entity. Enter a password of at least 8 characters.

```yaml title="scripts.yaml"
set_guest_password:
  alias: "Set guest Wi-Fi password"
  description: "Sets the guest network password. The password must be at least 8 characters."
  fields:
    password:
      name: Password
      description: The new guest network password.
      required: true
      selector:
        text:
          type: password
  sequence:
    - action: text.set_value
      target:
        entity_id: text.home_guest_network_password
      data:
        value: "{{ password }}"
```

The script does not show the password in the entity state, but Home Assistant can keep it in the trace of each run, as noted above.

## Related

- [Network entities](/reference/entities/network/): the guest network entities and the other network controls.
- [Dashboards and cards](/guides/dashboards/): add the guest network switch to a dashboard.
- [Recipes](/guides/recipes/): a complete automation that turns the guest network on for a party window.
