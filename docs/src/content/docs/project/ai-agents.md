---
title: Use with AI agents
description: Give an AI coding assistant the homeassistant-eero documentation as plain text through the site's llms.txt files, choose the right file for a task, use a prompt with rules for the entities and actions that change your network, and verify the mesh-restarting writes before an agent calls them.
---

Give an AI assistant the homeassistant-eero documentation in a form it can read, together with a short set of rules. Then the Home Assistant YAML it writes uses the real entity IDs and action names, and it does not restart your mesh by accident.

This site publishes its documentation as plain-text files that follow the [llms.txt convention](https://llmstxt.org/). Language models read these files more reliably than HTML pages. The files are generated from the pages you are reading, so they describe the same release.

## The files

| File | Contents | Use it when |
| --- | --- | --- |
| [`/llms.txt`](https://homeassistant-eero-docs.pages.dev/llms.txt) | A short index of the site and links to the other files. It does not contain the pages. | An agent supports llms.txt discovery, or you want the agent to choose which file to load. |
| [`/llms-full.txt`](https://homeassistant-eero-docs.pages.dev/llms-full.txt) | Every page on the site, in full. | The agent has a large context window, or you need every entity and field. |
| [`/llms-small.txt`](https://homeassistant-eero-docs.pages.dev/llms-small.txt) | Every page, shortened. | The context window is limited, but the agent needs the whole site. |
| [`/_llms-txt/guides.txt`](https://homeassistant-eero-docs.pages.dev/_llms-txt/guides.txt) | The start pages, the configuration pages, and the task guides. | The agent writes an automation, a script, or a dashboard. |
| [`/_llms-txt/reference.txt`](https://homeassistant-eero-docs.pages.dev/_llms-txt/reference.txt) | The entity reference, the actions, the events, the diagnostics, and the quality scale. | The agent needs an exact entity ID, attribute, or action field. |

## Choose a file

- **Writing an automation or a script:** load the guides file, and add the reference file when the agent needs exact entity IDs or action fields.
- **Checking an entity ID or an action field:** load the reference file. It lists each entity's ID pattern and each action's fields.
- **Troubleshooting or upgrading:** load `llms-full.txt`, which contains every page, including the [migration notes](/project/migration/) and the [troubleshooting page](/troubleshooting/).
- **Not sure:** load `llms-small.txt` if it fits in the agent's context. If it does not fit, load the file that matches the task.

## Give an agent the documentation

1. Choose a file from the table.
2. Give the agent the file. Depending on the tool, you can paste the file's URL and ask the agent to read it, download the file and add it to the project, or add the URL to the tool's list of documentation sources.
3. Add the rules from the [prompt snippet](#prompt-snippet) to your prompt, or to the instructions file that your agent reads for each request.
4. Review every generated automation and script before you save it, especially any call to an action or switch that changes your network.

## Prompt snippet

Copy this text into your prompt, or into the instructions file your agent reads.

```text
You are writing Home Assistant YAML for the homeassistant-eero integration (domain eero).
Documentation: https://homeassistant-eero-docs.pages.dev/_llms-txt/reference.txt

Rules:
1. Use entity IDs and action names exactly as the reference gives them. Entity IDs follow the
   pattern <platform>.<device name>_<entity name>, such as switch.home_kids_paused. Do not
   invent an entity, attribute, or action field. If the reference does not list it, say so.
2. An entity exists only when its gate is met: eero Plus, a selected activity metric, a
   reported value, or a wireless client. Say which gate applies when you use an entity.
3. eero.set_custom_dns and the Local DNS Caching switch reboot every eero on the network a few
   minutes after a DNS change. Never call them in a loop, on a timer, or from a trigger that
   can repeat. Read the current state first, and call them only when the state must change.
4. Blocking a device, pausing a profile or device, the network Reboot button, the eero Reboot
   button, and the firmware update install all disconnect clients or restart eeros. Ask the
   user before you add them to an automation.
   eero.delete_profile and the scheduled pause writes (eero.create_schedule, update_schedule,
   delete_schedule) change when devices lose internet access. Ask the user before you call them.
5. Writes that might restart the mesh are Band Steering, UPnP, WPA3, IPv6 Enabled, Power
   saving, 802.11r fast transition, and MLO mode. Ask the user before you automate them.
6. The eero API can accept a content filter write without applying it, and eero-api logs a
   warning for each content filter write. After you write a content filter change, check the switch's state
   on a later poll.
7. Use placeholders in examples: the network Home, the profile Kids, the IP addresses in
   192.0.2.x, the IPv6 addresses in 2001:db8::, the MAC address 00:00:5e:00:53:01, and the
   email address you@example.com.
8. Give the YAML as a complete, valid block: automations.yaml entries are a top-level list,
   and actions use the action: key.
```

Rules 3 through 5 matter most. An automation that calls a restarting write on a timer, or in response to a state that changes back and forth, can restart your network again and again.

## Check the mesh-restarting writes first

:::caution[Restarts the mesh]
Before an agent calls `eero.set_custom_dns`, or changes the Local DNS Caching switch, check the call yourself. Confirm that the value differs from the current one, that nothing calls it repeatedly, and that a restart of every eero is acceptable at that time. See [Actions](/reference/actions/#eeroset_custom_dns) and [Network entities](/reference/entities/network/#switches).
:::

The reference pages list each write with its tag. The integration's writes that restart the whole mesh are the Local DNS Caching switch, the network Reboot button, the firmware install on an eero update entity, and `eero.set_custom_dns`. Several other writes might restart the mesh, and the integration does not confirm them. Review those with the same care.

## Example prompts

- "Using the reference file, write an automation that turns on `switch.home_kids_paused` at 21:30 and turns it off at 07:00. Name the gate the entity needs."
- "Using the reference file, write an `eero.create_reservation` call for the MAC address 00:00:5e:00:53:01 at 192.0.2.50 on the network Home. Use only the fields the reference lists."
- "Review this automation for any call to `eero.set_custom_dns` or to `switch.home_local_dns_caching` that can repeat. Explain each risk."

## Related

- [Entities overview](/reference/entities/overview/): the naming pattern, the gates, and the tags.
- [Actions](/reference/actions/): every action, its fields, and its errors.
- [Troubleshooting](/troubleshooting/): symptoms, causes, and fixes.
