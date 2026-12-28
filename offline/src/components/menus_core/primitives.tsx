import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useId,
  useMemo,
  useRef,
  useState,
} from 'react';
import { useOptionalAnimation } from '../../core/animations';
import { InputMethod, useInput, type FocusDirection } from '../../core/input';
import { useSound, type VerifiedOreSoundId } from '../../core/sound';
import {
  buildSemanticClassName,
  injectSemanticCollectionStyle,
  RESOLVED_SEMANTIC_COLLECTIONS,
  SemanticTokenProvider as CoreSemanticTokenProvider,
  useOreTheme,
  useSemanticCollectionId,
  type SemanticColorProperty,
  type SemanticEmphasis,
  type SemanticRole,
  type SemanticRoleOrInherit,
  type SemanticSoundKey,
  type SemanticTokenCollection,
} from '../../core/theme';
import './menus_core.css';

/* ==================== Shared Utilities & Input Mode Scope ==================== */

export function cx(...parts: Array<string | false | null | undefined>): string {
  return parts.filter(Boolean).join(' ');
}

export type MenusInputMode = 'mouse' | 'keyboard' | 'touch' | 'gamepad';

const MenusInputModeContext = createContext<MenusInputMode | null>(null);

export interface MenusInputModeProviderProps {
  readonly inputMode: MenusInputMode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children: React.ReactNode;
}

/**
 * Allows scoping PC (`mouse`/`keyboard`), Mobile (`touch`), or Console (`gamepad`)
 * interaction behavior inside a subtree (used by the T1 Gallery & device previews).
 */
export function MenusInputModeProvider({
  inputMode,
  className,
  style,
  children,
}: MenusInputModeProviderProps): React.ReactElement {
  const modeClass =
    inputMode === 'touch'
      ? 'ore-input-touch'
      : inputMode === 'mouse'
        ? 'ore-input-mouse'
        : 'ore-input-focus';

  return (
    <MenusInputModeContext.Provider value={inputMode}>
      <div
        className={cx('ore-menus-scope menus', modeClass, className)}
        data-ore-input-mode={inputMode}
        style={style}
      >
        {children}
      </div>
    </MenusInputModeContext.Provider>
  );
}

export interface EffectiveInputModeInfo {
  readonly mode: MenusInputMode;
  readonly isMouse: boolean;
  readonly isTouch: boolean;
  readonly isKeyboard: boolean;
  readonly isGamepad: boolean;
  readonly isFocusInput: boolean;
  readonly allowHover: boolean;
}

export function useEffectiveInputMode(): EffectiveInputModeInfo {
  const override = useContext(MenusInputModeContext);
  const coreInput = useInput();

  const mode: MenusInputMode = useMemo(() => {
    if (override) return override;
    switch (coreInput.inputMethod) {
      case InputMethod.Touch:
        return 'touch';
      case InputMethod.Gamepad:
        return 'gamepad';
      case InputMethod.Keyboard:
        return 'keyboard';
      case InputMethod.GamepadAndMouse:
        return 'gamepad';
      default:
        return 'mouse';
    }
  }, [override, coreInput.inputMethod]);

  return useMemo(
    () => ({
      mode,
      isMouse: mode === 'mouse',
      isTouch: mode === 'touch',
      isKeyboard: mode === 'keyboard',
      isGamepad: mode === 'gamepad',
      isFocusInput: mode === 'keyboard' || mode === 'gamepad',
      allowHover: mode !== 'touch',
    }),
    [mode],
  );
}

/* ==================== 9. SemanticTokenProvider & Role Scope ==================== */

const SemanticRoleContext = createContext<SemanticRole>('neutral');

export function useSemanticRole(role?: SemanticRoleOrInherit): SemanticRole {
  const inherited = useContext(SemanticRoleContext);
  if (!role || role === 'inherit') return inherited;
  return role;
}

export interface SemanticRoleProviderProps {
  readonly role: SemanticRoleOrInherit;
  readonly children: React.ReactNode;
}

export function SemanticRoleProvider({
  role,
  children,
}: SemanticRoleProviderProps): React.ReactElement {
  const resolved = useSemanticRole(role);
  return <SemanticRoleContext.Provider value={resolved}>{children}</SemanticRoleContext.Provider>;
}

/**
 * Resolves Bedrock 1.26.71 semantic token CSS classes with exact inheritance:
 * `vanilla-neutral-{prop}` -> `vanilla-{role}-{prop}` -> `{collectionId}-{role}-{prop}`.
 */
export function useSemanticTokenClasses(
  role: SemanticRoleOrInherit | undefined,
  property: SemanticColorProperty,
  options: {
    readonly emphasis?: SemanticEmphasis;
    readonly interactive?: boolean;
    readonly reversed?: boolean;
  } = {},
): string {
  const resolvedRole = useSemanticRole(role);
  const collectionId = useSemanticCollectionId();
  const { collections } = useOreTheme();

  return useMemo(() => {
    const cls: string[] = [];
    const vanilla = collections.vanilla ?? RESOLVED_SEMANTIC_COLLECTIONS.vanilla;

    // 1. Vanilla neutral base fallback (supplies shared border/outline/disabled rules)
    if (resolvedRole !== 'neutral' && vanilla?.color?.neutral?.[property]) {
      cls.push(buildSemanticClassName('vanilla', 'neutral', property, options));
    }

    // 2. Vanilla role-specific rules
    if (vanilla?.color?.[resolvedRole]?.[property]) {
      cls.push(buildSemanticClassName('vanilla', resolvedRole, property, options));
    } else if (resolvedRole === 'neutral') {
      cls.push(buildSemanticClassName('vanilla', 'neutral', property, options));
    }

    // 3. Active collection override (realms, marketplace, marketplacePass, modalCollection, etc.)
    if (collectionId && collectionId !== 'vanilla') {
      const col = collections[collectionId];
      if (col?.color?.[resolvedRole]?.[property]) {
        cls.push(buildSemanticClassName(collectionId, resolvedRole, property, options));
      } else if (col?.color?.neutral?.[property] && resolvedRole === 'neutral') {
        cls.push(buildSemanticClassName(collectionId, 'neutral', property, options));
      }
    }

    return cls.join(' ');
  }, [
    resolvedRole,
    collectionId,
    collections,
    property,
    options.emphasis,
    options.interactive,
    options.reversed,
  ]);
}

