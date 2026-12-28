import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { resolveOreUrl } from '../../core/assets';
import { SOLID_SHADOW_STYLES_BY_TAG } from '../../generated/solid_shadow_styles';
import { SolidShadowHost } from './shadowHost';

/* ==================== 1. mc-primitive-button ==================== */

const BUTTON_UA_RESET = '.button { appearance: none; margin: 0; }\n';
const BUTTON_SHADOW_CSS = `${BUTTON_UA_RESET}${SOLID_SHADOW_STYLES_BY_TAG['mc-primitive-button'].css}`;

export interface McPrimitiveButtonProps {
  readonly text?: string;
  readonly disabled?: boolean;
  readonly focused?: boolean;
  readonly onClick?: (e: React.MouseEvent<HTMLElement> | React.KeyboardEvent<HTMLElement>) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-primitive-button` (`gameplay-solid.js`, Shadow CSS module `70835`).
 * 9-slice `--mcPrimitiveButton*` states: default, hovered, focused (`[data-focused]`), pressed, disabled.
 */
export function McPrimitiveButton({
  text = '',
  disabled = false,
  focused = false,
  onClick,
  className,
  style,
  hostRef,
}: McPrimitiveButtonProps): React.ReactElement {
  const [hovered, setHovered] = useState(false);
  const [pressed, setPressed] = useState(false);

  const handleMouseDown = useCallback(() => {
    if (!disabled) setPressed(true);
  }, [disabled]);

  const handleMouseUp = useCallback(() => {
    setPressed(false);
  }, []);

  const handleMouseEnter = useCallback(() => {
    setHovered(true);
  }, []);

  const handleMouseLeave = useCallback(() => {
    setHovered(false);
    setPressed(false);
  }, []);

  const handleTouchStart = useCallback(() => {
    if (!disabled) setPressed(true);
  }, [disabled]);

  const handleTouchEnd = useCallback(() => {
    setPressed(false);
  }, []);

  const handleClick = useCallback(
    (e: React.MouseEvent<HTMLButtonElement>) => {
      if (disabled) return;
      onClick?.(e);
    },
    [disabled, onClick],
  );

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent<HTMLButtonElement>) => {
      if (disabled) return;
      if (e.key === ' ' || e.key === 'Enter') {
        setPressed(true);
        if (e.key === ' ') {
          e.preventDefault();
          onClick?.(e);
        }
      }
    },
    [disabled, onClick],
  );

  const handleKeyUp = useCallback((e: React.KeyboardEvent<HTMLButtonElement>) => {
    if (e.key === ' ' || e.key === 'Enter') {
      setPressed(false);
    }
  }, []);

  const btnClasses = [
    'button',
    disabled ? 'disabled' : '',
    hovered && !disabled ? 'hovered' : '',
    pressed && !disabled ? 'pressed' : '',
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <SolidShadowHost
      tag="mc-primitive-button"
      shadowCss={BUTTON_SHADOW_CSS}
      className={className}
      style={style}
      hostRef={hostRef}
      hostAttributes={{
        'data-focused': focused ? '' : undefined,
      }}
      shadowContent={
        <button
          type="button"
          className={btnClasses}
          disabled={disabled}
          onMouseEnter={handleMouseEnter}
          onMouseLeave={handleMouseLeave}
          onMouseDown={handleMouseDown}
          onMouseUp={handleMouseUp}
          onTouchStart={handleTouchStart}
          onTouchEnd={handleTouchEnd}
          onTouchCancel={handleTouchEnd}
          onClick={handleClick}
          onKeyDown={handleKeyDown}
          onKeyUp={handleKeyUp}
        >
          {text}
        </button>
      }
    />
  );
}

/* ==================== 2. mc-primitive-image ==================== */

const IMAGE_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-primitive-image'].css;

/** Exact Bedrock 1.26.71 `gameplay-solid.js` `En`: `v === 0 ? "0" : (v * scale * 2) / 10 + "rem"`. */
function formatSolidSliceWidth(value: number, scale: number): string {
  return value === 0 ? '0' : `${(value * scale * 2) / 10}rem`;
}

function parseSliceString(slice: string): readonly [number, number, number, number] | null {
  const parts = slice.split(/[\s,]+/).filter((s) => s !== '');
  if (parts.length < 1 || parts.length > 4) return null;
  const nums = parts.map(Number);
  if (nums.some((n) => !Number.isFinite(n) || n < 0)) return null;
  const [top, right = top, bottom = top, left = right] = nums;
  return [top, right, bottom, left];
}

export interface McPrimitiveImageProps {
  readonly src?: string;
  /** CSS border-image-slice pixels: 1–4 space/comma-separated numbers (empty = unsliced `<img>`) */
  readonly slice?: string;
  /** Integer scale multiplier (default `1`: 1px = `0.2rem`; `scale=2`: 1px = `0.4rem`) */
  readonly scale?: number;
  readonly alt?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-primitive-image` (`gameplay-solid.js`, Shadow CSS module `22497`).
 * Supports unsliced `<img class="image">` and 9-slice `<div class="image">` via `slice` + `scale`.
 */
export function McPrimitiveImage({
  src = '',
  slice = '',
  scale = 1,
  alt = '',
  className,
  style,
  hostRef,
}: McPrimitiveImageProps): React.ReactElement {
  const resolvedSrc = useMemo(() => resolveOreUrl(src), [src]);

  const nineSliceStyle = useMemo<React.CSSProperties | null>(() => {
    if (!resolvedSrc || !slice) return null;
    const parsed = parseSliceString(slice);
    if (!parsed) return null;
    const safeScale = Number.isInteger(scale) && scale > 0 ? scale : 1;
    return {
      borderImageSource: `url("${resolvedSrc}")`,
      borderImageSlice: `${parsed.join(' ')} fill`,
      borderImageWidth: parsed.map((v) => formatSolidSliceWidth(v, safeScale)).join(' '),
      borderTopWidth: formatSolidSliceWidth(parsed[0], safeScale),
      borderRightWidth: formatSolidSliceWidth(parsed[1], safeScale),
      borderBottomWidth: formatSolidSliceWidth(parsed[2], safeScale),
      borderLeftWidth: formatSolidSliceWidth(parsed[3], safeScale),
    };
  }, [resolvedSrc, slice, scale]);

  return (
    <SolidShadowHost
      tag="mc-primitive-image"
      shadowCss={IMAGE_SHADOW_CSS}
      className={className}
      style={style}
      hostRef={hostRef}
      shadowContent={
        resolvedSrc ? (
          nineSliceStyle ? (
            <div className="image" style={nineSliceStyle} />
          ) : (
            <img className="image" src={resolvedSrc} alt={alt} />
          )
        ) : null
      }
    />
  );
}

/* ==================== 3. mc-primitive-input-checkbox ==================== */

const CHECKBOX_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-primitive-input-checkbox'].css;
/** Exact checkmark PNGs verified from `gameplay-solid-984d3ed77c6bade192ca.js` (`Hn` / `Wn`). */
const CHECKBOX_ICON_DISABLED = '/hbui/assets/checkGrey-a9d8c1986ac15e9d8b5f.png';
const CHECKBOX_ICON_ACTIVE = '/hbui/assets/checkWhite-bcfbfc531a61d1dd813c.png';

export interface McPrimitiveInputCheckboxProps {
  readonly checked?: boolean;
  readonly defaultChecked?: boolean;
  readonly disabled?: boolean;
  readonly focused?: boolean;
  readonly onChange?: (checked: boolean) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-primitive-input-checkbox` (`gameplay-solid.js`, Shadow CSS module `71103`).
 * Exact `2.4rem x 2.4rem` pixelated checkbox (`#8c8d90` -> `#3c8527` checked, `#b1b2b5` disabled).
 */
export function McPrimitiveInputCheckbox({
  checked: controlledChecked,
  defaultChecked = false,
  disabled = false,
  focused = false,
  onChange,
  className,
  style,
  hostRef,
}: McPrimitiveInputCheckboxProps): React.ReactElement {
  const [internalChecked, setInternalChecked] = useState(defaultChecked);
  const isChecked = controlledChecked !== undefined ? controlledChecked : internalChecked;

  const toggle = useCallback(() => {
    if (disabled) return;
    const next = !isChecked;
    if (controlledChecked === undefined) {
      setInternalChecked(next);
    }
    onChange?.(next);
  }, [disabled, isChecked, controlledChecked, onChange]);

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent<HTMLElement>) => {
      if (disabled) return;
      if (e.key === ' ' || e.key === 'Enter') {
        e.preventDefault();
        toggle();
      }
    },
    [disabled, toggle],
  );

