import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { createFacet, type Facet } from './facet';

/**
 * All 6 verified cubic-bezier easing functions extracted verbatim from
 * Bedrock 1.26.71 `/hbui/index-9694a7298a901e20d2f8.css`.
 */
export const ORE_EASINGS = {
  bounceOut: 'cubic-bezier(0.34,1.56,0.64,1)',
  springOvershoot: 'cubic-bezier(0.39,1.34,0.66,1.02)',
  expoOut: 'cubic-bezier(0.19,1,0.22,1)',
  cubicOut: 'cubic-bezier(0.215,0.61,0.355,1)',
  quartOut: 'cubic-bezier(0.25,1,0.5,1)',
  sineIn: 'cubic-bezier(0.11,0,0.5,0)',
  easeInOut: 'ease-in-out',
  easeOut: 'ease-out',
} as const;

/**
 * Verified Ore UI animation durations (ms) from Bedrock 1.26.71 CSS & JS bundles.
 */
export const ORE_DURATIONS = {
  floatingFocusMs: 80,
  switchSquishMs: 250,
  drawerSlideMs: 275,
  routeSlideMs: 275,
  modalFadeMs: 300,
  shakeMs: 300,
  tooltipPopMs: 200,
  hardcoreBorderMs: 600,
} as const;

export interface OreGradientDescriptor {
  readonly id: string;
  readonly name: string;
  readonly layer: 'menus' | 'gameplay' | 'editor';
  readonly css: string;
  readonly usage: string;
}

/**
 * All 13 verified Ore UI CSS gradients from Bedrock 1.26.71 bundles
 * (12 static CSS gradients across index/gameplay/editor CSS + 1 dynamic HSV saturation gradient in EditorColorPicker).
 */
export const ORE_GRADIENTS: readonly OreGradientDescriptor[] = [
  {
    id: 'lightSurfaceHighlight',
    name: 'Light Surface Sheen',
    layer: 'menus',
    css: 'linear-gradient(90deg, #f3f3f3, #ebebeb 95.45%)',
    usage: 'Shared Menus & Editor light control sheen',
  },
  {
    id: 'minecoinGoldShimmer',
    name: 'Minecoin Gold Shimmer',
    layer: 'menus',
    css: 'linear-gradient(90deg, #8a7500 0%, #8a7500 25%, #e5c317 0, #e5c317 40%, #ffe866 0, #ffe866 60%, #e5c317 0, #e5c317 75%, #8a7500 0, #8a7500)',
    usage: 'Marketplace Pass / Minecoin gold progress & shimmer bar',
  },
  {
    id: 'heroFadeLeftTight',
    name: 'Hero Fade Mask (10% -> 40%)',
    layer: 'menus',
    css: 'linear-gradient(90deg, rgba(0, 0, 0, 0) 10%, black 40%)',
    usage: 'Hero media card left edge fade',
  },
  {
    id: 'heroFadeLeftWide',
    name: 'Hero Fade Mask (36% -> 70%)',
    layer: 'menus',
    css: 'linear-gradient(90deg, rgba(0, 0, 0, 0) 36%, black 70%)',
    usage: 'Wide banner horizontal gradient mask',
  },
  {
    id: 'heroFadeLeftLate',
    name: 'Hero Fade Mask (60% -> 79%)',
    layer: 'menus',
    css: 'linear-gradient(90deg, rgba(0, 0, 0, 0) 60%, black 79%)',
    usage: 'Marketplace card right-aligned text contrast mask',
  },
  {
    id: 'hardcoreRedBar',
    name: 'Hardcore / Health Red Bar',
    layer: 'menus',
    css: 'linear-gradient(90deg, #bb1313 6%, #ff1313 0, #ff1313 95%, #bb1313 0)',
    usage: 'Segmented pixel-stepped red status/progress bar',
  },
  {
    id: 'neutralTrackBar',
    name: 'Neutral Stepped Track Bar',
    layer: 'menus',
    css: 'linear-gradient(90deg, #454545 6%, #5d5d5d 0, #5d5d5d 95%, #454545 0)',
    usage: 'Segmented pixel-stepped neutral background track',
  },
  {
    id: 'deathScreenVignette',
    name: 'Death Screen Crimson Vignette',
    layer: 'gameplay',
    css: 'radial-gradient(50% 50% at 50% 50%, rgba(0, 0, 0, 0.4) 0%, rgba(45, 4, 4, 0.8) 100%)',
    usage: 'Gameplay /gameplay/death fullscreen crimson vignette',
  },
  {
    id: 'gameplayTopFade',
    name: 'Gameplay Top Scrim',
    layer: 'gameplay',
    css: 'linear-gradient(180deg, rgba(0, 0, 0, 0.8) 4.49%, rgba(0, 0, 0, 0))',
    usage: 'Gameplay scroll container top edge shadow',
  },
  {
    id: 'gameplayBottomFade',
    name: 'Gameplay Bottom Scrim',
    layer: 'gameplay',
    css: 'linear-gradient(0deg, rgba(0, 0, 0, 0.8) 4.49%, rgba(0, 0, 0, 0))',
    usage: 'Gameplay scroll container bottom edge shadow',
  },
  {
    id: 'editorColorPickerValue',
    name: 'Editor ColorPicker Value Fade',
    layer: 'editor',
    css: 'linear-gradient(180deg, rgba(255, 255, 255, 0), black)',
    usage: 'EditorColorPicker 2D vertical black value gradient',
  },
  {
    id: 'editorGrayscaleRamp',
    name: 'Editor Alpha / Grayscale Ramp',
    layer: 'editor',
    css: 'linear-gradient(90deg, #000000, #ffffff)',
    usage: 'EditorColorPicker linear monochrome ramp',
  },
  {
    id: 'editorColorPickerSaturation',
    name: 'Editor ColorPicker Saturation Ramp',
    layer: 'editor',
    css: 'linear-gradient(to right, white, #3c8527)',
    usage: 'EditorColorPicker horizontal white-to-hue saturation gradient',
  },
] as const;

