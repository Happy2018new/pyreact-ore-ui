import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useOptionalAnimation } from '../../core/animations';
import { buildPaperDollUrl, buildQrUrl, resolveOreUrl } from '../../core/assets';
import type { SemanticEmphasis, SemanticRoleOrInherit } from '../../core/theme';
import {
  BUTTON_ICON_GAMEPAD_GAMEPLAY,
  BUTTON_ICON_GAMEPAD_MENUS,
  BUTTON_ICON_KEYBOARD,
  BUTTON_ICON_MOUSE,
  BUTTON_ICON_SOLID_GAMEPAD_GLYPHS,
  MENUS_ICONS,
  type MenusIconName,
  type SolidGamepadButtonName,
  type SolidGamepadPlatform,
} from '../../generated/icons_menus';
import {
  cx,
  InteractivePrimitive,
  useEffectiveInputMode,
  useSemanticTokenClasses,
} from './primitives';
import { Typography } from './typography';

/* ==================== 23. Image ==================== */

export type ImageAspectRatioPreset = '16:9' | '10:3' | '1:1' | { readonly width: number; readonly height: number };

const ASPECT_RATIO_PCT: Record<'16:9' | '10:3' | '1:1', number> = {
  '16:9': (9 / 16) * 100,
  '10:3': (3 / 10) * 100,
  '1:1': 100,
};

export interface ImageProps {
  readonly src: string;
  readonly alt?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly imageRendering?: 'auto' | 'pixelated';
  readonly height?: string | number;
  readonly width?: string | number;
  readonly aspectRatio?: ImageAspectRatioPreset;
  readonly paddingTopPercentage?: number;
  readonly cover?: boolean;
  readonly isGrayscale?: boolean;
  readonly isAnimated?: boolean;
  readonly onLoad?: () => void;
  readonly onError?: () => void;
}

/**
 * T1 Element #23: `Image` (`index.js` `ap` / `rp` / `lp`).
 * Resolves all 9 Bedrock C++ URL schemes via `resolveOreUrl`, supporting aspect-ratio
 * boxes, `cover` background-image mode, `imageRendering="pixelated"`, and grayscale.
 */
function ImageBase({
  src,
  alt = '',
  className,
  style,
  imageRendering = 'auto',
  height,
  width,
  aspectRatio,
  paddingTopPercentage,
  cover = false,
  isGrayscale = false,
  isAnimated = false,
  onLoad,
  onError,
}: ImageProps): React.ReactElement {
  const resolved = resolveOreUrl(src);

  const computedPaddingTop =
    paddingTopPercentage !== undefined
      ? paddingTopPercentage
      : typeof aspectRatio === 'string'
        ? ASPECT_RATIO_PCT[aspectRatio]
        : aspectRatio
          ? (aspectRatio.height / aspectRatio.width) * 100
          : undefined;

  const renderCls = cx(
    imageRendering === 'pixelated' ? 'ore-image-pixelated' : 'ore-image-auto',
    isGrayscale && 'ore-image-grayscale',
  );

  if (computedPaddingTop !== undefined) {
    return (
      <div
        className={cx('ore-image-aspect', className)}
        style={{ width: width ?? '100%', height, ...style }}
        data-animated={isAnimated ? 'true' : undefined}
      >
        <div style={{ paddingTop: `${computedPaddingTop}%` }} />
        <div
          className={cx('ore-image-inner', cover && 'ore-image-cover', renderCls)}
          style={cover ? { backgroundImage: `url("${resolved}")` } : undefined}
        >
          {!cover && (
            <img
              src={resolved}
              alt={alt}
              onLoad={onLoad}
              onError={onError}
              className={renderCls}
              style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
            />
          )}
        </div>
      </div>
    );
  }

  if (cover) {
    return (
      <div
        role="img"
        aria-label={alt}
        className={cx('ore-image-cover', renderCls, className)}
        style={{
          width: width ?? '100%',
          height: height ?? '100%',
          backgroundImage: `url("${resolved}")`,
          ...style,
        }}
      />
    );
  }

  return (
    <img
      src={resolved}
      alt={alt}
      onLoad={onLoad}
      onError={onError}
      data-animated={isAnimated ? 'true' : undefined}
      className={cx(renderCls, className)}
      style={{ width, height, display: 'block', ...style }}
    />
  );
}

export const Image = Object.assign(ImageBase, {
  AspectRatio: {
    '16:9': '16:9' as const,
    '10:3': '10:3' as const,
    '1:1': '1:1' as const,
  },
});

/* ==================== 24. AsyncImage ==================== */

export type AsyncImageStatus = 'loading' | 'loaded' | 'fallback';

export interface AsyncImageProps extends Omit<ImageProps, 'onLoad' | 'onError'> {
  readonly fallbackSrc: string;
  readonly forceStatus?: AsyncImageStatus;
}

/**
 * T1 Element #24: `AsyncImage` (`index.js` `h6`).
 * Wraps `Image` with async loading shimmer skeleton and automatic `fallbackSrc` swap on error.
 */
