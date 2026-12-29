// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import starlightLlmsTxt from 'starlight-llms-txt';

// https://astro.build/config
export default defineConfig({
	// Served from the root of the Cloudflare Pages domain, so no `base`.
	site: 'https://homeassistant-eero-docs.pages.dev',
	integrations: [
		starlight({
			title: 'homeassistant-eero',
			description:
				'Unofficial Home Assistant integration for eero mesh Wi-Fi networks: install it from the Marketplace or HACS, choose networks, eeros, profiles, and devices, and automate them with entities and actions.',
			social: [
				{
					icon: 'github',
					label: 'GitHub',
					href: 'https://github.com/fulviofreitas/homeassistant-eero',
				},
			],
			editLink: {
				baseUrl: 'https://github.com/fulviofreitas/homeassistant-eero/edit/main/docs/',
			},
			// Pagefind full-text search is built into Starlight; stated explicitly.
			pagefind: true,
			lastUpdated: false,
			logo: { src: './src/assets/logo.svg', alt: '', replacesTitle: false },
			favicon: '/favicon.svg',
			titleDelimiter: '·',
			head: [{ tag: 'meta', attrs: { name: 'theme-color', content: '#0a0d12' } }],
			customCss: ['./src/styles/theme.css', './src/styles/site.css', './src/styles/reference.css'],
			components: {
				Hero: './src/components/Hero.astro',
				MarkdownContent: './src/components/MarkdownContent.astro',
			},
			expressiveCode: {
				themes: ['github-dark-default', 'github-light-default'],
				styleOverrides: {
					borderRadius: '0.65rem',
					borderColor: 'var(--ea-border-strong)',
					codeFontFamily: "'JetBrains Mono Variable', ui-monospace, SFMono-Regular, Menlo, monospace",
					codeFontSize: '0.8125rem',
					codeLineHeight: '1.7',
					uiFontFamily: "'Inter Variable', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
					codePaddingBlock: '0.9rem',
					codePaddingInline: '1.1rem',
					frames: {
						shadowColor: 'transparent',
						editorActiveTabIndicatorTopColor: 'transparent',
						editorActiveTabIndicatorBottomColor: 'var(--sl-color-accent)',
					},
				},
			},
			plugins: [
				// Machine-readable docs for AI agents: /llms.txt, /llms-full.txt, /llms-small.txt
				// and one file per custom set under /_llms-txt/.
				starlightLlmsTxt({
					projectName: 'homeassistant-eero',
					description:
						'homeassistant-eero is an unofficial Home Assistant custom integration (domain `eero`) for eero mesh Wi-Fi networks. It polls the eero cloud through the eero-api Python package and creates devices and entities for networks, eeros, profiles, client devices, and backup networks, plus `eero.*` actions for blocked apps, DHCP reservations, port forwards, and custom DNS.',
					details:
						'- Install from the Home Assistant Marketplace (2026.11 or later) or through HACS (earlier versions), or copy `custom_components/eero/` by hand. Requires Home Assistant 2026.8.0 or later.\n- Accounts that sign in with Amazon are not supported; add an email or phone-number account as a network admin instead.\n- The integration polls the eero cloud in three tiers (fast, hourly, daily); it has no local API and no push updates.\n- `eero.set_custom_dns` and the Local DNS Caching switch restart every eero in the mesh. Read the custom DNS guide before automating them.\n- Content filters, ad blocking, advanced security, dynamic DNS, backup networks, and most activity metrics need an eero Plus subscription.',
					customSets: [
						{
							label: 'Guides',
							description:
								'Installation, configuration, and task-oriented guides with complete automation YAML.',
							paths: ['getting-started/**', 'installation', 'configuration/**', 'guides/**'],
						},
						{
							label: 'Reference',
							description:
								'Every entity per device type, every action and its fields, events, diagnostics, and the quality scale.',
							paths: ['reference/**'],
						},
					],
					promote: ['index*', 'getting-started/**', 'installation'],
					demote: ['project/**'],
				}),
			],
			sidebar: [
				{
					label: 'Start here',
					items: [
						{ label: 'Introduction', slug: 'getting-started/introduction' },
						{ label: 'Prerequisites', slug: 'getting-started/prerequisites' },
						{ label: 'Installation', slug: 'installation' },
						{ label: 'Quick start', slug: 'getting-started/quick-start' },
					],
				},
				{
					label: 'Configure',
					items: [
						{ label: 'Setup walkthrough', slug: 'configuration/setup' },
						{ label: 'Options flow', slug: 'configuration/options' },
						{ label: 'Reconfigure', slug: 'configuration/reconfigure' },
						{ label: 'Data updates and polling', slug: 'configuration/data-updates' },
					],
				},
				{
					label: 'Guides',
					items: [
						{ label: 'Track presence', slug: 'guides/presence' },
						{ label: 'Pause a profile on a schedule', slug: 'guides/pause-profiles' },
						{ label: 'Control guest Wi-Fi', slug: 'guides/guest-wifi' },
						{ label: 'Reservations and port forwards', slug: 'guides/reservations-and-port-forwards' },
						{ label: 'Set custom DNS', slug: 'guides/custom-dns' },
						{ label: 'Content filters and blocked apps', slug: 'guides/content-filters' },
						{ label: 'Dashboards and cards', slug: 'guides/dashboards' },
						{ label: 'Diagnostics for bug reports', slug: 'guides/bug-reports' },
						{ label: 'Recipes', slug: 'guides/recipes' },
					],
				},
				{
					label: 'Reference',
					items: [
						{
							label: 'Entities',
							items: [
								{ label: 'Overview', slug: 'reference/entities/overview' },
								{ label: 'Network', slug: 'reference/entities/network' },
								{ label: 'eero gateway or extender', slug: 'reference/entities/eero' },
								{ label: 'eero Beacon', slug: 'reference/entities/beacon' },
								{ label: 'Profile', slug: 'reference/entities/profile' },
								{ label: 'Client device', slug: 'reference/entities/client' },
								{ label: 'Backup network', slug: 'reference/entities/backup-network' },
							],
						},
						{ label: 'Actions', slug: 'reference/actions' },
						{ label: 'Events', slug: 'reference/events' },
						{ label: 'Diagnostics', slug: 'reference/diagnostics' },
						{ label: 'Quality scale', slug: 'reference/quality-scale' },
					],
				},
				{
					label: 'Help',
					collapsed: true,
					items: [
						{ label: 'FAQ', slug: 'faq' },
						{ label: 'Troubleshooting', slug: 'troubleshooting' },
						{ label: 'Known limitations', slug: 'limitations' },
					],
				},
				{
					label: 'Project',
					collapsed: true,
					items: [
						{ label: 'Migration and upgrades', slug: 'project/migration' },
						{ label: 'Translations', slug: 'project/translations' },
						{ label: 'Contributing', slug: 'project/contributing' },
						{ label: 'Use with AI agents', slug: 'project/ai-agents' },
						{
							label: 'Changelog',
							link: 'https://github.com/fulviofreitas/homeassistant-eero/blob/main/CHANGELOG.md',
							attrs: { target: '_blank', rel: 'noopener' },
						},
					],
				},
			],
		}),
	],
});
