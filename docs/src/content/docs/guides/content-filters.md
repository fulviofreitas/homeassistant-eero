---
title: Content filters and blocked apps
description: Turn the eero Plus content filter switches on and off for each profile, check that DNS-policy filtering is on, enable profile ad blocking, and block apps for a profile with eero.set_blocked_apps and the Block Apps sensor.
---

:::note[eero Plus]
Content filters, ad blocking, and the blocked apps action need an eero Plus subscription on the network. Without it, the entities are not created. The integration does not check the subscription before it calls `eero.set_blocked_apps`. If eero rejects the request, Home Assistant shows the error.
:::

**Goal:** filter content and block apps for a profile, such as `Kids`, from Home Assistant.

**Prerequisites:** eero Plus on the network, content filtering turned on for the network in the eero app, and the profile selected in the integration.

## Check that content filtering is on

The ten content filter switches are unavailable unless DNS-policy filtering is on for the network. Having eero Plus is not enough. Turn on content filtering for the network in the eero app. The switches become available on the next fast poll. Their state is read on the daily poll and after each change. If the switches stay unavailable, see [Troubleshooting](/troubleshooting/#content-filter-switches-are-unavailable).

## Content filter switches

Each profile has ten content filter switches. The table lists them for a profile named `Kids` on a network named `Home`:

| Switch name | Entity ID |
| --- | --- |
| Adult Content Filter | `switch.home_kids_adult_content_filter` |
| Chat and Messaging Content Filter | `switch.home_kids_chat_and_messaging_content_filter` |
| Gaming Content Filter | `switch.home_kids_gaming_content_filter` |
| Illegal or Criminal Content Filter | `switch.home_kids_illegal_or_criminal_content_filter` |
| Shopping Content Filter | `switch.home_kids_shopping_content_filter` |
| Social Media Content Filter | `switch.home_kids_social_media_content_filter` |
| Streaming Content Filter | `switch.home_kids_streaming_content_filter` |
| Violent Content Filter | `switch.home_kids_violent_content_filter` |
| SafeSearch Content Filter | `switch.home_kids_safesearch_content_filter` |
| YouTube Restricted Content Filter | `switch.home_kids_youtube_restricted_content_filter` |

Turn a filter on or off like any switch, for example from an automation:

```yaml title="Developer tools > Actions (YAML mode)"
action: switch.turn_on
target:
  entity_id: switch.home_kids_social_media_content_filter
```

### Check the state after a change

In a test on two eero Max 7 and two eero Pro 6 units with firmware v7.18.4-306, eero saved all ten filters and no eero restarted. The streaming filter also blocked YouTube and Netflix on a phone. Blocking was not checked for the other nine.

eero can accept a change and not apply it. The integration re-reads the state after each change. Check the switch after it updates, and confirm the filter's effect on a device, because the switch shows what eero reports.

## Ad blocking

Ad blocking works at two levels:

- `switch.home_ad_blocking` turns ad blocking on for the whole network.
- `switch.home_kids_ad_blocking` turns it on for one profile. It adds or removes the profile from the network's ad-block list.

`sensor.home_ad_blocking_status` reports whether ad blocking is off, on for the network, or on for some profiles.

## Block apps for a profile

The `eero.set_blocked_apps` action sets the list of blocked apps for a profile. The list you pass replaces the profile's current blocked apps. An empty list unblocks every supported app. The action does not check whether the list already matches, so it always sends the request.

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.set_blocked_apps
data:
  blocked_apps:
    - tiktok
    - roblox
  target_profile: Kids
  target_network: Home
```

The `blocked_apps` field accepts the app IDs listed in the [actions reference](/reference/actions/#eeroset_blocked_apps). Values are case-sensitive, and `last.fm` includes a dot.

The **Block Apps** binary sensor, `binary_sensor.home_kids_block_apps`, is on when the profile has any blocked apps. While it is on, its `blocked_apps` attribute lists the app IDs.

The automation below blocks three apps every night and clears the list in the morning:

```yaml title="automations.yaml"
- alias: "Block social apps for the Kids profile at night"
  triggers:
    - trigger: time
      at: "21:00:00"
  actions:
    - action: eero.set_blocked_apps
      data:
        blocked_apps:
          - tiktok
          - instagram
          - snapchat
        target_profile: Kids
        target_network: Home
- alias: "Unblock apps for the Kids profile in the morning"
  triggers:
    - trigger: time
      at: "06:30:00"
  actions:
    - action: eero.set_blocked_apps
      data:
        blocked_apps: []
        target_profile: Kids
        target_network: Home
```

:::caution[The morning step clears every blocked app]
An empty list replaces the profile's whole list of blocked apps, so it clears every app on that list. To keep some apps blocked, list them in the morning step instead of leaving the list empty.
:::

## Related

- [Profile entities](/reference/entities/profile/): the content filter, ad blocking, and Block Apps entities.
- [Actions reference](/reference/actions/#eeroset_blocked_apps): every field of `eero.set_blocked_apps`, with the full list of app IDs.
- [Pause a profile on a schedule](/guides/pause-profiles/): pause the profile's internet access instead of filtering it.
