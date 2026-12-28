import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import './fonts.css';
import {
  BUILTIN_SEMANTIC_COLLECTION_IDS,
  DDUI_DEFAULT_TOKENS,
  EDITOR_BUILTIN_THEME_IDS,
  EDITOR_COLOR_THEME_CSS_VARS,
  EDITOR_THEME_PALETTES,
  GAMEPLAY_SCOPE_CATEGORIES,
  GAMEPLAY_THEME_SCOPES,
  ORE_FONT_CATALOG,
  RESOLVED_SEMANTIC_COLLECTIONS,
  SEMANTIC_COLOR_PROPERTIES,
  SEMANTIC_EMPHASIS_VARIANTS,
  SEMANTIC_ROLES,
  SEMANTIC_SOUND_KEYS,
  SEMANTIC_STATES,
  type BuiltinSemanticCollectionId,
  type EditorThemeId,
  type GameplayScopeDescriptor,
  type GameplayThemeScopeClass,
  type OreFontDescriptor,
  type SemanticColorProperty,
  type SemanticEmphasis,
  type SemanticRole,
  type SemanticRoleOrInherit,
  type SemanticSoundKey,
  type SemanticState,
  type SemanticStateLeaf,
  type SemanticTokenCollection,
  type SpecularBevelPair,
} from './semanticTokensData';

export {
  BUILTIN_SEMANTIC_COLLECTION_IDS,
  DDUI_DEFAULT_TOKENS,
  EDITOR_BUILTIN_THEME_IDS,
  EDITOR_COLOR_THEME_CSS_VARS,
  EDITOR_THEME_PALETTES,
  GAMEPLAY_SCOPE_CATEGORIES,
  GAMEPLAY_THEME_SCOPES,
  ORE_FONT_CATALOG,
  RESOLVED_SEMANTIC_COLLECTIONS,
  SEMANTIC_COLOR_PROPERTIES,
  SEMANTIC_EMPHASIS_VARIANTS,
  SEMANTIC_ROLES,
  SEMANTIC_SOUND_KEYS,
  SEMANTIC_STATES,
};
export type {
  BuiltinSemanticCollectionId,
  EditorThemeId,
  GameplayScopeDescriptor,
  GameplayThemeScopeClass,
  OreFontDescriptor,
  SemanticColorProperty,
  SemanticEmphasis,
  SemanticRole,
  SemanticRoleOrInherit,
  SemanticSoundKey,
  SemanticState,
  SemanticStateLeaf,
  SemanticTokenCollection,
  SpecularBevelPair,
};

/** Official Bedrock 1.26.71 three-layer theme stylesheet URLs served by offline/server/server.py */
export const ORE_THEME_STYLESHEETS = {
  menus: '/hbui/menus-theme-1cbf519b33a90decf96e.css',
  gameplay: '/hbui/gameplay-theme-73c7801c2b4664cb356a.css',
  ddui: '/pack/styling/data-driven-style.css',
} as const;

export type OreThemeLayer = keyof typeof ORE_THEME_STYLESHEETS;

/* =================== 9-Slice Compiler (exact port of index.js `Cb`) =================== */

export type BoxShorthand =
  | number
  | readonly [number]
  | readonly [number, number]
  | readonly [number, number, number]
  | readonly [number, number, number, number];

export interface NineSliceOptions {
  /** Resolved asset URL (e.g. `/hbui/assets/...` or `ui://...`) */
  readonly src: string;
  /** CSS border-image-slice values in source texture pixels (1, 2, 3, or 4 values) */
  readonly slice: BoxShorthand;
  /**
   * Scale divisor matching Bedrock `Cb({ src, slice, scale = 0.5 })`.
   * At `scale = 0.5`: `v / 0.5 / 10 = v * 0.2rem` (exact 1:1 logical pixel mapping).
   * Defaults to `0.5` matching `wy` & DDUI C++ `sub_1479E50D0`.
   */
  readonly scale?: number;
  /** Optional border-image-outset in source pixels (default `[0]`) */
  readonly outset?: BoxShorthand;
  /** Optional explicit border width override in source pixels (defaults to `slice`) */
  readonly width?: BoxShorthand;
}

