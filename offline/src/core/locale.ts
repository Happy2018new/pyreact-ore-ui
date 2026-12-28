import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { useOptionalAnimation } from './animations';

export interface MinecraftColorPair {
  readonly code: string;
  readonly name: string;
  readonly foreground: string;
  readonly background: string;
}

/**
 * All 28 verified Bedrock 1.26.71 Minecraft `§` color codes extracted verbatim from
 * `index-a4f182116a64afbf2657.js` (`const su = {...}`).
 */
export const MINECRAFT_COLOR_CODES: Readonly<Record<string, MinecraftColorPair>> = {
  '§0': { code: '§0', name: 'Black', foreground: '#000000', background: '#000000' },
  '§1': { code: '§1', name: 'Dark Blue', foreground: '#0000AA', background: '#00002A' },
  '§2': { code: '§2', name: 'Dark Green', foreground: '#00AA00', background: '#002A00' },
  '§3': { code: '§3', name: 'Dark Aqua', foreground: '#00AAAA', background: '#002A2A' },
  '§4': { code: '§4', name: 'Dark Red', foreground: '#AA0000', background: '#2A0000' },
  '§5': { code: '§5', name: 'Dark Purple', foreground: '#AA00AA', background: '#2A002A' },
  '§6': { code: '§6', name: 'Gold', foreground: '#FFAA00', background: '#402A00' },
  '§7': { code: '§7', name: 'Gray', foreground: '#AAAAAA', background: '#2A2A2A' },
  '§8': { code: '§8', name: 'Dark Gray', foreground: '#555555', background: '#151515' },
  '§9': { code: '§9', name: 'Blue', foreground: '#5555FF', background: '#15153F' },
  '§a': { code: '§a', name: 'Green', foreground: '#55FF55', background: '#153F15' },
  '§b': { code: '§b', name: 'Aqua', foreground: '#55FFFF', background: '#153F3F' },
  '§c': { code: '§c', name: 'Red', foreground: '#FF5555', background: '#3F1515' },
  '§d': { code: '§d', name: 'Light Purple', foreground: '#FF55FF', background: '#3F153F' },
  '§e': { code: '§e', name: 'Yellow', foreground: '#FFFF55', background: '#3F3F15' },
  '§f': { code: '§f', name: 'White', foreground: '#FFFFFF', background: '#3F3F3F' },
  '§g': { code: '§g', name: 'Minecoin Gold', foreground: '#DDD605', background: '#373501' },
  '§h': { code: '§h', name: 'Material Quartz', foreground: '#E3D4D1', background: '#383534' },
  '§i': { code: '§i', name: 'Material Iron', foreground: '#CECACA', background: '#333232' },
  '§j': { code: '§j', name: 'Material Netherite', foreground: '#443A3B', background: '#110E0E' },
  '§m': { code: '§m', name: 'Material Redstone', foreground: '#971607', background: '#250501' },
  '§n': { code: '§n', name: 'Material Copper', foreground: '#B4684D', background: '#2D1A13' },
  '§p': { code: '§p', name: 'Material Gold', foreground: '#DEB12D', background: '#372C0B' },
  '§q': { code: '§q', name: 'Material Emerald', foreground: '#47A036', background: '#04280D' },
  '§s': { code: '§s', name: 'Material Diamond', foreground: '#2CBAA8', background: '#0B2E2A' },
  '§t': { code: '§t', name: 'Material Lapis', foreground: '#21497B', background: '#08121E' },
  '§u': { code: '§u', name: 'Material Amethyst', foreground: '#9A5CC6', background: '#261731' },
  '§v': { code: '§v', name: 'Material Resin', foreground: '#EB7114', background: '#3B1D05' },
};

export const MINECRAFT_COLOR_CODE_LIST: readonly MinecraftColorPair[] =
  Object.values(MINECRAFT_COLOR_CODES);

export interface FormattedTextSegment {
  readonly text: string;
  readonly foreground?: string;
  readonly shadowColor?: string;
  readonly bold: boolean;
  readonly italic: boolean;
  readonly obfuscated: boolean;
}

/**
 * Parses a Minecraft Bedrock string containing `§` color (28 codes) and style codes
 * (`§l` bold, `§o` italic, `§k` obfuscated, `§r` reset) into flat renderable segments.
 */
