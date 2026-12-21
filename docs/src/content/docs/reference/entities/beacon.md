---
title: eero Beacon entities
description: The nightlight entities the integration adds to an eero Beacon, namely the nightlight mode select, brightness number, and on and off schedule times, with their entity IDs, tiers, creation conditions, and write behavior.
---

An eero Beacon is an eero whose model is `eero Beacon`. It has every entity on the [eero gateway or extender](/reference/entities/eero/) page, and the entities below. Those entities use the same device name and entity ID pattern. For a Beacon named `Living Room` on the network `Home`, the nightlight mode is `select.home_living_room_nightlight_mode`.

The Beacon has 12 entities in the base set: 8 from the eero set, plus 4 nightlight entities. Its activity data usage sensors and port entities add to that count, as they do for any eero. See [Entities overview](/reference/entities/overview/) for the tags and gates.

## Numbers

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Nightlight Brightness | `number.home_living_room_nightlight_brightness` | none | fast | <span class="api-tag api-tag--write">write</span> | Unit `%`, percentage. The integration does not set a minimum, maximum, or step, so the Home Assistant number defaults apply. Config category. |

:::caution[Check the nightlight mode after a change]
The brightness write sends `enabled: true`, the new brightness, and the stored schedule with the schedule enabled. The code can therefore switch the nightlight to schedule mode. The integration does not verify this on hardware, so check **Nightlight Mode** after you change the brightness.
:::

## Selects

| Entity | Entity ID | Attributes | Tier | Tags and gates | Details |
| --- | --- | --- | --- | --- | --- |
| Nightlight Mode | `select.home_living_room_nightlight_mode` | none | fast | <span class="api-tag api-tag--write">write</span> | Options `ambient` (Ambient), `disabled` (Disabled), and `schedule` (Schedule). The mode is derived from the eero's state: nightlight off is `disabled`, nightlight on without a schedule is `ambient`, and nightlight on with a schedule is `schedule`. Config category. |

Selecting an option writes the following:

- `disabled` turns the nightlight off.
- `ambient` turns the nightlight on and disables the schedule.
- `schedule` turns the nightlight on with the schedule enabled. It sends the stored on and off times again. If the stored times are not text values, the write does nothing.

## Times

Both time entities are <span class="api-tag api-tag--write">write</span> entities in the `config` category, read from the fast tier. Each is created only when the Beacon reports a schedule time that the integration can parse. Some Beacons do not report a schedule, and then neither time entity exists.

| Entity | Entity ID | Format | Details |
| --- | --- | --- | --- |
| Nightlight On | `time.home_living_room_nightlight_on` | `HH:MM` | The start of the nightlight schedule. Writing a time keeps the end time as it is. Seconds are not used. |
| Nightlight Off | `time.home_living_room_nightlight_off` | `HH:MM` | The end of the nightlight schedule. Writing a time keeps the start time as it is. Seconds are not used. |
