## 📋 Description

<!-- What does this PR change, and why? -->

## 🔗 Related Issue

<!-- Fixes #123 or Closes #456 -->

## 🏷️ Type of Change

<!--
Mark one with an 'x'. The PR title must use the same Conventional Commits type:
release-please reads it on merge to main.
  - feat  → minor release      - fix / perf / revert → patch release
  - docs  → patch release (Documentation is a visible changelog section)
  - feat! / fix! (or a BREAKING CHANGE footer) → major release
  - chore / ci / test / refactor / style / build → no release
-->

- [ ] 🐛 **fix**: Bug fix (non-breaking change that fixes an issue)
- [ ] ✨ **feat**: New feature (new entity, platform, service or option)
- [ ] 💥 **breaking**: Breaking change (entities, unique IDs, options or services change for existing installs)
- [ ] 📦 **deps**: eero-api SDK update (`fix(deps)`)
- [ ] 📚 **docs**: Documentation only changes
- [ ] 🎨 **style**: Code style changes (formatting, no code change)
- [ ] ♻️ **refactor**: Code refactoring (no functional changes)
- [ ] ⚡ **perf**: Performance improvements (fewer API calls, faster polling)
- [ ] 🧪 **test**: Adding or updating tests
- [ ] 👷 **ci**: CI configuration changes
- [ ] 🔧 **chore**: Other changes (maintenance, etc.)

## 🏠 Home Assistant Impact

<!-- Mark everything that applies; delete nothing so reviewers see what was considered. -->

- [ ] Adds, removes or renames entities (list them below)
- [ ] Changes an entity `unique_id` or device identifier (needs a migration, or existing entities are orphaned)
- [ ] Changes the config flow, options flow or re-authentication
- [ ] Changes a service / action or `services.yaml`
- [ ] Changes what `diagnostics.py` exports (new fields are redacted: tokens, emails, phone numbers, MACs, IPs, serials)
- [ ] Changes API call volume or polling intervals (eero cloud rate limits)
- [ ] Changes the `eero-api` pin (`manifest.json`, `requirements_test.txt` and `requirements_test_ha.txt` move together)
- [ ] None of the above

<!-- Entities added / removed / renamed: -->

## ✅ Checklist

- [ ] I have performed a self-review of my changes
- [ ] New user-facing strings are in `strings.json` **and** every file in `translations/` (`en.json`, `pt-BR.json`)
- [ ] New entities have icons in `icons.json` and `quality_scale.yaml` is still accurate
- [ ] I have added tests that prove my fix/feature works (`tests/` and, for HA behaviour, `tests/ha/`)
- [ ] `ruff check .`, `mypy custom_components/eero` and `pytest` pass locally
- [ ] Still works on the minimum Home Assistant version in `hacs.json`
- [ ] I tested it on a real Home Assistant instance with a real eero network (say which HA version below)
- [ ] I have updated the documentation site (`docs/`) where behaviour changed
- [ ] All commits are signed off (`git commit -s`) per the [Developer Certificate of Origin](https://developercertificate.org/)

## 🧪 Testing

<!-- HA version, install type (OS / Container / Core), eero hardware, and what you checked. -->

## 📸 Screenshots (if applicable)

<!-- Entities, device page, config/options flow or diagnostics output (secrets removed). -->

## 📋 Additional Notes

<!-- Anything else reviewers should know. -->
