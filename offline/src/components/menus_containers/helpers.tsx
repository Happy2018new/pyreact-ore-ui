import React from 'react';
import {
  InputMethod,
  useInput,
  type InputFlags,
  deriveInputFlags,
} from '../../core/input';
import { useSound, type VerifiedOreSoundId } from '../../core/sound';
import {
  RESOLVED_SEMANTIC_COLLECTIONS,
  isSpecularBevelPair,
  resolveSemanticTokenValue,
  useOreTheme,
  useSemanticCollectionId,
  type SemanticRole,
  type SemanticState,
  type SemanticTokenCollection,
} from '../../core/theme';
import { useOptionalAnimation } from '../../core/animations';
import { resolveOreUrl } from '../../core/assets';
import {
  BUTTON_ICON_GAMEPAD_MENUS,
  BUTTON_ICON_KEYBOARD,
  BUTTON_ICON_MOUSE,
  MENUS_ICONS,
  type MenusIconName,
} from '../../generated/icons_menus';
import './menus_containers.css';

export type InputModeLike =
  | InputMethod
  | 'mouse'
  | 'keyboard'
  | 'gamepad'
  | 'touch'
  | 'gamepad_mouse'
  | (string & {});

export function normalizeInputMode(mode?: InputModeLike): InputMethod {
  if (typeof mode === 'number') {
    if (mode >= 0 && mode <= 4) return mode as InputMethod;
    return InputMethod.Mouse;
  }
  switch ((mode ?? '').toLowerCase()) {
    case 'touch':
    case 'mobile':
      return InputMethod.Touch;
    case 'gamepad':
    case 'controller':
      return InputMethod.Gamepad;
    case 'keyboard':
    case 'kb':
      return InputMethod.Keyboard;
    case 'gamepad_mouse':
    case 'gamepadandmouse':
      return InputMethod.GamepadAndMouse;
    case 'mouse':
    case 'pc':
    default:
      return InputMethod.Mouse;
  }
}

export function useSafeInput(override?: InputModeLike): InputFlags & {
  readonly inputMethod: InputMethod;
} {
  let ctxMethod: InputMethod | undefined;
  try {
    const ctx = useInput();
    ctxMethod = ctx.inputMethod;
  } catch {
    ctxMethod = undefined;
  }
  const effective =
    override !== undefined ? normalizeInputMode(override) : (ctxMethod ?? InputMethod.Mouse);
  return {
    ...deriveInputFlags(effective),
    inputMethod: effective,
  };
}

export function useSafeSound(): {
  readonly play: (soundId: VerifiedOreSoundId | (string & {})) => void;
} {
  let playFn: ((id: VerifiedOreSoundId | (string & {})) => void) | undefined;
  try {
    const ctx = useSound();
    playFn = (id) => {
      ctx.play(id);
    };
  } catch {
    playFn = undefined;
  }
  return {
    play: (id) => {
      playFn?.(id);
    },
  };
}

export function useSafeAnimationEnabled(): boolean {
  const anim = useOptionalAnimation();
  return anim ? anim.screenAnimationEnabled : true;
}

export function useSafeCollection(collectionIdOverride?: string): SemanticTokenCollection {
  let activeId = 'vanilla';
  let collections: Readonly<Record<string, SemanticTokenCollection>> = RESOLVED_SEMANTIC_COLLECTIONS;
  try {
    const theme = useOreTheme();
    const scopedId = useSemanticCollectionId();
    activeId = scopedId || theme.activeCollectionId;
    collections = theme.collections;
  } catch {
    // Standalone fallback
  }
  const id = collectionIdOverride || activeId;
  return collections[id] ?? RESOLVED_SEMANTIC_COLLECTIONS.vanilla;
}

export interface ResolvedRolePalette {
  readonly bg: string;
  readonly bgHover: string;
  readonly bgPress: string;
  readonly bgSelected: string;
  readonly bgDisabled: string;
  readonly border: string;
  readonly text: string;
  readonly textDimmer: string;
  readonly textDimmest: string;
  readonly textDisabled: string;
  readonly shadow: string;
  readonly overlay: string;
  readonly bevelTop: string;
  readonly bevelBottom: string;
}

function asColorStr(val: unknown, fallback: string): string {
  return typeof val === 'string' && val.length > 0 ? val : fallback;
}

