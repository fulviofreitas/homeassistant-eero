---
title: eero Beacon entities
description: The entities the integration creates for an eero Beacon, and why the nightlight controls are not available until someone tests them on a Beacon.
---

An eero Beacon is an eero whose model is `eero Beacon`. It has every entity on the [eero gateway or extender](/reference/entities/eero/) page: 8 base entities, plus its activity data usage sensors and port sensors.

## Nightlight controls

:::note[Not available since 3.0.0]
The integration does not create the nightlight mode, brightness, and on and off time entities. Nobody has confirmed on a real Beacon that they work and do not restart the eero. When you upgrade to 3.0.0, the entities from earlier versions are removed.
:::

If you have a Beacon, you can help bring them back. [Issue #97](https://github.com/fulviofreitas/homeassistant-eero/issues/97) has a short test that needs no code. Until then, use the eero app to control the nightlight.
