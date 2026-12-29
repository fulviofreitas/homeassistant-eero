---
title: Diagnostics for bug reports
description: Collect the information a bug report needs for the eero integration, including debug logs, the downloaded diagnostics and what to review before you share them, saved redacted API responses, and where to file the issue.
---

**Goal:** collect debug logs, diagnostics, and, when needed, saved API responses, then file an issue with the details a maintainer needs.

**Prerequisites:** the integration installed and set up. Make a note of your Home Assistant version and the integration version. The integration version is shown in the Marketplace or HACS, and it is the `version` field of `custom_components/eero/manifest.json`.

## Enable debug logging

You can turn on debug logging from the integration page, or in `configuration.yaml`.

### From the integration page

1. Go to **Settings** > **Devices & services** and select **eero**.
2. Open the menu (three dots) and select **Enable debug logging**.
3. Reproduce the problem.
4. Open the menu again and disable debug logging. Disabling it is what makes the collected log available to download.

### In configuration.yaml

Add this block to `configuration.yaml`, and restart Home Assistant:

```yaml title="configuration.yaml"
logger:
  default: warning
  logs:
    custom_components.eero: debug
    eero: debug
```

`custom_components.eero` is the integration. `eero` is the eero-api client that the integration uses. The integration does not log tokens, passwords, or verification codes. For more about logger configuration, see the [logger integration documentation](https://www.home-assistant.io/integrations/logger/).

Turn debug logging off again when you have collected the log, because it is verbose.

## Download diagnostics

Diagnostics summarize the state of the integration without the data it reads from eero.

1. Go to **Settings** > **Devices & services** and select **eero**.
2. Open the menu (three dots) and select **Download diagnostics**.

The download has two parts. The integration's section contains:

- The polling settings, and the health of each tier.
- A numbered summary for each network, with counts of its eeros, clients, reservations, port forwards, and ports, and the WAN readings with their age in seconds. Networks are numbered in the order the config entry lists them.

The integration's section leaves out your login, account name, user token, network, eero, and client names, network IDs, IP and MAC addresses, and raw API responses. Home Assistant adds its own system information and the Repairs records for the entry, and it names the file with a local config entry ID.

### Review the download before you share it

Read the whole file before you attach it to an issue:

- Check the Repairs records. They can include a network name, because the issue text names the network.
- Check the Home Assistant metadata in the file for anything you do not want to share.

For the full content of the integration's section and the reasons each value is included, see the [diagnostics reference](/reference/diagnostics/).

## Save redacted API responses

Saved responses are a different tool from diagnostics. They record each API response that the integration receives, so a maintainer can reproduce a problem with an exact response. Use them only when a maintainer asks.

1. Go to **Settings** > **Devices & services** and select **eero**, then open the entry's menu and select **Reconfigure**.
2. Select **Polling settings**.
3. Turn on **Save redacted server responses to .storage/eero_responses**, and select **Submit**.
4. Reproduce the problem, then turn the option off again.

The responses are written to `config/.storage/eero_responses/`. Login exchanges are never saved.

:::caution[Saved responses contain private data]
The integration replaces tokens, passwords, and keys with the text `**REDACTED**`, but it keeps other values. The saved files can contain MAC and IP addresses, device names, email addresses, Wi-Fi network names, and serial numbers. Review the files before you share any of them, and delete the folder when the issue is resolved.
:::

## File an issue

Report the problem at the [issue tracker](https://github.com/fulviofreitas/homeassistant-eero/issues). Include:

- Your Home Assistant version and the integration version.
- What you expected, what happened, and the steps to reproduce it.
- The debug log, with the relevant lines and the time they were written.
- The downloaded diagnostics, after you have reviewed them.
- Saved responses only if a maintainer asked for them, and only after you have reviewed them.

Before you post, remove any private data from the log, such as IP addresses, MAC addresses, and names.

## Related

- [Troubleshooting](/troubleshooting/): solve common problems before you file an issue.
- [Diagnostics reference](/reference/diagnostics/): the full content of the downloaded diagnostics.