export function resolveRolePalette(
  collection: SemanticTokenCollection,
  role: SemanticRole = 'neutral',
): ResolvedRolePalette {
  const get = (
    prop: Parameters<typeof resolveSemanticTokenValue>[2],
    state: SemanticState = 'default',
    emphasis: Parameters<typeof resolveSemanticTokenValue>[4] = 'regular',
  ) => resolveSemanticTokenValue(collection, role, prop, state, emphasis);

  const bg = asColorStr(get('background', 'default'), '#48494a');
  const bgHover = asColorStr(get('background', 'hovered'), bg);
  const bgPress = asColorStr(get('background', 'pressed'), '#313233');
  const bgSelected = asColorStr(get('background', 'selected'), bgPress);
  const bgDisabled = asColorStr(get('background', 'disabled'), '#b1b2b5');
  const border = asColorStr(get('border', 'default'), '#1e1e1f');
  const text = asColorStr(get('text', 'default', 'regular'), '#ffffff');
  const textDimmer = asColorStr(get('text', 'default', 'dimmer'), '#d0d1d4');
  const textDimmest = asColorStr(get('text', 'default', 'dimmest'), '#b1b2b5');
  const textDisabled = asColorStr(get('text', 'disabled', 'regular'), '#58585a');
  const shadow = asColorStr(get('shadow', 'default'), '#313233');
  const overlay = asColorStr(get('overlay', 'default'), 'rgba(0,0,0,0.7)');

  const bevelLeaf = get('bevel', 'default') ?? get('specular', 'default');
  const bevelTop = isSpecularBevelPair(bevelLeaf) ? bevelLeaf.top : 'rgba(255, 255, 255, 0.14)';
  const bevelBottom = isSpecularBevelPair(bevelLeaf) ? bevelLeaf.bottom : 'rgba(0, 0, 0, 0.32)';

  return {
    bg,
    bgHover,
    bgPress,
    bgSelected,
    bgDisabled,
    border,
    text,
    textDimmer,
    textDimmest,
    textDisabled,
    shadow,
    overlay,
    bevelTop,
    bevelBottom,
  };
}

export function useRolePalette(
  role: SemanticRole = 'neutral',
  collectionIdOverride?: string,
): ResolvedRolePalette {
  const col = useSafeCollection(collectionIdOverride);
  return React.useMemo(() => resolveRolePalette(col, role), [col, role]);
}

export function normalizeRole(role?: string, fallback: SemanticRole = 'neutral'): SemanticRole {
  if (!role || role === 'inherit') return fallback;
  return role as SemanticRole;
}

/* ==================== OreMaskIcon (Official 133 Menus Mask Icons) ==================== */

export interface OreMaskIconProps {
  readonly name: MenusIconName;
  readonly small?: boolean;
  readonly sizeRem?: number;
  readonly color?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly title?: string;
}

export function OreMaskIcon({
  name,
  small = false,
  sizeRem,
  color = 'currentColor',
  className,
  style,
  title,
}: OreMaskIconProps): React.ReactElement {
  const entry = MENUS_ICONS[name] ?? MENUS_ICONS.Default;
  const smallUrl = 'small' in entry ? entry.small : undefined;
  const smallMeta = 'smallMeta' in entry ? entry.smallMeta : undefined;
  const src = small && smallUrl ? smallUrl : entry.default;
  const meta = (small && smallMeta ? smallMeta : entry.defaultMeta) as {
    readonly width: number;
    readonly height: number;
    readonly canvasWidth?: number;
    readonly canvasHeight?: number;
  };
  const resolved = resolveOreUrl(src);
  const wRem = sizeRem ?? Number(((meta.canvasWidth ?? meta.width) * 0.2).toFixed(2));
  const hRem = sizeRem ?? Number(((meta.canvasHeight ?? meta.height) * 0.2).toFixed(2));

  return (
    <span
      className={['ore-mc-icon', className].filter(Boolean).join(' ')}
      title={title}
      aria-hidden="true"
      style={{
        width: `${wRem}rem`,
        height: `${hRem}rem`,
        backgroundColor: color,
        WebkitMaskImage: `url("${resolved}")`,
        maskImage: `url("${resolved}")`,
        ...style,
      }}
    />
  );
}