export function AsyncImage({
  src,
  fallbackSrc,
  forceStatus,
  className,
  style,
  ...rest
}: AsyncImageProps): React.ReactElement {
  const [status, setStatus] = useState<AsyncImageStatus>('loading');

  useEffect(() => {
    setStatus('loading');
  }, [src]);

  const effectiveStatus = forceStatus ?? status;

  if (effectiveStatus === 'loading') {
    return (
      <div
        className={cx('ore-async-image-skeleton', className)}
        style={{ position: 'relative', ...style }}
        data-async-status="loading"
      >
        {/* Hidden loader probe */}
        {!forceStatus && (
          <img
            src={resolveOreUrl(src)}
            alt=""
            onLoad={() => setStatus('loaded')}
            onError={() => setStatus('fallback')}
            style={{ position: 'absolute', opacity: 0, width: 1, height: 1, pointerEvents: 'none' }}
          />
        )}
      </div>
    );
  }

  return (
    <Image
      {...rest}
      src={effectiveStatus === 'fallback' ? fallbackSrc : src}
      className={className}
      style={style}
      onError={() => setStatus('fallback')}
    />
  );
}

/* ==================== 25. AnimatedGifImage ==================== */

export interface AnimatedGifImageProps {
  readonly gifSrc: string;
  readonly imageSrc: string;
  readonly alt?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly aspectRatio?: ImageAspectRatioPreset;
  readonly disableAnimation?: boolean;
  readonly width?: string | number;
  readonly height?: string | number;
}

/**
 * T1 Element #25: `AnimatedGifImage` (`index.js` `TY`).
 * Pixelated Image switching between `gifSrc` and static `imageSrc` according to
 * `disableAnimation` and global `core.animation.screenAnimationEnabled`.
 */
export function AnimatedGifImage({
  gifSrc,
  imageSrc,
  alt = '',
  className,
  style,
  aspectRatio,
  disableAnimation = false,
  width,
  height,
}: AnimatedGifImageProps): React.ReactElement {
  const anim = useOptionalAnimation();
  const screenAnimOn = anim ? anim.screenAnimationEnabled : true;
  const playGif = !disableAnimation && screenAnimOn;

  return (
    <Image
      src={playGif ? gifSrc : imageSrc}
      alt={alt}
      aspectRatio={aspectRatio}
      imageRendering="pixelated"
      isAnimated={playGif}
      width={width}
      height={height}
      className={className}
      style={style}
    />
  );
}

/* ==================== 26. BackgroundImage ==================== */

export interface BackgroundImageProps {
  readonly src: string;
  readonly backgroundColor?: string;
  readonly transform?: string;
  readonly filter?: string;
  readonly imageClassName?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children?: React.ReactNode;
}

/**
 * T1 Element #26: `BackgroundImage` (`index.js` `y$` / `S$`).
 * Full-bleed absolute background layer supporting transform, filter, and backgroundColor.
 */
export function BackgroundImage({
  src,
  backgroundColor = '#1e1e1f',
  transform,
  filter,
  imageClassName,
  className,
  style,
  children,
}: BackgroundImageProps): React.ReactElement {
  const resolved = resolveOreUrl(src);
  return (
    <div
      className={cx('ore-bg-image-root', className)}
      style={{ backgroundColor, ...style }}
    >
      <div className="ore-bg-image-layer">
        <div
          className={cx('ore-image-cover', imageClassName)}
          style={{
            width: '100%',
            height: '100%',
            backgroundImage: `url("${resolved}")`,
            transform,
            filter,
          }}
        />
      </div>
      <div className="ore-bg-image-content">{children}</div>
    </div>
  );
}

/* ==================== 27. Icon (all 133 MENUS_ICONS + small mode) ==================== */