export function buildEditorSaturationGradient(hueHex: string): string {
  return `linear-gradient(to right, white, ${hueHex})`;
}

/**
 * Exact verified keyframes from Bedrock 1.26.71 `/hbui/index-9694a7298a901e20d2f8.css`.
 */
export const ORE_ANIMATION_KEYFRAMES_CSS = `
@keyframes ore-shake {
  0% { transform: translate(0rem); }
  25% { transform: translate(0.4rem); }
  75% { transform: translate(-0.4rem); }
  to { transform: translate(0rem); }
}

@keyframes ore-slide-in-right {
  0% { transform: translateX(100%); }
  to { transform: translateX(0%); }
}

@keyframes ore-slide-out-left {
  0% { transform: translateX(0%); }
  to { transform: translateX(-100%); }
}

@keyframes ore-slide-in-left {
  0% { transform: translateX(-100%); }
  to { transform: translateX(0%); }
}

@keyframes ore-slide-out-right {
  0% { transform: translateX(0%); }
  to { transform: translateX(100%); }
}

@keyframes ore-switch-squish-right {
  0% { left: 0rem; }
  25% { left: 0.6rem; width: 4rem; }
  50% { left: 2.8rem; width: 3.2rem; }
  75% { left: 2.6rem; }
  to { left: 2.8rem; }
}

@keyframes ore-switch-squish-left {
  0% { right: 0rem; }
  25% { right: 0.6rem; width: 4rem; }
  50% { right: 2.8rem; width: 3.2rem; }
  75% { right: 2.6rem; }
  to { right: 2.8rem; }
}

@keyframes ore-shimmer {
  0% { background-position: 0% 0; }
  to { background-position: 100% 0; }
}

@keyframes ore-bounce-jump {
  0% { transform: translateY(0); }
  6% { transform: translateY(-20%); }
  8% { transform: translateY(10%); }
  12% { transform: translateY(-5%); }
  16%, to { transform: translateY(0); }
}

@keyframes ore-bob-up {
  50% { transform: translateY(-0.6rem); }
  to { transform: translate(0rem); }
}

@keyframes ore-fade-in {
  0% { opacity: 0; }
  to { opacity: 1; }
}

@keyframes ore-fade-out {
  0% { opacity: 1; }
  to { opacity: 0; }
}

@keyframes ore-hardcore-border-pulse {
  0%, 49% { border-color: #eb572b; }
  50%, 74% { border-color: #c3290e; }
  75%, 99% { border-color: #600707; }
  to { border-color: #1e1e1f; }
}

@keyframes ore-main-menu-drop-in {
  0% { transform: translateY(-7.5vh); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

@keyframes ore-tooltip-pop-in {
  0% { opacity: 0; transform: translateX(-50%) scale(0.7); }
  to { opacity: 1; transform: translateX(-50%) scale(1); }
}

@keyframes ore-splash-pulse {
  0%, 20%, 40%, 60%, 80%, to { transform: scale(1); }
  10% { transform: scale(1.04); }
  30%, 50%, 70%, 90% { transform: scale(1.03); }
}
`;

export const ORE_ANIMATION_STYLE_ID = 'ore-ui-keyframes-style';

