---
title: Installation
description: Install the eero integration for Home Assistant from the Marketplace, with HACS, or by copying the custom component by hand, restart Home Assistant, update the integration, and remove it.
---

Install the integration, and then [add it to your Home Assistant instance](/getting-started/quick-start/). Check the [prerequisites](/getting-started/prerequisites/) first. The integration requires Home Assistant 2026.8.0 or later.

## Install from the Marketplace (recommended)

The Marketplace is part of Home Assistant 2026.11 and later, and replaces HACS. It installs the integration and offers each new release as an update. If you use an earlier version, [install with HACS](#install-with-hacs) instead.

To open the repository from your Home Assistant instance, select the button below. The same button opens the Marketplace or HACS, depending on your Home Assistant version:

[![Open this repository in the Marketplace or HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=fulviofreitas&repository=homeassistant-eero&category=integration)

1. On the page that opens, select **Install**.
2. Review the version, and then select **Install** again.
3. If Home Assistant asks for a restart, restart it.

### Add the repository from its link

If the button does not open the repository, add it yourself. You need to be an administrator, and the Marketplace asks you to connect a GitHub account if you have not done so.

1. Go to **Settings** > **Marketplace** and select **Add from link**.
2. Under **GitHub link**, enter `https://github.com/fulviofreitas/homeassistant-eero`, and then select **Add**.
3. Open **eero** in the list and install it as described above.

## Install with HACS

Use this method on Home Assistant versions before 2026.11. [HACS](https://hacs.xyz/) cannot be installed on later versions. When you update to 2026.11 or later, Home Assistant moves what you installed with HACS to the Marketplace.

1. Select the button in the previous section. If it does not open HACS, open HACS yourself, select **Custom repositories** in the menu, and add `https://github.com/fulviofreitas/homeassistant-eero` with the type **Integration**.
2. Open **eero** in HACS and select **Download**.
3. Restart Home Assistant.

## Install by hand

Use this method if you do not use the Marketplace or HACS.

1. Download `eero.zip` from the [latest release](https://github.com/fulviofreitas/homeassistant-eero/releases/latest) of the repository. You can also copy the `custom_components/eero` folder from the source.
2. Extract `eero.zip` into `config/custom_components/eero/` in your Home Assistant configuration directory. The zip holds the integration's files at its top level, so do not create an extra `eero` folder inside. After the extraction, the file `config/custom_components/eero/manifest.json` must exist.
3. Restart Home Assistant.

## Dependencies

The integration depends on the `eero-api` package. Home Assistant installs it when the integration loads, at the version pinned in the integration's manifest. You do not install it yourself.

## Update the integration

On Home Assistant 2026.11 or later, new versions appear under **Settings** > **Updates**. Install the update, then restart Home Assistant. On earlier versions, install the new version of **eero** when HACS offers it, then restart Home Assistant. For a manual install, copy the files from the new release over the existing `config/custom_components/eero/` folder, then restart Home Assistant.

## Remove the integration

To remove the integration:

1. In Home Assistant, go to **Settings** > **Devices & services** and select **eero**.
2. Open the menu (three dots) of the entry and select **Delete**. Repeat this for each eero entry.
3. Remove the files as well:
   - **Marketplace:** when you delete the last entry, Home Assistant asks whether to uninstall the integration. You can also go to **Settings** > **Marketplace**, open **eero**, and select **Uninstall** in the menu (three dots).
   - **HACS:** open HACS, find **eero**, and select **Remove**.
   - **Manual install:** delete the `config/custom_components/eero` folder.
4. Restart Home Assistant.

If you turned on saved responses, also delete the `config/.storage/eero_responses/` folder. If you created an eero account only for Home Assistant, remove it as an admin in the eero app.

## Next steps

- [Quick start](/getting-started/quick-start/): add the integration and find your first entities.
- [Setup walkthrough](/configuration/setup/): every step of the setup flow.
