export type OreUrlScheme =
  | 'ui://'
  | 'pack://'
  | 'id://'
  | 'qr://'
  | 'profile-img://'
  | 'structure://'
  | 'minimap://'
  | 'geo-item://'
  | 'paperdoll://';

export interface OreUrlSchemeSpec {
  readonly scheme: OreUrlScheme;
  readonly gatewayPrefix: string;
  readonly description: string;
  readonly sampleOreUrl: string;
  readonly supportedParams: readonly string[];
}

/**
 * All 9 active Bedrock 1.26.71 C++ Cohtml ResourceHandler URL schemes
 * verified from `docs/inventory/assets.json` (`cpp_host_spec.active_url_schemes`).
 */
export const ACTIVE_URL_SCHEMES: readonly OreUrlSchemeSpec[] = [
  {
    scheme: 'ui://',
    gatewayPrefix: '/hbui/',
    description: 'Serves data/gui/dist/hbui/* with live atlas.json PNG cropping for all 662 atlas-only sprites.',
    sampleOreUrl: 'ui://hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png',
    supportedParams: [],
  },
  {
    scheme: 'pack://',
    gatewayPrefix: '/pack/',
    description: 'Resolves loose files & .brarchive entries across resource packs plus dynamic DDUI CSS.',
    sampleOreUrl: 'pack://textures/ui/CreateNewProject.png',
    supportedParams: ['packId'],
  },
  {
    scheme: 'id://',
    gatewayPrefix: '/id/',
    description: 'World / screenshot / marketplace cached preview thumbnails by opaque runtime ID.',
    sampleOreUrl: 'id://world-survival-01',
    supportedParams: [],
  },
  {
    scheme: 'qr://',
    gatewayPrefix: '/qr/',
    description: 'Generates crisp nearest-neighbor QR PNG honoring foregroundColor & backgroundColor.',
    sampleOreUrl: 'qr://minecraft-ore-ui-1.26.71?foregroundColor=%231e1e1f&backgroundColor=%23f4f6f9',
    supportedParams: ['foregroundColor', 'backgroundColor'],
  },
  {
    scheme: 'profile-img://',
    gatewayPrefix: '/profile-img/',
    description: 'Resolves player gamerpic / avatar RGBA texture by profile descriptor index.',
    sampleOreUrl: 'profile-img://steve-0',
    supportedParams: [],
  },
  {
    scheme: 'structure://',
    gatewayPrefix: '/structure/',
    description: 'Editor structure thumbnail renderer (falls back to textures/editor/Data-Empty.png).',
    sampleOreUrl: 'structure://demo-house',
    supportedParams: [],
  },
  {
    scheme: 'minimap://',
    gatewayPrefix: '/minimap/',
    description: 'Editor live minimap GPU texture target (`minimap://<uuid>[_<w>x<h>]`).',
    sampleOreUrl: 'minimap://00000000-0000-0000-0000-000000000001_256x256',
    supportedParams: [],
  },
  {
    scheme: 'geo-item://',
    gatewayPrefix: '/geo-item/',
    description: '3D offscreen item/block icon renderer supporting width, height, id, bag, and cache=retain.',
    sampleOreUrl: 'geo-item://diamond_sword?width=64&height=64',
    supportedParams: ['width', 'height', 'id', 'bag', 'cache'],
  },
  {
    scheme: 'paperdoll://',
    gatewayPrefix: '/paperdoll/',
    description: '3D offscreen PaperDoll renderer supporting width, height, id, reference_height, and bag.',
    sampleOreUrl: 'paperdoll://player?width=128&height=192',
    supportedParams: ['width', 'height', 'id', 'reference_height', 'bag'],
  },
] as const;

const DIRECT_SCHEME_PREFIX_MAP: readonly (readonly [OreUrlScheme, string])[] = [
  ['pack://', '/pack/'],
  ['id://', '/id/'],
  ['qr://', '/qr/'],
  ['profile-img://', '/profile-img/'],
  ['structure://', '/structure/'],
  ['minimap://', '/minimap/'],
  ['geo-item://', '/geo-item/'],
  ['paperdoll://', '/paperdoll/'],
];

