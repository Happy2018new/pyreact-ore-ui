import React, { useCallback, useEffect, useRef, useState } from 'react';
import { useOptionalAnimation } from '../../core/animations';
import { resolveOreUrl } from '../../core/assets';
import type { Facet } from '../../core/facet';
import { MinecraftFormattedText } from '../../core/locale';
import {
  BUTTON_ICON_GAMEPAD_GAMEPLAY,
  BUTTON_ICON_KEYBOARD,
  BUTTON_ICON_MOUSE,
  BUTTON_ICON_SOLID_GAMEPAD_GLYPHS,
  MENUS_ICONS,
  type SolidGamepadButtonName,
  type SolidGamepadPlatform,
} from '../../generated/icons_menus';
import { InternalPanel } from './PanelsAndContainers';
import {
  useGameplayInputMode,
  useMaybeFacet,
  useSafeGameplaySound,
  type GameplayInputMode,
} from './types';

/* ==================== 31: OreTypography & Spacing ==================== */

export type OreTypographyType =
  | 'header1'
  | 'header2'
  | 'header3'
  | 'header4'
  | 'header4B'
  | 'header5'
  | 'header5B'
  | 'sectionHeader'
  | 'subtitle1'
  | 'subtitle2'
  | 'body'
  | 'paragraphs'
  | 'captionTiny'
  | 'captionShort'
  | 'captionLong'
  | 'editorCaption'
  | 'editorHeader'
  | 'primaryButton'
  | 'secondaryButton'
  | 'destructiveButton';

export interface OreTypographyProps {
  readonly type?: OreTypographyType;
  readonly align?: 'left' | 'center' | 'right';
  readonly shadow?: boolean;
  readonly variant?: 'regular' | 'dimmer' | 'dimmest';
  readonly ellipsis?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children?: React.ReactNode;
}

