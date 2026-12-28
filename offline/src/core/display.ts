import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { createFacet, type Facet } from './facet';

export type StandardGuiScale = 1 | 2 | 3 | 4;

/**
 * Matches Bedrock 1.26.71 `core.device.display` facet model.
 */
export interface DisplayMetrics {
  readonly displayWidth: number;
  readonly displayHeight: number;
  readonly pixelsPerMillimeter: number;
  readonly guiScaleBase: number;
  readonly guiScaleModifier: number;
  readonly guiAccessibilityScaling: boolean;
}

/**
 * Matches Bedrock 1.26.71 `core.safeZone` facet model.
 */
export interface SafeZoneConfig {
  readonly safeAreaX: number; // clamped to [0.9, 1.0]
  readonly safeAreaY: number; // clamped to [0.9, 1.0]
  readonly screenPositionX: number; // clamped to [-0.1, 0.1]
  readonly screenPositionY: number; // clamped to [-0.1, 0.1]
}

export interface SafeAreaInsets {
  readonly marginTop: number;
  readonly marginBottom: number;
  readonly marginLeft: number;
  readonly marginRight: number;
}

export interface DisplayCssVars {
  readonly baseFontSizePx: number;
  readonly base1ScalePx: number;
  readonly base1ScaleNegPx: number;
  readonly minBorderWidthPx: number;
  readonly cssProperties: Readonly<Record<string, string>>;
}

export const ORE_LOGICAL_PX_PER_REM = 5;
export const ORE_REM_PER_LOGICAL_PX = 0.2;

export function clamp(value: number, min: number, max: number): number {
  return Math.min(Math.max(value, min), max);
}

/**
 * Exact Bedrock 1.26.71 GUI Scale CSS variable formula (index.js stmt 265 `as`):
 * - `html.style.fontSize = 5 * guiScale px` (so `1rem = 5 * guiScale px`, `0.2rem = 1 logical px`)
 * - `--baseFontSize = 5 * guiScale px`
 * - `--base1Scale = max(floor(guiScale / 2), 0.5) px`
 * - `--base1ScaleNeg = -base1Scale px`
 * - `--minBorderWidth = max(base1Scale, 1) px`
 */
export function computeDisplayCssVars(guiScale: number): DisplayCssVars {
  const safeScale = Number.isFinite(guiScale) && guiScale > 0 ? guiScale : 2;
  const baseFontSizePx = ORE_LOGICAL_PX_PER_REM * safeScale;
  const base1ScalePx = Math.max(Math.floor(safeScale / 2), 0.5);
  const base1ScaleNegPx = -base1ScalePx;
  const minBorderWidthPx = Math.max(base1ScalePx, 1);

  return {
    baseFontSizePx,
    base1ScalePx,
    base1ScaleNegPx,
    minBorderWidthPx,
    cssProperties: {
      '--baseFontSize': `${baseFontSizePx}px`,
      '--base1Scale': `${base1ScalePx}px`,
      '--base1ScaleNeg': `${base1ScaleNegPx}px`,
      '--minBorderWidth': `${minBorderWidthPx}px`,
    },
  };
}

/**
 * Exact Bedrock 1.26.71 SafeArea inset formula (index.js `Uc`).
 */
export function computeSafeAreaInsets(
  safeZone: SafeZoneConfig,
  viewportWidth: number,
  viewportHeight: number,
): SafeAreaInsets {
  const rx = clamp(safeZone.safeAreaX, 0.9, 1);
  const ry = clamp(safeZone.safeAreaY, 0.9, 1);
  const px = clamp(safeZone.screenPositionX, -0.1, 0.1);
  const py = clamp(safeZone.screenPositionY, -0.1, 0.1);

  return {
    marginTop: Math.round(((1 - ry + py) / 2) * viewportHeight),
    marginBottom: Math.round(((1 - ry - py) / 2) * viewportHeight),
    marginLeft: Math.round(((1 - rx + px) / 2) * viewportWidth),
    marginRight: Math.round(((1 - rx - px) / 2) * viewportWidth),
  };
}

/** Converts Ore UI logical pixels (1 logical px = 0.2rem) to CSS rem string. */
export function logicalPxToRem(logicalPx: number): string {
  if (logicalPx === 0) return '0';
  const rem = Number((logicalPx * ORE_REM_PER_LOGICAL_PX).toFixed(4));
  return `${rem}rem`;
}

/** Converts CSS rem value to physical screen pixels at the active guiScale. */
export function remToPhysicalPx(rem: number, guiScale: number): number {
  return rem * ORE_LOGICAL_PX_PER_REM * guiScale;
}

/** Converts logical UI pixels directly to physical screen pixels. */
export function logicalPxToPhysicalPx(logicalPx: number, guiScale: number): number {
  return logicalPx * guiScale;
}

/** Snaps any pixel measurement onto the nearest integer device pixel boundary. */
export function roundToPixelGrid(px: number, devicePixelRatio = 1): number {
  const dpr = devicePixelRatio > 0 ? devicePixelRatio : 1;
  return Math.round(px * dpr) / dpr;
}

/** Snaps a logical coordinate onto an integer physical pixel step at the active guiScale. */
export function snapLogicalToPixelGrid(logicalPx: number, guiScale: number): number {
  const physical = Math.round(logicalPx * guiScale);
  return physical / guiScale;
}

/**
 * Applies Bedrock's exact root fontSize and body CSS custom properties.
 */
