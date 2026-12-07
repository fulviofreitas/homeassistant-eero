---
title: Options flow
description: How the Configure option of an eero entry changes networks, resources, activity metrics, miscellaneous settings, and polling after setup, what deselecting each one removes, and when the integration reloads.
---

After setup, use **Configure** to change which networks, devices, activity metrics, and miscellaneous settings the integration uses. Its last step also holds the polling settings. To change the polling settings without the other steps, or to change the eero account, use [Reconfigure](/configuration/reconfigure/).

## Open Configure

1. Go to **Settings** > **Devices & services** and select **eero**.
2. Select the entry for the account.
3. Select **Configure**.

The form does not show a menu. It opens directly on the first step, and every field is filled in with the current value.

## Steps in order

The steps are the same as in [setup](/configuration/setup/), without the login and verification steps:

1. **Select Eero networks:** the networks the entry uses.
2. **Select network resources:** for each selected network, the eeros, profiles, clients, and filter behavior.
3. **Select activity metrics:** for each selected network, the activity metrics.
4. **Miscellaneous options:** for each selected network, the consider home interval and the two naming options.
5. **Advanced options:** saved responses, the polling interval, and the polling timeout.

Select **Submit** on the last step to save. When a value changed, saving reloads the integration with the new values.

## What deselecting removes

Changes take effect when you save. The integration reloads, and then it removes the devices and entities that no longer match your selection.

| Change | Result |
| --- | --- |
| Deselect a network | The integration stops using the network. Its network device, and the devices of its resources that no other configured network selects, are removed. |
| Deselect an eero or a profile | Its device and entities are removed. |
| Deselect a client, with the include filter | The client's device and entities are removed. |
| Select a client, with the exclude filter | The client's device and entities are removed, because the client is now excluded. |
| Deselect a client, with the exclude filter | The client gets a device and entities, because it is no longer excluded. |
| Deselect an activity metric | Its entity is deleted at the next setup. |

The resources step shows this warning in its description: "Deselecting a resource will delete (or add, depending on filter method) that device entry and all associated entities."

To bring back a removed device or entity, select it again and save.

:::note
When two or more networks are configured, a device is removed only if every configured network considers it stale. A client that one network still selects keeps its device.
:::

## Saved settings and the options flow

The options flow stores its values alongside the values from setup. The options take precedence. The integration reads the polling interval and timeout from the options, and it limits them to the valid range: the interval is at least 60 seconds, and the timeout is at most 30 seconds.

The Configure form shows the same labels as setup, but without the help text under each field.

## When the integration failed to load

Configure still works when the entry failed to load. For example, a network that was removed from the account may stop the integration from loading. In that case, the integration builds a connection from the stored session and lets you deselect the network that no longer exists.

## Errors

If the integration cannot read the account's networks from the eero API, the form stops with this message:

> Could not read the account's networks from the eero API. Try again later.

If the polling timeout is not less than the polling interval, the Advanced options form shows this error:

> Polling timeout should be set less than scan interval in order to avoid potential problems.

The form limits already keep the timeout below the interval, so you are unlikely to see this error.

## Next steps

- [Reconfigure](/configuration/reconfigure/): change the polling settings or the eero account.
- [Data updates and polling](/configuration/data-updates/): how the polling interval affects the data you see.
- [Troubleshooting](/troubleshooting/): a device is missing, or a device stays listed after you remove it.