export interface SemanticTokenProviderProps {
  /** Built-in collection ID ('vanilla' | 'realms' | 'marketplace' | ...) or custom collection object */
  readonly collection?: string | SemanticTokenCollection;
  /** Alias for collection ID */
  readonly collectionId?: string;
  /** Optional semantic role scoped for descendants */
  readonly role?: SemanticRoleOrInherit;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children: React.ReactNode;
}

/**
 * T1 Element #9: `SemanticTokenProvider` (`index.js` `jl` / `kl` / `zl`).
 * Injects `<style id="semantic-tokens-collection-id-{id}">`, scopes both semantic
 * collection & role for descendants, and applies `.menus` (+ `.realms` / `.neutral90`)
 * so official `menus-theme-1cbf519b33a90decf96e.css` variables cascade automatically.
 */
export function SemanticTokenProvider({
  collection,
  collectionId,
  role,
  className,
  style,
  children,
}: SemanticTokenProviderProps): React.ReactElement {
  const { registerCollection } = useOreTheme();
  const inheritedCollectionId = useSemanticCollectionId();

  const resolvedId =
    typeof collection === 'string'
      ? collection
      : collection?.id ?? collectionId ?? inheritedCollectionId ?? 'vanilla';

  useEffect(() => {
    if (collection && typeof collection === 'object') {
      registerCollection(collection);
      injectSemanticCollectionStyle(collection);
    }
  }, [collection, registerCollection]);

  const innerScopeClass =
    resolvedId === 'realms' ? 'realms' : role === 'neutral90' ? 'neutral90' : undefined;

  const content = role ? (
    <SemanticRoleProvider role={role}>{children}</SemanticRoleProvider>
  ) : (
    children
  );

  return (
    <CoreSemanticTokenProvider collectionId={resolvedId}>
      <div className={cx('ore-menus-scope menus', className)} style={style} data-semantic-collection={resolvedId}>
        {innerScopeClass ? <div className={innerScopeClass}>{content}</div> : content}
      </div>
    </CoreSemanticTokenProvider>
  );
}

/* ==================== 3. FloatingFocusIndicator ==================== */

export interface FloatingFocusRect {
  readonly left: number;
  readonly top: number;
  readonly width: number;
  readonly height: number;
  readonly variant?: 'default' | 'inverted';
}

interface FloatingFocusContextValue {
  readonly active: boolean;
  readonly rect: FloatingFocusRect | null;
  readonly setTargetRect: (rect: FloatingFocusRect | null) => void;
}

const FloatingFocusContext = createContext<FloatingFocusContextValue>({
  active: false,
  rect: null,
  setTargetRect: () => undefined,
});

export function useFloatingFocus(): FloatingFocusContextValue {
  return useContext(FloatingFocusContext);
}