export interface CompiledNineSliceTokens {
  readonly borderImageSource: string;
  readonly borderImageSlice: string;
  readonly borderTopWidth: string;
  readonly borderRightWidth: string;
  readonly borderBottomWidth: string;
  readonly borderLeftWidth: string;
  readonly borderImageWidth: string;
  readonly borderImageOutset: string;
}

export function normalizeBoxShorthand(
  input: BoxShorthand,
): readonly [number, number, number, number] {
  if (typeof input === 'number') {
    return [input, input, input, input];
  }
  if (input.length === 1) return [input[0], input[0], input[0], input[0]];
  if (input.length === 2) return [input[0], input[1], input[0], input[1]];
  if (input.length === 3) return [input[0], input[1], input[2], input[1]];
  return [input[0], input[1], input[2], input[3]];
}

function formatSliceDimension(px: number, scale: number): string {
  if (px === 0) return '0';
  const rem = Number((px / scale / 10).toFixed(4));
  return `${rem}rem`;
}

/**
 * Exact Bedrock 1.26.71 9-slice token compiler (`index.js` `Cb` & C++ DDUI `sub_1479E50D0`).
 * At default `scale = 0.5`, each source pixel maps to `0.2rem` (`slice * 0.2rem`).
 */
export function compileNineSliceTokens(options: NineSliceOptions): CompiledNineSliceTokens {
  const scale = options.scale ?? 0.5;
  const slice = normalizeBoxShorthand(options.slice);
  const width = options.width !== undefined ? normalizeBoxShorthand(options.width) : slice;
  const outset = options.outset !== undefined ? normalizeBoxShorthand(options.outset) : [0, 0, 0, 0] as const;

  const fmt = (v: number): string => formatSliceDimension(v, scale);

  return {
    borderImageSource: `url("${options.src}")`,
    borderImageSlice: `${slice.join(' ')} fill`,
    borderTopWidth: fmt(width[0]),
    borderRightWidth: fmt(width[1]),
    borderBottomWidth: fmt(width[2]),
    borderLeftWidth: fmt(width[3]),
    borderImageWidth: slice.map(fmt).join(' '),
    borderImageOutset: outset.map(fmt).join(' '),
  };
}

/**
 * Compiles a 9-slice descriptor directly into a React `CSSProperties` object
 * with `borderStyle: 'solid'` and crisp `imageRendering: 'pixelated'`.
 */
export function compileNineSliceStyle(options: NineSliceOptions): React.CSSProperties {
  const tokens = compileNineSliceTokens(options);
  return {
    borderStyle: 'solid',
    borderImageSource: tokens.borderImageSource,
    borderImageSlice: tokens.borderImageSlice,
    borderTopWidth: tokens.borderTopWidth,
    borderRightWidth: tokens.borderRightWidth,
    borderBottomWidth: tokens.borderBottomWidth,
    borderLeftWidth: tokens.borderLeftWidth,
    borderImageWidth: tokens.borderImageWidth,
    borderImageOutset: tokens.borderImageOutset,
    borderImageRepeat: 'stretch',
    imageRendering: 'pixelated',
  };
}

/* ============= Semantic Token Runtime <style> Injector (index.js hl/vl/Cl/wl) ============= */

export const SEMANTIC_STYLE_ID_PREFIX = 'semantic-tokens-collection-id-';

const EMPHASIS_PROPERTIES = new Set<string>(['text', 'icon', 'border', 'caret']);
const LIGHTING_PROPERTIES = new Set<string>(['specular', 'bevel']);
const COMPONENT_OVERRIDE_KEYS = new Set<string>(['button', 'pressable', 'panel', 'inputLegend']);

const STATE_TO_SHORT_CLASS: Readonly<Record<SemanticState, string>> = {
  default: 'base',
  hovered: 'hover',
  pressed: 'press',
  disabled: 'disable',
  selected: 'select',
  focused: 'focus',
};

const SHORT_CLASS_TO_STATE: Readonly<Record<string, SemanticState>> = {
  base: 'default',
  hover: 'hovered',
  press: 'pressed',
  disable: 'disabled',
  select: 'selected',
  focus: 'focused',
};

export function isSpecularBevelPair(value: unknown): value is SpecularBevelPair {
  return (
    typeof value === 'object' &&
    value !== null &&
    'top' in value &&
    'bottom' in value &&
    typeof (value as SpecularBevelPair).top === 'string' &&
    typeof (value as SpecularBevelPair).bottom === 'string'
  );
}

