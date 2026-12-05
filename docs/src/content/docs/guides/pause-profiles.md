---
title: Pause a profile on a schedule
description: Pause and resume an eero profile from a Home Assistant automation with the profile's Paused switch, and compare it with the Bedtime switch and bedtime time entities, which store a schedule on eero.
---

**Goal:** pause a profile, such as `Kids`, on a schedule, so that every device in the profile loses internet access at a set time and regains it later.

**Prerequisites:** the profile is selected in the integration's network resources, so the profile has a device and a `switch.home_kids_paused` entity. See [Setup walkthrough](/configuration/setup/#select-network-resources).

:::caution[Pausing disconnects every device in the profile]
Turning on the Paused switch cuts internet access for every device in the profile, including devices you do not expect to be affected. Use it only for a profile whose devices you want offline.
:::

## Choose between Paused and Bedtime

The profile has two ways to pause its devices. They behave differently:

| Entity | What it does |
| --- | --- |
| `switch.home_kids_paused` (**Paused**) | Pauses internet access for every device in the profile right away. Turn it off to resume. An automation can switch it on and off at any time. |
| `switch.home_kids_bedtime` (**Bedtime**) | Turns the profile's bedtime schedules on or off. The schedules are stored on eero, not in Home Assistant. |

The bedtime schedules have four time entities:

- `time.home_kids_bedtime_weekday_start` and `time.home_kids_bedtime_weekday_end` for Monday to Friday.
- `time.home_kids_bedtime_weekend_start` and `time.home_kids_bedtime_weekend_end` for Saturday and Sunday.

When you turn on **Bedtime** and no bedtime schedule exists, the integration creates a weekday schedule and a weekend schedule. Both are named **Bedtime**, and both run from 22:00 to 07:00. Turning **Bedtime** off disables the schedules, but it does not delete them. Changing a time entity rewrites the whole schedule. If you edit the same schedule in the eero app at the same moment, your edit can be overwritten.

Use **Bedtime** for a fixed nightly schedule. Use an automation with **Paused** when you need school nights, different times, or a condition on another entity.

## Pause the profile on school nights

This automation pauses the profile at 20:30 on Sunday to Thursday, and resumes it at 06:30 on Monday to Friday.

1. Confirm that `switch.home_kids_paused` exists in **Developer tools** > **States**.
2. Add the two automations below to `automations.yaml`. To use the automation editor instead, create each automation separately, switch it to YAML mode, and paste its YAML without the leading `- `.
3. Optional: check the result the next day in the profile's device page. The **Paused** switch shows the current state.

```yaml title="automations.yaml"
- alias: "Pause the Kids profile on school nights"
  triggers:
    - trigger: time
      at: "20:30:00"
  conditions:
    - condition: time
      weekday:
        - sun
        - mon
        - tue
        - wed
        - thu
  actions:
    - action: switch.turn_on
      target:
        entity_id: switch.home_kids_paused
- alias: "Resume the Kids profile on school mornings"
  triggers:
    - trigger: time
      at: "06:30:00"
  conditions:
    - condition: time
      weekday:
        - mon
        - tue
        - wed
        - thu
        - fri
  actions:
    - action: switch.turn_off
      target:
        entity_id: switch.home_kids_paused
```

The integration refreshes the fast tier after each change, so the switch shows the new state right away.

## Set a fixed bedtime with the Bedtime switch

If the same bedtime applies every night, you do not need an automation:

1. Open the profile's device page, or find `switch.home_kids_bedtime` in **Developer tools** > **States**.
2. Turn on **Bedtime**. The integration creates the weekday and weekend schedules if they do not exist.
3. Optional: change `time.home_kids_bedtime_weekday_start` and the other time entities to set your own times.

## Related

- [Profile entities](/reference/entities/profile/): every entity of a profile device.
- [Profiles and scheduled pauses](/reference/actions/#profiles-and-scheduled-pauses): create, change, and delete a profile's scheduled pauses, and the profiles themselves, from an action.
- [Content filters and blocked apps](/guides/content-filters/): filter content for the profile without pausing it.
- [Recipes](/guides/recipes/): a full example that pauses the profile each night.
