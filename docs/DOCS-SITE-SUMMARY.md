# Documentation site summary

This file records how the homeassistant-eero documentation site was built, verified, and deployed,
and how to maintain it. It lives outside `src/content/docs/`, so the site doesn't publish it.

- Live site: <https://homeassistant-eero-docs.pages.dev/>
- Source: `docs/` in this repository
- Deploy workflow: `.github/workflows/deploy-docs.yml`

## What changed

### Added

- `docs/`: a Starlight site, scaffolded from the official Starlight template and set to
  `name: "homeassistant-eero-docs"`, `private: true`, and `engines.node: ">=22.23.4"` (the value
  that Astro 7 requires). Dependencies match the eero-api docs site: Astro 7.x, Starlight 0.43.x,
  `starlight-llms-txt` 0.12.x, and the fontsource packages for Space Grotesk, Inter, and
  JetBrains Mono.
- The eero-api design system, ported from eero-api commit `9a1c56f`: `theme.css`, `site.css`,
  `reference.css`, and the `Hero`, `MarkdownContent`, `InstallStrip`, and `FeatureGrid`
  components. The tokens are unchanged: dark background `#0a0d12`, accent `#2ee59d` (dark) and
  `#047857` (light), cyan `#22c8ee`, and an opaque header (`rgba(10, 13, 18, 0.98)` dark,
  `rgba(255, 255, 255, 0.98)` light).
- Two new `api-tag` variants in `reference.css`:
  - `api-tag--disabled` ("disabled by default"): grey, 7.3:1 contrast in dark mode and 7.1:1 in
    light mode.
  - `api-tag--plus` ("eero Plus"): violet with a leading plus sign, 9.6:1 in dark mode and 7.7:1
    in light mode. Violet keeps it distinct from the cyan `write` tag.
