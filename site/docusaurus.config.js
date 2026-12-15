// @ts-check
const { themes } = require('prism-react-renderer');

const repoUrl = process.env.SITE_REPO_URL || 'https://github.com/dhangerkapil/foundry-compute-finetuning';
// Version label in the footer: the site package version plus the build date.
const siteVersion = `v${require('./package.json').version} (built ${new Date().toISOString().slice(0, 10)})`;

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'Fine-tuning workshop on Microsoft Foundry',
  tagline: 'Learn which steps of a workflow are worth fine-tuning in Microsoft Foundry, and prove it with before/after evidence.',
  favicon: 'img/favicon.svg',
  url: process.env.SITE_URL || 'https://dhangerkapil.github.io',
  baseUrl: process.env.SITE_BASE_URL || '/foundry-compute-finetuning/',
  organizationName: 'dhangerkapil',
  projectName: 'foundry-compute-finetuning',
  trailingSlash: false,
  onBrokenLinks: 'throw',
  onBrokenAnchors: 'throw',
  markdown: {
    format: 'detect',
    mermaid: true,
    hooks: { onBrokenMarkdownLinks: 'throw', onBrokenMarkdownImages: 'throw' },
  },
  i18n: { defaultLocale: 'en', locales: ['en'] },
  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          routeBasePath: '/',
          sidebarPath: './sidebars.js',
          showLastUpdateTime: false,
          numberPrefixParser: false,
        },
        blog: false,
        theme: { customCss: './src/css/custom.css' },
      }),
    ],
  ],
  themes: [
    '@docusaurus/theme-mermaid',
    [
      '@easyops-cn/docusaurus-search-local',
      { hashed: true, docsRouteBasePath: '/', indexBlog: false, highlightSearchTermsOnTargetPage: true },
    ],
  ],
  plugins: [
    [
      '@docusaurus/plugin-client-redirects',
      // The docs Home moved from the site root to /overview when the workshop hub took the root.
      { redirects: [{ from: ['/intro', '/home', '/docs', '/docs/overview'], to: '/overview' }] },
    ],
  ],
  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      colorMode: { respectPrefersColorScheme: true },
      navbar: {
        title: 'Foundry fine-tuning workshop',
        logo: { alt: 'Workshop logo', src: 'img/favicon.svg' },
        items: [
          { type: 'docSidebar', sidebarId: 'workshop', position: 'left', label: 'Docs' },
          { to: '/category/get-started', label: 'Get started', position: 'left' },
          { to: '/category/labs', label: 'Labs', position: 'left' },
          { to: '/category/results', label: 'Results', position: 'left' },
          { to: '/facilitator/runbook', label: 'Delivery guide', position: 'right' },
          { href: repoUrl, label: 'GitHub', position: 'right' },
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: 'Workshop',
            items: [
              { label: 'Workshop hub', to: '/' },
              { label: 'Overview', to: '/overview' },
              { label: 'Get started', to: '/category/get-started' },
              { label: 'Labs', to: '/category/labs' },
              { label: 'Results', to: '/category/results' },
              { label: 'Reading the evidence', to: '/concepts/04-reading-the-evidence' },
            ],
          },
          {
            title: 'Microsoft Learn',
            items: [
              { label: 'Microsoft Foundry documentation', href: 'https://learn.microsoft.com/azure/foundry/' },
              { label: 'Fine-tuning in Microsoft Foundry', href: 'https://learn.microsoft.com/azure/foundry/fine-tuning/overview' },
            ],
          },
          {
            title: 'More',
            items: [
              { label: 'Source on GitHub', href: repoUrl },
              { label: 'Report an issue', href: `${repoUrl}/issues` },
              { label: 'Feedback', href: `${repoUrl}/issues/new?title=Feedback%3A%20` },
            ],
          },
        ],
        copyright: `Synthetic and public data only. A PoC workshop, not a live system. Code under the MIT License. Site version ${siteVersion}.`,
      },
      prism: { theme: themes.github, darkTheme: themes.dracula, additionalLanguages: ['powershell', 'bash', 'json'] },
      docs: { sidebar: { hideable: true } },
    }),
};

module.exports = config;

