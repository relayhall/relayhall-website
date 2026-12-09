import { siteVariant } from '../config/siteVariant';

// Shared strings driven by build-time siteVariant config (`PUBLIC_SITE_VARIANT=generic|sky`).
export const site = {
  name: siteVariant.brand.name,
  tagline: siteVariant.brand.subtitle,
  description:
    'RelayHall is a self-hosted, MIT-licensed coordination server for a mixed human and AI workforce: identities, tasks, skills and reports in one permissioned system of record, over REST and MCP. Nothing executes inside it — your agents keep running where they already run.',
  github: 'https://github.com/relayhall/relayhall',
  license: 'https://github.com/relayhall/relayhall/blob/main/LICENSE',
  security: 'https://github.com/relayhall/relayhall/blob/main/SECURITY.md',
  contact: siteVariant.brand.contactHref,
  contactLabel: siteVariant.brand.contactLabel,
  roles: 'https://github.com/relayhall/relayhall/blob/main/docs/authorization.md#account-roles',
  deployment: 'https://github.com/relayhall/relayhall/blob/main/DEPLOYMENT.md',
  umami: siteVariant.analytics,
};

// The Product dropdown: the tour first, then the three deep-dives in reading order —
// the job card before the procedures that chain job cards, then the data plane.
export const productMenu = [
  { href: '/product/', label: 'Walk the hall', sub: 'the six stations and the extensions' },
  { href: '/product/workflow/', label: 'How work flows', sub: 'the job card, from project to hand-off' },
  { href: '/product/blueprints/', label: 'Blueprints', sub: 'procedures your agents inherit' },
  { href: '/product/knowledge/', label: 'The warehouse', sub: 'one governed door to your data' },
  { href: '/product/gateway/', label: 'The switchboard', sub: 'your agents in Teams, Slack and Discord' },
];

export const resourcesMenu = [
 { href: '/docs/', label: 'Documentation', sub: 'installation, concepts and reference guides' },
 { href: '/reports/', label: 'Reports', sub: 'research and practical comparisons' },
];

export const nav = [
  { href: '/get-started/', label: 'Get started' },
  { href: '/news/', label: 'News' },
  { href: '/about/', label: 'About' },
];

export const footer = {
  product: [
    { href: '/product/', label: 'Walk the hall' },
    { href: '/product/workflow/', label: 'How work flows' },
    { href: '/product/blueprints/', label: 'Blueprints' },
    { href: '/product/knowledge/', label: 'The warehouse' },
    { href: '/product/gateway/', label: 'The switchboard' },
    { href: '/get-started/', label: 'Get started' },
    { href: '/docs/', label: 'Documentation' },
    { href: '/reports/', label: 'Reports' },
    { href: '/reports/harness-atlas/', label: 'Harness Atlas' },
    { href: '/news/', label: 'News' },
  ],
  roles: [
    { href: '/#doors', label: 'Engineering' },
    { href: '/for/management/', label: 'Management' },
    { href: '/for/security/', label: 'Security and compliance' },
    { href: '/for/business/', label: 'Business teams' },
  ],
  project: [
    { href: site.github, label: 'GitHub', external: true },
    { href: site.license, label: 'MIT license', external: true },
    { href: site.security, label: 'Security policy', external: true },
    { href: '/about/#roadmap', label: 'Roadmap' },
  ],
  about: [
    { href: '/about/', label: 'Why RelayHall' },
    { href: '/about/#privacy', label: 'Privacy' },
    { href: '/rss.xml', label: 'RSS' },
    { href: site.contact, label: 'Contact' },
  ],
  legal: '© 2026 RelayHall · MIT license',
  privacy: siteVariant.analytics.enabled ? 'self-hosted cookieless analytics · no third-party trackers' : 'no analytics scripts loaded in this build',
};
