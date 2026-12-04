# eero-api 8.4.1 → 8.5.3 sync

Adoption of [eero-api](https://github.com/fulviofreitas/eero-api) v8.4.2–v8.5.2
in this integration, built on the Renovate PR #44 (`deps/eero-api`, which
proposed 8.5.1). The source of truth was the upstream `CHANGELOG.md`, the
linked PRs (#207, #208, #212, #213, #214, #216, #218, #219) and the diff
`v8.4.1..v8.5.2` of `src/` and `wiki/`.

## Key finding

The integration does not use the SDK's high-level `EeroClient`. `EeroHub`
(`custom_components/eero/api/__init__.py`) wraps the low-level `EeroAPI` and
reads networks from `GET /account` directly. Several upstream changes are
therefore facade-only: `get_networks()` merging and de-duplication, its nested
container fix, and the cache changes. They do not reach the integration.

## Evaluation matrix

| Upstream change | Impact on this integration | Action |
| --- | --- | --- |
| 8.4.2 (#207, #208) `get_networks()` adds Multi-Admin networks from `/account`, de-duplicated, owned first | None at runtime. The config and options flows have always listed networks from `/account`, which includes Multi-Admin networks, so they were already offered. `get_networks()` is never called. | `EeroHub.network_ids()` now de-duplicates by ID, keeps order, and accepts a bare list or an `id`-only entry, matching upstream's de-duplication. README states that Multi-Admin networks are offered. No migration: entry data, `unique_id`s and network IDs are unchanged. |
| 8.4.3 (#212) `set_sqm` sends `{"sqm": <bool>}` | The SQM switch was **not** broken here: it used a raw `PUT …/settings` with the same JSON body to avoid the SDK's broken query-parameter form. | Workaround removed. `EeroNetwork.async_set_sqm` calls `sdk.sqm.set_sqm(network_id, value, parent=network)`. `tests/test_sdk_contract.py` proves the request on the wire is unchanged. The switch already re-reads the fast tier after a write (read-compare-skip, then refresh). |
| 8.4.4 (#213) `get_schedules` reads the profile's `schedule` array | Under 8.4.1 the daily tier's `get_schedules` hit the `/schedules` collection, which answers 404. `call_optional` turned that into `[]`, so the Bedtime switch always read *off*, the times read *unknown*, and turning Bedtime on created a new pause every time. | Fixed by the bump; no code needed for the read. The saved-response name now points at the profile path. |
| 8.4.4 capitalised `ALL_DAYS`/`WEEKDAYS`/`WEEKEND`, input normalised | **Breaking for this integration**: `_bedtime_entries` compared a pause's days to `frozenset(WEEKDAYS)` case-sensitively. | Days are now compared case-insensitively on both sides (`api/profile.py`), so capitalised (API), lowercase and mixed-case pauses all match. |
| 8.4.4 `update_schedule` reads, merges and sends all five fields; an omitted `enabled` no longer re-enables a pause | Fixes the time entities: a start/end edit on a disabled pause no longer re-enables it. | The pause element (its own `url`), never a profile envelope, is passed to `update_schedule`; a new test pins this. From 8.5.3 the all-five-field PUT is live-verified and no longer logs a warning. README notes the non-atomic merge. |
| 8.4.4 `delete_schedule`/`update_schedule` refuse non-schedule envelopes | The integration never deletes pauses. It passes only schedule elements to `update_schedule`. | None needed. A refusal would surface as an `api_error` action error. |
| 8.4.4 schedule/bedtime writes invalidate the profile cache; cache keys normalised | Facade cache only; `EeroAPI` has no cache. | None. Bedtime entities already refresh the daily tier after a write (`tier=TIER_DAILY`, `request_refresh=True`). |
| 8.5.0 (#214) `get_profile_dns_policies`, `set_profile_content_filters` (10 flags, `PROFILE_CONTENT_FILTER_FLAGS`, uncharacterised write) | The integration already had the ten switches. They used raw `POST …/dns_policies/profiles/{id}`, gated only on eero Plus, and read their state from the profile envelope. | Writes now go through `sdk.dns_policies.set_profile_content_filters(network_id, profile_id, {flag: value})`, with the wire request unchanged. State comes from a new daily-tier `get_profile_dns_policies` read per configured profile, falling back to the profile envelope. The switches are available only while `premium_dns.dns_policies_enabled` is true, and both tiers are re-read after a write. Documented as an uncharacterised write in the README. |
| 8.5.0 `capable` lives under `capabilities.<name>`, not `premium_dns` | Audited: no code reads `capable` under `premium_dns`. `capabilities.premium.capable`, `capabilities.mlo_mode.capable` and `capabilities.backup_access_point.capable` are already read from the right place. | The new `dns_policies_enabled()` helper reads `premium_dns.dns_policies_enabled` only, and a test asserts `capable` does not count. |
| 8.5.1 (#218) nested `{"count", "data"}` networks container; `/account` errors in the fallback propagate | Not reached: `get_networks()` is unused. Coordinator refreshes never read `/account`: the fast tier reads `GET /networks/{id}` per configured network, and `/account` is read only by login, the config/options flows and reconfigure, whose existing error handling applies. | `network_ids()` accepts both shapes defensively. |
| 8.5.2 (#219) expired, cleared and invalidated cache entries removed | Facade cache only. Audited: the integration never touches the SDK's private cache. `release_notes_cache` is the integration's own. | None. |
| CI (#216) eero-api releases dispatch `eero-api-dependency-update-available` | `.github/workflows/renovate.yml` already listens for it, and Renovate opened #44 from it. | None. |

## Entities and services

No entity is added, removed or renamed; every `unique_id` (`<network>-<profile>-<key>`) is unchanged.

| Entity | Change |
| --- | --- |
| Smart Queue Management (network switch) | Write via `sdk.sqm.set_sqm`; same request, state re-read after the write. |
| Bedtime (profile switch), Bedtime weekday/weekend start/end (profile time) | Now find existing pauses: the state is read correctly, and pauses are no longer duplicated. Days are matched in any case. |
| Ten profile content-filter switches (Adult, Chat and Messaging, Gaming, Illegal or Criminal, Shopping, Social Media, Streaming, Violent, SafeSearch, YouTube Restricted) | Write via `set_profile_content_filters`; state from `get_profile_dns_policies` (daily tier). Unavailable unless `premium_dns.dns_policies_enabled`. Polling tier is daily, also following the fast tier. Re-reads fast and daily after a write. |

Services: none changed. The integration has no schedule, bedtime or pause
services; those features are entities only. `services.yaml`, `strings.json` and
the translations needed no change: no new entity names, and the read-failure
repair issue reuses the existing `premium_required`/`feature_unavailable`
templates with feature `content_filters`.

## Migration notes for existing users

- No config entry migration; nothing to reconfigure.
- **Bedtime** may show *on* and real times after the upgrade where it used to
  show *off* and *unknown*. That is the actual state finally being read.
  Turning Bedtime on repeatedly under earlier versions may have created
  duplicate "Bedtime" pauses; review them in the eero app.
- **Content filter switches** become *unavailable* on networks where DNS-policy
  filtering is off (eero Plus alone is not enough). Turn content filtering on in
  the eero app to use them. Their entity IDs, names and history are kept.
- The daily tier makes one extra request per configured profile, only on
  networks with DNS-policy filtering on.

## Files touched

- Pins: `custom_components/eero/manifest.json`, `requirements_test.txt`,
  `requirements_test_ha.txt` (all `eero-api==8.5.2`),
  `custom_components/eero/quality_scale.yaml` (version mention).
- Code: `custom_components/eero/api/__init__.py` (`network_ids`, merge of the
  daily DNS-policy read), `api/daily.py` (gated `get_profile_dns_policies`
  read), `api/util.py` (`dns_policies_enabled`), `api/network.py` (SQM via SDK,
  `dns_policies_enabled` property), `api/profile.py` (case-insensitive bedtime
  days, content filters via SDK with daily read), `entity.py`
  (`requires_dns_policies` availability gate), `switch.py` (content-filter
  descriptions).
- Tests: `tests/test_hub.py`, `tests/test_hub_coverage_gaps.py`,
  `tests/test_profile_properties.py`, `tests/ha/test_init_ha.py`,
  `tests/ha/test_full_fixture.py`.
- Docs: `README.md`, this file.

## Verification

Run locally, one test file per process (a full in-process HA suite run alongside
other workloads exceeded the shared pod's memory limit):

| Check | Environment | Result |
| --- | --- | --- |
| ruff | 3.13, ruff 0.16.10 | All checks passed |
| mypy | 3.14, HA 2026.10.0, mypy 2.4.0, eero-api 8.5.2 | No issues in 37 files |
| pytest (standalone) | 3.13, eero-api 8.5.2 | 351 passed (15 files) |
| pytest `tests/ha` | 3.14, HA 2026.8.0 (phcc 0.13.354) | 191 passed |
| pytest `tests/ha` | 3.14, HA 2026.10.0 (phcc 0.13.371) | 191 passed |
| Wire contract (`tests/test_sdk_contract.py`) | against the real SDK | 48 passed; the SQM and content-filter requests are byte-identical to before |

CI on PR #44 (commit `0707972`, run 47219479607) passed every check: Ruff,
Hassfest, HACS validation, Pytest 3.13, Pytest HA 2026.8.0 and 2026.10.0,
mypy, DCO and Codacy. eero-api updates need review (`automerge: false` in
`.github/renovate.json5`), so the PR was merged only after it was approved:
squash commit `70a9358`, whose CI on `main` passed every job. It shipped in
release 2.3.3 (#45).

## 8.5.3 follow-up

eero-api [v8.5.3](https://github.com/fulviofreitas/eero-api/releases/tag/v8.5.3)
(#223) was adopted separately, after 2.3.3 shipped 8.5.2. No Renovate PR had
been opened for it, so the bump was made by hand on `deps/eero-api-8.5.3`.

| Upstream change | Impact on this integration | Action |
| --- | --- | --- |
| Power-saving schedule writes send capitalised days; create/update/delete live-verified | None: the integration uses only the power-saving on/off toggle (`set_power_saving`), which is unchanged. | None. |
| `update_schedule` all-five-field PUT live-verified; no more warning | The Bedtime time entities and switch stop logging an SDK warning on each change. | None needed in code; the docs above are updated. |
| Profile create/delete live-verified | Not used. | None. |
| `set_profile_content_filters`: 2xx with no change observed while `dns_policies_enabled` is false | Confirms the availability gate. | None. |
| `ALL_DAYS`/`WEEKDAYS`/`WEEKEND` moved to the private `eero.api._days`; `eero.api.schedule` imports them without re-exporting | **Breaks this repo's strict mypy** (`profile.py` imported them from `eero.api.schedule`), though it still works at runtime. | `api/profile.py` defines `WEEKDAYS`/`WEEKEND` itself instead of importing a private module. A new test asserts they equal the SDK's values, so the bedtime matching still follows what `set_weekday_bedtime`/`set_weekend_bedtime` create. |
| `client.py` changes | Docstrings only. | None. |

Files touched: the three `eero-api` pins and `quality_scale.yaml`,
`custom_components/eero/api/profile.py`, `tests/test_profile_properties.py`,
this file.

Verification (one test file per process): ruff clean; mypy clean on HA
2026.10.0; pytest standalone 352 passed; `tests/ha` 191 passed on HA 2026.8.0
and 191 on HA 2026.10.0.

## Outstanding

- `set_profile_content_filters` is still uncharacterised upstream: the request
  shape follows a reported measurement, and a 200 may not mean it applied.
  8.5.3 recorded the off case (filtering off: 2xx, nothing changed), which is
  what the availability gate guards against; it is unverified with filtering on. The
  integration re-reads after each write but cannot confirm it against a live
  Plus network.
- `update_schedule`'s read-merge-write is not atomic: an edit made in the eero
  app between the read and the write is overwritten. (The all-five-field PUT
  itself is live-verified as of 8.5.3.)
- When DNS-policy filtering is switched on in the app, the switches become
  available on the next fast poll, but their state comes from the profile
  envelope until the next daily poll or write.
