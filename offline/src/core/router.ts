import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { ORE_DURATIONS, ORE_EASINGS, useOptionalAnimation } from './animations';
import { createFacet, type Facet } from './facet';

export type OreRouterAction = 'PUSH' | 'POP' | 'REPLACE';

export type OreRouteTransitionType =
  | 'RouteSlideTransition'
  | 'MainMenuRouteTransition'
  | 'RouteInstantTransition'
  | 'RouteNoTransition';

/**
 * Matches Bedrock 1.26.71 `core.RouterLocation`.
 */
export interface OreRouterLocation {
  readonly pathname: string;
  readonly search: string;
  readonly hash: string;
  readonly state?: unknown;
  readonly key: string;
}

/**
 * Matches Bedrock 1.26.71 `core.RouterState`.
 */
export interface OreRouterState {
  readonly length: number;
  readonly action: OreRouterAction;
  readonly location: OreRouterLocation;
  readonly history: readonly OreRouterLocation[];
  readonly index: number;
}

export interface OreOverlayEntry {
  readonly id: string;
  readonly kind: 'modal' | 'drawer';
  readonly title?: string;
  readonly payload?: unknown;
  readonly openedAt: number;
}

/**
 * Verified C++ Bedrock 1.26.71 route rewriters from docs/inventory/screens_t2.json:
 * - sub_142058a30: `/settings` -> `/oreui-settings`
 * - sub_142926c60: `/main-menu` -> `/legacy-main-menu`
 */
export const CPP_ROUTE_REWRITERS: Readonly<Record<string, string>> = {
  '/settings': '/oreui-settings',
  '/main-menu': '/legacy-main-menu',
};

let locationKeyCounter = 1;

export function parseRouteTarget(
  target: string,
  state?: unknown,
  applyCppRewriters = false,
): OreRouterLocation {
  let raw = target.trim() || '/';
  if (!raw.startsWith('/')) raw = '/' + raw;

  let hash = '';
  const hashIdx = raw.indexOf('#');
  if (hashIdx >= 0) {
    hash = raw.slice(hashIdx);
    raw = raw.slice(0, hashIdx);
  }

  let search = '';
  const queryIdx = raw.indexOf('?');
  if (queryIdx >= 0) {
    search = raw.slice(queryIdx);
    raw = raw.slice(0, queryIdx);
  }

  let pathname = raw || '/';
  if (applyCppRewriters && pathname in CPP_ROUTE_REWRITERS) {
    pathname = CPP_ROUTE_REWRITERS[pathname];
  }

  return {
    pathname,
    search,
    hash,
    state,
    key: `loc_${locationKeyCounter++}`,
  };
}

export function formatLocationPath(loc: OreRouterLocation): string {
  return `${loc.pathname}${loc.search}${loc.hash}`;
}

export interface OreRouterContextValue {
  readonly state: OreRouterState;
  readonly stateFacet: Facet<OreRouterState>;
  readonly location: OreRouterLocation;
  readonly action: OreRouterAction;
  readonly history: readonly OreRouterLocation[];
  readonly length: number;
  readonly canGoBack: boolean;
  readonly canGoForward: boolean;
  readonly push: (to: string, state?: unknown) => void;
  readonly replace: (to: string, state?: unknown) => void;
  readonly back: () => void;
  readonly go: (delta: number) => void;
  readonly overlays: readonly OreOverlayEntry[];
  readonly openOverlay: (entry: Omit<OreOverlayEntry, 'openedAt'>) => void;
  readonly closeOverlay: (id: string) => void;
  readonly closeTopOverlay: () => void;
  readonly clearOverlays: () => void;
}

const OreRouterContext = createContext<OreRouterContextValue | null>(null);

export interface OreRouterProviderProps {
  initialRoute?: string;
  applyCppRewriters?: boolean;
  onRouteChange?: (state: OreRouterState) => void;
  children: React.ReactNode;
}

