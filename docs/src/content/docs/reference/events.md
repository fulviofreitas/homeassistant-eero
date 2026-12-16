---
title: Events
description: The App events event entity, its entity ID, event type, attributes, hourly timing, and no-replay behavior, why the integration defines no device triggers, and an automation that reacts to new eero app events through a state trigger.
---

The integration has one event: the **App events** entity. It fires when the eero app's activity feed gets a new event. The integration defines no device triggers, conditions, or logbook entries. To react to events, use a state trigger on the event entity, as shown below.

## App events entity

| Property | Value |
| --- | --- |
| Entity ID | `event.home_app_events` for the network `Home`. The pattern is `event.<network>_app_events`. |
| Device | The network device |
| Unique ID | `NID-app_events` |
| Category | Diagnostic |
| Tier | Hourly |
| Created when | You select the **App Events** metric in the activity metrics step for the network. The entity is created at setup, or on the next poll after you select the metric. |
| eero Plus | Not required |
| Event types | `app_event` |

The entity exists only when you select its activity metric. Saving that change in **Configure** reloads the integration, which creates the entity.

## Event type and attributes

Each event has the event type `app_event`. The entity's `event_types` attribute lists `["app_event"]`. Home Assistant also sets an `event_type` attribute to the type of the most recent event.

The event's data is the event object the eero API returns, with its attributes. The integration does not define or document those fields, and they can change. Before you filter on a field, open **Developer tools** > **States**, select `event.home_app_events`, and check the attributes of a recent event.

The integration redacts these keys in the event data, and replaces each value with `**REDACTED**`, wherever they appear: `active_operational_dataset`, `commissioning_credential`, `master_key`, `password`, `psk`, and `user_token`.

## When events fire

The hourly tier reads the first page of app events from the eero API, which holds 25 events. The entity fires an event as follows:

1. When the entity is added, it records the events on the current page as seen, and does not fire them. If the hourly tier has not been read yet, which is usual right after Home Assistant starts, it records the events of that first read instead.
2. On each hourly update, it fires `app_event` once for each event on the page that it has not seen before.
3. An event that is not on the page at any hourly read never fires.

The integration recognizes an event by its `id`, `timestamp`, `created_at`, or `time` field, whichever is present first. If none is present, it recognizes the event by its full content.

Events can arrive up to about an hour late, because the hourly tier fetches them. The record of seen events lives only in memory. A restart of Home Assistant, or a reload of the integration, starts a new record, so events from before the entity was added are never fired again.

Each hourly read of app events adds one request to the eero API for the network.

## Device triggers

The integration defines no device triggers, because it has no custom triggers or conditions. Use a state trigger on the event entity. The state of the event entity changes each time an event fires, and the trigger's `to_state` carries the event's attributes.

## Automation example

This automation sends a persistent notification each time a new app event arrives. It checks the `event_type` attribute before it runs the action. For more about automations, see the [Home Assistant automation documentation](https://www.home-assistant.io/docs/automation/).

```yaml title="automations.yaml"
- alias: "Notify on eero app event"
  triggers:
    - trigger: state
      entity_id: event.home_app_events
  conditions:
    - condition: template
      value_template: "{{ trigger.to_state.attributes.event_type == 'app_event' }}"
  actions:
    - action: persistent_notification.create
      data:
        title: "eero app event"
        message: "A new eero app event arrived. Open the event entity in Developer tools to see its data."
```

:::note[Check the data fields first]
The event's data fields come from the eero API and are not documented by the integration. Check them in **Developer tools** > **States** before you add a condition on a field such as a name or a category.
:::