/* ==================== Official Gamepad / Keyboard / Mouse Button Glyphs ==================== */

export type OreLogicalButton =
  | 'A'
  | 'B'
  | 'X'
  | 'Y'
  | 'LB'
  | 'RB'
  | 'LT'
  | 'RT'
  | 'START'
  | 'SELECT'
  | 'BRACKET_OPEN'
  | 'BRACKET_CLOSE'
  | 'ENTER'
  | 'ESCAPE'
  | 'SPACE'
  | 'TAB'
  | 'MOUSE_LEFT'
  | 'MOUSE_RIGHT'
  | 'MOUSE_WHEEL';

export interface OreButtonGlyphProps {
  readonly button: OreLogicalButton;
  readonly inputMethod?: InputMethod;
  readonly swapAB?: boolean;
  readonly swapXY?: boolean;
  readonly sizeRem?: number;
  readonly className?: string;
}

const GAMEPAD_MAP: Readonly<Partial<Record<OreLogicalButton, string>>> = {
  A: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonA,
  B: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonB,
  X: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonX,
  Y: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonY,
  LB: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonLB,
  RB: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonRB,
  LT: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonLT,
  RT: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonRT,
  START: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonStart,
  SELECT: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonSelect,
  BRACKET_OPEN: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonLB,
  BRACKET_CLOSE: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonRB,
  ENTER: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonA,
  ESCAPE: BUTTON_ICON_GAMEPAD_MENUS.XboxButtonB,
};

const KEYBOARD_MAP: Readonly<Partial<Record<OreLogicalButton, { url: string; label: string }>>> = {
  A: { url: BUTTON_ICON_KEYBOARD.ENTER.url, label: 'Enter' },
  B: { url: BUTTON_ICON_KEYBOARD.ESCAPE.url, label: 'Esc' },
  X: { url: BUTTON_ICON_KEYBOARD.KEY_X.url, label: 'X' },
  Y: { url: BUTTON_ICON_KEYBOARD.KEY_Y.url, label: 'Y' },
  LB: { url: BUTTON_ICON_KEYBOARD.BRACKET_OPEN.url, label: '[' },
  RB: { url: BUTTON_ICON_KEYBOARD.BRACKET_CLOSE.url, label: ']' },
  LT: { url: BUTTON_ICON_KEYBOARD.KEY_Q.url, label: 'Q' },
  RT: { url: BUTTON_ICON_KEYBOARD.KEY_E.url, label: 'E' },
  BRACKET_OPEN: { url: BUTTON_ICON_KEYBOARD.BRACKET_OPEN.url, label: '[' },
  BRACKET_CLOSE: { url: BUTTON_ICON_KEYBOARD.BRACKET_CLOSE.url, label: ']' },
  ENTER: { url: BUTTON_ICON_KEYBOARD.ENTER.url, label: 'Enter' },
  ESCAPE: { url: BUTTON_ICON_KEYBOARD.ESCAPE.url, label: 'Esc' },
  SPACE: { url: BUTTON_ICON_KEYBOARD.SPACE.url, label: 'Space' },
  TAB: { url: BUTTON_ICON_KEYBOARD.TAB.url, label: 'Tab' },
  START: { url: BUTTON_ICON_KEYBOARD.ESCAPE.url, label: 'Esc' },
  SELECT: { url: BUTTON_ICON_KEYBOARD.TAB.url, label: 'Tab' },
};

const MOUSE_MAP: Readonly<Partial<Record<OreLogicalButton, string>>> = {
  MOUSE_LEFT: BUTTON_ICON_MOUSE.MOUSE_BUTTON_LEFT.url,
  MOUSE_RIGHT: BUTTON_ICON_MOUSE.MOUSE_BUTTON_RIGHT.url,
  MOUSE_WHEEL: BUTTON_ICON_MOUSE.MOUSE_WHEEL.url,
  A: BUTTON_ICON_MOUSE.MOUSE_BUTTON_LEFT.url,
  B: BUTTON_ICON_MOUSE.MOUSE_BUTTON_RIGHT.url,
};

