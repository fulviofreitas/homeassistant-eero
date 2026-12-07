---
title: Reconfigure
description: Change the polling settings or the eero account of an eero entry with Reconfigure, read the outcome of each account change, and sign in again when the eero session expires.
---

**Reconfigure** changes two things for an entry: its polling settings, and the eero account it uses. To change which networks and devices the entry uses, use [Configure](/configuration/options/) instead.

## Open Reconfigure

1. Go to **Settings** > **Devices & services** and select **eero**.
2. Select the entry for the account.
3. Open the menu (three dots) and select **Reconfigure**.

The menu offers two items: **Polling settings** and **Change account**.

## Polling settings

**Polling settings** changes how often and how long the integration waits for eero. It has three fields, with the same labels and limits as the advanced options in [setup](/configuration/setup/#advanced-options). Each field starts with the entry's current value. The defaults below are the values setup starts with.

| Field | Label | Default | Limits |
| --- | --- | --- | --- |
| `save_responses` | Save redacted server responses to .storage/eero_responses | Off | On or off |
| `scan_interval` | Polling interval | 300 seconds | 60 to 600 seconds, in steps of 30 |
| `timeout` | Polling timeout | 30 seconds | 10 to 30 seconds, in steps of 5 |

When you select **Submit**, the integration saves the values and reloads. The entry then finishes with the message:

> The entry was reconfigured successfully

To learn what the polling interval changes, see [Data updates and polling](/configuration/data-updates/).

## Change account

**Change account** switches the entry to a different eero account. The devices, entities, and their history are kept. They are tied to the network, eero, and client IDs, not to the account.

1. Choose **Change account**.
2. In **Login (email or SMS phone number)**, enter the login of the new account, and select **Submit**. The field is empty. Enter the login again even if it is the current account.
3. In **Verification code**, enter the code eero sends to the new login, and select **Submit**.

The new account must be an admin of the networks the entry uses. The outcome depends on which networks it can see.

| Case | Result |
| --- | --- |
| It can see all of the entry's networks | The entry switches to the new account and reloads. The flow ends with: The entry now uses the new account |
| It can see only some of them | The form **Some networks are not available** lists the networks it cannot see. If you select **Submit**, the entry switches to the new account. Those networks stay configured but become unavailable. Deselect them in **Configure**, or change back to the previous account. |
| It can see none of them | Nothing changes. The flow ends with: The new account cannot see any of the networks this entry is configured for. Nothing was changed. |
| It is already set up in another entry | Nothing changes. The flow ends with: The new account is already set up in another entry |
| It is the account the entry already uses | The change is allowed, and it renews the session. |

Two more messages can appear:

- **Invalid login** or **Invalid code**, if eero does not accept the login or the code.
- A setup or account change for the same account is already in progress, if another flow for that account is running.

The integration does not sign the previous account out of eero. If you used that account only for Home Assistant, remove it as an admin in the eero app.

## Sign in again

The integration starts reauthentication when the eero session expires, for example after you sign out of all sessions in the eero app. Entities stay unavailable until you sign in again. The integration shows a notice that asks you to reauthenticate, and it also starts the flow when a change you make from Home Assistant is rejected because the session has expired.

The sign-in form is **Reauthenticate Eero account**:

1. In **Login (email or SMS phone number)**, the stored login is filled in. Check it, and select **Submit**.
2. In **Verification code**, enter the code eero sends to the login, and select **Submit**.

The account must be the same account the entry was set up with. If you sign in with a different account, the flow ends with this message:

> The verified account is not the account this entry was set up with. To use a different account, choose Reconfigure, then Change account.

When the code is accepted for the same account, the flow ends with: Re-authentication was successful.

If an action or an entity change fails because the session expired, Home Assistant shows this error:

> The eero session has expired. Sign in again from the integration page.

## Next steps

- [Options flow](/configuration/options/): change the networks, devices, and activity metrics.
- [Troubleshooting](/troubleshooting/): what to do when entities are unavailable.