export interface FloatingFocusIndicatorProps {
  readonly children?: React.ReactNode;
  readonly clientX?: number;
  readonly clientY?: number;
  readonly width?: number;
  readonly height?: number;
  readonly variant?: 'default' | 'inverted';
  readonly active?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #3: `FloatingFocusIndicator` (`index.js` `Rd`/`Nd`/`Od`/`Ld`).
 * Renders the animated 80ms `ease-in-out` floating focus bracket ring using official
 * `--floatingFocusIndicatorBorderImageSource` 9-slice sprites and coordinates suppression
 * of static child `FocusBorder`s when active.
 */
export function FloatingFocusIndicator({
  children,
  clientX,
  clientY,
  width,
  height,
  variant = 'default',
  active = true,
  className,
  style,
}: FloatingFocusIndicatorProps): React.ReactElement {
  const [trackedRect, setTrackedRect] = useState<FloatingFocusRect | null>(null);
  const { isFocusInput } = useEffectiveInputMode();
  const anim = useOptionalAnimation();
  const animOn = anim ? anim.screenAnimationEnabled : true;

  const effectiveRect: FloatingFocusRect | null =
    clientX !== undefined && clientY !== undefined && width !== undefined && height !== undefined
      ? { left: clientX, top: clientY, width, height, variant }
      : trackedRect;

  const ctxValue = useMemo<FloatingFocusContextValue>(
    () => ({
      active: active && (isFocusInput || clientX !== undefined),
      rect: effectiveRect,
      setTargetRect: setTrackedRect,
    }),
    [active, isFocusInput, clientX, effectiveRect],
  );

  const showRing = active && effectiveRect !== null && (isFocusInput || clientX !== undefined);

  return (
    <FloatingFocusContext.Provider value={ctxValue}>
      <div className={cx('ore-menus-scope menus', className)} style={{ position: 'relative', ...style }}>
        {children}
        {showRing && effectiveRect && (
          <div
            className={cx(
              'ore-floating-focus',
              (effectiveRect.variant ?? variant) === 'inverted' && 'ore-floating-focus--inverted',
            )}
            data-testid="floating-focus-indicator"
            style={{
              left: effectiveRect.left,
              top: effectiveRect.top,
              width: effectiveRect.width,
              height: effectiveRect.height,
              transition: animOn ? undefined : 'none',
            }}
          />
        )}
      </div>
    </FloatingFocusContext.Provider>
  );
}

/* ==================== 2. FocusBorder ==================== */

export interface FocusBorderProps {
  readonly interactive?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly className?: string;
  readonly withoutBorders?: boolean;
  readonly inset?: 'outside' | 'edge' | 'inside' | boolean;
  readonly hasTexture?: boolean;
  readonly disabled?: boolean;
  /** Force visibility in gallery previews regardless of parent focus/inputMode */
  readonly forceVisible?: boolean;
}

/**
 * T1 Element #2: `FocusBorder` (`index.js` `wm`/`Pm`/`Tm`).
 * 0.2rem keyboard/gamepad focus outline (`outside` -0.4rem, `edge` -0.2rem, `inside` 0rem).
 * Automatically hidden in Mouse/Touch modes and yields when `FloatingFocusIndicator` is active.
 */
export function FocusBorder({
  interactive = true,
  role = 'inherit',
  className,
  withoutBorders = false,
  inset = 'outside',
  hasTexture = false,
  disabled = false,
  forceVisible = false,
}: FocusBorderProps): React.ReactElement | null {
  const floating = useFloatingFocus();
  const { isFocusInput } = useEffectiveInputMode();
  const outlineClass = useSemanticTokenClasses(role, 'outline', { interactive });

  // Suppressed when FloatingFocus context handles focus ring (unless forced)
  if (floating.active && !forceVisible) return null;

  const resolvedInset: 'outside' | 'edge' | 'inside' =
    inset === true
      ? 'inside'
      : inset === false
        ? withoutBorders
          ? 'edge'
          : 'outside'
        : withoutBorders && inset === 'outside'
          ? 'edge'
          : inset;

  return (
    <div
      aria-hidden="true"
      className={cx(
        'ore-focus-border',
        'ore-focus-border--auto',
        outlineClass,
        resolvedInset === 'edge' && 'ore-focus-border--edge',
        resolvedInset === 'inside' && 'ore-focus-border--inside',
        hasTexture && 'ore-focus-border--textured',
        disabled && 'disabled',
        forceVisible && 'ore-focus-border--visible ore-focus-border--force',
        !forceVisible && !isFocusInput && 'ore-focus-border--suppressed',
        className,
      )}
    />
  );
}

/* ==================== 6. LightingEffect ==================== */

export interface LightingEffectProps {
  readonly effect?: 'specular' | 'bevel';
  readonly role?: SemanticRoleOrInherit;
  readonly interactive?: boolean;
  readonly reversed?: boolean;
  readonly thin?: boolean;
  readonly top?: boolean;
  readonly bottom?: boolean;
  readonly left?: boolean;
  readonly right?: boolean;
  readonly hide?: boolean;
  readonly disabled?: boolean;
  readonly className?: string;
}

/**
 * T1 Element #6: `LightingEffect` (`index.js` `Om`/`Am`/`Lm`/`Fm`).
 * Minecraft 3D pixel bevel & specular edge lighting overlay colored by semantic tokens.
 */
export function LightingEffect({
  effect = 'bevel',
  role = 'inherit',
  interactive = true,
  reversed = false,
  thin = false,
  top = true,
  bottom = true,
  left = true,
  right = true,
  hide = false,
  disabled = false,
  className,
}: LightingEffectProps): React.ReactElement | null {
  const tokenClass = useSemanticTokenClasses(role, effect, { interactive, reversed });
  if (hide) return null;

  return (
    <div
      aria-hidden="true"
      className={cx(
        'ore-lighting',
        tokenClass,
        top && 'ore-lighting--top',
        right && 'ore-lighting--right',
        bottom && 'ore-lighting--bottom',
        left && 'ore-lighting--left',
        thin && 'ore-lighting--thin',
        disabled && 'disabled',
        className,
      )}
    />
  );
}

/* ==================== 5. Shortcut & InputLegend Registry ==================== */

export interface ShortcutOptions {
  readonly key?: string;
  readonly button?: string;
  readonly inputLegend?: string | false;
  readonly disabled?: boolean;
  readonly soundEffect?: VerifiedOreSoundId | (string & {});
  readonly scopeNodeId?: string;
}

export interface InputLegendEntry {
  readonly id: string;
  readonly key?: string;
  readonly button?: string;
  readonly label: string;
}

interface InputLegendContextValue {
  readonly entries: readonly InputLegendEntry[];
  readonly register: (entry: InputLegendEntry) => () => void;
}

const InputLegendContext = createContext<InputLegendContextValue | null>(null);

export function InputLegendRegistryProvider({
  children,
}: {
  readonly children: React.ReactNode;
}): React.ReactElement {
  const [entries, setEntries] = useState<InputLegendEntry[]>([]);
  const register = useCallback((entry: InputLegendEntry) => {
    setEntries((prev) => [...prev.filter((e) => e.id !== entry.id), entry]);
    return () => {
      setEntries((prev) => prev.filter((e) => e.id !== entry.id));
    };
  }, []);
  const val = useMemo(() => ({ entries, register }), [entries, register]);
  return <InputLegendContext.Provider value={val}>{children}</InputLegendContext.Provider>;
}

export function useInputLegendEntries(): readonly InputLegendEntry[] {
  return useContext(InputLegendContext)?.entries ?? [];
}

export interface ShortcutProps {
  readonly options: ShortcutOptions;
  readonly onClick: () => void;
}

/**
 * T1 Element #5: `Shortcut` (`index.js` `xf`).
 * Non-visual declarative keyboard & gamepad shortcut binding that also publishes its
 * hint label into `InputLegendContext` while enabled.
 */
export function Shortcut({ options, onClick }: ShortcutProps): null {
  const id = useId();
  const { applyShortcuts, removeShortcuts } = useInput();
  const { play } = useSound();
  const legendCtx = useContext(InputLegendContext);
  const onClickRef = useRef(onClick);
  onClickRef.current = onClick;

  const keyName = options.key ?? (options.button === 'B' ? 'Escape' : options.button);
  const disabled = Boolean(options.disabled);
  const soundEffect = options.soundEffect;

  useEffect(() => {
    if (disabled || !keyName) return;
    applyShortcuts([
      {
        id,
        key: keyName,
        scopeNodeId: options.scopeNodeId,
        handler: () => {
          if (soundEffect) play(soundEffect);
          onClickRef.current();
        },
      },
    ]);
    return () => {
      removeShortcuts([id]);
    };
  }, [id, keyName, disabled, options.scopeNodeId, soundEffect, applyShortcuts, removeShortcuts, play]);

  useEffect(() => {
    if (disabled || !options.inputLegend || !legendCtx) return;
    return legendCtx.register({
      id,
      key: options.key,
      button: options.button,
      label: options.inputLegend,
    });
  }, [id, disabled, options.key, options.button, options.inputLegend, legendCtx]);

  return null;
}

/* ==================== 1. InteractivePrimitive ==================== */

const HapticsContext = createContext<{ readonly triggerHaptic: (type?: string) => void }>({
  triggerHaptic: () => undefined,
});
const TouchLongPressContext = createContext<boolean>(true);
const GamepadLongPressContext = createContext<boolean>(true);

export type InteractiveForcedState =
  | 'default'
  | 'hovered'
  | 'focused'
  | 'pressed'
  | 'disabled'
  | 'long_pressed';

export interface InteractivePrimitiveProps {
  readonly children?: React.ReactNode;
  readonly tag?: 'div' | 'span';
  readonly className?: string;
  readonly classNameHovered?: string;
  readonly classNameFocused?: string;
  readonly classNamePressed?: string;
  readonly classNameDisabled?: string;
  readonly style?: React.CSSProperties;
  readonly disabled?: boolean;
  readonly selected?: boolean;
  readonly forceState?: InteractiveForcedState;
  readonly onClick?: (e?: React.SyntheticEvent) => void;
  readonly onClickSecondary?: (e: React.MouseEvent) => void;
  readonly onDoubleClick?: (e: React.MouseEvent) => void;
  readonly onGamepadOrKeyboardSelect?: () => void;
  readonly onFocusChanged?: (focused: boolean) => void;
  readonly onHoverChanged?: (hovered: boolean) => void;
  readonly onPressChanged?: (pressed: boolean) => void;
  readonly onMouseDown?: (e: React.MouseEvent) => void;
  readonly onMouseUp?: (e: React.MouseEvent) => void;
  readonly onTouchStart?: (e: React.TouchEvent) => void;
  readonly onTouchEnd?: (e: React.TouchEvent) => void;
  readonly onTouchLongPressStart?: () => void;
  readonly onTouchLongPressMove?: () => void;
  readonly onTouchLongPressEnd?: () => void;
  readonly onGamepadXLongPressStart?: () => void;
  readonly onGamepadXLongPressEnd?: () => void;
  readonly touchDetectionDelay?: number;
  readonly gamepadAlias?: string;
  readonly focusGridIndex?: number;
  readonly disableScrollIntoView?: boolean;
  readonly shouldBindFocus?: boolean;
  readonly shortcuts?: readonly ShortcutProps[];
  readonly onUp?: () => void;
  readonly onDown?: () => void;
  readonly onLeft?: () => void;
  readonly onRight?: () => void;
  readonly floatingFocusIndicatorVariant?: 'default' | 'inverted';
  readonly inputLegend?: string | false;
  readonly narrationText?: string;
  readonly getNarrationText?: () => string;
  readonly getEnumerationSuffix?: () => string;
  readonly soundEffectPressed?: VerifiedOreSoundId | (string & {}) | false;
  readonly soundEffectHovered?: VerifiedOreSoundId | (string & {}) | false;
  readonly soundEffectFocused?: VerifiedOreSoundId | (string & {}) | false;
  readonly soundRole?: SemanticRole;
  readonly delayedClick?: boolean;
  readonly pressDuration?: number;
  readonly tooltip?: string;
  readonly innerRef?: React.RefObject<HTMLElement>;
  readonly 'data-testid'?: string;
  readonly role?: React.AriaRole;
  readonly ariaChecked?: boolean;
  readonly tabIndex?: number;
}

/**
 * T1 Element #1: `InteractivePrimitive` (`index.js` `Qd` / `Jd`).
 * Core focusable, hoverable, pressable, long-pressable primitive that registers with
 * Ore UI's 2D focus graph, respects Touch hover suppression, fires semantic sounds,
 * and updates `FloatingFocusIndicator` target rects.
 */
function InteractivePrimitiveBase({
  children,
  tag = 'div',
  className,
  classNameHovered,
  classNameFocused,
  classNamePressed,
  classNameDisabled,
  style,
  disabled: disabledProp = false,
  selected = false,
  forceState,
  onClick,
  onClickSecondary,
  onDoubleClick,
  onGamepadOrKeyboardSelect,
  onFocusChanged,
  onHoverChanged,
  onPressChanged,
  onMouseDown,
  onMouseUp,
  onTouchStart,
  onTouchEnd,
  onTouchLongPressStart,
  onTouchLongPressMove,
  onTouchLongPressEnd,
  touchDetectionDelay = 450,
  gamepadAlias,
  focusGridIndex,
  disableScrollIntoView = false,
  shortcuts,
  onUp,
  onDown,
  onLeft,
  onRight,
  floatingFocusIndicatorVariant = 'default',
  narrationText,
  getNarrationText,
  soundEffectPressed,
  soundEffectHovered,
  soundEffectFocused,
  soundRole = 'neutral',
  delayedClick = false,
  pressDuration = 90,
  tooltip,
  innerRef,
  'data-testid': dataTestId,
  role = 'button',
  ariaChecked,
  tabIndex,
}: InteractivePrimitiveProps): React.ReactElement {
  const autoId = useId();
  const nodeId = gamepadAlias ?? `ore-node-${autoId}`;
  const localRef = useRef<HTMLDivElement>(null);
  const elemRef = (innerRef as React.RefObject<HTMLDivElement> | undefined) ?? localRef;

  const { allowHover, isFocusInput } = useEffectiveInputMode();
  const { applyNodes, removeNodes, focusedNodeId, requestFocus } = useInput();
  const { play, playSemantic } = useSound();
  const { triggerHaptic } = useContext(HapticsContext);
  const touchLongPressEnabled = useContext(TouchLongPressContext);
  const floatingFocus = useFloatingFocus();

  const [hoveredState, setHoveredState] = useState(false);
  const [focusedState, setFocusedState] = useState(false);
  const [pressedState, setPressedState] = useState(false);
  const [longPressedState, setLongPressedState] = useState(false);

  const longPressTimerRef = useRef<number | null>(null);
  const clickDelayTimerRef = useRef<number | null>(null);

  const disabled = disabledProp || forceState === 'disabled';
  const hovered = !disabled && (forceState === 'hovered' || (allowHover && hoveredState));
  const focused =
    !disabled &&
    (forceState === 'focused' || focusedState || focusedNodeId === nodeId);
  const pressed =
    !disabled && (forceState === 'pressed' || forceState === 'long_pressed' || pressedState);
  const longPressed = !disabled && (forceState === 'long_pressed' || longPressedState);

  const playSoundOrSemantic = useCallback(
    (
      override: VerifiedOreSoundId | (string & {}) | false | undefined,
      fallbackKey?: SemanticSoundKey,
    ) => {
      if (override === false) return;
      if (typeof override === 'string') {
        play(override);
      } else if (fallbackKey) {
        playSemantic(fallbackKey, soundRole);
      }
    },
    [play, playSemantic, soundRole],
  );

  const fireActivate = useCallback(
    (e?: React.SyntheticEvent) => {
      if (disabled) {
        playSemantic('reject', 'neutral');
        return;
      }
      playSoundOrSemantic(soundEffectPressed, 'press');
      triggerHaptic('press');
      if (delayedClick) {
        setPressedState(true);
        if (clickDelayTimerRef.current !== null) window.clearTimeout(clickDelayTimerRef.current);
        clickDelayTimerRef.current = window.setTimeout(() => {
          setPressedState(false);
          onClick?.(e);
        }, pressDuration);
      } else {
        onClick?.(e);
      }
    },
    [disabled, playSemantic, playSoundOrSemantic, soundEffectPressed, triggerHaptic, delayedClick, pressDuration, onClick],
  );

  useEffect(() => {
    return () => {
      if (longPressTimerRef.current !== null) window.clearTimeout(longPressTimerRef.current);
      if (clickDelayTimerRef.current !== null) window.clearTimeout(clickDelayTimerRef.current);
    };
  }, []);

  useEffect(() => {
    applyNodes([
      {
        id: nodeId,
        element: elemRef.current,
        col: focusGridIndex,
        disabled,
        onActivate: () => {
          onGamepadOrKeyboardSelect?.();
          fireActivate();
        },
      },
    ]);
    return () => {
      removeNodes([nodeId]);
    };
  }, [applyNodes, removeNodes, nodeId, focusGridIndex, disabled, elemRef, onGamepadOrKeyboardSelect, fireActivate]);

  // Update FloatingFocusIndicator target rect when focused
  useEffect(() => {
    if (!focused || !floatingFocus.active || !elemRef.current) return;
    const el = elemRef.current;
    const parent = el.offsetParent as HTMLElement | null;
    if (parent) {
      const er = el.getBoundingClientRect();
      const pr = parent.getBoundingClientRect();
      floatingFocus.setTargetRect({
        left: er.left - pr.left - 4,
        top: er.top - pr.top - 4,
        width: er.width + 8,
        height: er.height + 8,
        variant: floatingFocusIndicatorVariant,
      });
    }
  }, [focused, floatingFocus, elemRef, floatingFocusIndicatorVariant]);

  const handleMouseEnter = (): void => {
    if (disabled || !allowHover) return;
    setHoveredState(true);
    onHoverChanged?.(true);
    playSoundOrSemantic(soundEffectHovered);
  };

  const handleMouseLeave = (): void => {
    if (hoveredState) {
      setHoveredState(false);
      onHoverChanged?.(false);
    }
    if (pressedState) {
      setPressedState(false);
      onPressChanged?.(false);
    }
  };

  const handleMouseDown = (e: React.MouseEvent): void => {
    onMouseDown?.(e);
    if (e.button === 2) {
      onClickSecondary?.(e);
      return;
    }
    if (disabled) return;
    setPressedState(true);
    onPressChanged?.(true);
  };

  const handleMouseUp = (e: React.MouseEvent): void => {
    onMouseUp?.(e);
    if (pressedState) {
      setPressedState(false);
      onPressChanged?.(false);
    }
  };

  const handleTouchStart = (e: React.TouchEvent): void => {
    onTouchStart?.(e);
    if (disabled) return;
    setPressedState(true);
    onPressChanged?.(true);
    if (touchLongPressEnabled && onTouchLongPressStart) {
      longPressTimerRef.current = window.setTimeout(() => {
        setLongPressedState(true);
        triggerHaptic('longPress');
        onTouchLongPressStart();
      }, touchDetectionDelay);
    }
  };

  const handleTouchMove = (): void => {
    if (longPressedState) onTouchLongPressMove?.();
  };

  const handleTouchEnd = (e: React.TouchEvent): void => {
    onTouchEnd?.(e);
    if (longPressTimerRef.current !== null) {
      window.clearTimeout(longPressTimerRef.current);
      longPressTimerRef.current = null;
    }
    if (longPressedState) {
      setLongPressedState(false);
      onTouchLongPressEnd?.();
    }
    if (pressedState) {
      setPressedState(false);
      onPressChanged?.(false);
    }
  };

  const handleFocus = (): void => {
    if (disabled) return;
    setFocusedState(true);
    requestFocus(nodeId);
    onFocusChanged?.(true);
    playSoundOrSemantic(soundEffectFocused);
    if (!disableScrollIntoView && elemRef.current && isFocusInput) {
      elemRef.current.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    }
  };

  const handleBlur = (): void => {
    setFocusedState(false);
    setPressedState(false);
    onFocusChanged?.(false);
  };

  const handleKeyDown = (e: React.KeyboardEvent): void => {
    if (disabled) return;
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      setPressedState(true);
      onPressChanged?.(true);
      onGamepadOrKeyboardSelect?.();
      fireActivate(e);
      return;
    }
    const dirHandlers: Record<string, (() => void) | undefined> = {
      ArrowUp: onUp,
      ArrowDown: onDown,
      ArrowLeft: onLeft,
      ArrowRight: onRight,
    };
    const handler = dirHandlers[e.key];
    if (handler) {
      e.preventDefault();
      handler();
    }
  };