export function parseMinecraftFormattedText(input: string): FormattedTextSegment[] {
  if (!input) return [];

  const segments: FormattedTextSegment[] = [];
  let foreground: string | undefined;
  let shadowColor: string | undefined;
  let bold = false;
  let italic = false;
  let obfuscated = false;
  let buffer = '';

  const flush = (): void => {
    if (buffer.length > 0) {
      segments.push({
        text: buffer,
        foreground,
        shadowColor,
        bold,
        italic,
        obfuscated,
      });
      buffer = '';
    }
  };

  for (let i = 0; i < input.length; i++) {
    if (input[i] === '§' && i + 1 < input.length) {
      const codeChar = input[i + 1].toLowerCase();
      const fullCode = `§${codeChar}`;

      if (fullCode in MINECRAFT_COLOR_CODES) {
        flush();
        const pair = MINECRAFT_COLOR_CODES[fullCode];
        foreground = pair.foreground;
        shadowColor = pair.background;
        i += 1;
        continue;
      }

      if (codeChar === 'l') {
        flush();
        bold = true;
        i += 1;
        continue;
      }
      if (codeChar === 'o') {
        flush();
        italic = true;
        i += 1;
        continue;
      }
      if (codeChar === 'k') {
        flush();
        obfuscated = true;
        i += 1;
        continue;
      }
      if (codeChar === 'r') {
        flush();
        foreground = undefined;
        shadowColor = undefined;
        bold = false;
        italic = false;
        obfuscated = false;
        i += 1;
        continue;
      }
    }
    buffer += input[i];
  }
  flush();
  return segments;
}

/** Strips all `§x` formatting codes from a Bedrock string. */
export function stripMinecraftFormatting(input: string): string {
  return input.replace(/§[0-9a-vklmnor]/gi, '');
}

/**
 * Bedrock localization parameter substitution supporting:
 * - Positional placeholders: `%1`, `%2`, `%1$s`, `%2$d`
 * - Sequential placeholders: `%s`, `%d`
 * - Escaped literal percent: `%%`
 */
export function formatLocalizationTemplate(
  template: string,
  params: readonly (string | number)[] = [],
): string {
  if (!params || params.length === 0) {
    return template.replace(/%%/g, '%');
  }

  let seqIndex = 0;
  return template.replace(/%%|%(\d+)(?:\$[sd])?|%[sd]/g, (match, posGroup: string | undefined) => {
    if (match === '%%') return '%';
    if (posGroup !== undefined) {
      const idx = Number.parseInt(posGroup, 10) - 1;
      return idx >= 0 && idx < params.length ? String(params[idx]) : match;
    }
    const val = params[seqIndex++];
    return val !== undefined ? String(val) : match;
  });
}

const OBFUSCATED_GLYPHS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789#$%&@';

function scrambleText(text: string): string {
  let out = '';
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (ch === ' ' || ch === '\n' || ch === '\t') {
      out += ch;
    } else {
      const idx = Math.floor(Math.random() * OBFUSCATED_GLYPHS.length);
      out += OBFUSCATED_GLYPHS[idx];
    }
  }
  return out;
}