export interface IconProps {
  readonly name: MenusIconName;
  readonly type?: 'default' | 'small';
  readonly role?: SemanticRoleOrInherit;
  readonly variant?: SemanticEmphasis;
  readonly color?: string;
  readonly width?: string | number;
  readonly height?: string | number;
  readonly disabled?: boolean;
  readonly trimCanvas?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #27: `Icon` (`index.js` `gI` / `SP` / `CP` / `yP`).
 * Renders all 133 official Bedrock Menus icons via CSS `mask-image` + pixelated rendering
 * and semantic tinting, supporting `type="small"` on the 20 icons with small variants.
 */
export function Icon({
  name,
  type = 'default',
  role = 'inherit',
  variant = 'regular',
  color,
  width,
  height,
  disabled = false,
  trimCanvas = false,
  className,
  style,
}: IconProps): React.ReactElement {
  const entry = MENUS_ICONS[name];
  const useSmall = type === 'small' && 'smallMeta' in entry && entry.smallMeta !== undefined;
  const meta = useSmall
    ? (entry as typeof entry & { readonly smallMeta: typeof entry.defaultMeta }).smallMeta
    : entry.defaultMeta;

  const iconTokenClass = useSemanticTokenClasses(role, 'icon', {
    emphasis: variant,
    interactive: true,
  });

  const scaleDiv = meta.scale || 0.5;
  const rawW = trimCanvas ? meta.width : ('canvasWidth' in meta && meta.canvasWidth ? meta.canvasWidth : meta.width);
  const rawH = trimCanvas ? meta.height : ('canvasHeight' in meta && meta.canvasHeight ? meta.canvasHeight : meta.height);

  const computedW = width ?? `${Number((rawW / scaleDiv / 10).toFixed(3))}rem`;
  const computedH = height ?? `${Number((rawH / scaleDiv / 10).toFixed(3))}rem`;
  const maskW = `${Number((meta.width / scaleDiv / 10).toFixed(3))}rem`;
  const maskH = `${Number((meta.height / scaleDiv / 10).toFixed(3))}rem`;

  return (
    <div
      aria-hidden="true"
      data-icon-name={name}
      data-icon-type={useSmall ? 'small' : 'default'}
      className={cx('ore-icon', !color && iconTokenClass, disabled && 'disabled', className)}
      style={{
        width: computedW,
        height: computedH,
        backgroundColor: color,
        maskImage: `url("${meta.url}")`,
        WebkitMaskImage: `url("${meta.url}")`,
        maskSize: width || height ? 'contain' : `${maskW} ${maskH}`,
        WebkitMaskSize: width || height ? 'contain' : `${maskW} ${maskH}`,
        ...style,
      }}
    />
  );
}

export interface IconOrImageProps {
  readonly icon?: MenusIconName | React.ReactNode;
  readonly imageSource?: string;
  readonly disabled?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly className?: string;
}

export function IconOrImage({
  icon,
  imageSource,
  disabled,
  role = 'inherit',
  className,
}: IconOrImageProps): React.ReactElement | null {
  if (imageSource) {
    return (
      <Image
        src={imageSource}
        imageRendering="pixelated"
        isGrayscale={disabled}
        className={className}
        width="2.4rem"
        height="2.4rem"
      />
    );
  }
  if (!icon) return null;
  if (typeof icon === 'string' && icon in MENUS_ICONS) {
    return <Icon name={icon as MenusIconName} disabled={disabled} role={role} className={className} />;
  }
  return <span className={className}>{icon}</span>;
}

/* ==================== 28. SpriteAnimation ==================== */

export interface SpriteAnimationProps {
  readonly src: string;
  readonly frames: number;
  readonly duration: number;
  readonly width: number | string;
  readonly height: number | string;
  readonly repeat?: 'infinite' | number;
  readonly startFrame?: number;
  readonly imageRendering?: 'auto' | 'pixelated';
  readonly paused?: boolean;
  readonly disabled?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #28: `SpriteAnimation` (`index.js` `qO`).
 * Horizontal spritesheet animator driven by `@keyframes caa327c01ef79259bfeb` with `steps(frames - 1)`.
 */
export function SpriteAnimation({
  src,
  frames,
  duration,
  width,
  height,
  repeat = 'infinite',
  startFrame = 0,
  imageRendering = 'pixelated',
  paused = false,
  disabled = false,
  className,
  style,
}: SpriteAnimationProps): React.ReactElement | null {
  const anim = useOptionalAnimation();
  const animAllowed = anim ? anim.screenAnimationEnabled : true;
  if (disabled) return null;

  const wCss = typeof width === 'number' ? `${width}rem` : width;
  const hCss = typeof height === 'number' ? `${height}rem` : height;
  const safeFrames = Math.max(1, frames);
  const steps = Math.max(1, safeFrames - 1);
  const startPct = safeFrames > 1 ? (startFrame / (safeFrames - 1)) * 100 : 0;

  return (
    <div
      className={cx('ore-sprite-anim', className)}
      data-sprite-frames={safeFrames}
      style={{
        width: wCss,
        height: hCss,
        backgroundImage: `url("${resolveOreUrl(src)}")`,
        backgroundSize: `${safeFrames * 100}% 100%`,
        backgroundPosition: `${startPct}% 0`,
        imageRendering,
        animationName: animAllowed && !paused && safeFrames > 1 ? 'caa327c01ef79259bfeb' : 'none',
        animationDuration: `${duration}ms`,
        animationTimingFunction: `steps(${steps})`,
        animationIterationCount: repeat,
        animationPlayState: paused ? 'paused' : 'running',
        ...style,
      }}
    />
  );
}

/* ==================== 29. HighlightIcon ==================== */

const HIGHLIGHT_SHEEN_SPRITESHEET = '/hbui/assets/icon-highlight-spritesheet-87ec62988bf89f63558d.png';

export interface HighlightIconProps {
  readonly iconSrc: string;
  readonly selected?: boolean;
  readonly border?: boolean;
  readonly variant?: 'small' | 'large';
  readonly isGrayscale?: boolean;
  readonly className?: string;
}

/**
 * T1 Element #29: `HighlightIcon` (`index.js` `eA` / `QO`).
 * Framed `small` (2.4rem) / `large` (4.0rem) icon tile with official 8-frame 500ms highlight sheen sprite.
 */
export function HighlightIcon({
  iconSrc,
  selected = false,
  border = false,
  variant = 'small',
  isGrayscale = false,
  className,
}: HighlightIconProps): React.ReactElement {
  const borderClass = useSemanticTokenClasses('neutral', 'border');
  const isLarge = variant === 'large';
  const [animKey, setAnimKey] = useState(0);

  useEffect(() => {
    if (selected) {
      setAnimKey((k) => k + 1);
    }
  }, [selected]);

  return (
    <div
      className={cx(
        'ore-highlight-icon',
        isLarge ? 'ore-highlight-icon--large' : 'ore-highlight-icon--small',
        className,
      )}
    >
      <Image
        src={iconSrc}
        aspectRatio="1:1"
        imageRendering="pixelated"
        isGrayscale={isGrayscale}
        width="100%"
        height="100%"
      />
      {border && <div className={cx('ore-highlight-icon-border', borderClass)} />}
      {selected && (
        <div className="ore-highlight-icon-sheen" key={animKey}>
          <SpriteAnimation
            src={HIGHLIGHT_SHEEN_SPRITESHEET}
            frames={8}
            duration={500}
            width={isLarge ? '4rem' : '2.4rem'}
            height={isLarge ? '4rem' : '2.4rem'}
            repeat={1}
            imageRendering="pixelated"
          />
        </div>
      )}
    </div>
  );
}

/* ==================== 30. ButtonIcon ==================== */

export type ButtonIconGamepadFamily = SolidGamepadPlatform;
export type ButtonIconMenusXboxKey = keyof typeof BUTTON_ICON_GAMEPAD_MENUS;
export type ButtonIconKeyboardKey = keyof typeof BUTTON_ICON_KEYBOARD;
export type ButtonIconMouseKey = keyof typeof BUTTON_ICON_MOUSE;

export interface ButtonIconProps {
  /** Gamepad button glyph name (e.g. 'ButtonA', 'ButtonB', 'LeftShoulder', or Menus 'XboxButtonA') */
  readonly button?: SolidGamepadButtonName | ButtonIconMenusXboxKey;
  /** Keyboard key asset key ('ENTER', 'ESCAPE', 'KEY_E', 'SPACE', ...) or arbitrary label for 9-slice keycap */
  readonly keyCode?: ButtonIconKeyboardKey | (string & {});
  /** Mouse glyph ('MOUSE_BUTTON_LEFT' | 'MOUSE_BUTTON_RIGHT' | 'MOUSE_BUTTON_MIDDLE' | 'MOUSE_WHEEL' | 'MOUSE_MOVEMENT') */
  readonly mouseButton?: ButtonIconMouseKey;
  /** Controller family for gamepad glyphs */
  readonly platform?: ButtonIconGamepadFamily;
  /** Render context for Xbox glyphs ('menus' uses Menus Xbox PNGs, 'gameplay' uses Gameplay glyphs) */
  readonly context?: 'menus' | 'gameplay';
  /** Automatically pick glyph from active inputMode ('mouse'|'keyboard'|'touch'|'gamepad') when multiple bindings provided */
  readonly autoSwitchByInputMode?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

const SOLID_TO_MENUS_XBOX: Partial<Record<SolidGamepadButtonName, ButtonIconMenusXboxKey>> = {
  ButtonA: 'XboxButtonA',
  ButtonB: 'XboxButtonB',
  ButtonX: 'XboxButtonX',
  ButtonY: 'XboxButtonY',
  StartButton: 'XboxButtonStart',
  LeftShoulder: 'XboxButtonLB',
  RightShoulder: 'XboxButtonRB',
  LeftShoulder2: 'XboxButtonLT',
  RightShoulder2: 'XboxButtonRT',
  DpadUp: 'XboxButtonUp',
  DpadDown: 'XboxButtonDown',
  DpadLeft: 'XboxButtonLeft',
  DpadRight: 'XboxButtonRight',
  LeftStick: 'XboxButtonL3',
  RightStick: 'XboxButtonR3',
};

/**
 * T1 Element #30: `ButtonIcon` (`index.js` `kE`/`IE`/`xE`/`NE`).
 * Supports Xbox, PS4, PS5, Switch, 41 Keyboard PNGs + 9-slice generic keycap, and 5 Mouse glyphs,
 * with automatic device switching by `inputMode`.
 */
export function ButtonIcon({
  button,
  keyCode,
  mouseButton,
  platform = 'xbox',
  context = 'menus',
  autoSwitchByInputMode = false,
  className,
  style,
}: ButtonIconProps): React.ReactElement | null {
  const { mode } = useEffectiveInputMode();

  const effectiveKind: 'gamepad' | 'keyboard' | 'mouse' | 'touch' = useMemo(() => {
    if (autoSwitchByInputMode) {
      if (mode === 'touch') return 'touch';
      if (mode === 'gamepad' && button) return 'gamepad';
      if (mode === 'keyboard' && keyCode) return 'keyboard';
      if (mode === 'mouse' && mouseButton) return 'mouse';
      if (mode === 'mouse' && keyCode) return 'keyboard';
    }
    if (button) return 'gamepad';
    if (mouseButton) return 'mouse';
    if (keyCode) return 'keyboard';
    return 'gamepad';
  }, [autoSwitchByInputMode, mode, button, keyCode, mouseButton]);

  if (effectiveKind === 'touch') {
    return (
      <span
        className={cx('ore-button-icon-generic-keycap menus', className)}
        style={{ fontSize: '1.1rem', ...style }}
        data-button-icon-kind="touch"
      >
        TAP
      </span>
    );
  }

  if (effectiveKind === 'mouse' && mouseButton) {
    const asset = BUTTON_ICON_MOUSE[mouseButton];
    return (
      <div
        className={cx('ore-button-icon menus', className)}
        data-button-icon-kind="mouse"
        data-button-icon-key={mouseButton}
        style={{
          width: asset.width,
          height: asset.height,
          backgroundImage: `url("${asset.url}")`,
          backgroundSize: asset.backgroundSize,
          ...style,
        }}
      />
    );
  }

  if (effectiveKind === 'keyboard' && keyCode) {
    if (keyCode in BUTTON_ICON_KEYBOARD) {
      const asset = BUTTON_ICON_KEYBOARD[keyCode as ButtonIconKeyboardKey];
      return (
        <div
          className={cx('ore-button-icon menus', className)}
          data-button-icon-kind="keyboard"
          data-button-icon-key={keyCode}
          style={{
            width: asset.width,
            height: asset.height,
            backgroundImage: `url("${asset.url}")`,
            backgroundSize: asset.backgroundSize,
            ...style,
          }}
        />
      );
    }
    return (
      <span
        className={cx('ore-button-icon-generic-keycap menus', className)}
        data-button-icon-kind="keyboard-generic"
        style={style}
      >
        {keyCode}
      </span>
    );
  }

  // Gamepad glyph lookup (Xbox Menus/Gameplay, PS4, PS5, Switch)
  const targetButton = button ?? 'ButtonA';
  if (platform === 'xbox') {
    const xboxMenusKey =
      targetButton in BUTTON_ICON_GAMEPAD_MENUS
        ? (targetButton as ButtonIconMenusXboxKey)
        : SOLID_TO_MENUS_XBOX[targetButton as SolidGamepadButtonName];
    if (xboxMenusKey) {
      const url =
        context === 'gameplay' && xboxMenusKey in BUTTON_ICON_GAMEPAD_GAMEPLAY
          ? BUTTON_ICON_GAMEPAD_GAMEPLAY[xboxMenusKey as keyof typeof BUTTON_ICON_GAMEPAD_GAMEPLAY]
          : BUTTON_ICON_GAMEPAD_MENUS[xboxMenusKey];
      return (
        <div
          className={cx('ore-button-icon menus', className)}
          data-button-icon-kind="gamepad"
          data-button-icon-platform="xbox"
          style={{
            width: '2.4rem',
            height: '2.4rem',
            backgroundImage: `url("${url}")`,
            backgroundSize: 'contain',
            ...style,
          }}
        />
      );
    }
  }

  const solidKey: SolidGamepadButtonName =
    targetButton in BUTTON_ICON_SOLID_GAMEPAD_GLYPHS[platform]
      ? (targetButton as SolidGamepadButtonName)
      : 'ButtonA';
  const glyph = BUTTON_ICON_SOLID_GAMEPAD_GLYPHS[platform][solidKey];

  return (
    <div
      className={cx('ore-button-icon menus', className)}
      data-button-icon-kind="gamepad"
      data-button-icon-platform={platform}
      style={{
        width: `${Number((glyph.width * 0.2).toFixed(2))}rem`,
        height: `${Number((glyph.height * 0.2).toFixed(2))}rem`,
        minWidth: '2.2rem',
        minHeight: '2.2rem',
        backgroundImage: `url("${glyph.url}")`,
        backgroundSize: 'contain',
        ...style,
      }}
    />
  );
}

/* ==================== 31. PlayerAvatar ==================== */

export const PLAYER_AVATAR_VARIANT_SIZES = {
  small: 2.4,
  medium: 3.2,
  large: 5.2,
  jumbo: 10.2,
} as const;

export type PlayerAvatarVariant = keyof typeof PLAYER_AVATAR_VARIANT_SIZES;
export type PlayerAvatarStatus = 'online' | 'offline' | 'in_game' | 'away';

const DEFAULT_AVATAR_FALLBACK = '/hbui/assets/no-player-profile-d13a75350a6a889e7e8b.png';

export interface PlayerAvatarProps {
  readonly src?: string;
  readonly variant?: PlayerAvatarVariant;
  readonly status?: PlayerAvatarStatus;
  readonly statusBadge?: PlayerAvatarStatus;
  readonly identityBadge?: 'none' | 'xbox' | 'playstation' | 'switch';
  readonly grayscaleAvatar?: boolean;
  readonly usePersonaPicRendering?: boolean;
  readonly shouldShowNewStatus?: boolean;
  readonly hideStatusBadge?: boolean;
  readonly className?: string;
  readonly testid?: string;
}

/**
 * T1 Element #31: `PlayerAvatar` (`index.js` `gP` / `gP.List` / `PartyAvatarGrid` NA).
 */
function PlayerAvatarBase({
  src,
  variant = 'medium',
  status,
  statusBadge,
  identityBadge = 'none',
  grayscaleAvatar = false,
  usePersonaPicRendering = false,
  shouldShowNewStatus = false,
  hideStatusBadge = false,
  className,
  testid,
}: PlayerAvatarProps): React.ReactElement {
  const effectiveStatus = status ?? statusBadge ?? 'offline';
  const sizeRem = PLAYER_AVATAR_VARIANT_SIZES[variant];
  const borderClass = useSemanticTokenClasses('neutral', 'border');
  const [errored, setErrored] = useState(false);

  const imgSrc = !src || errored ? DEFAULT_AVATAR_FALLBACK : resolveOreUrl(src);
  const isPixelated = !src || errored || usePersonaPicRendering;
  const showStatus = !hideStatusBadge && effectiveStatus !== 'offline';
  const showIdentity = identityBadge !== 'none';

  return (
    <div
      className={cx('ore-player-avatar', borderClass, className)}
      style={{ width: `${sizeRem}rem`, height: `${sizeRem}rem` }}
      data-testid={testid ? `player-avatar-${testid}` : `player-avatar-${variant}`}
    >
      <img
        src={imgSrc}
        alt=""
        onError={() => setErrored(true)}
        className={cx(
          'ore-player-avatar-img',
          isPixelated && 'ore-image-pixelated',
          grayscaleAvatar && effectiveStatus === 'offline' && 'ore-image-grayscale',
        )}
      />
      {showStatus && (
        <div
          className={cx(
            'ore-player-avatar-status',
            `ore-player-avatar-status--${effectiveStatus}`,
            shouldShowNewStatus && 'ore-player-avatar-status--new',
          )}
          title={effectiveStatus}
        />
      )}
      {showIdentity && (
        <div className="ore-player-avatar-identity" title={identityBadge}>
          {identityBadge === 'xbox' ? 'X' : identityBadge === 'playstation' ? 'P' : 'N'}
        </div>
      )}
    </div>
  );
}

export interface PlayerAvatarListProps {
  readonly membersToShow?: number;
  readonly playerXuids: readonly string[];
  readonly profileImageUrls: readonly string[];
}

function PlayerAvatarList({
  membersToShow = 4,
  playerXuids,
  profileImageUrls,
}: PlayerAvatarListProps): React.ReactElement {
  const bgClass = useSemanticTokenClasses('neutral', 'background');
  const borderClass = useSemanticTokenClasses('neutral', 'border');
  const visible = playerXuids.slice(0, membersToShow);
  const extra = playerXuids.length - visible.length;

  return (
    <div className="ore-player-avatar-list">
      {visible.map((xuid, idx) => (
        <PlayerAvatarBase
          key={xuid}
          testid={xuid}
          src={profileImageUrls[idx] ?? ''}
          status="offline"
          variant="small"
          className={idx > 0 ? 'ore-player-avatar-list-overlap' : undefined}
        />
      ))}
      {extra > 0 && (
        <div className={cx('ore-player-avatar-overflow', bgClass, borderClass)}>
          <Typography type="captionShort" role="neutral">
            +{extra}
          </Typography>
        </div>
      )}
    </div>
  );
}

export function PartyAvatarGrid({
  profileImageUrls,
  sizeRem = 5.2,
}: {
  readonly profileImageUrls: readonly string[];
  readonly sizeRem?: number;
}): React.ReactElement {
  const cells = profileImageUrls.slice(0, 4);
  const borderClass = useSemanticTokenClasses('neutral', 'border');
  return (
    <div
      className={cx('ore-player-avatar', borderClass)}
      style={{
        width: `${sizeRem}rem`,
        height: `${sizeRem}rem`,
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gridTemplateRows: '1fr 1fr',
      }}
    >
      {[0, 1, 2, 3].map((i) => (
        <img
          key={i}
          src={cells[i] ? resolveOreUrl(cells[i]) : DEFAULT_AVATAR_FALLBACK}
          alt=""
          className="ore-player-avatar-img ore-image-pixelated"
        />
      ))}
    </div>
  );
}

export const PlayerAvatar = Object.assign(PlayerAvatarBase, {
  VARIANT_SIZES: PLAYER_AVATAR_VARIANT_SIZES,
  List: PlayerAvatarList,
  PartyGrid: PartyAvatarGrid,
});

/* ==================== 32. QRCode ==================== */

export interface QRCodeProps {
  readonly qrCodeSrc: string;
  readonly foregroundColor?: string;
  readonly backgroundColor?: string;
  readonly width?: string | number;
  readonly height?: string | number;
  readonly className?: string;
}

function renderFallbackQrSvg(payload: string, fg: string, bg: string): React.ReactElement {
  const size = 21;
  let hash = 2166136261;
  for (let i = 0; i < payload.length; i++) {
    hash ^= payload.charCodeAt(i);
    hash = Math.imul(hash, 16777619);
  }
  const cells: React.ReactElement[] = [];
  const isFinder = (r: number, c: number): boolean => {
    const inCorner =
      (r < 7 && c < 7) || (r < 7 && c >= size - 7) || (r >= size - 7 && c < 7);
    if (!inCorner) return false;
    const lr = r < 7 ? r : r - (size - 7);
    const lc = c < 7 ? c : c - (size - 7);
    return (
      lr === 0 || lr === 6 || lc === 0 || lc === 6 || (lr >= 2 && lr <= 4 && lc >= 2 && lc <= 4)
    );
  };
  for (let r = 0; r < size; r++) {
    for (let c = 0; c < size; c++) {
      const bit = isFinder(r, c) || (((hash ^ (r * 73856093) ^ (c * 19349663)) >>> 0) % 3 === 0);
      if (bit) {
        cells.push(<rect key={`${r}-${c}`} x={c} y={r} width={1} height={1} fill={fg} />);
      }
    }
  }
  return (
    <svg
      viewBox={`0 0 ${size} ${size}`}
      shapeRendering="crispEdges"
      style={{ width: '100%', height: '100%', display: 'block', backgroundColor: bg }}
    >
      {cells}
    </svg>
  );
}

/**
 * T1 Element #32: `QRCode` (`index.js` `mL`).
 * Pixelated 1:1 QR code requesting live `qr://` gateway URL with deterministic SVG fallback.
 */
export function QRCode({
  qrCodeSrc,
  foregroundColor = '#ffffff',
  backgroundColor = '#313233',
  width = '12rem',
  height = '12rem',
  className,
}: QRCodeProps): React.ReactElement {
  const [imgFailed, setImgFailed] = useState(false);
  const url = useMemo(
    () =>
      qrCodeSrc.startsWith('qr://')
        ? resolveOreUrl(
            `${qrCodeSrc}${qrCodeSrc.includes('?') ? '&' : '?'}foregroundColor=${encodeURIComponent(
              foregroundColor,
            )}&backgroundColor=${encodeURIComponent(backgroundColor)}`,
          )
        : buildQrUrl(qrCodeSrc, { foregroundColor, backgroundColor }),
    [qrCodeSrc, foregroundColor, backgroundColor],
  );

  useEffect(() => {
    setImgFailed(false);
  }, [url]);

  return (
    <div
      className={cx('ore-qr-code', className)}
      style={{ width, height, backgroundColor }}
      data-qr-payload={qrCodeSrc}
    >
      {imgFailed ? (
        renderFallbackQrSvg(qrCodeSrc, foregroundColor, backgroundColor)
      ) : (
        <img
          src={url}
          alt={`QR code: ${qrCodeSrc}`}
          onError={() => setImgFailed(true)}
          className="ore-image-pixelated"
          style={{ width: '100%', height: '100%', display: 'block' }}
        />
      )}
    </div>
  );
}

/* ==================== 33. PaperDoll ==================== */

const FALLBACK_DOLL_STEVE = '/hbui/assets/steve-doll-ae6ffc3931ec3e0f5e22.png';
const FALLBACK_DOLL_ALEX = '/hbui/assets/alex-doll-e10977ba32e09f9089c3.png';

export interface PaperDollProps {
  readonly skinKey?: string;
  readonly sizeInRem?: number;
  readonly referenceHeightInRem?: number;
  readonly rotationDegreesRef?: React.MutableRefObject<number>;
  readonly disableRotation?: boolean;
  readonly enabled?: boolean;
  readonly onDragX?: (deltaDegrees: number) => void;
  readonly className?: string;
}

/**
 * T1 Element #33: `PaperDoll` (`index.js` `$8`).
 * 3D character render via `paperdoll://` protocol (with Steve/Alex official sprite fallback),
 * interactive horizontal mouse/touch drag rotation with smooth inertia, and idle bob.
 */
export function PaperDoll({
  skinKey = 'player',
  sizeInRem = 16,
  referenceHeightInRem = 16,
  rotationDegreesRef,
  disableRotation = false,
  enabled = true,
  onDragX,
  className,
}: PaperDollProps): React.ReactElement {
  const anim = useOptionalAnimation();
  const animOn = anim ? anim.screenAnimationEnabled : true;
  const [rotation, setRotation] = useState(0);
  const [dragging, setDragging] = useState(false);
  const [loaded, setLoaded] = useState(false);
  const [useFallback, setUseFallback] = useState(false);

  const lastXRef = useRef<number | null>(null);
  const velocityRef = useRef(0);
  const rafRef = useRef<number | null>(null);

  const paperDollUrl = useMemo(
    () =>
      buildPaperDollUrl(skinKey, {
        width: Math.round(sizeInRem * 10),
        height: Math.round(referenceHeightInRem * 12),
        referenceHeight: Math.round(referenceHeightInRem * 10),
      }),
    [skinKey, sizeInRem, referenceHeightInRem],
  );

  const fallbackImg = skinKey.toLowerCase().includes('alex') ? FALLBACK_DOLL_ALEX : FALLBACK_DOLL_STEVE;

  useEffect(() => {
    setUseFallback(false);
    setLoaded(false);
  }, [paperDollUrl]);

  useEffect(() => {
    if (rotationDegreesRef) rotationDegreesRef.current = rotation;
  }, [rotation, rotationDegreesRef]);

  useEffect(() => {
    return () => {
      if (rafRef.current !== null) cancelAnimationFrame(rafRef.current);
    };
  }, []);

  const startInertia = (): void => {
    if (!animOn) return;
    const step = (): void => {
      if (Math.abs(velocityRef.current) < 0.15) {
        velocityRef.current = 0;
        rafRef.current = null;
        return;
      }
      velocityRef.current *= 0.92;
      setRotation((prev) => prev + velocityRef.current);
      rafRef.current = requestAnimationFrame(step);
    };
    if (rafRef.current !== null) cancelAnimationFrame(rafRef.current);
    rafRef.current = requestAnimationFrame(step);
  };

  const handlePointerDown = (e: React.PointerEvent<HTMLDivElement>): void => {
    if (disableRotation || !enabled) return;
    e.currentTarget.setPointerCapture(e.pointerId);
    lastXRef.current = e.clientX;
    velocityRef.current = 0;
    setDragging(true);
  };

  const handlePointerMove = (e: React.PointerEvent<HTMLDivElement>): void => {
    if (!dragging || lastXRef.current === null || disableRotation) return;
    const dx = e.clientX - lastXRef.current;
    lastXRef.current = e.clientX;
    const deltaDeg = dx * 0.9;
    velocityRef.current = deltaDeg;
    setRotation((prev) => prev + deltaDeg);
    onDragX?.(deltaDeg);
  };

  const handlePointerUp = (): void => {
    if (!dragging) return;
    setDragging(false);
    lastXRef.current = null;
    startInertia();
  };

  // Visual 3D-feel perspective transform while dragging
  const normalizedDeg = ((rotation % 360) + 360) % 360;
  const skewDeg = Math.sin((normalizedDeg * Math.PI) / 180) * 18;
  const scaleX = Math.cos((normalizedDeg * Math.PI) / 180) >= 0 ? 1 : -1;

  return (
    <div
      className={cx(
        'ore-paper-doll',
        !disableRotation && enabled && 'ore-paper-doll--rotatable',
        dragging && 'ore-paper-doll--dragging',
        className,
      )}
      style={{ width: `${sizeInRem}rem`, height: `${referenceHeightInRem}rem` }}
      onPointerDown={handlePointerDown}
      onPointerMove={handlePointerMove}
      onPointerUp={handlePointerUp}
      onPointerCancel={handlePointerUp}
      data-paperdoll-state={dragging ? 'dragging' : Math.abs(velocityRef.current) > 0.15 ? 'inertia_spinning' : 'idle'}
    >
      <div
        className={cx('ore-paper-doll-stage', animOn && !dragging && 'ore-paper-doll-bob')}
        style={{
          width: '100%',
          height: '100%',
          opacity: loaded || useFallback ? 1 : 0.85,
          transform: `perspective(60rem) rotateY(${skewDeg.toFixed(1)}deg) scaleX(${scaleX})`,
        }}
      >
        <img
          src={useFallback ? fallbackImg : paperDollUrl}
          alt={`PaperDoll (${skinKey})`}
          draggable={false}
          onLoad={() => setLoaded(true)}
          onError={() => setUseFallback(true)}
          className="ore-image-pixelated"
          style={{ maxWidth: '100%', maxHeight: '100%', objectFit: 'contain' }}
        />
      </div>
      {!disableRotation && (
        <Typography type="captionTiny" variant="dimmest" align="center" style={{ marginTop: '0.4rem' }}>
          ↔ Drag to rotate ({Math.round(normalizedDeg)}°)
        </Typography>
      )}
    </div>
  );
}

/* ==================== 34. VideoPreview ==================== */

export type TouchControlSchemeId = 'crosshair' | 'touch' | 'classic';

export interface TouchControlSchemeOption {
  readonly id: TouchControlSchemeId;
  readonly label: string;
  readonly description: string;
  readonly videoSrc: string;
}

export const TOUCH_CONTROL_SCHEMES: readonly TouchControlSchemeOption[] = [
  {
    id: 'crosshair',
    label: 'Joystick & Aim Crosshair',
    description: 'Use a virtual joystick to move and aim with the center crosshair.',
    videoSrc: '/hbui/assets/video_crosshair-769700a7dcf993b51540.webm',
  },
  {
    id: 'touch',
    label: 'Joystick & Tap to Interact',
    description: 'Move with joystick and tap directly on blocks or entities to interact.',
    videoSrc: '/hbui/assets/video_touch-e502156be0cd302bbb87.webm',
  },
  {
    id: 'classic',
    label: 'D-Pad & Tap to Interact',
    description: 'Classic Bedrock directional pad with direct touch-to-interact controls.',
    videoSrc: '/hbui/assets/video_classic-fbc33acf7b3125a15262.webm',
  },
] as const;

export interface VideoPreviewProps {
  readonly value?: TouchControlSchemeId;
  readonly onChange?: (scheme: TouchControlSchemeId) => void;
  readonly role?: SemanticRoleOrInherit;
  readonly className?: string;
}

/**
 * T1 Element #34: `VideoPreview` (`index.js` `H0`).
 * Loops official Bedrock WebM touch-control preview clips paired with scheme selector buttons.
 */
export function VideoPreview({
  value: controlledValue,
  onChange,
  role = 'neutral',
  className,
}: VideoPreviewProps): React.ReactElement {
  const [internalScheme, setInternalScheme] = useState<TouchControlSchemeId>('crosshair');
  const activeId = controlledValue ?? internalScheme;
  const active = TOUCH_CONTROL_SCHEMES.find((s) => s.id === activeId) ?? TOUCH_CONTROL_SCHEMES[0];
  const anim = useOptionalAnimation();
  const animOn = anim ? anim.screenAnimationEnabled : true;
  const videoRef = useRef<HTMLVideoElement>(null);

  useEffect(() => {
    const v = videoRef.current;
    if (!v) return;
    if (animOn) {
      void v.play().catch(() => undefined);
    } else {
      v.pause();
    }
  }, [animOn, active.videoSrc]);

  const handleSelect = (id: TouchControlSchemeId): void => {
    if (controlledValue === undefined) setInternalScheme(id);
    onChange?.(id);
  };

  return (
    <div className={cx('ore-video-preview', className)}>
      <div className="ore-video-preview-frame">
        <video
          ref={videoRef}
          key={active.videoSrc}
          src={active.videoSrc}
          loop
          muted
          autoPlay={animOn}
          playsInline
          className="ore-video-preview-el"
        />
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
        {TOUCH_CONTROL_SCHEMES.map((opt) => {
          const isSelected = opt.id === activeId;
          return (
            <InteractivePrimitive
              key={opt.id}
              data-testid="select-touch-control-button"
              selected={isSelected}
              onClick={() => handleSelect(opt.id)}
              className={cx(
                'ore-option-panel ore-option-panel--bordered',
                isSelected ? 'vanilla-primary-background' : 'vanilla-neutral80-background-interactive',
                'vanilla-neutral-border',
              )}
              style={{ padding: '0.8rem 1.2rem' }}
            >
              <Typography type="body" role={isSelected ? 'primary' : role}>
                {opt.label}
              </Typography>
              <Typography type="captionShort" variant="dimmer" role={isSelected ? 'primary' : role}>
                {opt.description}
              </Typography>
            </InteractivePrimitive>
          );
        })}
      </div>
    </div>
  );
}