  const handleKeyUp = (e: React.KeyboardEvent): void => {
    if (e.key === 'Enter' || e.key === ' ') {
      setPressedState(false);
      onPressChanged?.(false);
    }
  };

  const ariaLabel = narrationText ?? (getNarrationText ? getNarrationText() : undefined);

  const composedClass = cx(
    'ore-interactive',
    tag === 'span' && 'ore-interactive-inline',
    className,
    hovered && cx('hovered', classNameHovered),
    focused && cx('focused', classNameFocused),
    pressed && cx('pressed', classNamePressed),
    selected && 'selected',
    longPressed && 'long-pressed',
    disabled && cx('disabled', classNameDisabled),
  );

  const commonProps = {
    ref: elemRef as React.RefObject<HTMLDivElement & HTMLSpanElement>,
    className: composedClass,
    style,
    role,
    tabIndex: disabled ? -1 : tabIndex ?? 0,
    title: tooltip,
    'aria-disabled': disabled || undefined,
    'aria-checked': ariaChecked,
    'aria-label': ariaLabel,
    'data-testid': dataTestId,
    'data-gamepad-alias': gamepadAlias,
    onMouseEnter: handleMouseEnter,
    onMouseLeave: handleMouseLeave,
    onMouseDown: handleMouseDown,
    onMouseUp: handleMouseUp,
    onClick: (e: React.MouseEvent) => {
      e.stopPropagation();
      fireActivate(e);
    },
    onDoubleClick,
    onTouchStart: handleTouchStart,
    onTouchMove: handleTouchMove,
    onTouchEnd: handleTouchEnd,
    onFocus: handleFocus,
    onBlur: handleBlur,
    onKeyDown: handleKeyDown,
    onKeyUp: handleKeyUp,
  };