export function ensureOreAnimationKeyframes(): HTMLStyleElement | null {
  if (typeof document === 'undefined') return null;
  let el = document.getElementById(ORE_ANIMATION_STYLE_ID) as HTMLStyleElement | null;
  if (!el) {
    el = document.createElement('style');
    el.id = ORE_ANIMATION_STYLE_ID;
    el.textContent = ORE_ANIMATION_KEYFRAMES_CSS;
    document.head.appendChild(el);
  }
  return el;
}

export const ORE_TRANSITION_PRESETS = {
  floatingFocus: `left ${ORE_DURATIONS.floatingFocusMs}ms ease-in-out, top ${ORE_DURATIONS.floatingFocusMs}ms ease-in-out, width ${ORE_DURATIONS.floatingFocusMs}ms ease-in-out, height ${ORE_DURATIONS.floatingFocusMs}ms ease-in-out`,
  drawerSlide: `transform ${ORE_DURATIONS.drawerSlideMs}ms ease-in-out`,
  drawerBackdrop: `opacity ${ORE_DURATIONS.drawerSlideMs}ms ease-out`,
  bounceSpring: `transform ${ORE_DURATIONS.switchSquishMs}ms ${ORE_EASINGS.bounceOut}`,
  overshootSpring: `transform ${ORE_DURATIONS.switchSquishMs}ms ${ORE_EASINGS.springOvershoot}`,
} as const;

/* ==================== AnimationProvider (core.animation.screenAnimationEnabled) ==================== */

export interface AnimationContextValue {
  readonly screenAnimationEnabled: boolean;
  readonly screenAnimationEnabledFacet: Facet<boolean>;
  readonly setScreenAnimationEnabled: (enabled: boolean) => void;
  /** Returns `durationMs` if animations are enabled, else `0`. */
  readonly effectiveDuration: (durationMs: number) => number;
  /** Returns CSS animation shorthand or `'none'` when disabled. */
  readonly animationOrNone: (shorthand: string) => string;
  /** Returns CSS transition shorthand or `'none'` when disabled. */
  readonly transitionOrNone: (shorthand: string) => string;
}

const AnimationContext = createContext<AnimationContextValue | null>(null);

export interface AnimationProviderProps {
  screenAnimationEnabled?: boolean;
  onScreenAnimationEnabledChange?: (enabled: boolean) => void;
  children: React.ReactNode;
}

export function AnimationProvider({
  screenAnimationEnabled: controlled,
  onScreenAnimationEnabledChange,
  children,
}: AnimationProviderProps): React.ReactElement {
  const [internal, setInternal] = useState<boolean>(controlled ?? true);
  const enabled = controlled ?? internal;

  useEffect(() => {
    ensureOreAnimationKeyframes();
  }, []);

  useEffect(() => {
    if (typeof document !== 'undefined') {
      document.documentElement.setAttribute('data-ore-animations', enabled ? 'on' : 'off');
    }
  }, [enabled]);

  const screenAnimationEnabledFacet = useMemo(
    () => createFacet<boolean>({ initialValue: enabled }),
    [],
  );

  useEffect(() => {
    screenAnimationEnabledFacet.set(enabled);
  }, [screenAnimationEnabledFacet, enabled]);

  const setScreenAnimationEnabled = useCallback(
    (next: boolean) => {
      if (controlled === undefined) {
        setInternal(next);
      }
      onScreenAnimationEnabledChange?.(next);
    },
    [controlled, onScreenAnimationEnabledChange],
  );

  const effectiveDuration = useCallback(
    (durationMs: number) => (enabled ? durationMs : 0),
    [enabled],
  );

  const animationOrNone = useCallback(
    (shorthand: string) => (enabled ? shorthand : 'none'),
    [enabled],
  );

  const transitionOrNone = useCallback(
    (shorthand: string) => (enabled ? shorthand : 'none'),
    [enabled],
  );

  const value = useMemo<AnimationContextValue>(
    () => ({
      screenAnimationEnabled: enabled,
      screenAnimationEnabledFacet,
      setScreenAnimationEnabled,
      effectiveDuration,
      animationOrNone,
      transitionOrNone,
    }),
    [
      enabled,
      screenAnimationEnabledFacet,
      setScreenAnimationEnabled,
      effectiveDuration,
      animationOrNone,
      transitionOrNone,
    ],
  );

  return React.createElement(AnimationContext.Provider, { value }, children);
}

export function useAnimation(): AnimationContextValue {
  const ctx = useContext(AnimationContext);
  if (!ctx) {
    throw new Error('useAnimation must be used within an <AnimationProvider> or <OreUIProvider>');
  }
  return ctx;
}

export function useOptionalAnimation(): AnimationContextValue | null {
  return useContext(AnimationContext);
}