function compileColorDeclaration(
  selector: string,
  property: string,
  value: SemanticStateLeaf,
): string {
  switch (property) {
    case 'background':
    case 'icon':
    case 'shadow':
    case 'highlight':
    case 'overlay':
    case 'dropShadow':
      return `${selector} { background-color: ${String(value)}; }`;
    case 'border':
    case 'outline':
      return `${selector} { border-color: ${String(value)}; }`;
    case 'text':
      return `${selector} { color: ${String(value)}; }`;
    case 'caret':
      return `${selector} { caret-color: ${String(value)}; }`;
    case 'specular':
    case 'bevel': {
      if (!isSpecularBevelPair(value)) return '';
      const { top, bottom } = value;
      return selector.includes('reversed')
        ? `${selector} { border-top-color: ${bottom}; border-left-color: ${bottom}; border-bottom-color: ${top}; border-right-color: ${top}; }`
        : `${selector} { border-top-color: ${top}; border-left-color: ${top}; border-bottom-color: ${bottom}; border-right-color: ${bottom}; }`;
    }
    default:
      return '';
  }
}

/**
 * Compiles a Bedrock 1.26.71 SemanticTokenCollection into exact CSS rules matching
 * `index.js` `Cl` / `wl`, ready to be placed inside `<style id="semantic-tokens-collection-id-{id}">`.
 */
export function compileSemanticCollectionCss(collection: SemanticTokenCollection): string {
  const rules: string[] = [];
  const colId = collection.id;

  // 1. Color token rules: [collectionId, role, property, (emphasis?), stateShort]
  if (collection.color) {
    for (const [role, propMap] of Object.entries(collection.color)) {
      if (!propMap) continue;
      for (const [prop, emphasisOrStates] of Object.entries(propMap)) {
        if (!emphasisOrStates || typeof emphasisOrStates !== 'object') continue;
        const usesEmphasis = EMPHASIS_PROPERTIES.has(prop);
        const isLighting = LIGHTING_PROPERTIES.has(prop);

        const emitStateMap = (
          stateMap: Record<string, SemanticStateLeaf | undefined>,
          emphasis?: string,
        ): void => {
          for (const [stateName, leaf] of Object.entries(stateMap)) {
            if (leaf === undefined) continue;
            const short = STATE_TO_SHORT_CLASS[stateName as SemanticState];
            if (!short) continue;
            const stateClass = SHORT_CLASS_TO_STATE[short];
            const baseName = `${colId}-${role}-${prop}`;
            const fullName = `${baseName}-${short}`;
            const interactiveName = `${baseName}-interactive`;

            if (isLighting) {
              const normalSel =
                short === 'base'
                  ? `.${baseName},.${interactiveName}`
                  : `.${fullName}.${stateClass},.${stateClass} .${fullName},.${interactiveName}.${stateClass},.${stateClass} .${interactiveName}`;
              const reversedSel =
                short === 'base'
                  ? `.${baseName}.reversed,.${interactiveName}.reversed`
                  : `.${fullName}.reversed.${stateClass},.${stateClass} .${fullName}.reversed,.${interactiveName}.reversed.${stateClass},.${stateClass} .${interactiveName}.reversed`;
              const r1 = compileColorDeclaration(normalSel, prop, leaf);
              const r2 = compileColorDeclaration(reversedSel, prop, leaf);
              if (r1) rules.push(r1);
              if (r2) rules.push(r2);
            } else {
              const emphSuffix = !emphasis || emphasis === 'regular' ? '' : `.${emphasis}`;
              const sel =
                short === 'base'
                  ? `.${baseName}${emphSuffix},.${interactiveName}${emphSuffix}`
                  : `.${fullName}${emphSuffix}.${stateClass},.${stateClass} .${fullName}${emphSuffix},.${interactiveName}${emphSuffix}.${stateClass},.${stateClass} .${interactiveName}${emphSuffix}`;
              const r = compileColorDeclaration(sel, prop, leaf);
              if (r) rules.push(r);
            }
          }
        };

        if (usesEmphasis) {
          for (const [maybeEmph, inner] of Object.entries(emphasisOrStates)) {
            if (inner && typeof inner === 'object' && !isSpecularBevelPair(inner)) {
              emitStateMap(inner as Record<string, SemanticStateLeaf | undefined>, maybeEmph);
            }
          }
        } else {
          emitStateMap(emphasisOrStates as Record<string, SemanticStateLeaf | undefined>);
        }
      }
    }
  }

  // 2. Component override slot rules (button, pressable, panel, inputLegend)
  if (collection.component) {
    for (const [compName, slotMap] of Object.entries(collection.component)) {
      if (!COMPONENT_OVERRIDE_KEYS.has(compName) || !slotMap) continue;
      for (const [slotName, roleMap] of Object.entries(slotMap)) {
        if (!roleMap) continue;
        for (const [roleName, stateMap] of Object.entries(roleMap)) {
          if (!stateMap) continue;
          for (const [stateName, declObj] of Object.entries(stateMap)) {
            if (!declObj || typeof declObj !== 'object') continue;
            const short = STATE_TO_SHORT_CLASS[stateName as SemanticState] ?? stateName;
            const stateClass = SHORT_CLASS_TO_STATE[short] ?? stateName;
            const base = `${colId}-${compName}-${slotName}-${roleName}`;
            const interactive = `${base}-interactive`;
            const selector =
              short === 'base'
                ? `.${base},.${interactive}`
                : `.${base}.${stateClass},.${stateClass} .${base},.${interactive}.${stateClass},.${stateClass} .${interactive}`;
            const decls: string[] = [];
            for (const [k, v] of Object.entries(declObj)) {
              const kebab = k.replace(/[A-Z]/g, (ch) => `-${ch.toLowerCase()}`);
              if (k === 'borderImageSource' || k === 'backgroundImage') {
                const resolvedUrl = v.startsWith('ui://') ? `/${v.slice('ui://'.length)}` : v;
                decls.push(`${kebab}: url(${resolvedUrl});`, 'image-rendering: pixelated;');
                if (k === 'borderImageSource') decls.push('border-width: 0;');
              } else if (k === 'color') {
                decls.push(`color: ${v};`, 'text-shadow: none;');
              } else {
                decls.push(`${kebab}: ${v};`);
              }
            }
            if (decls.length > 0) {
              rules.push(`${selector} { ${decls.join(' ')} }`);
            }
          }
        }
      }
    }
  }

  return rules.join('\n');
}