  const renderedShortcuts = shortcuts?.map((sc, i) => (
    <Shortcut key={i} options={sc.options} onClick={sc.onClick} />
  ));

  return tag === 'span' ? (
    <span {...commonProps}>
      {renderedShortcuts}
      {children}
    </span>
  ) : (
    <div {...commonProps}>
      {renderedShortcuts}
      {children}
    </div>
  );
}

export interface InteractivePrimitiveMaybeProps extends InteractivePrimitiveProps {
  readonly isInteractive?: boolean;
}

function InteractivePrimitiveMaybe({
  isInteractive = true,
  children,
  className,
  style,
  tag = 'div',
  'data-testid': dataTestId,
  ...rest
}: InteractivePrimitiveMaybeProps): React.ReactElement {
  if (!isInteractive) {
    return tag === 'span' ? (
      <span className={className} style={style} data-testid={dataTestId}>
        {children}
      </span>
    ) : (
      <div className={className} style={style} data-testid={dataTestId}>
        {children}
      </div>
    );
  }
  return (
    <InteractivePrimitiveBase
      className={className}
      style={style}
      tag={tag}
      data-testid={dataTestId}
      {...rest}
    >
      {children}
    </InteractivePrimitiveBase>
  );
}

export const InteractivePrimitive = Object.assign(InteractivePrimitiveBase, {
  Maybe: InteractivePrimitiveMaybe,
  HapticsProvider: ({
    onTrigger,
    children,
  }: {
    readonly onTrigger?: (type?: string) => void;
    readonly children: React.ReactNode;
  }) => (
    <HapticsContext.Provider value={{ triggerHaptic: onTrigger ?? (() => undefined) }}>
      {children}
    </HapticsContext.Provider>
  ),
  TouchLongPressSupportProvider: ({
    enabled = true,
    children,
  }: {
    readonly enabled?: boolean;
    readonly children: React.ReactNode;
  }) => (
    <TouchLongPressContext.Provider value={enabled}>{children}</TouchLongPressContext.Provider>
  ),
  GamepadLongPressSupportProvider: ({
    enabled = true,
    children,
  }: {
    readonly enabled?: boolean;
    readonly children: React.ReactNode;
  }) => (
    <GamepadLongPressContext.Provider value={enabled}>{children}</GamepadLongPressContext.Provider>
  ),
});

