import fs from 'node:fs';
import path from 'node:path';

export type SiteVariantId = 'generic' | 'sky';

export interface SiteVariantNotice {
  eyebrow: string;
  title: string;
  body: string;
  links?: Array<{ label: string; href: string }>;
}

export interface SiteVariantConfig {
  variantId: SiteVariantId;
  siteUrl: string;
  noindex: boolean;
  brand: {
    name: string;
    subtitle: string;
    contactHref: string;
    contactLabel: string;
    orbAccentHex: string;
  };
  install: {
    repoUrl: string;
    composeNote: string;
    ssoRecipeTitle: string;
    ssoRecipeBody: string;
  };
  analytics: {
    enabled: boolean;
    src: string;
    recorder: string;
    websiteId: string;
    domains: string;
  };
  internalNotice: SiteVariantNotice | null;
}

const GENERIC_DEFAULT: SiteVariantConfig = {
  variantId: 'generic',
  siteUrl: 'https://relayhall.com',
  noindex: false,
  brand: {
    name: 'RelayHall',
    subtitle: 'The governed system of record for a mixed human and AI workforce.',
    contactHref: 'https://github.com/relayhall/relayhall/issues',
    contactLabel: 'GitHub Issues',
    orbAccentHex: '#14b8a6',
  },
  install: {
    repoUrl: 'https://github.com/relayhall/relayhall.git',
    composeNote: 'linux + docker · 2 gb ram · one core · latest public beta · optional companion plugins',
    ssoRecipeTitle: 'Single sign-on (OIDC + SCIM)',
    ssoRecipeBody:
      'Local accounts work out of the box with zero external dependencies. When rolling out to an organization, configure standard OIDC + PKCE against Microsoft Entra ID, Okta, Keycloak, or authentik in your deployment environment, and enable SCIM provisioning for automated user and group sync.',
  },
  analytics: {
    enabled: true,
    src: 'https://stats.relayhall.com/script.js',
    recorder: 'https://stats.relayhall.com/recorder.js',
    websiteId: '27d090bd-2d03-4111-adec-56cdd4f94700',
    domains: 'relayhall.com,www.relayhall.com',
  },
  internalNotice: null,
};

function resolveVariantId(): SiteVariantId {
  const raw = (import.meta.env?.PUBLIC_SITE_VARIANT ?? process.env.PUBLIC_SITE_VARIANT ?? 'generic')
    .trim()
    .toLowerCase();
  return raw === 'sky' ? 'sky' : 'generic';
}

function loadLocalOverride(variantId: SiteVariantId): Partial<SiteVariantConfig> | null {
  if (variantId !== 'sky') return null;
  const candidate = path.resolve(process.cwd(), 'site.variant.local.json');
  if (!fs.existsSync(candidate)) return null;
  try {
    const parsed = JSON.parse(fs.readFileSync(candidate, 'utf8')) as unknown;
    return parsed && typeof parsed === 'object' ? (parsed as Partial<SiteVariantConfig>) : null;
  } catch {
    return null;
  }
}

export function getSiteVariant(): SiteVariantConfig {
  const variantId = resolveVariantId();
  const base: SiteVariantConfig =
    variantId === 'sky'
      ? {
          ...GENERIC_DEFAULT,
          variantId: 'sky',
          noindex: true,
          analytics: { ...GENERIC_DEFAULT.analytics, enabled: false, domains: '' },
        }
      : GENERIC_DEFAULT;

  const override = loadLocalOverride(variantId);
  if (!override) return base;

  return {
    variantId,
    siteUrl: typeof override.siteUrl === 'string' && override.siteUrl ? override.siteUrl : base.siteUrl,
    noindex: typeof override.noindex === 'boolean' ? override.noindex : base.noindex,
    brand: { ...base.brand, ...(override.brand ?? {}) },
    install: { ...base.install, ...(override.install ?? {}) },
    analytics: { ...base.analytics, ...(override.analytics ?? {}) },
    internalNotice: override.internalNotice ?? base.internalNotice,
  };
}

export const siteVariant = getSiteVariant();
