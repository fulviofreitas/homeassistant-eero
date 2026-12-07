---
title: Installation
description: Install the eero integration for Home Assistant with HACS or by copying the custom component by hand, restart Home Assistant, update the integration, and remove it.
---

Install the integration, restart Home Assistant, and then [add it to your Home Assistant instance](/getting-started/quick-start/). Check the [prerequisites](/getting-started/prerequisites/) first. The integration requires Home Assistant 2026.8.0 or later.

## Install with HACS (recommended)

[HACS](https://hacs.xyz/) installs the integration and offers each new release as an update.

To open the repository in HACS from your Home Assistant instance, select the button below:

[![Open this repository in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=fulviofreitas&repository=homeassistant-eero&category=integration)

1. On the page that opens in HACS, select **Download**.
2. Restart Home Assistant.

### Add the repository by hand

If the button does not open HACS, add the repository as a custom repository:

1. In HACS, open the menu and select **Custom repositories**.
2. Add `https://github.com/fulviofreitas/homeassistant-eero` with the type **Integration**.
3. Search for **eero** in HACS, open it, and select **Download**.
4. Restart Home Assistant.

## Install by hand

Use this method if you do not use HACS.

1. Download `eero.zip` from the [latest release](https://github.com/fulviofreitas/homeassistant-eero/releases/latest) of the repository. You can also copy the `custom_components/eero` folder from the source.
2. Extract `eero.zip` into `config/custom_components/eero/` in your Home Assistant configuration directory. The zip holds the integration's files at its top level, so do not create an extra `eero` folder inside. After the extraction, the file `config/custom_components/eero/manifest.json` must exist.
3. Restart Home Assistant.

## Dependencies

The integration depends on the `eero-api` package. Home Assistant installs it when the integration loads, at the version pinned in the integration's manifest. You do not install it yourself.

## Update the integration

With HACS, install the new version of **eero** when HACS offers it, then restart Home Assistant. For a manual install, copy the files from the new release over the existing `config/custom_components/eero/` folder, then restart Home Assistant.

## Remove the integration

To remove the integration:

1. In Home Assistant, go to **Settings** > **Devices & services** and select **eero**.
2. Open the menu (three dots) of the entry and select **Delete**. Repeat this for each eero entry.
3. To remove the files as well, open HACS, find **eero**, and select **Remove**. For a manual install, delete the `config/custom_components/eero` folder instead. Then restart Home Assistant.

If you turned on saved responses, also delete the `config/.storage/eero_responses/` folder. If you created an eero account only for Home Assistant, remove it as an admin in the eero app.

## Next steps

- [Quick start](/getting-started/quick-start/): add the integration and find your first entities.
- [Setup walkthrough](/configuration/setup/): every step of the setup flow.