export function OreRouterProvider({
  initialRoute = '/main-menu',
  applyCppRewriters = false,
  onRouteChange,
  children,
}: OreRouterProviderProps): React.ReactElement {
  const [routerState, setRouterState] = useState<OreRouterState>(() => {
    const first = parseRouteTarget(initialRoute, undefined, applyCppRewriters);
    return {
      length: 1,
      action: 'POP',
      location: first,
      history: [first],
      index: 0,
    };
  });

  const [overlays, setOverlays] = useState<OreOverlayEntry[]>([]);

  const stateFacet = useMemo(() => createFacet<OreRouterState>({ initialValue: routerState }), []);

  useEffect(() => {
    stateFacet.set(routerState);
    onRouteChange?.(routerState);
  }, [routerState, stateFacet, onRouteChange]);

  const push = useCallback(
    (to: string, state?: unknown) => {
      const loc = parseRouteTarget(to, state, applyCppRewriters);
      setRouterState((prev) => {
        const sliced = prev.history.slice(0, prev.index + 1);
        const nextHistory = [...sliced, loc];
        return {
          length: nextHistory.length,
          action: 'PUSH',
          location: loc,
          history: nextHistory,
          index: nextHistory.length - 1,
        };
      });
    },
    [applyCppRewriters],
  );

  const replace = useCallback(
    (to: string, state?: unknown) => {
      const loc = parseRouteTarget(to, state, applyCppRewriters);
      setRouterState((prev) => {
        const nextHistory = [...prev.history];
        nextHistory[prev.index] = loc;
        return {
          length: nextHistory.length,
          action: 'REPLACE',
          location: loc,
          history: nextHistory,
          index: prev.index,
        };
      });
    },
    [applyCppRewriters],
  );

  const go = useCallback((delta: number) => {
    if (delta === 0) return;
    setRouterState((prev) => {
      const targetIndex = Math.max(0, Math.min(prev.history.length - 1, prev.index + delta));
      if (targetIndex === prev.index) return prev;
      return {
        length: prev.history.length,
        action: 'POP',
        location: prev.history[targetIndex],
        history: prev.history,
        index: targetIndex,
      };
    });
  }, []);

  const back = useCallback(() => {
    go(-1);
  }, [go]);

  const openOverlay = useCallback((entry: Omit<OreOverlayEntry, 'openedAt'>) => {
    setOverlays((prev) => {
      const withoutDup = prev.filter((item) => item.id !== entry.id);
      return [...withoutDup, { ...entry, openedAt: Date.now() }];
    });
  }, []);

  const closeOverlay = useCallback((id: string) => {
    setOverlays((prev) => prev.filter((item) => item.id !== id));
  }, []);

  const closeTopOverlay = useCallback(() => {
    setOverlays((prev) => (prev.length > 0 ? prev.slice(0, -1) : prev));
  }, []);

  const clearOverlays = useCallback(() => {
    setOverlays([]);
  }, []);

  const value = useMemo<OreRouterContextValue>(
    () => ({
      state: routerState,
      stateFacet,
      location: routerState.location,
      action: routerState.action,
      history: routerState.history,
      length: routerState.length,
      canGoBack: routerState.index > 0,
      canGoForward: routerState.index < routerState.history.length - 1,
      push,
      replace,
      back,
      go,
      overlays,
      openOverlay,
      closeOverlay,
      closeTopOverlay,
      clearOverlays,
    }),
    [
      routerState,
      stateFacet,
      push,
      replace,
      back,
      go,
      overlays,
      openOverlay,
      closeOverlay,
      closeTopOverlay,
      clearOverlays,
    ],
  );

  return React.createElement(OreRouterContext.Provider, { value }, children);
}

export function useOreRouter(): OreRouterContextValue {
  const ctx = useContext(OreRouterContext);
  if (!ctx) {
    throw new Error('useOreRouter must be used within an <OreRouterProvider> or <OreUIProvider>');
  }
  return ctx;
}

export interface OreRouteTransitionProps {
  readonly transition: OreRouteTransitionType;
  readonly action?: OreRouterAction;
  readonly routeKey: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children: React.ReactNode;
}

/**
 * Renders route content with one of Bedrock 1.26.71's 4 verified route transitions:
 * - `RouteSlideTransition`: horizontal slide matching PUSH (from right) / POP (from left)
 * - `MainMenuRouteTransition`: vertical drop-in (`-7.5vh -> 0`) + fade
 * - `RouteInstantTransition`: immediate crossfade / cut
 * - `RouteNoTransition`: zero animation
 */
export function OreRouteTransitionView({
  transition,
  action = 'PUSH',
  routeKey,
  className,
  style,
  children,
}: OreRouteTransitionProps): React.ReactElement {
  const anim = useOptionalAnimation();
  const enabled = anim ? anim.screenAnimationEnabled : true;

  let animationCss = 'none';
  if (enabled) {
    if (transition === 'RouteSlideTransition') {
      const kf = action === 'POP' ? 'ore-slide-in-left' : 'ore-slide-in-right';
      animationCss = `${kf} ${ORE_DURATIONS.routeSlideMs}ms ${ORE_EASINGS.expoOut} both`;
    } else if (transition === 'MainMenuRouteTransition') {
      animationCss = `ore-main-menu-drop-in ${ORE_DURATIONS.modalFadeMs}ms ${ORE_EASINGS.cubicOut} both`;
    } else if (transition === 'RouteInstantTransition') {
      animationCss = `ore-fade-in 120ms ease-out both`;
    }
  }

  return React.createElement(
    'div',
    {
      key: routeKey,
      className,
      'data-ore-transition': transition,
      style: {
        width: '100%',
        height: '100%',
        animation: animationCss,
        ...style,
      },
    },
    children,
  );
}

export function RouteSlideTransition(
  props: Omit<OreRouteTransitionProps, 'transition'>,
): React.ReactElement {
  return React.createElement(OreRouteTransitionView, {
    ...props,
    transition: 'RouteSlideTransition',
  });
}

export function MainMenuRouteTransition(
  props: Omit<OreRouteTransitionProps, 'transition'>,
): React.ReactElement {
  return React.createElement(OreRouteTransitionView, {
    ...props,
    transition: 'MainMenuRouteTransition',
  });
}

export function RouteInstantTransition(
  props: Omit<OreRouteTransitionProps, 'transition'>,
): React.ReactElement {
  return React.createElement(OreRouteTransitionView, {
    ...props,
    transition: 'RouteInstantTransition',
  });
}

export function RouteNoTransition(
  props: Omit<OreRouteTransitionProps, 'transition'>,
): React.ReactElement {
  return React.createElement(OreRouteTransitionView, {
    ...props,
    transition: 'RouteNoTransition',
  });
}
