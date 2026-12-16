[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=for-the-badge)](https://github.com/hacs/integration)
[![Documentation](https://img.shields.io/badge/docs-homeassistant--eero--docs.pages.dev-2ee59d.svg?style=for-the-badge)](https://homeassistant-eero-docs.pages.dev/)

# eero for Home Assistant

A custom integration that brings eero mesh Wi-Fi networks into [Home Assistant](https://www.home-assistant.io). It reads your networks, eeros, profiles, and connected devices from the eero cloud, and lets you control them: pause a profile, block a device, turn the guest network on or off, change network settings, install firmware, and more.

This is an unofficial project, not affiliated with or endorsed by eero or Amazon.

## Documentation

**The full documentation is at [homeassistant-eero-docs.pages.dev](https://homeassistant-eero-docs.pages.dev/).** It's the single source of user documentation for this integration; this README only points to it.

| To do this | Read |
| --- | --- |
| Check what you need before you install | [Prerequisites](https://homeassistant-eero-docs.pages.dev/getting-started/prerequisites/) |
| Install with HACS or by hand, update, or remove the integration | [Installation](https://homeassistant-eero-docs.pages.dev/installation/) |
| Add the integration and see your first entities | [Quick start](https://homeassistant-eero-docs.pages.dev/getting-started/quick-start/) |
| Understand every setup step, option, and default | [Setup walkthrough](https://homeassistant-eero-docs.pages.dev/configuration/setup/) |
| Learn how often data updates and how rate limits are handled | [Data updates and polling](https://homeassistant-eero-docs.pages.dev/configuration/data-updates/) |
| Automate presence, profiles, guest Wi-Fi, DNS, and more | [Guides](https://homeassistant-eero-docs.pages.dev/guides/presence/) and [Recipes](https://homeassistant-eero-docs.pages.dev/guides/recipes/) |
| Look up an entity, attribute, or entity ID | [Entities reference](https://homeassistant-eero-docs.pages.dev/reference/entities/overview/) |
| Look up an `eero.*` action and its fields | [Actions reference](https://homeassistant-eero-docs.pages.dev/reference/actions/) |
| See what the integration can't do | [Known limitations](https://homeassistant-eero-docs.pages.dev/limitations/) |
| Fix a problem or prepare a bug report | [Troubleshooting](https://homeassistant-eero-docs.pages.dev/troubleshooting/) and [Diagnostics for bug reports](https://homeassistant-eero-docs.pages.dev/guides/bug-reports/) |
| Upgrade from an earlier version | [Migration and upgrades](https://homeassistant-eero-docs.pages.dev/project/migration/) |
| Contribute code, docs, or a translation | [Contributing](https://homeassistant-eero-docs.pages.dev/project/contributing/) |

AI agents can read the whole site as plain text from [`llms.txt`](https://homeassistant-eero-docs.pages.dev/llms.txt).

## Install

[![Open your Home Assistant instance and open this repository inside HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=fulviofreitas&repository=homeassistant-eero&category=integration)

Select **Download** on the page that opens, and then restart Home Assistant. For the manual method and the requirements, see [Installation](https://homeassistant-eero-docs.pages.dev/installation/).

## Project

- **History:** this fork continues [lpleva/home-assistant-eero](https://github.com/lpleva/home-assistant-eero), itself a fork of [schmittx/home-assistant-eero](https://github.com/schmittx/home-assistant-eero). From 2.0.0 it talks to the eero cloud through the [`eero-api`](https://pypi.org/project/eero-api/) package. See [Project background](https://homeassistant-eero-docs.pages.dev/getting-started/introduction/#project-background).
- **Changes:** [CHANGELOG.md](CHANGELOG.md) records what each version changed. The current version is the `version` field in `custom_components/eero/manifest.json`.
- **Issues:** report problems in the [issue tracker](https://github.com/fulviofreitas/homeassistant-eero/issues).
- **Docs source:** the site is built from [`docs/`](docs/). To change the documentation, edit the pages there.

## Credit

- [schmittx/home-assistant-eero](https://github.com/schmittx/home-assistant-eero) - the original integration
- [@343max's eero-client project](https://github.com/343max/eero-client) - Basic API auth and refresh methods
- [@jrlucier's eero_tracker project](https://github.com/jrlucier/eero_tracker) - Initial Home Assistant idea

<div align="center">

## 📊 Repository Metrics

![Repository Metrics](https://raw.githubusercontent.com/fulviofreitas/homeassistant-eero/metrics/metrics.repository.svg)

</div>
