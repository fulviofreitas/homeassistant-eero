---
title: Recipes
description: Complete automations.yaml examples for the eero integration for Home Assistant, covering a nightly profile pause, a device connecting, blocking a device during homework, a guest network party window, a weekly network reboot, a firmware update notice, and an app event alert.
---

Each recipe is a complete automation list for `automations.yaml`. Each one explains what it does and what to watch for. The entity IDs assume a network named `Home`, a profile named `Kids`, a wired client named `Game Console`, and an eero named `Office`. Replace them with your own.

To use several recipes in one file, put all their items in one list, with a single `- alias` entry for each automation. Do not paste two separate lists into the same file.

## Pause the Kids profile at night and resume in the morning

This pair pauses the profile at 21:30 and resumes it at 07:00, every day. Pausing cuts internet access for every device in the profile. For a fixed nightly schedule stored on eero, use the profile's Bedtime switch instead. See [Pause a profile on a schedule](/guides/pause-profiles/).

```yaml title="automations.yaml"
- alias: "Pause the Kids profile at night"
  triggers:
    - trigger: time
      at: "21:30:00"
  actions:
    - action: switch.turn_on
      target:
        entity_id: switch.home_kids_paused
- alias: "Resume the Kids profile in the morning"
  triggers:
    - trigger: time
      at: "07:00:00"
  actions:
    - action: switch.turn_off
      target:
        entity_id: switch.home_kids_paused
```

## Notify when a device connects

This automation sends a notification when the wired game console connects to the network. The device tracker changes state on the next fast poll, so the notification can arrive up to the polling interval after the device connects. The default interval is five minutes.

```yaml title="automations.yaml"
- alias: "Game console connected"
  triggers:
    - trigger: state
      entity_id: device_tracker.home_game_console_wired
      from: not_home
      to: home
  actions:
    - action: persistent_notification.create
      data:
        title: Game console connected
        message: The game console joined the Home network.
```

## Block a device while homework mode is on

This automation blocks the game console while the `homework_mode` helper is on, and unblocks it when the helper turns off. The action name is a template, so one automation handles both states. Create the `homework_mode` input boolean helper first.

:::caution[Blocking removes the device from the network]
A blocked device cannot use the network until its Blocked switch is turned off again. Check the switch's state after you change homework mode.
:::

```yaml title="automations.yaml"
- alias: "Block the game console during homework"
  triggers:
    - trigger: state
      entity_id: input_boolean.homework_mode
      to:
        - "on"
        - "off"
  actions:
    - action: "switch.turn_{{ trigger.to_state.state }}"
      target:
        entity_id: switch.home_game_console_wired_blocked
```

## Turn the guest network on for a party window

This pair turns the guest network on at 18:00 and off at 23:00 on Saturdays. Turning it off disconnects every guest client, so set the window to match when guests are present.

```yaml title="automations.yaml"
- alias: "Guest network on for the party window"
  triggers:
    - trigger: time
      at: "18:00:00"
  conditions:
    - condition: time
      weekday:
        - sat
  actions:
    - action: switch.turn_on
      target:
        entity_id: switch.home_guest_network
- alias: "Guest network off after the party window"
  triggers:
    - trigger: time
      at: "23:00:00"
  conditions:
    - condition: time
      weekday:
        - sat
  actions:
    - action: switch.turn_off
      target:
        entity_id: switch.home_guest_network
```

## Reboot the network every week at night

This automation presses the network's Reboot button at 03:30 every Sunday.

:::caution[Restarts the mesh]
The network Reboot button restarts every eero on the network. Every connected device loses its connection until the eeros finish restarting. Schedule it for a time when nobody needs the network.
:::

```yaml title="automations.yaml"
- alias: "Reboot the network every Sunday night"
  triggers:
    - trigger: time
      at: "03:30:00"
  conditions:
    - condition: time
      weekday:
        - sun
  actions:
    - action: button.press
      target:
        entity_id: button.home_reboot
```

## Notify when an eero firmware update is available

This automation sends a notification when the firmware update entity of the `Office` eero turns on, which means an update is available. Installing the update from any eero updates every eero on the network.

```yaml title="automations.yaml"
- alias: "Notify when eero firmware is available"
  triggers:
    - trigger: state
      entity_id: update.home_office_firmware
      to: "on"
  actions:
    - action: persistent_notification.create
      data:
        title: eero firmware update available
        message: An eero firmware update is available. Installing it updates every eero on the network.
```

## Alert on a new app event

The App events entity fires an `app_event` event for each new event in the eero app's activity feed. This automation runs when the entity changes state, and it checks the event type before it sends a notification. The integration fetches app events once an hour, so an event can arrive up to an hour late. Events from before Home Assistant started are not sent again.

The event's own fields are not documented by the integration yet. Look at the entity's attributes in **Developer tools** > **States** when an event arrives, and filter on them if you need to.

```yaml title="automations.yaml"
- alias: "Alert on a new eero app event"
  triggers:
    - trigger: state
      entity_id: event.home_app_events
  conditions:
    - condition: template
      value_template: "{{ trigger.to_state.attributes.event_type == 'app_event' }}"
  actions:
    - action: persistent_notification.create
      data:
        title: New eero app event
        message: The eero app reported a new event. See the App events entity for its attributes.
```

## Related

- [Actions reference](/reference/actions/): every field of the `eero.*` actions.
- [Dashboards and cards](/guides/dashboards/): show the same entities on a dashboard.
- [Event entities](/reference/events/): the App events entity and its `app_event` event type.