export interface MinecraftFormattedTextProps {
  readonly text: string;
  readonly shadow?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Renders Bedrock strings with all 28 `§` color codes + `§l`/`§o`/`§k`/`§r` formatting.
 */
export function MinecraftFormattedText({
  text,
  shadow = false,
  className,
  style,
}: MinecraftFormattedTextProps): React.ReactElement {
  const anim = useOptionalAnimation();
  const animationsEnabled = anim ? anim.screenAnimationEnabled : true;
  const segments = useMemo(() => parseMinecraftFormattedText(text), [text]);
  const hasObfuscated = useMemo(() => segments.some((s) => s.obfuscated), [segments]);
  const [, setTick] = useState(0);

  useEffect(() => {
    if (!hasObfuscated || !animationsEnabled) return;
    const id = window.setInterval(() => {
      setTick((t) => (t + 1) % 10000);
    }, 65);
    return () => window.clearInterval(id);
  }, [hasObfuscated, animationsEnabled]);

  return React.createElement(
    'span',
    { className, style },
    segments.map((seg, idx) => {
      const segStyle: React.CSSProperties = {};
      if (seg.foreground) segStyle.color = seg.foreground;
      if (seg.bold) segStyle.fontWeight = 700;
      if (seg.italic) segStyle.fontStyle = 'italic';
      if (shadow && seg.shadowColor) {
        segStyle.textShadow = `0.2rem 0.2rem 0 ${seg.shadowColor}`;
      }
      const content = seg.obfuscated
        ? animationsEnabled
          ? scrambleText(seg.text)
          : seg.text.replace(/\S/g, '#')
        : seg.text;
      return React.createElement('span', { key: idx, style: segStyle }, content);
    }),
  );
}

/* ==================== Locale Provider & /api/lang/<loc>.json Loader ==================== */

export type SupportedLocale = 'zh_CN' | 'en_US' | 'ja_JP' | 'ko_KR' | 'zh_TW' | (string & {});

export interface LocaleContextValue {
  readonly locale: SupportedLocale;
  readonly setLocale: (locale: SupportedLocale) => void;
  readonly dictionary: Readonly<Record<string, string>>;
  readonly keyCount: number;
  readonly loading: boolean;
  readonly error: string | null;
  readonly translate: (key: string, params?: readonly (string | number)[]) => string;
  readonly hasKey: (key: string) => boolean;
  readonly formatDate: (date: Date | number) => string;
  readonly getHowLongAgoAsString: (timestampMs: number) => string;
}

const langCache = new Map<string, Record<string, string>>();

export async function fetchLocaleDictionary(locale: string): Promise<Record<string, string>> {
  const cached = langCache.get(locale);
  if (cached) return cached;
  const response = await fetch(`/api/lang/${encodeURIComponent(locale)}.json`);
  if (!response.ok) {
    throw new Error(`Failed to load /api/lang/${locale}.json (${response.status})`);
  }
  const data = (await response.json()) as Record<string, string>;
  langCache.set(locale, data);
  return data;
}

const LocaleContext = createContext<LocaleContextValue | null>(null);

export interface LocaleProviderProps {
  locale?: SupportedLocale;
  onLocaleChange?: (locale: SupportedLocale) => void;
  initialDictionary?: Record<string, string>;
  autoFetch?: boolean;
  children: React.ReactNode;
}

export function LocaleProvider({
  locale: controlledLocale,
  onLocaleChange,
  initialDictionary,
  autoFetch = true,
  children,
}: LocaleProviderProps): React.ReactElement {
  const [internalLocale, setInternalLocale] = useState<SupportedLocale>(controlledLocale ?? 'zh_CN');
  const locale = controlledLocale ?? internalLocale;

  const [dictionary, setDictionary] = useState<Record<string, string>>(
    () => initialDictionary ?? langCache.get(locale) ?? {},
  );
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!autoFetch) return;
    let cancelled = false;
    setLoading(true);
    setError(null);
    fetchLocaleDictionary(locale)
      .then((dict) => {
        if (!cancelled) {
          setDictionary(dict);
          setLoading(false);
        }
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : String(err));
          setLoading(false);
        }
      });
    return () => {
      cancelled = true;
    };
  }, [locale, autoFetch]);

  const setLocale = useCallback(
    (next: SupportedLocale) => {
      if (controlledLocale === undefined) {
        setInternalLocale(next);
      }
      onLocaleChange?.(next);
    },
    [controlledLocale, onLocaleChange],
  );

  const translate = useCallback(
    (key: string, params?: readonly (string | number)[]): string => {
      const raw = dictionary[key];
      if (raw === undefined) return key;
      return formatLocalizationTemplate(raw, params);
    },
    [dictionary],
  );

  const hasKey = useCallback(
    (key: string): boolean => Object.prototype.hasOwnProperty.call(dictionary, key),
    [dictionary],
  );

  const formatDate = useCallback(
    (date: Date | number): string => {
      const d = typeof date === 'number' ? new Date(date) : date;
      const bcp47 = locale.replace('_', '-');
      try {
        return new Intl.DateTimeFormat(bcp47, {
          year: 'numeric',
          month: 'short',
          day: 'numeric',
        }).format(d);
      } catch {
        return d.toISOString().slice(0, 10);
      }
    },
    [locale],
  );

  const getHowLongAgoAsString = useCallback(
    (timestampMs: number): string => {
      const diffSec = Math.max(0, Math.floor((Date.now() - timestampMs) / 1000));
      if (diffSec < 60) return locale.startsWith('zh') ? '刚刚' : 'Just now';
      const mins = Math.floor(diffSec / 60);
      if (mins < 60) return locale.startsWith('zh') ? `${mins} 分钟前` : `${mins}m ago`;
      const hrs = Math.floor(mins / 60);
      if (hrs < 24) return locale.startsWith('zh') ? `${hrs} 小时前` : `${hrs}h ago`;
      const days = Math.floor(hrs / 24);
      return locale.startsWith('zh') ? `${days} 天前` : `${days}d ago`;
    },
    [locale],
  );

  const keyCount = useMemo(() => Object.keys(dictionary).length, [dictionary]);

  const value = useMemo<LocaleContextValue>(
    () => ({
      locale,
      setLocale,
      dictionary,
      keyCount,
      loading,
      error,
      translate,
      hasKey,
      formatDate,
      getHowLongAgoAsString,
    }),
    [
      locale,
      setLocale,
      dictionary,
      keyCount,
      loading,
      error,
      translate,
      hasKey,
      formatDate,
      getHowLongAgoAsString,
    ],
  );

  return React.createElement(LocaleContext.Provider, { value }, children);
}

export function useLocale(): LocaleContextValue {
  const ctx = useContext(LocaleContext);
  if (!ctx) {
    throw new Error('useLocale must be used within a <LocaleProvider> or <OreUIProvider>');
  }
  return ctx;
}

/**
 * Prefix-scoped translation hook matching Bedrock 1.26.71 `index.js` `om(prefix)`.
 */
export function useTranslation(prefix = ''): {
  readonly t: (key: string, params?: readonly (string | number)[]) => string;
  readonly f: {
    readonly formatDate: (date: Date | number) => string;
    readonly getHowLongAgoAsString: (timestampMs: number) => string;
  };
} {
  const { translate, formatDate, getHowLongAgoAsString } = useLocale();
  return useMemo(
    () => ({
      t: (key: string, params?: readonly (string | number)[]) => {
        const fullKey = prefix ? `${prefix}.${key}` : key;
        return translate(fullKey, params);
      },
      f: { formatDate, getHowLongAgoAsString },
    }),
    [prefix, translate, formatDate, getHowLongAgoAsString],
  );
}