/**
 * Resolves any of Bedrock 1.26.71's 9 C++ URL schemes (`ui://`, `pack://`, `id://`,
 * `qr://`, `profile-img://`, `structure://`, `minimap://`, `geo-item://`, `paperdoll://`)
 * to the local offline asset gateway path served by `offline/server/server.py`.
 *
 * Already-resolved HTTP/root-relative/data/blob URLs pass through unchanged.
 */
export function resolveOreUrl(inputUrl: string): string {
  if (!inputUrl) return '';
  const trimmed = inputUrl.trim();
  const lower = trimmed.toLowerCase();

  if (lower.startsWith('ui://')) {
    const rest = trimmed.slice('ui://'.length).replace(/^\/+/, '');
    if (rest.startsWith('hbui/')) {
      return `/${rest}`;
    }
    return `/ui/${rest}`;
  }

  for (const [scheme, prefix] of DIRECT_SCHEME_PREFIX_MAP) {
    if (lower.startsWith(scheme)) {
      const rest = trimmed.slice(scheme.length).replace(/^\/+/, '');
      return `${prefix}${rest}`;
    }
  }

  return trimmed;
}

/** Extracts which of the 9 Bedrock Ore UI URL schemes a URL uses, or `null`. */
export function detectOreUrlScheme(inputUrl: string): OreUrlScheme | null {
  const lower = inputUrl.trim().toLowerCase();
  if (lower.startsWith('ui://')) return 'ui://';
  for (const [scheme] of DIRECT_SCHEME_PREFIX_MAP) {
    if (lower.startsWith(scheme)) return scheme;
  }
  return null;
}

/* ==================== Typed URL Builders ==================== */

export function buildUiUrl(hbuiRelPath: string): string {
  const clean = hbuiRelPath.replace(/^\/+/, '');
  return resolveOreUrl(clean.startsWith('hbui/') ? `ui://${clean}` : `ui://hbui/${clean}`);
}

export function buildPackUrl(packRelPath: string, packId?: string): string {
  const clean = packRelPath.replace(/^\/+/, '');
  const qs = packId ? `?packId=${encodeURIComponent(packId)}` : '';
  return resolveOreUrl(`pack://${clean}${qs}`);
}

export function buildQrUrl(
  payload: string,
  options: { foregroundColor?: string; backgroundColor?: string } = {},
): string {
  const params = new URLSearchParams();
  if (options.foregroundColor) params.set('foregroundColor', options.foregroundColor);
  if (options.backgroundColor) params.set('backgroundColor', options.backgroundColor);
  const qs = params.toString();
  return resolveOreUrl(`qr://${encodeURIComponent(payload)}${qs ? `?${qs}` : ''}`);
}

export function buildGeoItemUrl(
  itemName: string,
  options: {
    width?: number;
    height?: number;
    id?: number;
    bag?: Record<string, unknown>;
    cache?: 'retain';
  } = {},
): string {
  const params = new URLSearchParams();
  if (options.width !== undefined) params.set('width', String(options.width));
  if (options.height !== undefined) params.set('height', String(options.height));
  if (options.id !== undefined) params.set('id', String(options.id));
  if (options.bag) params.set('bag', JSON.stringify(options.bag));
  if (options.cache) params.set('cache', options.cache);
  const qs = params.toString();
  return resolveOreUrl(`geo-item://${encodeURIComponent(itemName)}${qs ? `?${qs}` : ''}`);
}

export function buildPaperDollUrl(
  skinKey = 'player',
  options: {
    width?: number;
    height?: number;
    id?: number;
    referenceHeight?: number;
    bag?: Record<string, unknown>;
  } = {},
): string {
  const params = new URLSearchParams();
  if (options.width !== undefined) params.set('width', String(options.width));
  if (options.height !== undefined) params.set('height', String(options.height));
  if (options.id !== undefined) params.set('id', String(options.id));
  if (options.referenceHeight !== undefined) {
    params.set('reference_height', String(options.referenceHeight));
  }
  if (options.bag) params.set('bag', JSON.stringify(options.bag));
  const qs = params.toString();
  return resolveOreUrl(`paperdoll://${encodeURIComponent(skinKey)}${qs ? `?${qs}` : ''}`);
}
