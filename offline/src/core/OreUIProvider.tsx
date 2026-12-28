import React, { useEffect, useMemo } from 'react';
import { AnimationProvider, useAnimation } from './animations';
import { CommandProvider, CommandRegistry, useCommandRegistry } from './commands';
import { DisplayProvider, useDisplay, type SafeZoneConfig } from './display';
import { FacetProvider, FacetRegistry, useFacetRegistry } from './facet';
import {
  FloatingFocusOverlay,
  InputMethod,
  InputProvider,
  useInput,
} from './input';
import { LocaleProvider, useLocale, type SupportedLocale } from './locale';
import { QueryProvider, QueryRegistry } from './query';
import {
  OreRouterProvider,
  useOreRouter,
  type OreRouterState,
} from './router';
import { OreSoundProvider, useSound } from './sound';
import {
  OreThemeProvider,
  type BuiltinSemanticCollectionId,
  type EditorThemeId,
  type GameplayThemeScopeClass,
} from './theme';

export interface OreUIProviderProps {
  /** Initial or controlled GUI scale (1..4). Defaults to 2 (1rem = 10px, 0.2rem = 2px). */
  readonly guiScale?: number;
  readonly onGuiScaleChange?: (scale: number) => void;
  readonly applyDisplayToDocument?: boolean;
  readonly safeZone?: Partial<SafeZoneConfig>;

  /** Locale code served by /api/lang/<locale>.json (e.g. 'zh_CN', 'en_US'). */
  readonly locale?: SupportedLocale;
  readonly onLocaleChange?: (locale: SupportedLocale) => void;
  readonly autoFetchLocale?: boolean;

  /** InputMethod enum (Mouse=2 default). */
  readonly inputMethod?: InputMethod;
  readonly onInputMethodChange?: (method: InputMethod) => void;
  readonly showFloatingFocusOverlay?: boolean;

  /** Global animation gate matching core.animation.screenAnimationEnabled. */
  readonly screenAnimationEnabled?: boolean;
  readonly onScreenAnimationEnabledChange?: (enabled: boolean) => void;

  /** Initial router path & optional C++ rewriters. */
  readonly initialRoute?: string;
  readonly applyCppRewriters?: boolean;
  readonly onRouteChange?: (state: OreRouterState) => void;

  /** Three-layer theme defaults. */
  readonly initialSemanticCollectionId?: BuiltinSemanticCollectionId | string;
  readonly initialEditorThemeId?: EditorThemeId;
  readonly initialGameplayScope?: GameplayThemeScopeClass;
  readonly loadOfficialStylesheets?: boolean;
  readonly injectAllBuiltinSemanticCollections?: boolean;

  /** Sound synth toggle. */
  readonly soundSynthEnabled?: boolean;

  /** Optional externally owned registries. */
  readonly facetRegistry?: FacetRegistry;
  readonly queryRegistry?: QueryRegistry;
  readonly commandRegistry?: CommandRegistry;
  readonly mirrorCommandsToWindow?: boolean;

  readonly children: React.ReactNode;
}

/**
 * Internal bridge keeping Bedrock's `core.*` Facets & `soundCommandGroup` synchronized
 * with the live React provider states.
 */
function CoreRuntimeSynchronizer({
  showFloatingFocusOverlay,
  children,
}: {
  readonly showFloatingFocusOverlay: boolean;
  readonly children: React.ReactNode;
}): React.ReactElement {
  const facetRegistry = useFacetRegistry();
  const commandRegistry = useCommandRegistry();
  const { display, safeZone } = useDisplay();
  const { screenAnimationEnabled } = useAnimation();
  const { locale } = useLocale();
  const {
    lastInputMethod,
    pointerInputMethod,
    focusInputMethod,
  } = useInput();
  const { state: routerState } = useOreRouter();
  const { play, fadeOut, isPlaying } = useSound();

  useEffect(() => {
    facetRegistry.set('core.device.display', display);
  }, [facetRegistry, display]);

  useEffect(() => {
    facetRegistry.set('core.safeZone', safeZone);
  }, [facetRegistry, safeZone]);

  useEffect(() => {
    facetRegistry.set('core.animation', { screenAnimationEnabled });
  }, [facetRegistry, screenAnimationEnabled]);

  useEffect(() => {
    facetRegistry.set('core.locale', { locale });
  }, [facetRegistry, locale]);

  useEffect(() => {
    facetRegistry.set('core.input', {
      swapABButton: false,
      swapXYButton: false,
      lastInputMethod,
      pointerInputMethod,
      focusInputMethod,
      supportedInputMethods: [
        InputMethod.Gamepad,
        InputMethod.Touch,
        InputMethod.Mouse,
        InputMethod.Keyboard,
        InputMethod.GamepadAndMouse,
      ],
      enableControllerHints: true,
      keyboardType: 0,
      interactionModelLocked: false,
    });
  }, [facetRegistry, lastInputMethod, pointerInputMethod, focusInputMethod]);

  useEffect(() => {
    facetRegistry.set('core.RouterState', routerState);
  }, [facetRegistry, routerState]);

  useEffect(() => {
    commandRegistry.registerGroup('soundCommandGroup', {
      play: (soundId: unknown, volume = 1, pitch = 1) =>
        play(String(soundId), {
          volume: Number(volume) || 1,
          pitch: Number(pitch) || 1,
        }).instanceId,
      fadeOut: (instanceId: unknown, durationMs = 0) =>
        fadeOut(Number(instanceId), Number(durationMs) || 0),
      isPlaying: (instanceId: unknown) => isPlaying(Number(instanceId)),
    });
  }, [commandRegistry, play, fadeOut, isPlaying]);

  return React.createElement(
    React.Fragment,
    null,
    children,
    showFloatingFocusOverlay ? React.createElement(FloatingFocusOverlay, null) : null,
  );
}

