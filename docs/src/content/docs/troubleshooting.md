---
title: Troubleshooting
description: Symptoms, causes, and fixes for homeassistant-eero, covering reauthentication, Repairs issues, rate limits and timeouts, content filter switches, device trackers, missing and stale devices, debug logging, diagnostics, and saved API responses.
---

Each section starts with the symptom you see. Then it gives the cause and the fix. For the entities and their gates, see [Entities overview](/reference/entities/overview/). To report a problem, follow [Diagnostics for bug reports](/guides/bug-reports/).

## Re-authentication

### The integration asks to re-authenticate

**Symptom:** a notice titled "Reauthenticate Eero account" appears, and the integration's entities are unavailable.

**Cause:** the eero session expired or was revoked. For example, you signed out of all sessions in the eero app.

**Fix:**

1. Open the notice, or go to **Settings** > **Devices & services** > **eero**, and start the reauthentication.
2. Enter the login (email address or phone number) and the verification code that eero sends.

The account must be the same one the entry was set up with. Another account is refused with this message: "The verified account is not the account this entry was set up with. To use a different account, choose Reconfigure, then Change account." To use a different account, see [Reconfigure](/configuration/reconfigure/).

## Repairs issues

### A Repairs issue appears

**Symptom:** a Repairs issue appears under **Settings** > **System** > **Repairs**.

**Cause and fix:** the integration raises four kinds of issue. The titles below are the exact titles that Home Assistant shows.

| Issue title | Meaning | What to do |
| --- | --- | --- |
| eero Plus required for {feature} | The network is not entitled to a feature that needs eero Plus. The entities that depend on it are not created. | Subscribe to eero Plus, or ignore the issue. It clears itself once the subscription is active. |
| {feature} is not available | The hardware or the account does not support the feature. The entities that depend on it are not created. | Nothing. It clears itself if the feature becomes available. |
| Network {network} is unavailable | The eero API no longer finds a configured network. It was removed from the account, or the account lost access to it. Its entities are unavailable. Other networks keep working. | Deselect the network in **Configure**, or restore access in the eero app. It clears itself once the network answers again. |
| Live WAN throughput is not available on {network} | The network refused the live usage burst that the WAN download and WAN upload sensors need. The two sensors stay unavailable, and the network is not asked again until the integration is reloaded. | Disable the two sensors if the network does not support the burst. Otherwise, fix the cause, such as access or the subscription, and reload the integration. |

The `{feature}` placeholder shows the feature's key. The keys are `blacklist`, `schedules`, `content_filters`, `reservations`, `forwards`, `fast_transition`, `connections`, `thread`, `entitlements`, `backup_access_points`, `backup_internet`, `updates`, and `wan_throughput`, along with the activity metric keys you select.

:::note[Ignored issues]
Version 2.4.0 changed the Repairs issue IDs. An issue you ignored before the update can appear again. Ignore it again to hide it.
:::

## Rate limits and timeouts

### Entities are unavailable, or the log mentions rate limits

**Symptom:** entities become unavailable, and the log shows one of these messages:

- "Rate limited by the eero API; the next poll is in {seconds} seconds."
- "Timed out talking to the eero API."
- "The eero API rejected the request: {error}"

**Cause:** the eero API rate-limited the integration, a request timed out, or the API rejected a request.

**Fix:** the integration backs off on its own and recovers on the next successful poll. When the fast tier is rate-limited, its interval doubles on each limited poll, up to 15 minutes. A failed hourly or daily poll is retried after 5, then 10, then 15 minutes. If the API sends a `Retry-After` header, the next poll waits at least that long, up to one hour.

:::tip[Reduce the request volume]
If the problems recur, raise the polling interval in **Reconfigure** > **Polling settings**. Select fewer activity metrics, because each one adds a request every hour. A profile metric adds one request for each profile.
:::

The polling timeout cannot be higher than 30 seconds, which is the limit of the `eero-api` client.

## Entities

### Content filter switches are unavailable

**Symptom:** the content filter switches on a profile show unavailable.

**Cause:** the network's DNS-policy filtering is off. eero Plus alone is not enough.

**Fix:** turn on content filtering for the network in the eero app. The switches become available on the next fast poll. Their state is read on the next daily poll, or after you change one. See [Profile entities](/reference/entities/profile/#content-filter-switches).

### A device tracker flips between home and away

**Symptom:** a device tracker changes between `home` and `not_home` while the device stays on your network.

**Cause:** Wi-Fi devices that sleep drop off the network for a short time.

**Fix:** in **Configure**, open **Miscellaneous options** for the network, and set **Consider home interval** to a value longer than the polling interval. For example, use 10 minutes with the default 300-second polling interval. The value is in minutes, from 0 to 30. A value of 0 turns the feature off. The integration logs an info message at setup when the consider home interval is not longer than the polling interval.

### A device is missing

**Symptom:** a client has no device, or it is missing some of its entities.

**Cause and fix:**

- The client filter excludes it. In **Configure**, go to **Select network resources**. With **Include selected**, only the clients you select get entities. Select the client, or change the filter to **Exclude selected**.
- An entity needs eero Plus, and the network does not have it. Plus entities are not created without the subscription.
- An activity sensor exists only when you select its metric in the activity metrics step.

### A device that is gone stays listed

**Symptom:** a client device stays in Home Assistant after the eero stopped reporting it as connected.

**Fix:** open the device's page in Home Assistant, and select **Delete**. Home Assistant allows the deletion only when the eero does not report the client as connected. The client is added back if it reconnects and the client filter allows it.

## Diagnostics and logs

### Enable debug logging

**Symptom:** you need more detail from the log to report a problem.

**Fix:** turn on debug logging from the integration's page with **Enable debug logging**, reproduce the problem, and then turn it off to download the log. Or add this to `configuration.yaml`, and restart Home Assistant:

```yaml title="configuration.yaml"
logger:
  default: warning
  logs:
    custom_components.eero: debug
    eero: debug
```

`custom_components.eero` is the integration. `eero` is the `eero-api` client. Tokens, passwords, and verification codes are not logged. For the logger integration, see the [Home Assistant logger documentation](https://www.home-assistant.io/integrations/logger/).

### Download diagnostics

**Symptom:** a bug report asks for the integration's diagnostics.

**Fix:** download the diagnostics from the entry's menu, and review the file before you share it. See [Diagnostics](/reference/diagnostics/) for what the file contains and what to review.

### Save API responses

**Symptom:** a problem depends on a particular response from the eero API.

**Fix:** turn on **Save redacted server responses to .storage/eero_responses** in **Reconfigure** > **Polling settings**, or in the advanced options. The integration writes each response to `config/.storage/eero_responses/`. It redacts tokens, passwords, and keys, and it never saves the login exchange. The files still contain MAC and IP addresses, device names, and email addresses, so treat them as private. Turn the option off when you have the data you need. See [Diagnostics](/reference/diagnostics/#saved-api-responses-are-different).

## Data is out of date

**Symptom:** a change you made in the eero app does not appear in Home Assistant right away.

**Cause:** the integration polls the eero cloud and receives no pushed changes. Data from the daily tier, such as bedtime schedules, the block list, reservations, port forwards, Thread, and firmware, can take up to a day to update.

**Fix:** nothing is needed. To see the change sooner, make the change from Home Assistant, which refreshes the tier that holds the data. See [Data updates and polling](/configuration/data-updates/).