- 35 content pages plus the home page. For the layout, see [Structure](#structure).
- `.github/workflows/deploy-docs.yml`: builds `docs/` and uploads `docs/dist/` to Cloudflare Pages.

### Changed

- `custom_components/eero/manifest.json`: `documentation` now points to
  `https://homeassistant-eero-docs.pages.dev/`. `issue_tracker` is unchanged.
- `README.md`: a Documentation badge in the header and a Documentation section. In a follow-up
  change, the README was cut down to a landing page (description, a task-to-page link table,
  the HACS install button, project links, and credits), so the site is the single source of user
  documentation. See [Single source of truth](#single-source-of-truth).
- `.github/workflows/ci.yml`: the docs-only filter changed from `^(docs|wiki)/` to `^docs/`.
- `pyproject.toml`: `docs/` is excluded from ruff (`extend-exclude`), mypy (`exclude`), and pytest
  collection (`norecursedirs`, which keeps pytest's default entries).
- `.codacy.yml`: `docs/**` and `docs/package-lock.json` are excluded from every Codacy engine.
- `.gitignore`: ignores a local knowledge-graph tool's output folder at any depth, so it never
  gets committed.

### Removed

- `.github/workflows/sync-wiki.yml`. It synced a `wiki/` folder that no longer exists.

### Not changed

- `info.md`: the file is empty and nothing uses it (commit `2c1869b`, "Leave info.md blank for
  now"). HACS shows the README, so no link was added.
- The release zip: `release.yml` and `release-please.yml` both run
  `cd custom_components/eero && zip -r ...`, so `eero.zip` still contains only
  `custom_components/eero/`. `hacs.json` (`content_in_root: false`, `zip_release: true`,
  `filename: eero.zip`) is unaffected.

## Structure

```text
docs/
├── astro.config.mjs          # site config, explicit sidebar, llms.txt sets
├── package.json / package-lock.json
├── public/favicon.svg        # eero-api mark
├── src/
│   ├── assets/logo.svg       # eero-api mark (the title supplies the wordmark)
│   ├── components/           # Hero, InstallStrip, FeatureGrid, MarkdownContent
│   ├── styles/               # theme.css, site.css, reference.css
│   └── content/docs/
│       ├── index.mdx
│       ├── installation.md, faq.md, troubleshooting.md, limitations.md
│       ├── getting-started/  # introduction, prerequisites, quick-start
│       ├── configuration/    # setup, options, reconfigure, data-updates
│       ├── guides/           # presence, pause-profiles, guest-wifi,
│       │                     # reservations-and-port-forwards, custom-dns,
│       │                     # content-filters, dashboards, bug-reports, recipes
│       ├── reference/
│       │   ├── entities/     # overview, network, eero, beacon, profile, client, backup-network
│       │   └── actions.md, events.md, diagnostics.md, quality-scale.md
│       └── project/          # migration, translations, contributing, ai-agents
├── README.md                 # how to develop the site
└── DOCS-SITE-SUMMARY.md      # this file
```

The sidebar has six groups: **Start here**, **Configure**, **Guides**, **Reference**, **Help**
(collapsed), and **Project** (collapsed). The **Changelog** entry links to `CHANGELOG.md` on
GitHub and opens in a new tab.

For AI agents, `starlight-llms-txt` publishes `/llms.txt`, `/llms-full.txt`, `/llms-small.txt`,
`/_llms-txt/guides.txt`, and `/_llms-txt/reference.txt`. The getting-started pages are promoted
and `project/**` is demoted.

## How the work was done

- Facts: a `python-pro` agent extracted every flow step, polling rule, entity, action, event,
  diagnostics field, and Repairs issue from `custom_components/eero/`, with `file:line` citations.
  The writers worked from that dossier and from the README.
- Content: two `documentation-engineer` agents wrote the pages in Google developer
  documentation style.
- Accuracy: a separate `code-reviewer` checked every page against the code without seeing the
  dossier or the writers' notes, and fixed about 55 statements in 22 files.
- Design: a `ui-designer` agent ported the design and checked it in screenshots.
- Deployment: a `deployment-engineer` agent wrote the workflow and ran the linters.

## Verification

| Check | Result |
|---|---|
| `npm run build` | 37 HTML pages (35 content pages, the home page, and 404). Pagefind indexed 37 files. All five `llms*.txt` files exist. |
| Internal links and anchors (a script that parses every HTML page in `dist/`) | 2,858 internal links and 962 `#anchor` links checked, 0 broken. The 22 site URLs in `README.md`, `quality_scale.yaml`, and this file also resolve, anchors included. The script was also checked against a page with known-bad links. |
| Sidebar URLs served from `dist/` | All 35 sidebar entries, the home page, the five `llms*.txt` files, the Pagefind script, and the favicon returned 200. |
| YAML examples | 40 YAML code blocks parsed, 0 errors. |
| markdownlint with the repo's `.markdownlint.json` | 40 files (the site pages, `docs/` Markdown, and `README.md`), 0 errors. A known-bad test file was flagged, which confirms the config applied. |
| ruff (`ruff check .`, ruff 0.16.10, Python 3.13) | Passed. |
| mypy (`mypy custom_components/eero`, Python 3.14) | No issues in 37 source files. |
| pytest, plain suite (Python 3.13, `requirements_test.txt`) | 355 passed, run one file per process. |
| pytest, `tests/ha` (Python 3.14, `requirements_test_ha.txt`, Home Assistant 2026.10.0) | 196 passed, run one file per process. |
| actionlint | `deploy-docs.yml` is clean. `ci.yml` reports only shellcheck info-level notes (SC2086), which `main` already had before this change. |
| zizmor (`--offline`) | Both workflows report no findings. The auditor persona shows two `secrets-outside-env` warnings on `deploy-docs.yml`, the same as eero-api's `deploy.yml`. |
| Action pins | The `uses:` lines are byte-identical to eero-api's `deploy.yml`. |
| Forbidden-term grep | No hits in `docs/` source, `dist/` (including `llms*.txt`), the README diff, or the workflows. |
| PII grep | Emails: only `you@example.com`. MACs: only `00:00:5e:00:53:01`. IPv4: only `192.0.2.x` (other dotted numbers are SVG path data). Phone numbers: only `+15555550100`. |
| Screenshots (`ui-designer`) | Home, a guide, the network entities page, and the actions page in dark and light mode, plus home and entities at 375 px. No horizontal page scroll, header alpha 0.98 after scrolling, no third-party requests, no console errors, and Pagefind finds `custom_dns`. |

hassfest and HACS validation run only in CI (Docker and GitHub API actions). They ran on the push;
see [Deployment](#deployment).

## Images

| Image | Decision |
|---|---|
| `src/assets/logo.svg`, `public/favicon.svg` | Used. eero-api's original mark (prompt chevron and mesh nodes). Checked visually: no personal data and no eero or Amazon marks. |
| `custom_components/eero/brand/icon.png`, `logo.png` | Rejected for the site. They show a shield with a stylized "e" and a Wi-Fi symbol; that they're original artwork can't be confirmed, and they resemble eero's brand. They aren't used anywhere on the site. |
| `metrics.repository.svg` | Not used. It's a README metrics image, not documentation. It's no longer on `main`: the metrics workflow commits it to the `metrics` branch. |

No screenshots of Home Assistant or the eero app appear on the site.

## Deployment

- Hosting: Cloudflare Pages Direct Upload project `homeassistant-eero-docs`, created through the
  Cloudflare API with `production_branch: main`. The read-back showed the subdomain
  `homeassistant-eero-docs.pages.dev` and no git source. There's no Cloudflare Git integration,
  no committed wrangler config, and no `.env` file.
- Output: static only. There's no `@astrojs/cloudflare` adapter, and `site` is
  `https://homeassistant-eero-docs.pages.dev` with no `base`.
- Workflow: `🌐 Deploy Docs` runs on pushes to `main` that change `docs/**` or the workflow
  itself, and on `workflow_dispatch`.
  - Concurrency group `${{ github.workflow }}-production`, never cancelled.
  - `permissions: {}`, and the job gets `contents: read` and `deployments: write`.
  - Node 24 with no dependency cache, because zizmor flags cache poisoning in production deploys.
  - `npm ci`, `npm run build`, then `cloudflare/wrangler-action` (wrangler 4.171.0) running
    `pages deploy docs/dist --project-name=homeassistant-eero-docs --branch=main`.
- Secrets: `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` were added through stdin. The repo
  had no `CLOUDFLARE_*` secrets before.
- Commit type: `docs:`. In `release-please-config.json`, the `docs` changelog section is visible
  (`hidden: false`). Release-please therefore treats the commit as releasable and opens a patch
  release PR, which ships the new `documentation` URL in `manifest.json`. Nothing is released
  until a maintainer merges that PR.
- First deploy: commit `c9796e2` on 2026-12-07. Deploy Docs run `47763404909` succeeded in
  47 seconds and uploaded 122 files (deployment `https://50ed094d.homeassistant-eero-docs.pages.dev`).
  Every step passed. `https://homeassistant-eero-docs.pages.dev/` and `/llms.txt` returned 200
  with the new content.
- Other runs on that push: CI Pipeline `47763404953` passed every job, including hassfest, HACS
  validation, and both Home Assistant test versions (2026.8.0 and 2026.10.0). zizmor and
  Release Please also passed.
- Release: release-please opened PR #61, `chore(main): release 2.4.1`, with this commit under
  **Documentation**. Its CI passed. It is waiting for a maintainer to merge.
- Auto-Merge: the `pull_request_target` runs on PR #61 ended in `startup_failure`. The same
  failure has happened on every pull request since at least 2026-12-04, so this change did not
  cause it.
- Repository Website field: it was empty and is now `https://homeassistant-eero-docs.pages.dev/`.

## Wiki retirement

The GitHub wiki was cloned read-only. It contains one page:

| Wiki page | Content | Where it went |
|---|---|---|
| `Home.md` | One line: "Welcome to the homeassistant-eero wiki!" | Nothing to move. The site's [Introduction](https://homeassistant-eero-docs.pages.dev/getting-started/introduction/) and home page replace it. |

The repo no longer has a `wiki/` folder, and `sync-wiki.yml` is removed. `git grep -n wiki` finds
no remaining wiki links in the source, tests, or `.github/` files. The `wiki` mention in
`EERO_API_SYNC.md` refers to eero-api's history and was left as is.

**Maintainer action:** turn off the wiki in **Settings** > **General** > **Features** > **Wikis**.

## Single source of truth

The site is the only place that documents how to use the integration. The README links to it and
holds no user documentation of its own. When the README was cut down, the following changed:

- Before removal, every README section was checked against the site. Only **Known limitations**
  was missing, so it became a new page, `limitations.md` (**Help** > **Known limitations**). That
  page also adds Passpoint, which no other page mentioned. Every other section already had a
  page: supported devices and use cases (Introduction), prerequisites, installation and removal,
  setup parameters, options and reconfigure, data updates, supported functions (entity
  reference), actions, examples (Recipes), troubleshooting, and credits (Introduction).
- `custom_components/eero/quality_scale.yaml`: the `docs-*` rule comments now cite site URLs
  instead of README sections.
- `.github/PULL_REQUEST_TEMPLATE.md`: the checklist asks for updates to the site in `docs/`
  instead of `README.md` and `info.md`.
- Site pages no longer cite "the README" as a source (FAQ, network entities, quality scale,
  Contributing).

Keep it that way: document behavior on the site only, and add a row to the README's link table
only when a new top-level task needs a starting point.

## Findings not fixed

These are places where the former README (before it became a landing page), `services.yaml`,
`strings.json`, or `quality_scale.yaml` disagreed with the code. README line numbers refer to
commit `c9796e2`. The site follows the code in each case.

1. README line 332: the profile activity row ("Data Usage, Ad Blocks, Threat Blocks, Scans")
   sits after the Content filters prose instead of inside the Profile table, so it renders as a
   stray line.
2. README lines 239 and 602: "An entity is only created when the network reports the feature it
   reads." The code creates most entities whenever the property exists (`util.py` `check_support`).
   Only MLO mode, the Beacon schedule times, and the `requires_value` entities depend on a
   reported value.
3. README line 221 lists three writes without an immediate refresh. The Reboot, Run Speed Test,
   and Run Internet Backup Test buttons and the firmware install also skip it (`button.py`,
   `update.py`). `eero.set_custom_dns` refreshes only the daily tier.
4. README line 136: each activity metric costs "one extra API request per hour." Profile metrics
   cost one request per profile per metric (`api/hourly.py`).
5. README line 150: unprofiled usage, the eeros summary, app events, and notifications selected
   under Profiles or Clients create no entity but still cost requests.
6. README line 365: `eero.set_blocked_apps` "Requires eero Plus." The integration doesn't check
   the subscription before it calls the API.
7. README line 339: the wireless attributes are given as "band, channel and bandwidth." The keys
   are `bandwidth_receive`, `bandwidth_transmit`, `channel`, and `operating_band` (binary sensor),
   and `band`, `channel`, and `channel_width_rx` (device tracker). The binary sensor can show
   `None None` when the frequency is missing (`binary_sensor.py`).
8. README line 249: a Smart Queue Management change "may restart the mesh." The code has no such
   note, and eero-api verified the write with no restart.
9. README lines 130 and 357: backup networks need eero Plus. They also need the selected
   network's `backup_access_point` capability (`api/daily.py`).
10. README line 39: "a Repairs issue explains which feature needs it" whenever eero Plus is
    missing. The integration raises the issue only when the API refuses a read.
11. README line 602 says **Configure** > **Network resources**. The step is titled
    **Select network resources** in `strings.json`.
12. README line 624: diagnostics omit network names. The Repairs records that Home Assistant
    adds can contain a network name in their placeholders.
13. README line 168: the timeout "must be shorter than the polling interval." The form limits
    (interval of 60 seconds or more, timeout of 30 seconds or less) make that error unreachable.
14. README line 274: a speed test result appears "about a minute later." The code has no such
    timing.
15. `services.yaml`: the `delete_reservation` example suggests an IP address is accepted, but the
    code takes the reservation ID only. The `set_custom_dns` `ipv4` example is one comma-separated
    string, which `cv.ensure_list` sends as a single address. The file has no selectors, so the
    UI shows plain text boxes. Its examples also use non-placeholder values (`192.168.4.100`,
    `1.1.1.1`).
16. `strings.json`: the `already_configured` abort says "The desired network is already
    configured," but the check is per eero account. Several labels use "Eero" where the README
    uses "eero" (for example, **Verify Eero account**); the site quotes the labels exactly. It
    declares Thread key, credential, and dataset attribute names that the code never sets, and
    state labels for the `status` sensor, which isn't an enum sensor.
17. `quality_scale.yaml`: `config-flow` says every field has a `data_description`, but the
    options flow strings have none. The `parallel-updates` comment omits the event platform.
    `manifest.json` has no `quality_scale` key, so the site claims no tier.
18. An empty `target_network: []` targets every network, even for actions where the field is
    required. The README doesn't mention this.

## Maintain the entity and action pages

The reference pages are written by hand from the code. Update them in the same pull request as
any change that adds, renames, or removes an entity or action.

### Entity pages (`src/content/docs/reference/entities/`)

1. Find the entity description in its platform module (for example, `switch.py`) and its English
   name in `strings.json` under `entity.<platform>.<translation_key>.name`.
2. Open the page for the device type: `network.md`, `eero.md`, `beacon.md` (Beacon-only extras),
   `profile.md`, `client.md`, or `backup-network.md`.
3. Add or update the entry under the platform section. Give the exact English name, the entity
   ID with the placeholder names, the attribute keys from `extra_state_attributes`, the unit, the
   polling tier, and the gates.
4. Add the tags:
   - `<span class="api-tag api-tag--write">write</span>` for entities that change the network.
   - `<span class="api-tag api-tag--reboot">restarts mesh</span>` only for writes confirmed to
     restart every eero (DNS writes, the network Reboot button, firmware installs). For writes
     that only might restart the mesh, use a `:::caution` aside instead.
   - `<span class="api-tag api-tag--disabled">disabled by default</span>` for
     `entity_registry_enabled_default=False`. Today that's only the WAN download and upload
     sensors and the eero port action buttons.
   - `<span class="api-tag api-tag--plus">eero Plus</span>` for `premium_type` descriptions.
5. Update the entity counts in `overview.md` and at the top of the device page.
6. If the change affects a guide or recipe, update its YAML and run the YAML check.

### Action page (`src/content/docs/reference/actions.md`)

1. Read the action's schema in `services.py` and `schemas.py`, its fields in `services.yaml`, and
   its name, description, and errors in `strings.json` (`services` and `exceptions`).
2. Keep the heading in the form `` ## `eero.<action>` ``. Guides link to anchors such as
   `#eeroset_custom_dns`.
3. Update the fields table (type, required, default, selector), the example, the behavior notes,
   and the exact error messages.
4. If the action list or the `blocked_apps` values change, update the `<details>` list and the
   `eero.*` card on the home page.

### Before you merge

1. Build: `npm ci && npm run build` in `docs/`.
2. Check that the build lists the new pages, that `dist/pagefind/` exists, and that the
   `llms*.txt` files changed as expected.
3. Run markdownlint with the repo config:
   `npx markdownlint-cli2 --config .markdownlint.json "docs/**/*.md" "docs/**/*.mdx" "#docs/node_modules"`.
4. Use placeholders only: `you@example.com`, `+15555550100`, `YOUR-NETWORK-ID`,
   `00:00:5e:00:53:xx`, `192.0.2.x`, and `2001:db8::`.
