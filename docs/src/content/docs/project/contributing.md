---
title: Contributing
description: How to set up a development environment for homeassistant-eero, the Python versions and commands the CI checks use, the commit, sign-off, and pull request rules, how releases are made, and how to preview and build this documentation site.
---

This page explains how to change the integration or this documentation site, and what the project's automated checks require. The source is at [github.com/fulviofreitas/homeassistant-eero](https://github.com/fulviofreitas/homeassistant-eero). Report bugs and request features in its [issue tracker](https://github.com/fulviofreitas/homeassistant-eero/issues).

## Prerequisites

- Git, and a GitHub account to fork the repository.
- Python 3.13, for linting and the standalone tests.
- Python 3.14, for mypy and the Home Assistant tests. The Home Assistant test requirements need Python 3.14.
- Node.js 22.23.4 or later, only if you work on this documentation site.

## Set up a development environment

1. Fork the repository on GitHub, and clone your fork:

   ```bash
   git clone https://github.com/YOUR-GITHUB-USERNAME/homeassistant-eero.git
   cd homeassistant-eero
   ```

2. Create a Python 3.13 environment for linting and the standalone tests:

   ```bash
   python3.13 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements_test.txt
   ```

3. Create a Python 3.14 environment for mypy and the Home Assistant tests:

   ```bash
   python3.14 -m venv .venv-ha
   source .venv-ha/bin/activate
   pip install -r requirements_test_ha.txt "$(python3 .github/scripts/ha_test_versions.py newest)"
   ```

   The second argument installs the test package for the newest Home Assistant version that CI tests, and that version of Home Assistant with it.

4. Create a branch for your change:

   ```bash
   git checkout -b fix/my-change
   ```

The standalone requirements install `pytest`, `pytest-asyncio`, `ruff`, `eero-api`, `aiohttp`, and a few packages that only the tests use. The Home Assistant requirements install `mypy` and `eero-api`. The pin for `eero-api` lives in `custom_components/eero/manifest.json`, `requirements_test.txt`, and `requirements_test_ha.txt`. Change all three together.

## Run the checks

Run these commands before you open a pull request:

| Check | Python | Command |
| --- | --- | --- |
| Lint | 3.13 | `ruff check .` |
| Standalone tests | 3.13 | `pytest -q` |
| Type check | 3.14 | `mypy custom_components/eero` |
| Home Assistant tests | 3.14 | `pytest -q tests/ha` |

The `pytest` configuration ignores `tests/ha`, so a bare `pytest -q` runs only the standalone tests. Pass `tests/ha` explicitly to run the Home Assistant tests. Ruff uses a line length of 100 and targets Python 3.13. Mypy runs in strict mode.

### What CI checks

The CI workflow runs these jobs. A failure in any of them blocks the merge.

1. **Commit lint** checks every commit message against Conventional Commits.
2. **Lint** runs `ruff check .`.
3. **Type check** runs mypy on `custom_components/eero` with Python 3.14.
4. **Security** runs Semgrep with the `p/python` and `p/security-audit` rule sets on `custom_components/`.
5. **Hassfest** runs the Home Assistant integration validator.
6. **HACS** runs the HACS validation for an integration.
7. **Tests** runs `pytest -q` with Python 3.13.
8. **Home Assistant tests** runs `pytest -q tests/ha` with Python 3.14, once for each Home Assistant version in `.github/ha-test-versions.json`. A test fails if Home Assistant logs a deprecation warning for this integration during it.
9. **CI success** passes only when every job above passed.

### Home Assistant versions

CI tests three Home Assistant versions: the minimum that `hacs.json` declares, and the two newest. Home Assistant 2026.11 and later are tested with `pytest-homeassistant`. Older versions are tested with `pytest-homeassistant-custom-component`, which stopped at Home Assistant 2026.10.4.

The versions move without manual work:

- On the 15th of every month, the **Home Assistant Test Rotation** workflow checks for a new Home Assistant release. Once a release is two months newer than the newest tested version, the workflow opens a pull request that adds it and drops the oldest version above the minimum.
- Renovate opens a pull request for each new patch release of a tested version.

To raise the minimum, change `hacs.json` and the oldest entry in `.github/ha-test-versions.json` in the same pull request. CI fails if no test version matches the minimum.

A pull request that changes only documentation files, such as Markdown files, the issue templates, and the `docs/` directory, runs only the commit lint job.