export function injectSemanticCollectionStyle(collection: SemanticTokenCollection): HTMLStyleElement | null {
  if (typeof document === 'undefined') return null;
  const styleId = `${SEMANTIC_STYLE_ID_PREFIX}${collection.id}`;
  let styleEl = document.getElementById(styleId) as HTMLStyleElement | null;
  if (!styleEl) {
    styleEl = document.createElement('style');
    styleEl.id = styleId;
    styleEl.setAttribute('data-ore-semantic-collection', collection.id);
    document.head.appendChild(styleEl);
  }
  const css = compileSemanticCollectionCss(collection);
  if (styleEl.textContent !== css) {
    styleEl.textContent = css;
  }
  return styleEl;
}

export function buildSemanticClassName(
  collectionId: string,
  role: SemanticRole,
  property: SemanticColorProperty,
  options: {
    emphasis?: SemanticEmphasis;
    interactive?: boolean;
    reversed?: boolean;
  } = {},
): string {
  const parts = [`${collectionId}-${role}-${property}${options.interactive ? '-interactive' : ''}`];
  if (options.emphasis && options.emphasis !== 'regular') {
    parts.push(options.emphasis);
  }
  if (options.reversed) {
    parts.push('reversed');
  }
  return parts.join(' ');
}

/**
 * Resolves a concrete color/specular leaf from a collection with fallback to `vanilla`.
 */
export function resolveSemanticTokenValue(
  collection: SemanticTokenCollection,
  role: SemanticRole,
  property: SemanticColorProperty,
  state: SemanticState = 'default',
  emphasis: SemanticEmphasis = 'regular',
): SemanticStateLeaf | undefined {
  const lookup = (col: SemanticTokenCollection | undefined): SemanticStateLeaf | undefined => {
    const propNode = col?.color?.[role]?.[property];
    if (!propNode) return undefined;
    if (EMPHASIS_PROPERTIES.has(property)) {
      const emphNode = propNode[emphasis] ?? propNode.regular;
      return emphNode?.[state] ?? emphNode?.default;
    }
    return propNode[state] ?? propNode.default;
  };
  return lookup(collection) ?? lookup(RESOLVED_SEMANTIC_COLLECTIONS.vanilla);
}

