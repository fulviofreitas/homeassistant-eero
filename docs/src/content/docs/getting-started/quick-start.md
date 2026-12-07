---
title: Quick start
description: Add the eero integration to Home Assistant, sign in with a verification code, choose networks and devices, track every client if you want, and find your first entities and a sample automation.
---

This page walks you through adding the integration for the first time. Install the integration first, following [Installation](/installation/). You need an eero account that is an admin of the network, and a Home Assistant version of 2026.8.0 or later. See [Prerequisites](/getting-started/prerequisites/).

## Add the integration

Select the button below to start setup in your Home Assistant instance:

[![Open your Home Assistant instance and start setting up eero.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=eero)

Or add it by hand:

1. In Home Assistant, go to **Settings** > **Devices & services** and select **Add integration**.
2. Search for **eero** and select it.

## Sign in

1. On the **Login to Eero account** step, enter the email address or phone number of your eero account in **Login (email or SMS phone number)**. For example, enter `you@example.com`, or a phone number with its country code, such as `+15555550100`.
2. Select **Submit**. eero sends a one-time code to that address or number.
3. On the **Verify Eero account** step, enter the code in **Verification code**, and select **Submit**.

If the code is wrong, the form shows **Invalid code**. If the login is not accepted, the form shows **Invalid login**.

## Choose networks and devices

After you sign in, the integration asks you what to add. Setup has several steps. For the exact fields and defaults of each step, see the [setup walkthrough](/configuration/setup/).

1. **Select Eero networks:** every network on the account is selected by default. Clear any network you do not want to add.
2. **Select network resources:** for each network, every eero and every profile is selected by default. Wired and wireless clients are not selected.
3. **Select activity metrics:** no metrics are selected by default. Activity metrics add sensors and make extra requests to eero, so add only the ones you need.
4. **Miscellaneous options** and **Advanced options:** the defaults work for most setups.

You can accept the defaults for every step.

### Track every client

With the default client filter, **Include selected**, and no clients selected, the integration creates no client devices. Only the eeros, profiles, and network devices get entities.

To track every device on the network:

1. In **Select network resources**, set **Wired clients filter behavior** to **Exclude selected**.
2. Set **Wireless clients filter behavior** to **Exclude selected**.
3. Leave **Wired clients** and **Wireless clients** empty.

With **Exclude selected** and nothing selected, every client gets entities, including clients that join the network later. To keep only some devices, use **Include selected** and select those devices instead.

The other steps keep their defaults. The [setup walkthrough](/configuration/setup/) lists every field and its default.

## Find your first entities

The integration creates one device for each network, each eero, and each profile you selected. The device names start with the network's name, such as `Home Kids` for the profile `Kids` on the network `Home`. Entity IDs start with the same name, in lowercase with underscores. The examples below assume a network named `Home`. Your entity IDs start with your own network's name.

To find the devices:

1. Go to **Settings** > **Devices & services** and select **eero**.
2. Select a device, such as the network device, to see its entities.

To check the state of an entity:

1. Go to **Developer tools** > **States**.
2. In the filter, enter an entity ID, for example `switch.home_guest_network`.

These entity IDs are a good place to start:

- `switch.home_guest_network`, the guest network switch.
- `sensor.home_connected_clients`, the number of connected clients.
- `button.home_reboot`, the network reboot button. It reboots every eero on the network, so do not press it to test.
- `switch.home_kids_paused`, the Paused switch of the profile `Kids`.
- `update.home_office_firmware`, the firmware update entity of an eero named `Office`.

For the full list of entities, see the [entity reference](/reference/entities/overview/).

## Try a first automation

This automation sends a notification in Home Assistant when the guest network turns on. Add it to your `automations.yaml` file. To use the automation editor instead, create an automation, switch it to YAML mode, and paste the YAML without the leading `- `.

```yaml title="automations.yaml"
- alias: "Notify when the guest network turns on"
  triggers:
    - trigger: state
      entity_id: switch.home_guest_network
      to: "on"
  actions:
    - action: persistent_notification.create
      data:
        title: Guest network on
        message: The guest network turned on.
```

To learn how automations are built, see the [Home Assistant automation documentation](https://www.home-assistant.io/docs/automation/).

## Next steps

- [Setup walkthrough](/configuration/setup/): every setup step, field, and default.
- [Data updates and polling](/configuration/data-updates/): how often the data refreshes.
- [Track presence](/guides/presence/): use device trackers for your devices and people.
- [Recipes](/guides/recipes/): complete automations for common tasks.
- [Troubleshooting](/troubleshooting/): what to do when something goes wrong.
