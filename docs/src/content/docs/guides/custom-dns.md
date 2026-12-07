---
title: Set custom DNS
description: Set custom DNS servers for an eero network with eero.set_custom_dns or the Local DNS Caching switch, switch back to automatic DNS, and automate these changes safely, knowing that every DNS change restarts the whole mesh.
---

:::danger[Every DNS change restarts the mesh]
Each DNS write restarts every eero on the network a few minutes after the write. Devices lose their connection while the eeros restart. This applies to the `eero.set_custom_dns` action and to the **Local DNS Caching** switch. Change DNS only when you can accept the outage, and do not automate it on a short interval.
:::

**Goal:** point a network at custom DNS servers, or switch it back to automatic (ISP-provided) DNS, with a single write per change.

**Prerequisites:** the network is set up in the integration. You have the DNS server addresses you want to use. The examples use the placeholder addresses `192.0.2.53` and `192.0.2.54` for IPv4, and `2001:db8::53` for IPv6.

## Check the current DNS mode

The **DNS mode** sensor shows `custom` or `automatic`.

1. Go to **Developer tools** > **States**.
2. In the filter, enter `sensor.home_dns_mode`.

The sensor reads the fast tier. After a change, it updates on the next fast poll, not immediately. See [Data updates and polling](/configuration/data-updates/).

## Set custom DNS servers

The `eero.set_custom_dns` action writes the IPv4 and IPv6 servers you list. Use a YAML list for each address family. A comma-separated string is sent as one address, so do not write `ipv4: "192.0.2.53, 192.0.2.54"`.

1. Open **Developer tools** > **Actions**, and switch to YAML mode.
2. Paste the action below and run it.
3. Wait for the next fast poll, then check `sensor.home_dns_mode`.

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.set_custom_dns
data:
  target_network: Home
  ipv4:
    - 192.0.2.53
    - 192.0.2.54
  ipv6:
    - "2001:db8::53"
```

The action sends one write, and only for the address families that differ from the current settings. If the network already has these servers, the action sends nothing. A family that you leave out keeps its current servers.

## Switch back to automatic DNS

Set `automatic` to `true`. This switches both families back to automatic DNS, and it ignores `ipv4` and `ipv6`.

```yaml title="Developer tools > Actions (YAML mode)"
action: eero.set_custom_dns
data:
  target_network: Home
  automatic: true
```

If both families are already automatic, the action sends nothing.

## Automate the change safely

The examples below change DNS when a helper turns on, and switch back when it turns off. Create the `use_custom_dns` input boolean helper first. Each automation uses `mode: single`, so one run cannot start while another is still running.

```yaml title="automations.yaml"
- alias: "Use custom DNS on the Home network"
  mode: single
  triggers:
    - trigger: state
      entity_id: input_boolean.use_custom_dns
      to: "on"
  actions:
    - action: eero.set_custom_dns
      data:
        target_network: Home
        ipv4:
          - 192.0.2.53
          - 192.0.2.54
        ipv6:
          - "2001:db8::53"
- alias: "Return the Home network to automatic DNS"
  mode: single
  triggers:
    - trigger: state
      entity_id: input_boolean.use_custom_dns
      to: "off"
  actions:
    - action: eero.set_custom_dns
      data:
        target_network: Home
        automatic: true
```

Keep these rules in any automation you write:

- Do not retry a failed DNS call in a loop, and do not run the action on a short repeating trigger. Each write that changes the settings restarts the mesh.
- Do not toggle the helper to test the automation. Each change restarts every eero.
- If the action fails, check the network before you run it again.

## Local DNS Caching

The **Local DNS Caching** switch, `switch.home_local_dns_caching`, is a DNS write too. Turning it on or off restarts every eero a few minutes later, in the same way as the action. The integration does not refresh its state right after the change, so the switch updates on the next fast poll.

## Related

- [Actions reference](/reference/actions/#eeroset_custom_dns): every field of `eero.set_custom_dns`.
- [Network entities](/reference/entities/network/): the DNS mode sensor and the Local DNS Caching switch.
- [Data updates and polling](/configuration/data-updates/): which changes refresh data right away.