/* ==================== Dynamic Stylesheet Loader ==================== */

export function ensureThemeStylesheetLoaded(layer: OreThemeLayer): HTMLLinkElement | null {
  if (typeof document === 'undefined') return null;
  const href = ORE_THEME_STYLESHEETS[layer];
  const existing = document.querySelector<HTMLLinkElement>(`link[data-ore-theme-layer="${layer}"]`);
  if (existing) return existing;
  const link = document.createElement('link');
  link.rel = 'stylesheet';
  link.href = href;
  link.setAttribute('data-ore-theme-layer', layer);
  document.head.appendChild(link);
  return link;
}

/* ==================== Editor 4-Theme CSS Variable Injector ==================== */

export function getEditorThemeCssVariables(
  themeId: EditorThemeId,
  overrides?: Readonly<Record<string, string>>,
): Record<string, string> {
  const palette = EDITOR_THEME_PALETTES[themeId] ?? EDITOR_THEME_PALETTES['minecraft:editor:theme:dark'];
  const vars: Record<string, string> = {};
  for (const [propKey, cssVar] of Object.entries(EDITOR_COLOR_THEME_CSS_VARS)) {
    const color = overrides?.[propKey] ?? palette.colors[propKey];
    if (color) {
      vars[cssVar] = color;
    }
  }
  return vars;
}

export function injectEditorThemeVariables(
  themeId: EditorThemeId,
  target?: HTMLElement | null,
  overrides?: Readonly<Record<string, string>>,
): Record<string, string> {
  const vars = getEditorThemeCssVariables(themeId, overrides);
  const el = target ?? (typeof document !== 'undefined' ? document.documentElement : null);
  if (el) {
    for (const [k, v] of Object.entries(vars)) {
      el.style.setProperty(k, v);
    }
  }
  return vars;
}

/* ==================== Gameplay 57-Scope Wrapper ==================== */

export function getGameplayScopeClassName(scope?: GameplayThemeScopeClass | string): string {
  if (!scope || scope === 'gameplay') return 'gameplay';
  return `gameplay ${scope}`;
}

export interface GameplayScopeWrapperProps {
  scope?: GameplayThemeScopeClass | string;
  className?: string;
  style?: React.CSSProperties;
  children: React.ReactNode;
}

export function GameplayScopeWrapper({
  scope,
  className,
  style,
  children,
}: GameplayScopeWrapperProps): React.ReactElement {
  const extraClass = scope && scope !== 'gameplay' ? scope : '';
  return React.createElement(
    'div',
    {
      className: ['gameplay', className].filter(Boolean).join(' '),
      style,
    },
    extraClass
      ? React.createElement('div', { className: extraClass, style: { width: '100%', height: '100%' } }, children)
      : children,
  );
}

/* ==================== Unified ThemeProvider & Hooks ==================== */

export interface OreThemeContextValue {
  readonly activeCollectionId: string;
  readonly activeCollection: SemanticTokenCollection;
  readonly setActiveCollectionId: (id: string) => void;
  readonly registerCollection: (collection: SemanticTokenCollection) => void;
  readonly collections: Readonly<Record<string, SemanticTokenCollection>>;
  readonly editorThemeId: EditorThemeId;
  readonly setEditorThemeId: (id: EditorThemeId) => void;
  readonly editorThemeVars: Readonly<Record<string, string>>;
  readonly gameplayScope: GameplayThemeScopeClass;
  readonly setGameplayScope: (scope: GameplayThemeScopeClass) => void;
  readonly loadedLayers: readonly OreThemeLayer[];
}

const OreThemeContext = createContext<OreThemeContextValue | null>(null);

export interface OreThemeProviderProps {
  initialCollectionId?: BuiltinSemanticCollectionId | string;
  initialEditorThemeId?: EditorThemeId;
  initialGameplayScope?: GameplayThemeScopeClass;
  loadOfficialStylesheets?: boolean;
  injectAllBuiltinSemanticCollections?: boolean;
  children: React.ReactNode;
}