  const boxClasses = ['box', isChecked ? 'checked' : '', disabled ? 'disabled' : '']
    .filter(Boolean)
    .join(' ');
  const checkClasses = ['check', !isChecked ? 'hidden' : ''].filter(Boolean).join(' ');

  return (
    <SolidShadowHost
      tag="mc-primitive-input-checkbox"
      shadowCss={CHECKBOX_SHADOW_CSS}
      className={className}
      style={style}
      hostRef={hostRef}
      role="checkbox"
      tabIndex={disabled ? -1 : 0}
      aria-checked={isChecked}
      aria-disabled={disabled}
      onClick={toggle}
      onKeyDown={handleKeyDown}
      hostAttributes={{
        'data-focused': focused ? '' : undefined,
      }}
      shadowContent={
        <div className={boxClasses}>
          <div
            className={checkClasses}
            style={{
              backgroundImage: `url(${disabled ? CHECKBOX_ICON_DISABLED : CHECKBOX_ICON_ACTIVE})`,
            }}
          />
        </div>
      }
    />
  );
}

/* ==================== 4. mc-primitive-input-text ==================== */

const INPUT_TEXT_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-primitive-input-text'].css;

function clampByCodePoints(text: string, maxlength?: number): string {
  if (!maxlength || maxlength <= 0 || text.length <= maxlength) return text;
  return Array.from(text).slice(0, maxlength).join('');
}

