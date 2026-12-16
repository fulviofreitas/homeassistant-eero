---
title: Quality scale
description: Summary of the integration's quality_scale.yaml, the Home Assistant quality scale rules it tracks, each rule's status (done, exempt, or todo) and exemption reason, grouped by the Bronze, Silver, Gold, and Platinum tiers, with the counts for each status.
---

The integration keeps a `quality_scale.yaml` file. It lists each rule of the [Home Assistant integration quality scale](https://developers.home-assistant.io/docs/core/integration-quality-scale/) with a status of `done`, `exempt`, or `todo`. A rule marked `exempt` does not apply to this integration, and the file gives the reason. The file groups its rules under the Bronze, Silver, Gold, and Platinum headings.

The integration's `manifest.json` does not declare a quality scale level. This page reports what the file records, and it does not claim an official level.

## Counts

The file lists 54 rules. None is marked `todo`.

| Tier | Rules | Done | Exempt | Todo |
| --- | --- | --- | --- | --- |
| Bronze | 20 | 18 | 2 | 0 |
| Silver | 10 | 10 | 0 | 0 |
| Gold | 21 | 19 | 2 | 0 |
| Platinum | 3 | 3 | 0 | 0 |
| **Total** | **54** | **50** | **4** | **0** |

The file records 97 percent line coverage for the integration's tests, measured across the standalone and Home Assistant test suites. The coverage figure is taken from the file and might be out of date.

## Bronze

| Rule | Status | Note |
| --- | --- | --- |
| action-setup | done | Every action is registered at setup, and each action skips entries that are not loaded. See [Actions](/reference/actions/). |
| appropriate-polling | done | Three polling tiers, with a burst only while a WAN sensor is enabled. See [Data updates and polling](/configuration/data-updates/). |
| brands | done | The icon and logo ship with the integration. |
| common-modules | done | Coordinators, the entity base, actions, and the forms each live in their own module. |
| config-flow | done | The config flow and options flow have descriptions for their fields. |
| config-flow-test-coverage | done | The tests cover the setup, reauthentication, reconfigure, and options flows. |
| dependency-transparency | done | The `eero-api` package comes from PyPI, and its source is on GitHub. |
| docs-actions | done | The [Actions](/reference/actions/) reference covers all 13 actions. |
| docs-conditions | exempt | The integration provides no conditions. |
| docs-high-level-description | done | See the [Introduction](/getting-started/introduction/). |
| docs-installation-instructions | done | See [Installation](/installation/). |
| docs-removal-instructions | done | See [Remove the integration](/installation/#remove-the-integration). |
| docs-triggers | exempt | The integration provides no triggers. |
| entity-event-setup | done | Entities read from their coordinators. None subscribes to events itself. |
| entity-unique-id | done | Unique IDs come from the configured network, resource, and entity keys, not from live data. |
| has-entity-name | done | Entity names come from the device name and the translated entity name. |
| runtime-data | done | Each config entry keeps its runtime data in the entry. |
| test-before-configure | done | The login and verification steps check the account before the entry is created. |
| test-before-setup | done | The fast tier's first refresh runs during setup; the hourly and daily tiers' first refresh runs right after it, in the background. An expired session starts reauthentication. |
| unique-config-entry | done | The eero account ID is the unique ID, so an account cannot be added twice. |

## Silver

| Rule | Status | Note |
| --- | --- | --- |
| action-exceptions | done | Action and write errors are translated, and an expired session starts reauthentication. |
| config-entry-unloading | done | Unloading removes the platforms and the entry's Repairs issues. |
| docs-configuration-parameters | done | The configuration options are documented in [Options](/configuration/options/) and [Reconfigure](/configuration/reconfigure/). |
| docs-installation-parameters | done | The setup parameters are documented in [Setup walkthrough](/configuration/setup/). |
| entity-unavailable | done | An entity is unavailable when its last poll failed or its resource is no longer reported. |
| integration-owner | done | The code owner is listed in `manifest.json`. |
| log-when-unavailable | done | The coordinator logs once when a tier becomes unavailable and once when it recovers. |
| parallel-updates | done | Read-only platforms set `PARALLEL_UPDATES` to 0, and the platforms that write set it to 1. |
| reauthentication-flow | done | The reauthentication flow requires the same account, and it stores the new token. |
| test-coverage | done | The file records the coverage figure given above. |

## Gold

| Rule | Status | Note |
| --- | --- | --- |
| devices | done | One device for each network, eero, profile, client, and backup network. Each device links to its network. |
| diagnostics | done | The diagnostics download summarizes the entry. See [Diagnostics](/reference/diagnostics/). |
| discovery | exempt | Cloud-account integration; the eero account cannot be discovered on the local network. |
| discovery-update-info | exempt | No discovery; the integration talks only to the cloud API. |
| docs-data-update | done | See [Data updates and polling](/configuration/data-updates/). |
| docs-examples | done | The guides include automation examples. See [Recipes](/guides/recipes/). |
| docs-known-limitations | done | See [Known limitations](/limitations/). |
| docs-supported-devices | done | See [Supported devices and features](/getting-started/introduction/#supported-devices-and-features). |
| docs-supported-functions | done | The entity reference covers the supported functions. See [Entities overview](/reference/entities/overview/). |
| docs-troubleshooting | done | See [Troubleshooting](/troubleshooting/). |
| docs-use-cases | done | See [Use cases](/getting-started/introduction/#use-cases). |
| dynamic-devices | done | Clients and profiles added after setup get entities without a reload, within the client filter. |
| entity-category | done | Entities use the diagnostic and config categories. See [Entities overview](/reference/entities/overview/#entity-categories). |
| entity-device-class | done | Entities set device classes where the API data fits one. |
| entity-disabled-by-default | done | The port action buttons and the WAN sensors are disabled by default. |
| entity-translations | done | Entity names, states, and attributes come from translations, and pt-BR is included. See [Translations](/project/translations/). |
| exception-translations | done | Action errors and coordinator failures use translated messages. |
| icon-translations | done | Icons come from the integration's icon file, keyed by translation key. |
| reconfiguration-flow | done | Reconfigure offers Polling settings and Change account. See [Reconfigure](/configuration/reconfigure/). |
| repair-issues | done | Repairs issues are raised for features that are unavailable, and cleared when the feature works again. See [Troubleshooting](/troubleshooting/#a-repairs-issue-appears). |
| stale-devices | done | Deselected resources are removed at setup, and a disconnected client can be deleted from its device page. |

## Platinum

| Rule | Status | Note |
| --- | --- | --- |
| async-dependency | done | The `eero-api` package uses asyncio and aiohttp, and no executor jobs remain. |
| inject-websession | done | The integration passes Home Assistant's shared HTTP session to the API client. |
| strict-typing | done | The integration passes mypy in strict mode, checked in CI. |