## Commit messages

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/), in the form `<type>(<scope>): <description>`. The `commitlint.config.js` file allows these types:

- `feat`, `fix`, `perf`, `refactor`
- `docs`, `style`, `test`, `chore`, `ci`, `build`, `revert`

The header, meaning the type, scope, and description, can be up to 110 characters. The description must not end with a period. An example commit message is `docs(faq): correct the polling interval`.

Releases are computed from commit types, and the pull request template gives this mapping:

| Type | Release effect |
| --- | --- |
| `feat` | Minor release |
| `fix`, `perf`, `revert` | Patch release |
| `docs` | Patch release, with a documentation section in the changelog |
| `feat!` or `fix!`, or a `BREAKING CHANGE` footer | Major release |
| `chore`, `ci`, `test`, `refactor`, `style`, `build` | No release |

## Sign off your commits

The pull request template asks that every commit be signed off with `git commit -s`. The sign-off certifies the [Developer Certificate of Origin](https://developercertificate.org/). Git adds a `Signed-off-by:` line from your configured name and email.

```bash
git commit -s -m "fix(sensor): report unknown speeds as unknown"
```

To sign off commits you already made, rebase them with `git rebase --signoff <base>`, then push your branch again.

## Open a pull request

1. Push your branch to your fork, and open a pull request against `main`.
2. Give the pull request a title that uses the Conventional Commits type of your change. Release-please reads that title when the pull request merges to `main`.
3. Fill in the pull request template. It asks for the type of change and the Home Assistant impact. Mark each item that applies.

The template checklist asks you to confirm these points:

- Every new user-facing string is in `strings.json`, and in every file in `translations/`. See [Translations](/project/translations/).
- Every new entity has an icon in `icons.json`, and `quality_scale.yaml` is still accurate.
- Tests prove the fix or feature works. Put standalone tests in `tests/` and Home Assistant behavior tests in `tests/ha/`.
- The checks above pass locally.
- The change works on the minimum Home Assistant version in `hacs.json`.
- The documentation site in `docs/` is updated where behavior changed, as described below. The site is the single source of user documentation; `README.md` only links to it.
- You tested the change on a real Home Assistant instance with a real eero network, and you state the Home Assistant version in the pull request.

If your change adds, removes, or renames entities, list them in the pull request. If it changes an entity unique ID, a config flow, an action, or the data that diagnostics export, the template asks you to say so.

## Releases

Releases are automated. Release-please reads the Conventional Commits on `main`, updates the version and the changelog, and creates the release. A release workflow builds the `eero.zip` file that the Marketplace and HACS install.

## Work on the documentation site

The documentation site is built with [Astro](https://astro.build/) and [Starlight](https://starlight.astro.build/). Its source is in the `docs/` directory.

### Preview the site

1. Install the dependencies and start the development server:

   ```bash
   cd docs
   npm ci
   npm run dev
   ```

2. Open the local address that Astro prints in your browser. The page reloads when you save a file.
3. Run `npm run build` before you open a pull request. A pull request that changes only documentation runs only the commit lint job, so the build is your check for broken pages and links.

The Node.js version the site requires is set in the `engines` field of `docs/package.json`.

### Where pages live

| Path | Contents |
| --- | --- |
| `docs/src/content/docs/` | Every page, in Markdown or MDX. The file path sets the URL, so `reference/actions.md` is served at `/reference/actions/`. |
| `docs/astro.config.mjs` | The site configuration and the sidebar. The sidebar is explicit, so add each new page to it. |
| `docs/src/content/docs/reference/entities/` | One page for each device type's entities. |

### Writing rules

- Use placeholder data only: `you@example.com`, `+15555550100`, the network ID `YOUR-NETWORK-ID`, MAC addresses such as `00:00:5e:00:53:01`, IPv4 addresses in the `192.0.2.x` range, and IPv6 addresses in the `2001:db8::` range.
- Write internal links as absolute paths with a trailing slash, such as `/reference/actions/`.
- Follow the [Google developer documentation style guide](https://developers.google.com/style): sentence-case headings, second person, present tense, and active voice.
- Keep the Markdown lint rules in `.markdownlint.json` at the repository root.
- Every entity, action, and error message on a reference page must match the code and `strings.json`.

## Get help

Open an [issue](https://github.com/fulviofreitas/homeassistant-eero/issues) to report a bug or ask a question. For a bug report, follow [Diagnostics for bug reports](/guides/bug-reports/).