export function OreThemeProvider({
  initialCollectionId = 'vanilla',
  initialEditorThemeId = 'minecraft:editor:theme:dark',
  initialGameplayScope = 'gameplay',
  loadOfficialStylesheets = true,
  injectAllBuiltinSemanticCollections = true,
  children,
}: OreThemeProviderProps): React.ReactElement {
  const [collections, setCollections] = useState<Record<string, SemanticTokenCollection>>(() => ({
    ...RESOLVED_SEMANTIC_COLLECTIONS,
  }));
  const [activeCollectionId, setActiveCollectionId] = useState<string>(initialCollectionId);
  const [editorThemeId, setEditorThemeId] = useState<EditorThemeId>(initialEditorThemeId);
  const [gameplayScope, setGameplayScope] = useState<GameplayThemeScopeClass>(initialGameplayScope);
  const [loadedLayers, setLoadedLayers] = useState<OreThemeLayer[]>([]);

  useEffect(() => {
    if (!loadOfficialStylesheets) return;
    const layers: OreThemeLayer[] = ['menus', 'gameplay', 'ddui'];
    for (const layer of layers) {
      ensureThemeStylesheetLoaded(layer);
    }
    setLoadedLayers(layers);
  }, [loadOfficialStylesheets]);

  useEffect(() => {
    if (injectAllBuiltinSemanticCollections) {
      for (const col of Object.values(collections)) {
        injectSemanticCollectionStyle(col);
      }
    } else {
      const current = collections[activeCollectionId] ?? collections.vanilla;
      if (current) injectSemanticCollectionStyle(current);
    }
  }, [collections, activeCollectionId, injectAllBuiltinSemanticCollections]);

  const editorThemeVars = useMemo(() => getEditorThemeCssVariables(editorThemeId), [editorThemeId]);

  const registerCollection = useCallback((collection: SemanticTokenCollection) => {
    setCollections((prev) => ({ ...prev, [collection.id]: collection }));
    injectSemanticCollectionStyle(collection);
  }, []);

  const activeCollection = collections[activeCollectionId] ?? collections.vanilla;

  const value = useMemo<OreThemeContextValue>(
    () => ({
      activeCollectionId,
      activeCollection,
      setActiveCollectionId,
      registerCollection,
      collections,
      editorThemeId,
      setEditorThemeId,
      editorThemeVars,
      gameplayScope,
      setGameplayScope,
      loadedLayers,
    }),
    [
      activeCollectionId,
      activeCollection,
      registerCollection,
      collections,
      editorThemeId,
      editorThemeVars,
      gameplayScope,
      loadedLayers,
    ],
  );

  return React.createElement(OreThemeContext.Provider, { value }, children);
}

export function useOreTheme(): OreThemeContextValue {
  const ctx = useContext(OreThemeContext);
  if (!ctx) {
    throw new Error('useOreTheme must be used within an <OreThemeProvider> or <OreUIProvider>');
  }
  return ctx;
}

export interface SemanticTokenScopeProps {
  collectionId: string;
  children: React.ReactNode;
}

const LocalSemanticCollectionContext = createContext<string | null>(null);

export function SemanticTokenProvider({
  collectionId,
  children,
}: SemanticTokenScopeProps): React.ReactElement {
  const { collections } = useOreTheme();
  useEffect(() => {
    const col = collections[collectionId];
    if (col) injectSemanticCollectionStyle(col);
  }, [collections, collectionId]);
  return React.createElement(
    LocalSemanticCollectionContext.Provider,
    { value: collectionId },
    children,
  );
}

export function useSemanticCollectionId(): string {
  const local = useContext(LocalSemanticCollectionContext);
  const { activeCollectionId } = useOreTheme();
  return local ?? activeCollectionId;
}

export interface EditorThemeScopeProps {
  themeId?: EditorThemeId;
  overrides?: Readonly<Record<string, string>>;
  className?: string;
  style?: React.CSSProperties;
  children: React.ReactNode;
}

export function EditorThemeScope({
  themeId,
  overrides,
  className,
  style,
  children,
}: EditorThemeScopeProps): React.ReactElement {
  const { editorThemeId } = useOreTheme();
  const effectiveTheme = themeId ?? editorThemeId;
  const vars = useMemo(
    () => getEditorThemeCssVariables(effectiveTheme, overrides),
    [effectiveTheme, overrides],
  );
  return React.createElement(
    'div',
    {
      className,
      'data-editor-theme': effectiveTheme,
      style: { ...(vars as React.CSSProperties), ...style },
    },
    children,
  );
}
