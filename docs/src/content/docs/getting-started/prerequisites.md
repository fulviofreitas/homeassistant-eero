---
title: Prerequisites
description: What you need before you install the eero integration for Home Assistant, including the Home Assistant version, an eero account that signs in with email or SMS, network admin access, and steps for accounts that sign in with Amazon.
---

Check these requirements before you install the integration.

## Home Assistant

- Home Assistant **2026.8.0** or later. The integration's `hacs.json` declares this minimum version.
- Internet access from Home Assistant. All data comes from the eero cloud, and the integration has no local API.

## eero account

- An eero account that signs in with an **email address** or a **phone number** that can receive an SMS. Setup sends a one-time verification code to that address or number.
- Admin access to the eero network you want to add. Any admin of the network works, so you can use a separate account for Home Assistant.

The integration does not ask for your eero password. It uses the session token that the verification code produces.

:::caution[Amazon sign-in is not supported]
Accounts that sign in to eero with Amazon cannot complete setup. Use the workaround below.
:::

### Create an account for Home Assistant

Use these steps if your eero account signs in with Amazon:

1. Create a separate eero account that signs in with an email address or a phone number. Use an address or number that you can receive codes on.
2. In the eero app, add the new account as an admin of the network you want to use.
3. In Home Assistant, sign in to the integration with the new account's email address or phone number, as described in the [quick start](/getting-started/quick-start/).

The upstream project has [step-by-step instructions for this workaround](https://github.com/schmittx/home-assistant-eero/issues/77#issuecomment-1960875926).

If you already set up the integration with another account, use **Reconfigure** > **Change account** to move the entry to the new account. See [Reconfigure](/configuration/reconfigure/).

## Optional: eero Plus

Some features need an eero Plus subscription on the network:

- Content filters, ad blocking, advanced security, and dynamic DNS.
- Backup networks, backup internet, and the Run Internet Backup Test button.
- Some activity metrics, such as day and month data usage and the ad block, threat block, and scan counters.

Without the subscription, the integration does not create the dependent entities, and it can show a Repairs issue that names the feature. The integration works without eero Plus for everything else.

## Next steps

- [Installation](/installation/): install the integration from the Marketplace, with HACS, or by hand.
- [Quick start](/getting-started/quick-start/): add the integration and sign in.