/* ==================== 4. FocusContainer ==================== */

export interface FocusContainerProps {
  readonly children?: React.ReactNode;
  readonly containerRef?: React.RefObject<HTMLDivElement>;
  readonly disabled?: boolean;
  readonly hidden?: boolean;
  readonly resetDelegationMemoryOnDisabled?: boolean;
  readonly shouldBindFocus?: boolean;
  readonly delegateFocusFromMemory?: boolean;
  readonly delegateFocusByAlias?: string;
  readonly alias?: string;
  readonly scrollAxis?: 'vertical' | 'horizontal' | 'both';
  readonly scrollIntoViewAlign?: 'start' | 'center' | 'end' | 'nearest';
  readonly disableScrollIntoView?: boolean;
  readonly variant?: 'landmark' | 'group' | 'scroll';
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #4: `FocusContainer` (`FocusLandmark` Jm / `FocusGroup` Ro / `ScrollIntoViewContainer` Dm).
 * Provides focus trapping (`shouldBindFocus`), alias delegation, focus memory restoration,
 * disabled grayscale tree exclusion, and directional containment.
 */
export function FocusContainer({
  children,
  containerRef,
  disabled = false,
  hidden = false,
  resetDelegationMemoryOnDisabled = false,
  shouldBindFocus = false,
  delegateFocusFromMemory = false,
  delegateFocusByAlias,
  alias,
  scrollAxis = 'vertical',
  scrollIntoViewAlign = 'nearest',
  disableScrollIntoView = false,
  variant = 'landmark',
  className,
  style,
}: FocusContainerProps): React.ReactElement {
  const internalRef = useRef<HTMLDivElement>(null);
  const hostRef = containerRef ?? internalRef;
  const lastFocusedAliasRef = useRef<string | null>(null);
  const { requestFocus, navigate } = useInput();

  useEffect(() => {
    if (disabled && resetDelegationMemoryOnDisabled) {
      lastFocusedAliasRef.current = null;
    }
  }, [disabled, resetDelegationMemoryOnDisabled]);

  useEffect(() => {
    if (disabled || hidden) return;
    if (delegateFocusByAlias) {
      requestFocus(delegateFocusByAlias);
    } else if (delegateFocusFromMemory && lastFocusedAliasRef.current) {
      requestFocus(lastFocusedAliasRef.current);
    }
  }, [disabled, hidden, delegateFocusByAlias, delegateFocusFromMemory, requestFocus]);

  const handleFocusCapture = (e: React.FocusEvent<HTMLDivElement>): void => {
    const target = e.target as HTMLElement | null;
    const targetAlias = target?.getAttribute('data-gamepad-alias');
    if (targetAlias) lastFocusedAliasRef.current = targetAlias;
    if (variant === 'scroll' && !disableScrollIntoView && target) {
      target.scrollIntoView({
        block: scrollAxis === 'horizontal' ? 'nearest' : scrollIntoViewAlign,
        inline: scrollAxis === 'vertical' ? 'nearest' : scrollIntoViewAlign,
      });
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLDivElement>): void => {
    if (!shouldBindFocus || disabled) return;
    const dirMap: Record<string, FocusDirection | undefined> = {
      ArrowUp: 'up',
      ArrowDown: 'down',
      ArrowLeft: 'left',
      ArrowRight: 'right',
    };
    const dir = dirMap[e.key];
    if (dir) {
      e.stopPropagation();
      navigate(dir);
    }
  };

  return (
    <div
      ref={hostRef}
      data-focus-container={variant}
      data-focus-alias={alias}
      data-focus-bound={shouldBindFocus ? 'true' : undefined}
      aria-hidden={hidden || undefined}
      onFocusCapture={handleFocusCapture}
      onKeyDown={handleKeyDown}
      className={cx(
        'ore-focus-container',
        disabled && 'ore-focus-container--disabled',
        hidden && 'ore-focus-container--hidden',
        shouldBindFocus && 'ore-focus-container--bound',
        className,
      )}
      style={
        variant === 'scroll'
          ? {
              overflowY: scrollAxis === 'horizontal' ? 'hidden' : 'auto',
              overflowX: scrollAxis === 'vertical' ? 'hidden' : 'auto',
              ...style,
            }
          : style
      }
    >
      {children}
    </div>
  );
}

export const FocusLandmark = (props: Omit<FocusContainerProps, 'variant'>): React.ReactElement => (
  <FocusContainer {...props} variant="landmark" />
);

export const FocusGroup = (props: Omit<FocusContainerProps, 'variant'>): React.ReactElement => (
  <FocusContainer {...props} variant="group" />
);

export const ScrollIntoViewContainer = (
  props: Omit<FocusContainerProps, 'variant'>,
): React.ReactElement => <FocusContainer {...props} variant="scroll" />;

/* ==================== 7. DragAndDrop ==================== */

export type DragAndDropState = 'idle' | 'dragging' | 'reordering' | 'cancelled';

export interface DragAndDropContextValue {
  readonly state: DragAndDropState;
  readonly activeId: string | null;
  readonly overId: string | null;
  readonly startDrag: (id: string) => void;
  readonly hoverOver: (id: string) => void;
  readonly drop: () => void;
  readonly cancel: () => void;
  readonly moveByDelta: (id: string, delta: -1 | 1) => void;
}

const DragAndDropContext = createContext<DragAndDropContextValue | null>(null);

export function useDragAndDrop(): DragAndDropContextValue | null {
  return useContext(DragAndDropContext);
}

export interface DragAndDropProps {
  readonly children: React.ReactNode;
  readonly onReorder?: (fromId: string, toId: string) => void;
  readonly onMoveDelta?: (id: string, delta: -1 | 1) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #7: `DragAndDrop` (`index.js` `IN`/`SN`).
 * Supports pointer drag-and-drop AND keyboard/gamepad lift-move-drop reordering
 * (used for Resource/Behavior Pack priority stacks) with semantic `lift` audio.
 */
export function DragAndDrop({
  children,
  onReorder,
  onMoveDelta,
  className,
  style,
}: DragAndDropProps): React.ReactElement {
  const { playSemantic } = useSound();
  const [state, setState] = useState<DragAndDropState>('idle');
  const [activeId, setActiveId] = useState<string | null>(null);
  const [overId, setOverId] = useState<string | null>(null);

  const startDrag = useCallback(
    (id: string) => {
      playSemantic('lift', 'neutral');
      setActiveId(id);
      setOverId(id);
      setState('dragging');
    },
    [playSemantic],
  );

  const hoverOver = useCallback(
    (id: string) => {
      if (!activeId) return;
      setOverId(id);
      setState('reordering');
    },
    [activeId],
  );

  const drop = useCallback(() => {
    if (activeId && overId && activeId !== overId) {
      onReorder?.(activeId, overId);
      playSemantic('press', 'neutral');
    }
    setActiveId(null);
    setOverId(null);
    setState('idle');
  }, [activeId, overId, onReorder, playSemantic]);

  const cancel = useCallback(() => {
    playSemantic('reject', 'neutral');
    setActiveId(null);
    setOverId(null);
    setState('cancelled');
    window.setTimeout(() => setState('idle'), 240);
  }, [playSemantic]);

  const moveByDelta = useCallback(
    (id: string, delta: -1 | 1) => {
      playSemantic('lift', 'neutral');
      onMoveDelta?.(id, delta);
    },
    [onMoveDelta, playSemantic],
  );

  const ctx = useMemo<DragAndDropContextValue>(
    () => ({ state, activeId, overId, startDrag, hoverOver, drop, cancel, moveByDelta }),
    [state, activeId, overId, startDrag, hoverOver, drop, cancel, moveByDelta],
  );

  return (
    <DragAndDropContext.Provider value={ctx}>
      <div className={cx('ore-dnd-root', className)} style={style} data-dnd-state={state}>
        {children}
        {(state === 'dragging' || state === 'reordering') && (
          <div className="ore-dnd-overlay" aria-hidden="true" />
        )}
      </div>
    </DragAndDropContext.Provider>
  );
}

export interface DraggableItemProps {
  readonly id: string;
  readonly children: React.ReactNode;
  readonly className?: string;
}

export function DraggableItem({ id, children, className }: DraggableItemProps): React.ReactElement {
  const dnd = useDragAndDrop();
  const isDragging = dnd?.activeId === id;
  const isOver = dnd?.overId === id && dnd?.activeId !== null && dnd?.activeId !== id;

  return (
    <div
      draggable
      tabIndex={0}
      role="listitem"
      onDragStart={() => dnd?.startDrag(id)}
      onDragOver={(e) => {
        e.preventDefault();
        dnd?.hoverOver(id);
      }}
      onDrop={(e) => {
        e.preventDefault();
        dnd?.drop();
      }}
      onDragEnd={() => dnd?.drop()}
      onKeyDown={(e) => {
        if (e.key === ' ' || e.key === 'Enter') {
          e.preventDefault();
          if (isDragging) dnd?.drop();
          else dnd?.startDrag(id);
        } else if (e.key === 'Escape' && isDragging) {
          e.preventDefault();
          dnd?.cancel();
        } else if (e.key === 'ArrowUp' && isDragging) {
          e.preventDefault();
          dnd?.moveByDelta(id, -1);
        } else if (e.key === 'ArrowDown' && isDragging) {
          e.preventDefault();
          dnd?.moveByDelta(id, 1);
        }
      }}
      className={cx(
        'ore-dnd-item',
        isDragging && 'ore-dnd-item--dragging',
        isOver && 'ore-dnd-item--over',
        className,
      )}
    >
      {children}
    </div>
  );
}

/* ==================== 8. ScreenTransition ==================== */

export type ScreenTransitionStatus = 'entering' | 'entered' | 'exiting' | 'exited';

export interface ScreenTransitionProps {
  readonly visible: boolean;
  readonly variant?: 'instant' | 'fade' | 'slide';
  readonly unmountOnExit?: boolean;
  readonly alwaysMounted?: boolean;
  readonly inlineLayout?: boolean;
  readonly inverse?: boolean;
  readonly enabled?: boolean;
  readonly appear?: boolean;
  readonly isScreenAnimationEnabled?: boolean;
  readonly onStatusChange?: (status: ScreenTransitionStatus) => void;
  readonly onAnimationEnd?: () => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children: React.ReactNode;
}

/**
 * T1 Element #8: `ScreenTransition` (`InstantTransition` Lo / `FadeTransition` ys / `SlideTransition` gC).
 * Drives exact Bedrock directional slide & fade `@keyframes` and respects `core.animation.screenAnimationEnabled`.
 */
export function ScreenTransition({
  visible,
  variant = 'slide',
  unmountOnExit = false,
  alwaysMounted = false,
  inlineLayout = true,
  inverse = false,
  enabled = true,
  appear = true,
  isScreenAnimationEnabled,
  onStatusChange,
  onAnimationEnd,
  className,
  style,
  children,
}: ScreenTransitionProps): React.ReactElement | null {
  const anim = useOptionalAnimation();
  const animationsAllowed =
    enabled &&
    variant !== 'instant' &&
    (isScreenAnimationEnabled ?? (anim ? anim.screenAnimationEnabled : true));

  const [status, setStatus] = useState<ScreenTransitionStatus>(() =>
    visible ? (appear && animationsAllowed ? 'entering' : 'entered') : 'exited',
  );
  const firstMountRef = useRef(true);

  useEffect(() => {
    if (firstMountRef.current) {
      firstMountRef.current = false;
      if (!appear) {
        const next: ScreenTransitionStatus = visible ? 'entered' : 'exited';
        setStatus(next);
        onStatusChange?.(next);
        return;
      }
    }

    if (!animationsAllowed) {
      const next: ScreenTransitionStatus = visible ? 'entered' : 'exited';
      setStatus(next);
      onStatusChange?.(next);
      return;
    }

    const next: ScreenTransitionStatus = visible ? 'entering' : 'exiting';
    setStatus(next);
    onStatusChange?.(next);

    const dur = variant === 'fade' ? 280 : 400;
    const timer = window.setTimeout(() => {
      const settled: ScreenTransitionStatus = visible ? 'entered' : 'exited';
      setStatus(settled);
      onStatusChange?.(settled);
      onAnimationEnd?.();
    }, dur);

    return () => window.clearTimeout(timer);
  }, [visible, animationsAllowed, variant, appear, onStatusChange, onAnimationEnd]);

  if (status === 'exited' && unmountOnExit && !alwaysMounted) {
    return null;
  }

  let animClass: string | undefined;
  if (animationsAllowed) {
    if (variant === 'fade') {
      if (status === 'entering') animClass = 'ore-transition-fade-in';
      else if (status === 'exiting') animClass = 'ore-transition-fade-out';
    } else if (variant === 'slide') {
      if (status === 'entering') {
        animClass = inverse ? 'ore-transition-slide-in-left' : 'ore-transition-slide-in-right';
      } else if (status === 'exiting') {
        animClass = inverse ? 'ore-transition-slide-out-right' : 'ore-transition-slide-out-left';
      }
    }
  }

  return (
    <div
      className={cx('ore-transition-host', className)}
      style={style}
      data-transition-variant={variant}
      data-transition-status={status}
    >
      <div
        className={cx(
          'ore-transition-layer',
          !inlineLayout && 'ore-transition-layer--absolute',
          status === 'exited' && 'ore-transition-layer--hidden',
          animClass,
        )}
      >
        {children}
      </div>
    </div>
  );
}

export const InstantTransition = (
  props: Omit<ScreenTransitionProps, 'variant'>,
): React.ReactElement | null => <ScreenTransition {...props} variant="instant" />;

export const FadeTransition = (
  props: Omit<ScreenTransitionProps, 'variant'>,
): React.ReactElement | null => <ScreenTransition {...props} variant="fade" />;

export const SlideTransition = (
  props: Omit<ScreenTransitionProps, 'variant'>,
): React.ReactElement | null => <ScreenTransition {...props} variant="slide" />;