export function OreButtonGlyph({
  button,
  inputMethod = InputMethod.Gamepad,
  swapAB = false,
  swapXY = false,
  sizeRem = 2.4,
  className,
}: OreButtonGlyphProps): React.ReactElement | null {
  if (inputMethod === InputMethod.Touch) return null;

  let effective: OreLogicalButton = button;
  if (swapAB && (effective === 'A' || effective === 'B')) {
    effective = effective === 'A' ? 'B' : 'A';
  }
  if (swapXY && (effective === 'X' || effective === 'Y')) {
    effective = effective === 'X' ? 'Y' : 'X';
  }

  if (
    button === 'MOUSE_LEFT' ||
    button === 'MOUSE_RIGHT' ||
    button === 'MOUSE_WHEEL' ||
    (inputMethod === InputMethod.Mouse && MOUSE_MAP[effective])
  ) {
    const mouseUrl = MOUSE_MAP[effective];
    if (mouseUrl) {
      return (
        <span
          className={['ore-mc-glyph-img', className].filter(Boolean).join(' ')}
          aria-hidden="true"
          style={{
            width: `${sizeRem}rem`,
            height: `${sizeRem}rem`,
            backgroundImage: `url("${resolveOreUrl(mouseUrl)}")`,
          }}
        />
      );
    }
  }

  if (inputMethod === InputMethod.Gamepad || inputMethod === InputMethod.GamepadAndMouse) {
    const gpUrl = GAMEPAD_MAP[effective];
    if (gpUrl) {
      return (
        <span
          className={['ore-mc-glyph-img', className].filter(Boolean).join(' ')}
          aria-hidden="true"
          style={{
            width: `${sizeRem}rem`,
            height: `${sizeRem}rem`,
            backgroundImage: `url("${resolveOreUrl(gpUrl)}")`,
          }}
        />
      );
    }
  }

  const kb = KEYBOARD_MAP[effective];
  if (kb) {
    return (
      <span
        className={['ore-mc-glyph-img', className].filter(Boolean).join(' ')}
        aria-hidden="true"
        title={kb.label}
        style={{
          width: `${sizeRem}rem`,
          height: `${sizeRem}rem`,
          backgroundImage: `url("${resolveOreUrl(kb.url)}")`,
        }}
      />
    );
  }

  return <span className={['ore-mc-keycap', className].filter(Boolean).join(' ')}>{effective}</span>;
}

/* ==================== OreActionButton (Internal Beveled Button) ==================== */

export interface OreActionButtonProps {
  readonly children?: React.ReactNode;
  readonly role?: SemanticRole;
  readonly onClick?: () => void;
  readonly disabled?: boolean;
  readonly flat?: boolean;
  readonly iconOnly?: boolean;
  readonly hovered?: boolean;
  readonly pressed?: boolean;
  readonly focused?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly title?: string;
  readonly testId?: string;
  readonly soundId?: VerifiedOreSoundId;
  readonly collectionId?: string;
}

export function OreActionButton({
  children,
  role = 'secondary',
  onClick,
  disabled = false,
  flat = false,
  iconOnly = false,
  hovered = false,
  pressed = false,
  focused = false,
  className,
  style,
  title,
  testId,
  soundId = 'random.click',
  collectionId,
}: OreActionButtonProps): React.ReactElement {
  const palette = useRolePalette(role, collectionId);
  const { play } = useSafeSound();

  const handleClick = (): void => {
    if (disabled) {
      play('ui.reject');
      return;
    }
    play(soundId);
    onClick?.();
  };

  return (
    <button
      type="button"
      data-testid={testId}
      title={title}
      disabled={disabled}
      onClick={handleClick}
      className={[
        'ore-mc-btn',
        flat ? 'is-flat' : '',
        iconOnly ? 'is-icon-only' : '',
        hovered ? 'is-hovered' : '',
        pressed ? 'is-pressed' : '',
        focused ? 'is-focused' : '',
        disabled ? 'is-disabled' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={
        {
          '--ore-btn-bg': palette.bg,
          '--ore-btn-hover': palette.bgHover,
          '--ore-btn-press': palette.bgPress,
          '--ore-btn-text': palette.text,
          '--ore-btn-shadow': palette.shadow,
          '--ore-btn-bevel-top': palette.bevelTop,
          ...style,
        } as React.CSSProperties
      }
    >
      {children}
    </button>
  );
}
