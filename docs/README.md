# homeassistant-eero documentation site

Source of [homeassistant-eero-docs.pages.dev](https://homeassistant-eero-docs.pages.dev/), built with
[Astro](https://astro.build/) and [Starlight](https://starlight.astro.build/) and deployed to
Cloudflare Pages by [`.github/workflows/deploy-docs.yml`](../.github/workflows/deploy-docs.yml) on
every push to `main` that changes `docs/`.

## Develop

Requires Node `>=22.23.4` (see `engines` in `package.json`).

```bash
cd docs
npm ci
npm run dev       # http://localhost:4321
npm run build     # static output in docs/dist/ (includes the Pagefind search index and llms*.txt)
npm run preview   # serve docs/dist/ locally
```

## Layout

| Path | Contents |
|------|----------|
| `astro.config.mjs` | Site config, the explicit sidebar, and the `starlight-llms-txt` sets |
| `src/content/docs/` | Pages (Markdown/MDX); the file path is the URL |
| `src/content/docs/reference/entities/` | One page per device type: every entity the integration creates |
| `src/content/docs/reference/actions.md` | Every `eero.*` action from `services.yaml` and `services.py` |
| `src/styles/` | Theme tokens, site layout, and reference styles (including the `api-tag` pills) |
| `src/components/` | Home page hero, install strip, feature grid, and the reference-page wrapper |
| `public/` | Static files copied as-is |

## Writing rules

- Every documented entity, attribute, option, default, action field, and UI label must exist in
  `custom_components/eero/`. UI labels and entity names come from `strings.json`, unchanged.
- Use placeholders only: `you@example.com`, `+15555550100`, `YOUR-NETWORK-ID`, MACs
  `00:00:5e:00:53:xx`, IPs `192.0.2.x` and `2001:db8::`, and generic names such as "Home",
  "Kids", and "Living Room TV".
- The site is the single source of user documentation. The repository `README.md` only links
  here; don't copy page content into it.
- Internal links are root-absolute with a trailing slash, for example `/guides/custom-dns/`.
- Tag entities and actions with the `api-tag` spans described in `DOCS-SITE-SUMMARY.md`.
- When the integration changes, update the matching pages under `reference/`; see
  `DOCS-SITE-SUMMARY.md` for the checklist.