/**
 * Unified root provider for the standalone Bedrock 1.26.71 Ore UI Framework.
 * Composes Display, Animation, Sound, Facet, Query, Command, Theme, Locale, Input, and Router.
 */
export function OreUIProvider({
  guiScale = 2,
  onGuiScaleChange,
  applyDisplayToDocument = true,
  safeZone,
  locale = 'zh_CN',
  onLocaleChange,
  autoFetchLocale = true,
  inputMethod = InputMethod.Mouse,
  onInputMethodChange,
  showFloatingFocusOverlay = true,
  screenAnimationEnabled = true,
  onScreenAnimationEnabledChange,
  initialRoute = '/main-menu',
  applyCppRewriters = false,
  onRouteChange,
  initialSemanticCollectionId = 'vanilla',
  initialEditorThemeId = 'minecraft:editor:theme:dark',
  initialGameplayScope = 'gameplay',
  loadOfficialStylesheets = true,
  injectAllBuiltinSemanticCollections = true,
  soundSynthEnabled = true,
  facetRegistry: externalFacetRegistry,
  queryRegistry: externalQueryRegistry,
  commandRegistry: externalCommandRegistry,
  mirrorCommandsToWindow = false,
  children,
}: OreUIProviderProps): React.ReactElement {
  const facetRegistry = useMemo(
    () => externalFacetRegistry ?? new FacetRegistry(),
    [externalFacetRegistry],
  );
  const queryRegistry = useMemo(
    () => externalQueryRegistry ?? new QueryRegistry(),
    [externalQueryRegistry],
  );
  const commandRegistry = useMemo(
    () => externalCommandRegistry ?? new CommandRegistry({ mirrorToWindow: mirrorCommandsToWindow }),
    [externalCommandRegistry, mirrorCommandsToWindow],
  );

  return (
    <DisplayProvider
      guiScale={guiScale}
      onGuiScaleChange={onGuiScaleChange}
      safeZone={safeZone}
      applyToDocument={applyDisplayToDocument}
    >
      <AnimationProvider
        screenAnimationEnabled={screenAnimationEnabled}
        onScreenAnimationEnabledChange={onScreenAnimationEnabledChange}
      >
        <OreSoundProvider synthEnabled={soundSynthEnabled}>
          <FacetProvider registry={facetRegistry}>
            <QueryProvider registry={queryRegistry}>
              <CommandProvider
                registry={commandRegistry}
                mirrorToWindow={mirrorCommandsToWindow}
              >
                <OreThemeProvider
                  initialCollectionId={initialSemanticCollectionId}
                  initialEditorThemeId={initialEditorThemeId}
                  initialGameplayScope={initialGameplayScope}
                  loadOfficialStylesheets={loadOfficialStylesheets}
                  injectAllBuiltinSemanticCollections={injectAllBuiltinSemanticCollections}
                >
                  <LocaleProvider
                    locale={locale}
                    onLocaleChange={onLocaleChange}
                    autoFetch={autoFetchLocale}
                  >
                    <InputProvider
                      inputMethod={inputMethod}
                      onInputMethodChange={onInputMethodChange}
                    >
                      <OreRouterProvider
                        initialRoute={initialRoute}
                        applyCppRewriters={applyCppRewriters}
                        onRouteChange={onRouteChange}
                      >
                        <CoreRuntimeSynchronizer
                          showFloatingFocusOverlay={showFloatingFocusOverlay}
                        >
                          {children}
                        </CoreRuntimeSynchronizer>
                      </OreRouterProvider>
                    </InputProvider>
                  </LocaleProvider>
                </OreThemeProvider>
              </CommandProvider>
            </QueryProvider>
          </FacetProvider>
        </OreSoundProvider>
      </AnimationProvider>
    </DisplayProvider>
  );
}
