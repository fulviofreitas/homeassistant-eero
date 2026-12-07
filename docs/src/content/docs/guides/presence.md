---
title: Track presence
description: Use the eero integration's device trackers for client devices and profiles to detect arrivals and departures, set the consider home interval, add a tracker to a Home Assistant person, and run an automation when a device arrives.
---

**Goal:** know when a phone, laptop, or profile connects to your eero network, and run an automation when it arrives.

**Prerequisites:** the integration set up with the client devices you want to track selected. A client gets a device tracker only if the client filter allows it. See [Quick start](/getting-started/quick-start/#track-every-client).

## What the trackers report

Each selected client and each profile has a device tracker:

- A client tracker, such as `device_tracker.home_alex_phone_wireless`, reports `home` while the device is connected and `not_home` when it is not. While connected, it also has attributes such as `ip`, `mac`, and `connected_to`, which names the eero the device is connected through. Wireless clients also have band and channel attributes. The [client reference](/reference/entities/client/) lists them all.
- A profile tracker, such as `device_tracker.home_kids`, reports `home` while any device in the profile is connected.

The trackers update on the next fast poll after a device connects or disconnects. With the default polling interval of 300 seconds, a change can take up to five minutes to appear. See [Data updates and polling](/configuration/data-updates/).

## Set the consider home interval

The consider home interval keeps a tracker at `home` for a while after the device drops off the network. Wireless devices often sleep and briefly disconnect, so a short interval prevents false departures.

1. Go to **Settings** > **Devices & services** and select **eero**, then select **Configure**.
2. Step through the form until **Miscellaneous options** appears for your network.
3. Set **Consider home interval (applicable to device tracker entities only)** to a value longer than the polling interval, such as `10` minutes.
4. Continue through the remaining steps, and select **Submit** on the last step to save.

The interval can be 0 to 30 minutes. At `0`, a tracker follows the connection state exactly. The timer is kept in memory, so a restart or a reload starts it again.

## Add the tracker to a person

A Home Assistant person combines one or more device trackers into a single state, `home` or `not_home`. For details, see the [person integration documentation](https://www.home-assistant.io/integrations/person/).

1. Go to **Settings** > **People** and open the person, or add a new person.
2. Add `device_tracker.home_alex_phone_wireless` to the person's device trackers.
3. Save the person.

## Run an automation on arrival

This automation sends a notification when the tracker changes from `not_home` to `home`. It uses `persistent_notification.create`, which needs no notification service. To send to your phone instead, replace the action with a notify action for your service.

```yaml title="automations.yaml"
- alias: "Notify when Alex's phone arrives home"
  triggers:
    - trigger: state
      entity_id: device_tracker.home_alex_phone_wireless
      from: not_home
      to: home
  actions:
    - action: persistent_notification.create
      data:
        title: Alex is home
        message: Alex's phone joined the Home network.
```

To run an automation when a person arrives, trigger on the person entity instead. The `person.alex` entity below is the person you created in the previous section:

```yaml title="automations.yaml"
- alias: "Notify when Alex arrives home"
  triggers:
    - trigger: state
      entity_id: person.alex
      from: not_home
      to: home
  actions:
    - action: persistent_notification.create
      data:
        title: Alex is home
        message: Alex arrived home.
```

## Related

- [Profile entities](/reference/entities/profile/) and [client device entities](/reference/entities/client/).
- [Recipes](/guides/recipes/): more arrival and automation examples.
- [Troubleshooting](/troubleshooting/): a tracker that flips between `home` and `not_home`.