export interface McPrimitiveInputTextProps {
  readonly value?: string;
  readonly defaultValue?: string;
  readonly disabled?: boolean;
  readonly placeholder?: string;
  readonly icon?: '' | 'search';
  readonly maxlength?: number;
  readonly focused?: boolean;
  readonly onInput?: (value: string) => void;
  readonly onChange?: (value: string) => void;
  readonly onFocus?: () => void;
  readonly onBlur?: () => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-primitive-input-text` (`gameplay-solid.js`, Shadow CSS module `86563`).
 * 9-slice `--baseTextField*` states (`default`, `filled`, `hovered`, `editing`, `disabled`) + `icon="search"`.
 */
export function McPrimitiveInputText({
  value: controlledValue,
  defaultValue = '',
  disabled = false,
  placeholder = '',
  icon = '',
  maxlength = 0,
  focused = false,
  onInput,
  onChange,
  onFocus,
  onBlur,
  className,
  style,
  hostRef,
}: McPrimitiveInputTextProps): React.ReactElement {
  const [internalValue, setInternalValue] = useState(() =>
    clampByCodePoints(defaultValue, maxlength),
  );
  const [hovered, setHovered] = useState(false);
  const [editing, setEditing] = useState(false);
  const inputRef = useRef<HTMLInputElement | null>(null);
  const commitStartRef = useRef<string>(controlledValue ?? defaultValue);

  const currentValue = controlledValue !== undefined ? controlledValue : internalValue;

  useEffect(() => {
    if (disabled && editing) {
      setEditing(false);
      inputRef.current?.blur();
    }
  }, [disabled, editing]);

  const handleFieldMouseDown = useCallback(
    (e: React.MouseEvent<HTMLDivElement>) => {
      e.stopPropagation();
      if (disabled) return;
      if (e.target !== inputRef.current) {
        e.preventDefault();
        inputRef.current?.focus();
      }
    },
    [disabled],
  );

  const handleFocus = useCallback(() => {
    if (disabled) {
      inputRef.current?.blur();
      return;
    }
    commitStartRef.current = currentValue;
    setEditing(true);
    onFocus?.();
  }, [disabled, currentValue, onFocus]);

  const handleBlur = useCallback(() => {
    setEditing(false);
    if (currentValue !== commitStartRef.current) {
      commitStartRef.current = currentValue;
      onChange?.(currentValue);
    }
    onBlur?.();
  }, [currentValue, onChange, onBlur]);

  const handleChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      if (disabled) return;
      const next = clampByCodePoints(e.target.value, maxlength);
      if (controlledValue === undefined) {
        setInternalValue(next);
      }
      onInput?.(next);
    },
    [disabled, maxlength, controlledValue, onInput],
  );

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent<HTMLInputElement>) => {
      if (e.key === 'Enter' || e.key === 'Escape') {
        e.preventDefault();
        inputRef.current?.blur();
      }
    },
    [],
  );

  const isFilled = currentValue !== '';
  const fieldClasses = [
    'field',
    isFilled ? 'filled' : '',
    hovered && !disabled ? 'hovered' : '',
    editing ? 'editing' : '',
    disabled ? 'disabled' : '',
  ]
    .filter(Boolean)
    .join(' ');

  const iconClasses = ['icon', icon === 'search' ? 'search' : ''].filter(Boolean).join(' ');
  const placeholderClasses = [
    'placeholder',
    disabled ? 'disabled' : '',
    isFilled || editing ? 'hidden' : '',
  ]
    .filter(Boolean)
    .join(' ');
  const inputClasses = ['input', disabled ? 'disabled' : ''].filter(Boolean).join(' ');

  return (
    <SolidShadowHost
      tag="mc-primitive-input-text"
      shadowCss={INPUT_TEXT_SHADOW_CSS}
      className={className}
      style={style}
      hostRef={hostRef}
      hostAttributes={{
        'data-focused': focused || editing ? '' : undefined,
      }}
      shadowContent={
        <div
          className={fieldClasses}
          onMouseDown={handleFieldMouseDown}
          onMouseEnter={() => setHovered(true)}
          onMouseLeave={() => setHovered(false)}
          onClick={() => !disabled && inputRef.current?.focus()}
        >
          <div className={iconClasses} />
          <div className="entry">
            <div className={placeholderClasses}>
              <div className="placeholderText">{placeholder}</div>
            </div>
            <input
              ref={inputRef}
              type="text"
              className={inputClasses}
              value={currentValue}
              disabled={disabled}
              maxLength={maxlength > 0 ? maxlength : undefined}
              onChange={handleChange}
              onFocus={handleFocus}
              onBlur={handleBlur}
              onKeyDown={handleKeyDown}
            />
          </div>
        </div>
      }
    />
  );
}