export function applyDisplayVarsToDocument(guiScale: number): DisplayCssVars {
  const vars = computeDisplayCssVars(guiScale);
  if (typeof document !== 'undefined') {
    const html = document.documentElement;
    const body = document.body;
    if (html) {
      html.style.fontSize = `${vars.baseFontSizePx}px`;
    }
    if (body) {
      for (const [k, v] of Object.entries(vars.cssProperties)) {
        body.style.setProperty(k, v);
      }
    }
  }
  return vars;
}

export interface DisplayContextValue {
  readonly guiScale: number;
  readonly guiScaleFacet: Facet<number>;
  readonly setGuiScale: (scale: number) => void;
  readonly display: DisplayMetrics;
  readonly displayFacet: Facet<DisplayMetrics>;
  readonly cssVars: DisplayCssVars;
  readonly safeZone: SafeZoneConfig;
  readonly setSafeZone: (next: Partial<SafeZoneConfig>) => void;
  readonly safeArea: SafeAreaInsets;
}

const DEFAULT_SAFE_ZONE: SafeZoneConfig = {
  safeAreaX: 1,
  safeAreaY: 1,
  screenPositionX: 0,
  screenPositionY: 0,
};

const DisplayContext = createContext<DisplayContextValue | null>(null);

export interface DisplayProviderProps {
  guiScale?: number;
  onGuiScaleChange?: (scale: number) => void;
  safeZone?: Partial<SafeZoneConfig>;
  applyToDocument?: boolean;
  children: React.ReactNode;
}

export function DisplayProvider({
  guiScale: controlledGuiScale,
  onGuiScaleChange,
  safeZone: initialSafeZone,
  applyToDocument = true,
  children,
}: DisplayProviderProps): React.ReactElement {
  const [internalGuiScale, setInternalGuiScale] = useState<number>(controlledGuiScale ?? 2);
  const guiScale = controlledGuiScale ?? internalGuiScale;

  const [safeZone, setSafeZoneState] = useState<SafeZoneConfig>({
    ...DEFAULT_SAFE_ZONE,
    ...initialSafeZone,
  });

  const [viewport, setViewport] = useState<{ width: number; height: number }>(() => ({
    width: typeof window !== 'undefined' ? window.innerWidth : 1280,
    height: typeof window !== 'undefined' ? window.innerHeight : 720,
  }));

  useEffect(() => {
    if (typeof window === 'undefined') return;
    const onResize = (): void => {
      setViewport({ width: window.innerWidth, height: window.innerHeight });
    };
    window.addEventListener('resize', onResize);
    return () => window.removeEventListener('resize', onResize);
  }, []);

  const cssVars = useMemo(() => computeDisplayCssVars(guiScale), [guiScale]);

  useEffect(() => {
    if (applyToDocument) {
      applyDisplayVarsToDocument(guiScale);
    }
  }, [applyToDocument, guiScale]);

  const guiScaleFacet = useMemo(() => createFacet<number>({ initialValue: guiScale }), []);
  useEffect(() => {
    guiScaleFacet.set(guiScale);
  }, [guiScaleFacet, guiScale]);

  const display: DisplayMetrics = useMemo(
    () => ({
      displayWidth: viewport.width,
      displayHeight: viewport.height,
      pixelsPerMillimeter: 3.78,
      guiScaleBase: guiScale,
      guiScaleModifier: 0,
      guiAccessibilityScaling: false,
    }),
    [viewport.width, viewport.height, guiScale],
  );

  const displayFacet = useMemo(() => createFacet<DisplayMetrics>({ initialValue: display }), []);
  useEffect(() => {
    displayFacet.set(display);
  }, [displayFacet, display]);

  const safeArea = useMemo(
    () => computeSafeAreaInsets(safeZone, viewport.width, viewport.height),
    [safeZone, viewport.width, viewport.height],
  );

  const setGuiScale = useCallback(
    (scale: number) => {
      const clamped = clamp(scale, 1, 6);
      if (controlledGuiScale === undefined) {
        setInternalGuiScale(clamped);
      }
      onGuiScaleChange?.(clamped);
    },
    [controlledGuiScale, onGuiScaleChange],
  );

  const setSafeZone = useCallback((patch: Partial<SafeZoneConfig>) => {
    setSafeZoneState((prev) => ({ ...prev, ...patch }));
  }, []);

  const value = useMemo<DisplayContextValue>(
    () => ({
      guiScale,
      guiScaleFacet,
      setGuiScale,
      display,
      displayFacet,
      cssVars,
      safeZone,
      setSafeZone,
      safeArea,
    }),
    [
      guiScale,
      guiScaleFacet,
      setGuiScale,
      display,
      displayFacet,
      cssVars,
      safeZone,
      setSafeZone,
      safeArea,
    ],
  );

  return React.createElement(DisplayContext.Provider, { value }, children);
}

export function useDisplay(): DisplayContextValue {
  const ctx = useContext(DisplayContext);
  if (!ctx) {
    throw new Error('useDisplay must be used within a <DisplayProvider> or <OreUIProvider>');
  }
  return ctx;
}

export function useGuiScale(): number {
  return useDisplay().guiScale;
}

export function useSafeArea(): SafeAreaInsets {
  return useDisplay().safeArea;
}

export interface SafeAreaContainerProps {
  className?: string;
  style?: React.CSSProperties;
  children: React.ReactNode;
}

export function SafeAreaContainer({
  className,
  style,
  children,
}: SafeAreaContainerProps): React.ReactElement {
  const safeArea = useSafeArea();
  return React.createElement(
    'div',
    {
      className,
      style: {
        boxSizing: 'border-box',
        paddingTop: safeArea.marginTop,
        paddingBottom: safeArea.marginBottom,
        paddingLeft: safeArea.marginLeft,
        paddingRight: safeArea.marginRight,
        width: '100%',
        height: '100%',
        ...style,
      },
    },
    children,
  );
}