function OreTypographyBase({
  type = 'body',
  align = 'left',
  shadow = false,
  variant = 'regular',
  ellipsis = false,
  className,
  style,
  children,
}: OreTypographyProps): React.ReactElement {
  return (
    <div
      className={[
        'gd-ore-typo',
        `gd-ore-typo--${type}`,
        `gd-ore-typo--${align}`,
        shadow ? 'gd-ore-typo--shadow' : '',
        variant === 'dimmer' ? 'gd-ore-typo--dimmer' : '',
        variant === 'dimmest' ? 'gd-ore-typo--dimmest' : '',
        ellipsis ? 'gd-ore-typo--ellipsis' : '',
        className ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
      style={style}
    >
      {typeof children === 'string' ? (
        <MinecraftFormattedText text={children} shadow={shadow} />
      ) : (
        children
      )}
    </div>
  );
}

function OreTypographyFormattingCodes({
  text,
  shadow = false,
}: {
  readonly text: string;
  readonly shadow?: boolean;
}): React.ReactElement {
  return <MinecraftFormattedText text={text} shadow={shadow} />;
}

export const OreTypography = Object.assign(OreTypographyBase, {
  FormattingCodes: OreTypographyFormattingCodes,
});

export type OreSpacingSize = 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8;

export interface SpacingProps {
  readonly size: OreSpacingSize | Facet<OreSpacingSize>;
  readonly className?: string;
}

export function Spacing({ size, className }: SpacingProps): React.ReactElement {
  const resolvedSize = useMaybeFacet<OreSpacingSize>(size, 2);
  return <div className={[`gd-spacing-${resolvedSize}`, className ?? ''].filter(Boolean).join(' ')} />;
}

/* ==================== 28: FlexPaddingContainer ==================== */

export interface FlexPaddingContainerProps {
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function FlexPaddingContainer({
  children,
  className,
  style,
}: FlexPaddingContainerProps): React.ReactElement {
  return (
    <div className={['gd-flex-padding', className].filter(Boolean).join(' ')} style={style}>
      {children}
    </div>
  );
}

/* ==================== 20: ContainerScrollableGrid & ContainerScrollBar ==================== */

export interface ContainerGridSize {
  readonly visibleWidth: string;
  readonly visibleHeight: string;
  readonly contentHeight?: string;
}

export interface ContainerScrollableGridProps {
  readonly children?: React.ReactNode;
  readonly gridSize: ContainerGridSize | Facet<ContainerGridSize>;
  readonly scrollViewRef?: React.RefObject<HTMLDivElement>;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function ContainerScrollableGrid({
  children,
  gridSize,
  scrollViewRef,
  className,
  style,
}: ContainerScrollableGridProps): React.ReactElement {
  const size = useMaybeFacet<ContainerGridSize>(gridSize, {
    visibleWidth: '34.2rem',
    visibleHeight: '11.4rem',
  });
  const internalRef = useRef<HTMLDivElement>(null);
  const viewRef = scrollViewRef ?? internalRef;
  const trackRef = useRef<HTMLDivElement>(null);

  const [thumbPct, setThumbPct] = useState<{ top: number; height: number; scrollable: boolean }>({
    top: 0,
    height: 100,
    scrollable: false,
  });

  const syncMetrics = useCallback(() => {
    const el = viewRef.current;
    if (!el) return;
    const { scrollTop, scrollHeight, clientHeight } = el;
    if (scrollHeight <= clientHeight + 1) {
      setThumbPct({ top: 0, height: 100, scrollable: false });
      return;
    }
    const ratio = clientHeight / scrollHeight;
    const heightPct = Math.max(15, ratio * 100);
    const maxScroll = scrollHeight - clientHeight;
    const topPct = maxScroll > 0 ? (scrollTop / maxScroll) * (100 - heightPct) : 0;
    setThumbPct({ top: topPct, height: heightPct, scrollable: true });
  }, [viewRef]);

  useEffect(() => {
    syncMetrics();
    const id = window.setTimeout(syncMetrics, 60);
    return () => window.clearTimeout(id);
  }, [syncMetrics, children, size.visibleHeight, size.visibleWidth]);

  const handleTrackPointer = (clientY: number): void => {
    const el = viewRef.current;
    const track = trackRef.current;
    if (!el || !track) return;
    const rect = track.getBoundingClientRect();
    if (rect.height <= 0) return;
    const ratio = Math.min(1, Math.max(0, (clientY - rect.top) / rect.height));
    el.scrollTop = ratio * (el.scrollHeight - el.clientHeight);
    syncMetrics();
  };

  return (
    <div className={['gd-container-scroll-grid', className].filter(Boolean).join(' ')} style={style}>
      <div
        className="gd-container-scroll-viewport-wrap"
        style={{ width: size.visibleWidth, height: size.visibleHeight }}
      >
        <div
          ref={viewRef}
          className="gd-container-scroll-viewport"
          style={{ width: '100%', height: '100%' }}
          onScroll={syncMetrics}
        >
          <div className="gd-container-scroll-items">{children}</div>
        </div>
        <div className="gd-container-scroll-border" aria-hidden="true" />
      </div>

      {thumbPct.scrollable && (
        <div
          ref={trackRef}
          className="gd-container-scrollbar-track"
          style={{ height: size.visibleHeight }}
          onPointerDown={(e) => {
            e.currentTarget.setPointerCapture(e.pointerId);
            handleTrackPointer(e.clientY);
          }}
          onPointerMove={(e) => {
            if (e.buttons === 0) return;
            handleTrackPointer(e.clientY);
          }}
        >
          <div className="gd-container-scrollbar-rail">
            <div
              className="gd-container-scrollbar-thumb"
              style={{
                top: `${thumbPct.top}%`,
                height: `${thumbPct.height}%`,
              }}
            />
          </div>
        </div>
      )}
    </div>
  );
}

/* ==================== 21: ScrollView & MouseScrollbar ==================== */

export interface ScrollViewProps {
  readonly children?: React.ReactNode;
  readonly horizontal?: boolean;
  readonly floating?: boolean;
  readonly scrollingContainerRef?: React.RefObject<HTMLDivElement>;
  readonly scrollViewSafeZoneBottom?: number;
  readonly inputMode?: GameplayInputMode;
  readonly 'data-testid'?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function ScrollView({
  children,
  horizontal = false,
  floating = false,
  scrollingContainerRef,
  scrollViewSafeZoneBottom = 0,
  inputMode,
  'data-testid': testId = 'scroll-view',
  className,
  style,
}: ScrollViewProps): React.ReactElement {
  const { isTouch } = useGameplayInputMode(inputMode);
  const internalRef = useRef<HTMLDivElement>(null);
  const contentRef = scrollingContainerRef ?? internalRef;
  const trackRef = useRef<HTMLDivElement>(null);
  const [scrollingActive, setScrollingActive] = useState(false);
  const fadeTimerRef = useRef<number | null>(null);

  const [metrics, setMetrics] = useState<{ pos: number; size: number; scrollable: boolean }>({
    pos: 0,
    size: 100,
    scrollable: false,
  });

  const recompute = useCallback(() => {
    const el = contentRef.current;
    if (!el) return;
    if (horizontal) {
      const { scrollLeft, scrollWidth, clientWidth } = el;
      if (scrollWidth <= clientWidth + 1) {
        setMetrics({ pos: 0, size: 100, scrollable: false });
        return;
      }
      const sizePct = Math.max(15, (clientWidth / scrollWidth) * 100);
      const maxS = scrollWidth - clientWidth;
      const posPct = maxS > 0 ? (scrollLeft / maxS) * (100 - sizePct) : 0;
      setMetrics({ pos: posPct, size: sizePct, scrollable: true });
    } else {
      const { scrollTop, scrollHeight, clientHeight } = el;
      if (scrollHeight <= clientHeight + 1) {
        setMetrics({ pos: 0, size: 100, scrollable: false });
        return;
      }
      const sizePct = Math.max(15, (clientHeight / scrollHeight) * 100);
      const maxS = scrollHeight - clientHeight;
      const posPct = maxS > 0 ? (scrollTop / maxS) * (100 - sizePct) : 0;
      setMetrics({ pos: posPct, size: sizePct, scrollable: true });
    }
  }, [contentRef, horizontal]);

  useEffect(() => {
    recompute();
    const id = window.setTimeout(recompute, 60);
    return () => {
      window.clearTimeout(id);
      if (fadeTimerRef.current !== null) window.clearTimeout(fadeTimerRef.current);
    };
  }, [recompute, children]);

  const handleScroll = (): void => {
    recompute();
    setScrollingActive(true);
    if (fadeTimerRef.current !== null) window.clearTimeout(fadeTimerRef.current);
    fadeTimerRef.current = window.setTimeout(() => setScrollingActive(false), 750);
  };

  const scrubScrollbar = (clientCoord: number): void => {
    const el = contentRef.current;
    const track = trackRef.current;
    if (!el || !track) return;
    const rect = track.getBoundingClientRect();
    if (horizontal) {
      if (rect.width <= 0) return;
      const ratio = Math.min(1, Math.max(0, (clientCoord - rect.left) / rect.width));
      el.scrollLeft = ratio * (el.scrollWidth - el.clientWidth);
    } else {
      if (rect.height <= 0) return;
      const ratio = Math.min(1, Math.max(0, (clientCoord - rect.top) / rect.height));
      el.scrollTop = ratio * (el.scrollHeight - el.clientHeight);
    }
    recompute();
  };

  return (
    <div
      className={[
        'gd-scroll-view',
        horizontal ? 'gd-scroll-view--horizontal' : '',
        className ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
      data-testid={testId}
      style={style}
    >
      <div
        ref={contentRef}
        className={[
          'gd-scroll-view-content',
          metrics.scrollable && !isTouch && !horizontal && floating
            ? 'gd-scroll-view-content--floating-v'
            : '',
        ]
          .filter(Boolean)
          .join(' ')}
        onScroll={handleScroll}
        style={{
          paddingBottom: scrollViewSafeZoneBottom > 0 ? `${scrollViewSafeZoneBottom}rem` : undefined,
        }}
      >
        {children}
      </div>

      {metrics.scrollable && !isTouch && !horizontal && (
        <div
          ref={trackRef}
          className={[
            'gd-mouse-scrollbar-v',
            floating ? 'gd-mouse-scrollbar-v--floating' : '',
          ]
            .filter(Boolean)
            .join(' ')}
          data-testid="mouse-scrollbar"
          onPointerDown={(e) => {
            e.currentTarget.setPointerCapture(e.pointerId);
            scrubScrollbar(e.clientY);
          }}
          onPointerMove={(e) => {
            if (e.buttons === 0) return;
            scrubScrollbar(e.clientY);
          }}
        >
          <div className="gd-mouse-scrollbar-v-track" />
          <div
            className="gd-mouse-scrollbar-v-thumb"
            style={{ top: `${metrics.pos}%`, height: `${metrics.size}%` }}
          >
            <div className="gd-mouse-scrollbar-thumb-shadow" />
          </div>
        </div>
      )}

      {metrics.scrollable && !isTouch && horizontal && (
        <div
          ref={trackRef}
          className={[
            'gd-mouse-scrollbar-h',
            floating ? 'gd-mouse-scrollbar-h--floating' : '',
          ]
            .filter(Boolean)
            .join(' ')}
          data-testid="mouse-scrollbar"
          onPointerDown={(e) => {
            e.currentTarget.setPointerCapture(e.pointerId);
            scrubScrollbar(e.clientX);
          }}
          onPointerMove={(e) => {
            if (e.buttons === 0) return;
            scrubScrollbar(e.clientX);
          }}
        >
          <div className="gd-mouse-scrollbar-h-track" />
          <div
            className="gd-mouse-scrollbar-h-thumb"
            style={{ left: `${metrics.pos}%`, width: `${metrics.size}%` }}
          >
            <div className="gd-mouse-scrollbar-thumb-shadow" />
          </div>
        </div>
      )}

      {metrics.scrollable && isTouch && !horizontal && (
        <div className="gd-touch-scrollbar-v" aria-hidden="true">
          <div
            className={[
              'gd-touch-scrollbar-v-thumb',
              scrollingActive ? 'gd-touch-scrollbar-v-thumb--active' : 'gd-touch-scrollbar-v-thumb--idle',
            ].join(' ')}
            style={{ top: `${metrics.pos}%`, height: `${metrics.size}%` }}
          />
        </div>
      )}

      {metrics.scrollable && isTouch && horizontal && (
        <div className="gd-touch-scrollbar-h" aria-hidden="true">
          <div
            className={[
              'gd-touch-scrollbar-h-thumb',
              scrollingActive ? 'gd-touch-scrollbar-v-thumb--active' : 'gd-touch-scrollbar-v-thumb--idle',
            ].join(' ')}
            style={{ left: `${metrics.pos}%`, width: `${metrics.size}%` }}
          />
        </div>
      )}
    </div>
  );
}

/* ==================== 22: BaseTextField & TextField ==================== */

export interface BaseTextFieldProps {
  readonly value?: string | Facet<string>;
  readonly placeholder?: string;
  readonly disabled?: boolean;
  readonly maxLength?: number;
  readonly rows?: number;
  readonly isNumber?: boolean;
  readonly clearable?: boolean;
  readonly placeholderIcon?: React.ReactNode;
  readonly invalidShakeTrigger?: number;
  readonly onChange?: (value: string) => void;
  readonly onBlur?: () => void;
  readonly role?: string;
  readonly inputMode?: GameplayInputMode;
  readonly 'data-testid'?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function BaseTextField({
  value,
  placeholder = '',
  disabled = false,
  maxLength,
  rows = 1,
  isNumber = false,
  clearable = false,
  placeholderIcon,
  invalidShakeTrigger = 0,
  onChange,
  onBlur,
  role = 'neutral80',
  inputMode,
  'data-testid': testId,
  className,
  style,
}: BaseTextFieldProps): React.ReactElement {
  const resolvedValue = useMaybeFacet(value, '');
  const { isTouch } = useGameplayInputMode(inputMode);
  const playSound = useSafeGameplaySound();
  const [focused, setFocused] = useState(false);
  const [shaking, setShaking] = useState(false);

  const triggerShake = useCallback(() => {
    playSound('ui.reject');
    setShaking(false);
    window.requestAnimationFrame(() => {
      setShaking(true);
      window.setTimeout(() => setShaking(false), 240);
    });
  }, [playSound]);

  useEffect(() => {
    if (invalidShakeTrigger > 0) {
      triggerShake();
    }
  }, [invalidShakeTrigger, triggerShake]);

  const handleChange = (raw: string): void => {
    if (disabled) return;
    if (isNumber && raw !== '' && !/^-?\d*\.?\d*$/.test(raw)) {
      triggerShake();
      return;
    }
    if (maxLength !== undefined && raw.length > maxLength) {
      triggerShake();
      onChange?.(raw.slice(0, maxLength));
      return;
    }
    onChange?.(raw);
  };

  const showPlaceholderOverlay = !resolvedValue && Boolean(placeholder);

  return (
    <div
      className={[
        'gd-textfield-box',
        focused ? 'gd-textfield-box--focused' : '',
        disabled ? 'gd-textfield-box--disabled' : '',
        shaking ? 'gd-textfield-box--shake' : '',
        className ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
      data-role={role}
      data-testid={testId}
      style={style}
    >
      {showPlaceholderOverlay && (
        <div className="gd-textfield-placeholder">
          {placeholderIcon && <span className="gd-textfield-placeholder-icon">{placeholderIcon}</span>}
          <span>{placeholder}</span>
        </div>
      )}

      {rows > 1 ? (
        <textarea
          className="gd-textfield-input"
          rows={rows}
          value={resolvedValue}
          disabled={disabled}
          maxLength={maxLength}
          onFocus={() => setFocused(true)}
          onBlur={() => {
            setFocused(false);
            onBlur?.();
          }}
          onChange={(e) => handleChange(e.target.value)}
        />
      ) : (
        <input
          type="text"
          inputMode={isNumber ? 'decimal' : 'text'}
          className="gd-textfield-input"
          value={resolvedValue}
          disabled={disabled}
          maxLength={maxLength}
          onFocus={() => setFocused(true)}
          onBlur={() => {
            setFocused(false);
            onBlur?.();
          }}
          onChange={(e) => handleChange(e.target.value)}
        />
      )}

      {clearable && !disabled && resolvedValue.length > 0 && (
        <button
          type="button"
          className={['gd-textfield-clear', isTouch ? 'gd-textfield-clear--touch' : '']
            .filter(Boolean)
            .join(' ')}
          aria-label="Clear"
          onClick={() => {
            playSound('random.click');
            onChange?.('');
          }}
        >
          <img
            src="/hbui/assets/crossWhite-0f6ce1fda32c98dfb02d.png"
            alt="clear"
            style={{ width: '1.6rem', height: '1.6rem', imageRendering: 'pixelated' }}
          />
        </button>
      )}
    </div>
  );
}

export interface TextFieldProps extends BaseTextFieldProps {
  readonly label?: string;
  readonly description?: string;
  readonly tooltip?: string;
  readonly isTransparent?: boolean;
}

export function TextField({
  label,
  description,
  tooltip,
  isTransparent = true,
  ...rest
}: TextFieldProps): React.ReactElement {
  return (
    <InternalPanel isTransparent={isTransparent} compact={false}>
      <div className="gd-textfield-wrapper" title={tooltip}>
        {label && (
          <>
            <OreTypography type="body">{label}</OreTypography>
            <Spacing size={1} />
          </>
        )}
        <BaseTextField {...rest} />
        {description && (
          <>
            <Spacing size={1} />
            <OreTypography type="captionShort" variant="dimmer">
              {description}
            </OreTypography>
          </>
        )}
      </div>
    </InternalPanel>
  );
}

/* ==================== 23: BaseSwitch & FormSwitch ==================== */

export interface BaseSwitchProps {
  readonly value?: boolean | Facet<boolean>;
  readonly disabled?: boolean;
  readonly showOnOffText?: boolean;
  readonly onChange?: (value: boolean) => void;
  readonly onRole?: string;
  readonly offRole?: string;
  readonly thumbRole?: string;
  readonly imgSrc?: string;
  readonly 'data-testid'?: string;
}

export function BaseSwitch({
  value,
  disabled = false,
  showOnOffText = false,
  onChange,
  onRole = 'primary',
  offRole = 'neutral50',
  thumbRole = 'secondary',
  imgSrc,
  'data-testid': testId,
}: BaseSwitchProps): React.ReactElement {
  const checked = useMaybeFacet(value, false);
  const anim = useOptionalAnimation();
  const animEnabled = anim ? anim.screenAnimationEnabled : true;
  const playSound = useSafeGameplaySound();
  const [animDir, setAnimDir] = useState<'on' | 'off' | null>(null);

  const toggle = (): void => {
    if (disabled) {
      playSound('ui.reject');
      return;
    }
    const next = !checked;
    playSound('random.click');
    if (animEnabled) {
      setAnimDir(next ? 'on' : 'off');
      window.setTimeout(() => setAnimDir(null), 260);
    }
    onChange?.(next);
  };

  return (
    <div
      role="switch"
      aria-checked={checked}
      aria-disabled={disabled}
      tabIndex={disabled ? -1 : 0}
      className={['gd-switch-root', disabled ? 'gd-switch-root--disabled' : ''].filter(Boolean).join(' ')}
      data-on-role={onRole}
      data-off-role={offRole}
      data-thumb-role={thumbRole}
      data-testid={testId}
      onClick={toggle}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          toggle();
        }
      }}
    >
      {showOnOffText && (
        <span className="gd-switch-onoff-text gd-switch-onoff-text--off">OFF</span>
      )}
      <div
        className={[
          'gd-switch-track',
          checked ? 'gd-switch-track--on' : '',
          disabled ? 'gd-switch-track--disabled' : '',
        ]
          .filter(Boolean)
          .join(' ')}
      >
        <div className="gd-switch-icons-row" aria-hidden="true">
          <div className="gd-switch-icon-half">
            <img
              src="/hbui/assets/onImage-b40d0be137ba09eb7464.png"
              alt=""
              className="gd-switch-on-glyph"
            />
          </div>
          <div className="gd-switch-icon-half">
            <img
              src="/hbui/assets/offImage-cc9095b148d166ec7212.png"
              alt=""
              className="gd-switch-off-glyph"
            />
          </div>
        </div>

        <div
          className={[
            'gd-switch-thumb-wrap',
            checked ? 'gd-switch-thumb-wrap--on' : 'gd-switch-thumb-wrap--off',
            animDir === 'on' ? 'gd-switch-thumb-wrap--anim-on' : '',
            animDir === 'off' ? 'gd-switch-thumb-wrap--anim-off' : '',
          ]
            .filter(Boolean)
            .join(' ')}
        >
          <div className="gd-switch-thumb">
            <div className="gd-switch-thumb-face">
              {imgSrc && (
                <img
                  src={resolveOreUrl(imgSrc)}
                  alt=""
                  style={{ width: '2rem', height: '2rem', imageRendering: 'pixelated' }}
                />
              )}
            </div>
            <div className="gd-switch-thumb-shadow" />
          </div>
        </div>
      </div>
      {showOnOffText && (
        <span className="gd-switch-onoff-text gd-switch-onoff-text--on">ON</span>
      )}
    </div>
  );
}

export interface FormSwitchProps extends BaseSwitchProps {
  readonly title?: string;
  readonly description?: string;
  readonly tooltip?: string;
  readonly isTransparent?: boolean;
}

export function FormSwitch({
  title,
  description,
  tooltip,
  isTransparent = true,
  ...rest
}: FormSwitchProps): React.ReactElement {
  return (
    <InternalPanel isTransparent={isTransparent} disabled={rest.disabled}>
      <div className="gd-form-switch-row" title={tooltip}>
        <div className="gd-form-switch-labels">
          {title && <OreTypography type="body">{title}</OreTypography>}
          {description && (
            <OreTypography type="captionShort" variant="dimmer">
              {description}
            </OreTypography>
          )}
        </div>
        <BaseSwitch {...rest} />
      </div>
    </InternalPanel>
  );
}

/* ==================== 24: BaseSlider & FormSlider ==================== */

export interface BaseSliderProps {
  readonly value?: number | Facet<number>;
  readonly range?: readonly [number, number];
  readonly step?: number;
  readonly showSteps?: boolean;
  readonly disabled?: boolean;
  readonly onChange?: (value: number) => void;
  readonly 'data-testid'?: string;
}

export function BaseSlider({
  value,
  range = [0, 100],
  step = 1,
  showSteps = false,
  disabled = false,
  onChange,
  'data-testid': testId,
}: BaseSliderProps): React.ReactElement {
  const [min, max] = range;
  const safeStep = step > 0 ? step : 1;
  const rawVal = useMaybeFacet(value, min);
  const clamped = Math.min(max, Math.max(min, rawVal));
  const span = Math.max(1e-6, max - min);
  const pct = ((clamped - min) / span) * 100;

  const trackRef = useRef<HTMLDivElement>(null);
  const [dragging, setDragging] = useState(false);

  const stepCount = Math.max(1, Math.min(20, Math.round(span / safeStep)));

  const commitFromClientX = useCallback(
    (clientX: number) => {
      if (disabled || !onChange || !trackRef.current) return;
      const rect = trackRef.current.getBoundingClientRect();
      if (rect.width <= 0) return;
      const ratio = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width));
      const raw = min + ratio * (max - min);
      const snapped = Math.round((raw - min) / safeStep) * safeStep + min;
      const next = Math.min(max, Math.max(min, Number(snapped.toFixed(6))));
      onChange(next);
    },
    [disabled, onChange, min, max, safeStep],
  );

  useEffect(() => {
    if (!dragging) return;
    const stop = (): void => setDragging(false);
    window.addEventListener('pointerup', stop);
    window.addEventListener('mouseup', stop);
    window.addEventListener('blur', stop);
    return () => {
      window.removeEventListener('pointerup', stop);
      window.removeEventListener('mouseup', stop);
      window.removeEventListener('blur', stop);
    };
  }, [dragging]);

  return (
    <div
      ref={trackRef}
      role="slider"
      tabIndex={disabled ? -1 : 0}
      aria-valuemin={min}
      aria-valuemax={max}
      aria-valuenow={clamped}
      aria-disabled={disabled}
      data-testid={testId}
      className={[
        'gd-slider-root',
        dragging ? 'gd-slider-root--dragging' : '',
        disabled ? 'gd-slider-root--disabled' : '',
      ]
        .filter(Boolean)
        .join(' ')}
      onPointerDown={(e) => {
        if (disabled) return;
        if (e.pointerType === 'mouse' && e.button !== 0) return;
        e.preventDefault();
        try {
          e.currentTarget.setPointerCapture(e.pointerId);
        } catch (_err) {
          // Ignore synthetic pointer capture errors
        }
        setDragging(true);
        commitFromClientX(e.clientX);
      }}
      onPointerMove={(e) => {
        if (!dragging || disabled) return;
        if (e.pointerType === 'mouse' && e.buttons === 0) {
          setDragging(false);
          return;
        }
        commitFromClientX(e.clientX);
      }}
      onPointerUp={() => setDragging(false)}
      onPointerCancel={() => setDragging(false)}
      onLostPointerCapture={() => setDragging(false)}
      onDragStart={(e) => e.preventDefault()}
      onKeyDown={(e) => {
        if (disabled || !onChange) return;
        if (e.key === 'ArrowRight' || e.key === 'ArrowUp') {
          e.preventDefault();
          onChange(Math.min(max, Number((clamped + safeStep).toFixed(6))));
        } else if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') {
          e.preventDefault();
          onChange(Math.max(min, Number((clamped - safeStep).toFixed(6))));
        }
      }}
    >
      <div className="gd-slider-track">
        {showSteps && (
          <div className="gd-slider-steps" aria-hidden="true">
            {Array.from({ length: stepCount }, (_, i) => (
              <div key={i} className="gd-slider-step-segment" />
            ))}
          </div>
        )}
      </div>
      <div
        className="gd-slider-fill"
        style={{ clipPath: `inset(0 ${100 - pct}% 0 0)` }}
        aria-hidden="true"
      />
      <div className="gd-slider-thumb" style={{ left: `${pct}%` }}>
        <div className="gd-slider-thumb-face" />
        <div className="gd-slider-thumb-shadow" />
      </div>
    </div>
  );
}

export interface FormSliderProps extends BaseSliderProps {
  readonly title?: string;
  readonly description?: string;
  readonly unit?: string;
  readonly fixedFormatDigits?: number;
  readonly tooltip?: string;
  readonly isTransparent?: boolean;
}

export function FormSlider({
  title,
  description,
  unit = '',
  fixedFormatDigits,
  tooltip,
  isTransparent = true,
  ...rest
}: FormSliderProps): React.ReactElement {
  const resolvedVal = useMaybeFacet(rest.value, rest.range?.[0] ?? 0);
  const formatted =
    fixedFormatDigits !== undefined
      ? resolvedVal.toFixed(Math.max(0, fixedFormatDigits))
      : String(resolvedVal);

  return (
    <InternalPanel isTransparent={isTransparent} disabled={rest.disabled}>
      <div title={tooltip} style={{ width: '100%' }}>
        <div className="gd-slider-header">
          {title && <OreTypography type="body">{title}</OreTypography>}
          <div className="gd-slider-value">
            {formatted}
            {unit}
          </div>
        </div>
        <BaseSlider {...rest} />
        {description && (
          <>
            <Spacing size={1} />
            <OreTypography type="captionShort" variant="dimmer">
              {description}
            </OreTypography>
          </>
        )}
      </div>
    </InternalPanel>
  );
}

/* ==================== 25: Dropdown, DropdownMenu & DropdownItem ==================== */

export interface DropdownOption<T = string | number> {
  readonly value: T;
  readonly label: string;
  readonly description?: string;
  readonly imageSource?: string;
  readonly Icon?: React.ComponentType;
}

export interface DropdownItemProps<T = string | number> {
  readonly option: DropdownOption<T>;
  readonly selected: boolean;
  readonly onSelect: (value: T) => void;
}

export function DropdownItem<T = string | number>({
  option,
  selected,
  onSelect,
}: DropdownItemProps<T>): React.ReactElement {
  const playSound = useSafeGameplaySound();
  const IconComp = option.Icon;

  return (
    <button
      type="button"
      role="option"
      aria-selected={selected}
      className={['gd-dropdown-item', selected ? 'gd-dropdown-item--selected' : '']
        .filter(Boolean)
        .join(' ')}
      onClick={() => {
        playSound('random.click');
        onSelect(option.value);
      }}
    >
      <div style={{ display: 'flex', flexDirection: 'row', alignItems: 'center', minWidth: 0 }}>
        {option.imageSource && (
          <img src={resolveOreUrl(option.imageSource)} alt="" className="gd-dropdown-item-icon" />
        )}
        {IconComp && (
          <span className="gd-dropdown-item-icon" style={{ display: 'inline-flex', alignItems: 'center' }}>
            <IconComp />
          </span>
        )}
        <div style={{ display: 'flex', flexDirection: 'column', minWidth: 0 }}>
          <span>{option.label}</span>
          {option.description && (
            <span style={{ fontSize: '1.2rem', color: '#d0d1d4' }}>{option.description}</span>
          )}
        </div>
      </div>
      <img
        src="/hbui/assets/checkWhite-bcfbfc531a61d1dd813c.png"
        alt=""
        className={['gd-dropdown-check', !selected ? 'gd-dropdown-check--hidden' : '']
          .filter(Boolean)
          .join(' ')}
      />
    </button>
  );
}

export interface DropdownProps<T = string | number> {
  readonly options: readonly DropdownOption<T>[];
  readonly value?: T | Facet<T>;
  readonly label?: string;
  readonly description?: string;
  readonly placeholder?: string;
  readonly disabled?: boolean;
  readonly onChange?: (value: T) => void;
  readonly menuRole?: string;
  readonly itemRole?: string;
  readonly tooltip?: string;
  readonly isTransparent?: boolean;
  readonly 'data-testid'?: string;
}

export function Dropdown<T = string | number>({
  options,
  value,
  label,
  description,
  placeholder = 'Select an option...',
  disabled = false,
  onChange,
  menuRole = 'secondary',
  itemRole = 'neutral60',
  tooltip,
  isTransparent = true,
  'data-testid': testId,
}: DropdownProps<T>): React.ReactElement {
  const resolvedVal = useMaybeFacet<T | undefined>(value as T | Facet<T> | undefined, undefined);
  const [open, setOpen] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);
  const playSound = useSafeGameplaySound();

  useEffect(() => {
    if (!open || typeof document === 'undefined') return;
    const onDocClick = (e: MouseEvent): void => {
      if (rootRef.current && !rootRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, [open]);

  const activeOption = options.find((opt) => opt.value === resolvedVal);

  return (
    <InternalPanel isTransparent={isTransparent} disabled={disabled}>
      <div
        ref={rootRef}
        className="gd-dropdown-root"
        data-menu-role={menuRole}
        data-item-role={itemRole}
        data-testid={testId}
        title={tooltip}
      >
        {label && (
          <>
            <OreTypography type="body">{label}</OreTypography>
            <Spacing size={1} />
          </>
        )}

        <button
          type="button"
          className={[
            'gd-dropdown-trigger',
            !activeOption ? 'gd-dropdown-trigger--placeholder' : '',
          ]
            .filter(Boolean)
            .join(' ')}
          disabled={disabled}
          aria-expanded={open}
          onClick={() => {
            if (disabled) return;
            playSound('random.click');
            setOpen((v) => !v);
          }}
        >
          <span>{activeOption ? activeOption.label : placeholder}</span>
          <span
            style={{
              display: 'inline-block',
              width: '1.6rem',
              height: '1.6rem',
              backgroundColor: 'currentColor',
              WebkitMaskImage: `url(${open ? MENUS_ICONS.ChevronUp.default : MENUS_ICONS.ChevronDown.default})`,
              maskImage: `url(${open ? MENUS_ICONS.ChevronUp.default : MENUS_ICONS.ChevronDown.default})`,
              WebkitMaskRepeat: 'no-repeat',
              maskRepeat: 'no-repeat',
              WebkitMaskPosition: 'center',
              maskPosition: 'center',
              WebkitMaskSize: 'contain',
              maskSize: 'contain',
            }}
          />
        </button>

        {open && !disabled && (
          <div className="gd-dropdown-menu-anchor">
            <div className="gd-dropdown-menu" role="listbox">
              {options.map((opt, idx) => (
                <DropdownItem
                  key={idx}
                  option={opt}
                  selected={opt.value === resolvedVal}
                  onSelect={(val) => {
                    onChange?.(val);
                    setOpen(false);
                  }}
                />
              ))}
            </div>
          </div>
        )}

        {description && (
          <>
            <Spacing size={1} />
            <OreTypography type="captionShort" variant="dimmer">
              {description}
            </OreTypography>
          </>
        )}
      </div>
    </InternalPanel>
  );
}

/* ==================== 26: Checkbox ==================== */

export interface CheckboxProps {
  readonly checked?: boolean | Facet<boolean>;
  readonly disabled?: boolean;
  readonly label?: string;
  readonly description?: string;
  readonly onChange?: (checked: boolean) => void;
  readonly 'data-testid'?: string;
}

export function Checkbox({
  checked,
  disabled = false,
  label,
  description,
  onChange,
  'data-testid': testId,
}: CheckboxProps): React.ReactElement {
  const isChecked = useMaybeFacet(checked, false);
  const playSound = useSafeGameplaySound();

  const handleToggle = (): void => {
    if (disabled) return;
    playSound('random.click');
    onChange?.(!isChecked);
  };

  return (
    <div
      role="checkbox"
      aria-checked={isChecked}
      aria-disabled={disabled}
      tabIndex={disabled ? -1 : 0}
      className={['gd-checkbox-row', disabled ? 'gd-checkbox-row--disabled' : '']
        .filter(Boolean)
        .join(' ')}
      data-testid={testId}
      onClick={handleToggle}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          handleToggle();
        }
      }}
    >
      <div className="gd-checkbox-inner">
        <div
          className={[
            'gd-checkbox-box',
            isChecked ? 'gd-checkbox-box--checked' : '',
            disabled ? 'gd-checkbox-box--disabled' : '',
          ]
            .filter(Boolean)
            .join(' ')}
        >
          {isChecked && (
            <img
              src={
                disabled
                  ? '/hbui/assets/checkGrey-a9d8c1986ac15e9d8b5f.png'
                  : '/hbui/assets/checkWhite-bcfbfc531a61d1dd813c.png'
              }
              alt="checked"
              className="gd-checkbox-check"
            />
          )}
        </div>
        {(label || description) && (
          <div className="gd-checkbox-labels">
            {label && <OreTypography type="body">{label}</OreTypography>}
            {description && (
              <OreTypography type="captionShort" variant="dimmer">
                {description}
              </OreTypography>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

/* ==================== 27: OreButton (3D Beveled Button) ==================== */

export type OreButtonVariant = 'primary' | 'secondary' | 'hero' | 'destructive';

export interface OreButtonProps {
  readonly variant?: OreButtonVariant;
  readonly disabled?: boolean;
  readonly onClick?: () => void;
  readonly inputLegend?: string | false;
  readonly imgSrc?: string;
  readonly tooltip?: string;
  readonly soundEffectPressed?: string;
  readonly gamepadAlias?: string;
  readonly autoWidth?: boolean;
  readonly 'data-testid'?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children?: React.ReactNode;
}

export function OreButton({
  variant = 'secondary',
  disabled = false,
  onClick,
  inputLegend,
  imgSrc,
  tooltip,
  soundEffectPressed = 'random.click',
  gamepadAlias,
  autoWidth = false,
  'data-testid': testId,
  className,
  style,
  children,
}: OreButtonProps): React.ReactElement {
  const playSound = useSafeGameplaySound();
  const [pressed, setPressed] = useState(false);
  const hasChildren = children !== undefined && children !== null && children !== '';

  return (
    <button
      type="button"
      disabled={disabled}
      title={tooltip}
      data-testid={testId}
      data-gamepad-alias={gamepadAlias}
      data-input-legend={typeof inputLegend === 'string' ? inputLegend : undefined}
      className={[
        'gd-ore-button',
        `gd-ore-button--${variant}`,
        disabled ? 'gd-ore-button--disabled' : '',
        pressed ? 'gd-ore-button--pressed' : '',
        autoWidth ? 'gd-ore-button--auto-width' : '',
        className ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
      style={style}
      onPointerDown={() => {
        if (!disabled) setPressed(true);
      }}
      onPointerUp={() => setPressed(false)}
      onPointerLeave={() => setPressed(false)}
      onClick={() => {
        if (disabled) {
          playSound('ui.reject');
          return;
        }
        playSound(soundEffectPressed);
        onClick?.();
      }}
    >
      <div className="gd-ore-button-frame">
        <div className="gd-ore-button-face">
          {imgSrc && (
            <img
              src={resolveOreUrl(imgSrc)}
              alt=""
              className={[
                'gd-ore-button-img',
                hasChildren ? 'gd-ore-button-img--with-label' : '',
              ]
                .filter(Boolean)
                .join(' ')}
            />
          )}
          {hasChildren && (
            <span>
              {typeof children === 'string' ? (
                <MinecraftFormattedText text={children} />
              ) : (
                children
              )}
            </span>
          )}
        </div>
      </div>
    </button>
  );
}

/* ==================== 29: InputLegend & ButtonGlyphs ==================== */

export type KeyboardGlyphKey = keyof typeof BUTTON_ICON_KEYBOARD;
export type MouseGlyphKey = keyof typeof BUTTON_ICON_MOUSE;
export type XboxGameplayGlyphKey = keyof typeof BUTTON_ICON_GAMEPAD_GAMEPLAY;

export interface ButtonGlyphProps {
  readonly kind: 'gamepad' | 'keyboard' | 'mouse';
  readonly button: string;
  readonly gamepadPlatform?: SolidGamepadPlatform;
  readonly fallbackLabel?: string;
}

export function ButtonGlyph({
  kind,
  button,
  gamepadPlatform = 'xbox',
  fallbackLabel,
}: ButtonGlyphProps): React.ReactElement {
  if (kind === 'keyboard') {
    const asset = BUTTON_ICON_KEYBOARD[button as KeyboardGlyphKey];
    if (asset) {
      return (
        <span
          className="gd-button-glyph"
          style={{
            backgroundImage: `url(${asset.url})`,
            width: asset.width,
            height: asset.height,
          }}
          aria-hidden="true"
        />
      );
    }
    return <span className="gd-keyboard-keycap">{fallbackLabel ?? button}</span>;
  }

  if (kind === 'mouse') {
    const asset = BUTTON_ICON_MOUSE[button as MouseGlyphKey];
    if (asset) {
      return (
        <span
          className="gd-button-glyph"
          style={{
            backgroundImage: `url(${asset.url})`,
            width: asset.width,
            height: asset.height,
          }}
          aria-hidden="true"
        />
      );
    }
  }

  // Gamepad (Xbox gameplay or Solid 4-platform glyphs)
  const solidMap = BUTTON_ICON_SOLID_GAMEPAD_GLYPHS[gamepadPlatform];
  const solidGlyph = solidMap[button as SolidGamepadButtonName];
  if (solidGlyph) {
    return (
      <span
        className="gd-button-glyph"
        style={{ backgroundImage: `url(${solidGlyph.url})` }}
        aria-hidden="true"
      />
    );
  }
  const xboxUrl =
    BUTTON_ICON_GAMEPAD_GAMEPLAY[button as XboxGameplayGlyphKey] ??
    BUTTON_ICON_GAMEPAD_GAMEPLAY.XboxButtonA;

  return (
    <span
      className="gd-button-glyph"
      style={{ backgroundImage: `url(${xboxUrl})` }}
      aria-hidden="true"
    />
  );
}

export interface InputLegendHint {
  readonly id: string;
  readonly label: string;
  readonly gamepadButton?: string;
  readonly keyboardKey?: KeyboardGlyphKey | string;
  readonly mouseButton?: MouseGlyphKey;
  readonly onClick?: () => void;
}

export interface InputLegendProps {
  readonly hints: readonly InputLegendHint[];
  readonly enableKeyboardInputLegend?: boolean;
  readonly enableMouseInputLegend?: boolean;
  readonly isClickable?: boolean;
  readonly pinned?: boolean;
  readonly hidden?: boolean;
  readonly gamepadPlatform?: SolidGamepadPlatform;
  readonly inputMode?: GameplayInputMode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function InputLegend({
  hints,
  enableKeyboardInputLegend = true,
  enableMouseInputLegend = true,
  isClickable = false,
  pinned = false,
  hidden = false,
  gamepadPlatform = 'xbox',
  inputMode,
  className,
  style,
}: InputLegendProps): React.ReactElement {
  const { inputMode: activeMode } = useGameplayInputMode(inputMode);
  const playSound = useSafeGameplaySound();

  const shouldHide =
    hidden ||
    activeMode === 'touch' ||
    (activeMode === 'keyboard' && !enableKeyboardInputLegend) ||
    (activeMode === 'mouse' && !enableMouseInputLegend);

  return (
    <div
      className={[
        'gd-input-legend',
        pinned ? 'gd-input-legend--pinned' : '',
        shouldHide ? 'gd-input-legend--hidden' : '',
        className ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
      style={style}
    >
      {hints.map((hint) => {
        let glyph: React.ReactElement;
        if (activeMode === 'mouse' && hint.mouseButton) {
          glyph = <ButtonGlyph kind="mouse" button={hint.mouseButton} />;
        } else if ((activeMode === 'keyboard' || activeMode === 'mouse') && hint.keyboardKey) {
          glyph = <ButtonGlyph kind="keyboard" button={hint.keyboardKey} />;
        } else {
          glyph = (
            <ButtonGlyph
              kind="gamepad"
              button={hint.gamepadButton ?? 'XboxButtonA'}
              gamepadPlatform={gamepadPlatform}
            />
          );
        }

        return (
          <button
            key={hint.id}
            type="button"
            className={[
              'gd-input-legend-item',
              isClickable || hint.onClick ? 'gd-input-legend-item--clickable' : '',
            ]
              .filter(Boolean)
              .join(' ')}
            onClick={() => {
              if (!isClickable && !hint.onClick) return;
              playSound('random.click');
              hint.onClick?.();
            }}
          >
            {glyph}
            <span>{hint.label}</span>
          </button>
        );
      })}
    </div>
  );
}

/* ==================== 30: ModalDialog & Spinner & ErrorModal ==================== */

export interface SpinnerProps {
  readonly label?: string;
}

export function Spinner({ label }: SpinnerProps): React.ReactElement {
  const [gifFailed, setGifFailed] = useState(false);

  return (
    <div className="gd-spinner-wrap" role="status" aria-label={label ?? 'Loading'}>
      {!gifFailed ? (
        <img
          src="/hbui/assets/animation-074ed0ba8c16bb30e36c.gif"
          alt={label ?? 'Loading'}
          className="gd-spinner-gif"
          onError={() => setGifFailed(true)}
        />
      ) : (
        <div className="gd-spinner-fallback">
          {[0, 1, 2].map((i) => (
            <span
              key={i}
              className="gd-spinner-fallback-dot"
              style={{ animationDelay: `${i * 180}ms` }}
            />
          ))}
        </div>
      )}
    </div>
  );
}

export interface ModalDialogProps {
  readonly open?: boolean;
  readonly inline?: boolean;
  readonly children?: React.ReactNode;
  readonly className?: string;
}

function ModalDialogBase({
  open = true,
  inline = false,
  children,
  className,
}: ModalDialogProps): React.ReactElement | null {
  if (!open) return null;
  return (
    <div className={['gd-modal-overlay', inline ? 'gd-modal-overlay--inline' : ''].filter(Boolean).join(' ')}>
      <div className={['gd-modal-dialog', className ?? ''].filter(Boolean).join(' ')} role="dialog" aria-modal="true">
        {children}
      </div>
    </div>
  );
}

function ModalHeader({ children }: { readonly children?: React.ReactNode }): React.ReactElement {
  return (
    <div className="gd-modal-header">
      <OreTypography type="header4">{children}</OreTypography>
    </div>
  );
}

function ModalContent({ children }: { readonly children?: React.ReactNode }): React.ReactElement {
  return <div className="gd-modal-content">{children}</div>;
}

function ModalText({ children }: { readonly children?: React.ReactNode }): React.ReactElement {
  return <OreTypography type="body">{children}</OreTypography>;
}

function ModalButtons({ children }: { readonly children?: React.ReactNode }): React.ReactElement {
  return <div className="gd-modal-buttons">{children}</div>;
}

export const ModalDialog = Object.assign(ModalDialogBase, {
  Header: ModalHeader,
  Content: ModalContent,
  Text: ModalText,
  Buttons: ModalButtons,
  Spinner,
});

export interface ErrorModalProps {
  readonly title?: string;
  readonly errorMessage?: string;
  readonly onDismiss?: () => void;
  readonly action?: { readonly label: string; readonly onClick: () => void };
  readonly inline?: boolean;
}

export function ErrorModal({
  title = 'Error',
  errorMessage = 'Something went wrong.',
  onDismiss,
  action,
  inline = true,
}: ErrorModalProps): React.ReactElement {
  return (
    <ModalDialog open inline={inline}>
      <ModalDialog.Header>{title}</ModalDialog.Header>
      <ModalDialog.Content>
        <ModalDialog.Text>{errorMessage}</ModalDialog.Text>
      </ModalDialog.Content>
      <ModalDialog.Buttons>
        {action && (
          <OreButton variant="primary" onClick={action.onClick}>
            {action.label}
          </OreButton>
        )}
        {onDismiss && (
          <OreButton variant="secondary" onClick={onDismiss}>
            Go Back
          </OreButton>
        )}
      </ModalDialog.Buttons>
    </ModalDialog>
  );
}
