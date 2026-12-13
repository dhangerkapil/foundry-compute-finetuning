// @ts-check
const { themes } = require('prism-react-renderer');

const repoUrl = process.env.SITE_REPO_URL || 'https://github.com/dhangerkapil/foundry-compute-finetuning';

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'FSI fine-tuning workshop on Microsoft Foundry',
  tagline: 'Learn which steps of a financial services workflow are worth fine-tuning, and prove it with before/after evidence.',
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
  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      colorMode: { respectPrefersColorScheme: true },
      navbar: {
        title: 'FSI fine-tuning workshop',
        logo: { alt: 'Workshop logo', src: 'img/favicon.svg' },
        items: [
          { type: 'docSidebar', sidebarId: 'workshop', position: 'left', label: 'Docs' },
          { to: '/category/labs', label: 'Labs', position: 'left' },
          { to: '/category/results', label: 'Results', position: 'left' },
          { href: repoUrl, label: 'GitHub', position: 'right' },
        ],
      },
      footer: {
        style: 'dark',
        links: [
          { title: 'Workshop', items: [{ label: 'Home', to: '/' }, { label: 'Get started', to: '/category/get-started' }, { label: 'Labs', to: '/category/labs' }] },
          { title: 'Evidence', items: [{ label: 'Results', to: '/category/results' }, { label: 'Reading the evidence', to: '/concepts/04-reading-the-evidence' }] },
          { title: 'Repository', items: [{ label: 'Source on GitHub', href: repoUrl }] },
        ],
        copyright: 'Synthetic and public data only. A PoC workshop, not a live system. Code under the MIT License.',
      },
      prism: { theme: themes.github, darkTheme: themes.dracula, additionalLanguages: ['powershell', 'bash', 'json'] },
      docs: { sidebar: { hideable: true } },
    }),
};

module.exports = config;

