import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useOptionalAnimation } from '../../core/animations';
import { useSound } from '../../core/sound';
import type { SemanticRole, SemanticRoleOrInherit } from '../../core/theme';
import type { MenusIconName } from '../../generated/icons_menus';
import { Button, SquareIconButton } from './actions';
import { OptionPanel, Spacing } from './layout';
import { Icon } from './media';
import {
  cx,
  FocusBorder,
  FocusLandmark,
  InteractivePrimitive,
  LightingEffect,
  useEffectiveInputMode,
  useSemanticTokenClasses,
} from './primitives';
import { FormDescription, FormLabel, Typography } from './typography';

/* ==================== 44. BaseTextField ==================== */

export type BaseTextFieldForcedState =
  | 'default'
  | 'hovered'
  | 'focused'
  | 'selected_editing'
  | 'disabled'
  | 'invalid_shake';

export interface BaseTextFieldProps {
  readonly value?: string;
  readonly defaultValue?: string;
  readonly placeholder?: string;
  readonly placeholderIcon?: MenusIconName;
  readonly label?: string;
  readonly rows?: number;
  readonly maxLength?: number;
  readonly isNumber?: boolean;
  readonly disabled?: boolean;
  readonly clearable?: boolean;
  readonly role?: 'neutral80' | 'neutral90' | SemanticRole;
  readonly forceState?: BaseTextFieldForcedState;
  readonly selectOnFirstFocus?: boolean;
  readonly onChange?: (value: string) => void;
  readonly onBlur?: (value: string) => void;
  readonly onFocus?: () => void;
  readonly onSubmit?: (value: string) => void;
  readonly onClear?: () => void;
  readonly onKeyDown?: (e: React.KeyboardEvent<HTMLInputElement | HTMLTextAreaElement>) => void;
  readonly onKeyUp?: (e: React.KeyboardEvent<HTMLInputElement | HTMLTextAreaElement>) => void;
  readonly gamepadAlias?: string;
  readonly narrationText?: string;
  readonly tooltip?: string;
  readonly className?: string;
  readonly 'data-testid'?: string;
}

/**
 * T1 Element #44: `BaseTextField` (`index.js` `vg` / `og` / `tg`).
 * Consumes all official `--baseTextField*` 9-slice, typography, caret, and clear-button tokens
 * (including `.menus .neutral90` recessed dark world-name variant) + horizontal shake feedback.
 */
export function BaseTextField({
  value: controlledValue,
  defaultValue = '',
  placeholder,
  placeholderIcon,
  label,
  rows = 1,
  maxLength,
  isNumber = false,
  disabled: disabledProp = false,
  clearable = false,
  role = 'neutral80',
  forceState,
  selectOnFirstFocus = false,
  onChange,
  onBlur,
  onFocus,
  onSubmit,
  onClear,
  onKeyDown,
  onKeyUp,
  gamepadAlias,
  narrationText,
  tooltip,
  className,
  'data-testid': dataTestId,
}: BaseTextFieldProps): React.ReactElement {
  const [internalVal, setInternalVal] = useState(defaultValue);
  const value = controlledValue !== undefined ? controlledValue : internalVal;
  const [hovered, setHovered] = useState(false);
  const [focused, setFocused] = useState(false);
  const [shaking, setShaking] = useState(false);
  const firstFocusRef = useRef(true);
  const shakeTimerRef = useRef<number | null>(null);
  const inputRef = useRef<HTMLInputElement & HTMLTextAreaElement>(null);

  const { allowHover } = useEffectiveInputMode();
  const { play } = useSound();

  const disabled = disabledProp || forceState === 'disabled';
  const isHovered = !disabled && (forceState === 'hovered' || (allowHover && hovered));
  const isSelected = !disabled && (forceState === 'selected_editing' || focused);
  const isFocused = !disabled && (forceState === 'focused' || focused);
  const isShaking = forceState === 'invalid_shake' || shaking;

  const triggerShake = useCallback(() => {
    play('ui.reject');
    setShaking(false);
    window.requestAnimationFrame(() => {
      setShaking(true);
      if (shakeTimerRef.current !== null) window.clearTimeout(shakeTimerRef.current);
      shakeTimerRef.current = window.setTimeout(() => setShaking(false), 240);
    });
  }, [play]);

  useEffect(() => {
    return () => {
      if (shakeTimerRef.current !== null) window.clearTimeout(shakeTimerRef.current);
    };
  }, []);

  const handleChange = (nextRaw: string): void => {
    if (disabled) return;
    if (isNumber && nextRaw !== '' && !/^-?\d*\.?\d*$/.test(nextRaw)) {
      triggerShake();
      return;
    }
    if (maxLength !== undefined && nextRaw.length > maxLength) {
      triggerShake();
      return;
    }
    if (controlledValue === undefined) setInternalVal(nextRaw);
    onChange?.(nextRaw);
  };

  const handleClear = (): void => {
    if (disabled) return;
    play('random.click');
    if (controlledValue === undefined) setInternalVal('');
    onChange?.('');
    onClear?.();
    inputRef.current?.focus();
  };

  const showClear = clearable && !disabled && value.length > 0;
  const isMultiline = rows > 1;
  const isNeutral90 = role === 'neutral90';

  const fieldNode = (
    <div
      className={cx(
        'ore-base-textfield',
        isHovered && 'hovered',
        isFocused && 'focused',
        isSelected && 'selected',
        disabled && 'disabled',
        showClear && 'ore-base-textfield--has-clear',
        isShaking && 'ore-base-textfield--shake',
        className,
      )}
      title={tooltip}
      data-testid={dataTestId}
      data-gamepad-alias={gamepadAlias}
      onMouseEnter={() => {
        if (!disabled && allowHover) setHovered(true);
      }}
      onMouseLeave={() => setHovered(false)}
    >
      <FocusBorder role={role} inset="outside" disabled={disabled} forceVisible={forceState === 'focused'} />
      {placeholderIcon && (
        <span className="ore-base-textfield-icon">
          <Icon name={placeholderIcon} role={role} disabled={disabled} />
        </span>
      )}
      {isMultiline ? (
        <textarea
          ref={inputRef}
          rows={rows}
          value={value}
          placeholder={placeholder}
          disabled={disabled}
          aria-label={narrationText ?? label ?? placeholder}
          className="ore-base-textfield-input"
          onChange={(e) => handleChange(e.target.value)}
          onFocus={(e) => {
            setFocused(true);
            if (selectOnFirstFocus && firstFocusRef.current) {
              firstFocusRef.current = false;
              e.currentTarget.select();
            }
            onFocus?.();
          }}
          onBlur={() => {
            setFocused(false);
            onBlur?.(value);
          }}
          onKeyDown={(e) => {
            if (maxLength !== undefined && value.length >= maxLength && e.key.length === 1 && !e.ctrlKey && !e.metaKey) {
              triggerShake();
            }
            onKeyDown?.(e);
          }}
          onKeyUp={onKeyUp}
        />
      ) : (
        <input
          ref={inputRef}
          type="text"
          inputMode={isNumber ? 'decimal' : 'text'}
          value={value}
          placeholder={placeholder}
          disabled={disabled}
          aria-label={narrationText ?? label ?? placeholder}
          className="ore-base-textfield-input"
          onChange={(e) => handleChange(e.target.value)}
          onFocus={(e) => {
            setFocused(true);
            if (selectOnFirstFocus && firstFocusRef.current) {
              firstFocusRef.current = false;
              e.currentTarget.select();
            }
            onFocus?.();
          }}
          onBlur={() => {
            setFocused(false);
            onBlur?.(value);
          }}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              onSubmit?.(value);
            } else if (
              maxLength !== undefined &&
              value.length >= maxLength &&
              e.key.length === 1 &&
              !e.ctrlKey &&
              !e.metaKey
            ) {
              triggerShake();
            }
            onKeyDown?.(e);
          }}
          onKeyUp={onKeyUp}
        />
      )}
      {showClear && (
        <button
          type="button"
          aria-label="Clear text"
          className="ore-base-textfield-clear"
          onClick={handleClear}
        >
          <Icon name="Cross" role={role} type="small" />
        </button>
      )}
    </div>
  );

  return (
    <div className="menus ore-base-textfield-wrap">
      {isNeutral90 ? (
        <div className="neutral90" style={{ display: 'flex', flex: 1, width: '100%' }}>
          {fieldNode}
        </div>
      ) : (
        fieldNode
      )}
    </div>
  );
}

/* ==================== 45. TextField ==================== */

export const TextFieldValidationResult = {
  VALID: 'VALID',
  INVALID: 'INVALID',
} as const;

export type TextFieldValidationStatus =
  (typeof TextFieldValidationResult)[keyof typeof TextFieldValidationResult];

export interface TextFieldProps extends Omit<BaseTextFieldProps, 'label'> {
  readonly label?: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly textDisabled?: boolean;
  readonly transparent?: boolean;
  readonly wrapperRole?: SemanticRoleOrInherit;
  readonly indentedPanel?: boolean;
  readonly validationStatus?: TextFieldValidationStatus;
  readonly validationError?: string;
}

/**
 * T1 Element #45: `TextField` (`index.js` `aE` / `aE.WithButton` / `aE.ValidationResult`).
 */
function TextFieldBase({
  label,
  description,
  disabled = false,
  textDisabled,
  transparent = false,
  role = 'neutral80',
  wrapperRole = 'neutral',
  indentedPanel = false,
  validationStatus,
  validationError,
  ...rest
}: TextFieldProps): React.ReactElement {
  const isInvalid = validationStatus === TextFieldValidationResult.INVALID || Boolean(validationError);
  return (
    <OptionPanel
      role={wrapperRole}
      isTransparent={transparent}
      indented={indentedPanel}
      border={!transparent}
    >
      {label && (
        <>
          <FormLabel disabled={disabled}>{label}</FormLabel>
          <Spacing size={1} />
        </>
      )}
      <BaseTextField
        role={role}
        disabled={disabled || textDisabled}
        forceState={isInvalid ? 'invalid_shake' : rest.forceState}
        {...rest}
      />
      {isInvalid && validationError && (
        <>
          <Spacing size={1} />
          <Typography type="captionShort" role="destructiveTint">
            {validationError}
          </Typography>
        </>
      )}
      {description && (
        <>
          <Spacing size={1} />
          <FormDescription disabled={disabled}>{description}</FormDescription>
        </>
      )}
    </OptionPanel>
  );
}

export interface TextFieldWithButtonProps extends TextFieldProps {
  readonly buttonText: React.ReactNode;
  readonly buttonVariant?: 'primary' | 'secondary' | 'destructive' | 'hero';
  readonly buttonInputLegend?: string | false;
  readonly buttonDisabled?: boolean;
  readonly buttonOnClick?: () => void;
}

function TextFieldWithButton({
  label,
  description,
  disabled = false,
  textDisabled,
  transparent = false,
  role = 'neutral80',
  wrapperRole = 'neutral',
  indentedPanel = false,
  validationStatus,
  validationError,
  buttonText,
  buttonVariant = 'secondary',
  buttonInputLegend,
  buttonDisabled = false,
  buttonOnClick,
  ...rest
}: TextFieldWithButtonProps): React.ReactElement {
  const isInvalid = validationStatus === TextFieldValidationResult.INVALID || Boolean(validationError);
  return (
    <OptionPanel
      role={wrapperRole}
      isTransparent={transparent}
      indented={indentedPanel}
      border={!transparent}
    >
      {label && (
        <>
          <FormLabel disabled={disabled}>{label}</FormLabel>
          <Spacing size={1} />
        </>
      )}
      <div className="ore-textfield-with-btn">
        <div style={{ flex: 1, minWidth: 0, display: 'flex' }}>
          <BaseTextField
            role={role}
            disabled={disabled || textDisabled}
            forceState={isInvalid ? 'invalid_shake' : rest.forceState}
            {...rest}
          />
        </div>
        <div className="ore-textfield-btn-slot">
          <Button
            variant={buttonVariant}
            disabled={disabled || buttonDisabled}
            inputLegend={buttonInputLegend}
            onClick={buttonOnClick}
            fullWidth
          >
            {buttonText}
          </Button>
        </div>
      </div>
      {isInvalid && validationError && (
        <>
          <Spacing size={1} />
          <Typography type="captionShort" role="destructiveTint">
            {validationError}
          </Typography>
        </>
      )}
      {description && (
        <>
          <Spacing size={1} />
          <FormDescription disabled={disabled}>{description}</FormDescription>
        </>
      )}
    </OptionPanel>
  );
}

export const TextField = Object.assign(TextFieldBase, {
  WithButton: TextFieldWithButton,
  ValidationResult: TextFieldValidationResult,
});

/* ==================== 46. ProfanityFilteredTextField ==================== */

const DEFAULT_PROFANITY_PATTERNS = [/\bgrief(er|ing)?\b/i, /\bheck\b/i, /\bbadword\b/i, /\bcurse\b/i];

export interface ProfanityFilteredTextFieldProps extends TextFieldProps {
  readonly filterProfanity?: (text: string) => boolean;
  readonly clearOnProfanity?: boolean;
  readonly forceWarningOpen?: boolean;
}

/**
 * T1 Element #46: `ProfanityFilteredTextField` (`index.js` `SA` / `SA.WithButton`).
 * Checks text on blur against Bedrock profanity policy, optionally clears offensive input,
 * and shows the `ProfanityWarningModal`.
 */
function ProfanityFilteredTextFieldBase({
  value: controlledValue,
  defaultValue = '',
  onChange,
  onBlur,
  filterProfanity,
  clearOnProfanity = true,
  forceWarningOpen = false,
  ...rest
}: ProfanityFilteredTextFieldProps): React.ReactElement {
  const [internalVal, setInternalVal] = useState(defaultValue);
  const value = controlledValue !== undefined ? controlledValue : internalVal;
  const [warningOpen, setWarningOpen] = useState(forceWarningOpen);
  const { play } = useSound();

  useEffect(() => {
    setWarningOpen(forceWarningOpen);
  }, [forceWarningOpen]);

  const checkProfanity = useCallback(
    (text: string): boolean => {
      if (filterProfanity) return filterProfanity(text);
      return DEFAULT_PROFANITY_PATTERNS.some((re) => re.test(text));
    },
    [filterProfanity],
  );

  const handleChange = (v: string): void => {
    if (controlledValue === undefined) setInternalVal(v);
    onChange?.(v);
  };

  const handleBlur = (v: string): void => {
    if (checkProfanity(v)) {
      play('ui.reject');
      setWarningOpen(true);
      if (clearOnProfanity) {
        if (controlledValue === undefined) setInternalVal('');
        onChange?.('');
      }
    }
    onBlur?.(v);
  };

  return (
    <>
      <TextField
        {...rest}
        value={value}
        onChange={handleChange}
        onBlur={handleBlur}
        validationError={warningOpen ? 'Text contains filtered words.' : rest.validationError}
      />
      {warningOpen && (
        <div className="ore-inline-modal-backdrop" role="dialog" aria-modal="true">
          <div className="ore-inline-modal-card">
            <div className="ore-inline-modal-header">
              <Typography type="header5A" role="neutral20">
                Profanity Filter
              </Typography>
            </div>
            <div className="ore-inline-modal-body">
              <Typography type="body" align="center">
                The text you entered cannot be used because it violates Minecraft Community Standards.
              </Typography>
            </div>
            <div className="ore-inline-modal-footer">
              <Button variant="primary" delayedClick onClick={() => setWarningOpen(false)}>
                Close
              </Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

export interface ProfanityFilteredTextFieldWithButtonProps extends TextFieldWithButtonProps {
  readonly filterProfanity?: (text: string) => boolean;
  readonly clearOnProfanity?: boolean;
}

function ProfanityFilteredTextFieldWithButton({
  value: controlledValue,
  defaultValue = '',
  onChange,
  onBlur,
  filterProfanity,
  clearOnProfanity = true,
  ...rest
}: ProfanityFilteredTextFieldWithButtonProps): React.ReactElement {
  const [internalVal, setInternalVal] = useState(defaultValue);
  const value = controlledValue !== undefined ? controlledValue : internalVal;
  const [warningOpen, setWarningOpen] = useState(false);
  const { play } = useSound();

  const checkProfanity = (text: string): boolean =>
    filterProfanity ? filterProfanity(text) : DEFAULT_PROFANITY_PATTERNS.some((re) => re.test(text));

  return (
    <>
      <TextField.WithButton
        {...rest}
        value={value}
        onChange={(v) => {
          if (controlledValue === undefined) setInternalVal(v);
          onChange?.(v);
        }}
        onBlur={(v) => {
          if (checkProfanity(v)) {
            play('ui.reject');
            setWarningOpen(true);
            if (clearOnProfanity) {
              if (controlledValue === undefined) setInternalVal('');
              onChange?.('');
            }
          }
          onBlur?.(v);
        }}
      />
      {warningOpen && (
        <div className="ore-inline-modal-backdrop" role="dialog" aria-modal="true">
          <div className="ore-inline-modal-card">
            <div className="ore-inline-modal-header">
              <Typography type="header5A" role="neutral20">
                Profanity Filter
              </Typography>
            </div>
            <div className="ore-inline-modal-body">
              <Typography type="body" align="center">
                The text you entered was blocked by the profanity filter.
              </Typography>
            </div>
            <div className="ore-inline-modal-footer">
              <Button variant="primary" onClick={() => setWarningOpen(false)}>
                Close
              </Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

export const ProfanityFilteredTextField = Object.assign(ProfanityFilteredTextFieldBase, {
  WithButton: ProfanityFilteredTextFieldWithButton,
});

/* ==================== 47. KeybindInputField ==================== */

export interface KeybindInputFieldProps {
  readonly value?: string;
  readonly defaultValue?: string;
  readonly valueText?: string;
  readonly title?: string;
  readonly isCaptureMode?: boolean;
  readonly isDefaultValue?: boolean;
  readonly onChange?: (nextKey: string) => void;
  readonly onReset?: () => void;
  readonly onClick?: () => void;
  readonly disabled?: boolean;
  readonly hidden?: boolean;
  readonly gamepadAlias?: string;
  readonly inputLegend?: string | false;
  readonly narrationText?: string;
  readonly showResetButton?: boolean;
  readonly className?: string;
}

/**
 * T1 Element #47: `KeybindInputField` (`index.js` `Vme`/`Xme`/`qme`/`zme`).
 * Consumes ALL 7 official `--inputField*` tokens, features animated capture chevrons
 * (`@keyframes cc5ff268d8706e7e3d7b` / `c99acadf06ce73a36fdd`, `800ms steps(2) alternate`),
 * live key capture, and optional paired Reset `SquareIconButton`.
 */
export function KeybindInputField({
  value: controlledValue,
  defaultValue = 'Space',
  valueText,
  title,
  isCaptureMode: controlledCapture,
  isDefaultValue,
  onChange,
  onReset,
  onClick,
  disabled = false,
  hidden = false,
  gamepadAlias,
  inputLegend = 'Rebind',
  narrationText,
  showResetButton = true,
  className,
}: KeybindInputFieldProps): React.ReactElement | null {
  const [internalVal, setInternalVal] = useState(defaultValue);
  const [internalCapture, setInternalCapture] = useState(false);
  const anim = useOptionalAnimation();
  const animOn = anim ? anim.screenAnimationEnabled : true;
  const { play } = useSound();

  const currentVal = controlledValue ?? internalVal;
  const isCapturing = controlledCapture ?? internalCapture;
  const isDefault = isDefaultValue ?? currentVal === defaultValue;

  const bgClass = useSemanticTokenClasses('neutral80', 'background', { interactive: true });
  const borderClass = useSemanticTokenClasses('neutral80', 'border', { interactive: true });
  const shadowClass = useSemanticTokenClasses('neutral80', 'shadow', { interactive: true });
  const textClass = useSemanticTokenClasses('neutral80', 'text', { interactive: true });

  useEffect(() => {
    if (!isCapturing || disabled) return;
    const handleKey = (e: KeyboardEvent): void => {
      e.preventDefault();
      e.stopPropagation();
      if (e.key === 'Escape') {
        play('ui.reject');
        setInternalCapture(false);
        return;
      }
      const label = e.key === ' ' ? 'Space' : e.key.length === 1 ? e.key.toUpperCase() : e.key;
      play('random.click');
      if (controlledValue === undefined) setInternalVal(label);
      onChange?.(label);
      setInternalCapture(false);
    };
    window.addEventListener('keydown', handleKey, true);
    return () => window.removeEventListener('keydown', handleKey, true);
  }, [isCapturing, disabled, controlledValue, onChange, play]);

  if (hidden) return null;

  const field = (
    <FocusLandmark shouldBindFocus={isCapturing} className="menus" style={{ display: 'flex', flex: 1, maxWidth: '24rem' }}>
      <InteractivePrimitive
        disabled={disabled}
        gamepadAlias={gamepadAlias}
        inputLegend={inputLegend}
        narrationText={narrationText ?? `${title ?? 'Keybind'}: ${isCapturing ? 'Press any key' : valueText ?? currentVal}`}
        onClick={() => {
          if (disabled) return;
          if (controlledCapture === undefined) setInternalCapture((c) => !c);
          onClick?.();
        }}
        className={cx('ore-keybind-field', bgClass, borderClass, textClass, className)}
      >
        <div className={cx('ore-keybind-shadow', shadowClass)} aria-hidden="true" />
        <FocusBorder role="neutral80" disabled={disabled} forceVisible={isCapturing} />
        <div className="ore-keybind-inner">
          {isCapturing ? (
            <div className="ore-keybind-capture" data-capture-mode="true">
              <Icon
                name="ChevronRight"
                role="neutral80"
                className={cx(animOn && 'ore-keybind-chevron-anim ore-keybind-chevron-left')}
              />
              <div className="ore-keybind-underline" />
              <Icon
                name="ChevronLeft"
                role="neutral80"
                className={cx(animOn && 'ore-keybind-chevron-anim ore-keybind-chevron-right')}
              />
            </div>
          ) : (
            <Typography type="body" role="neutral80" disableable disabled={disabled} overflowEllipsis>
              {valueText ?? currentVal}
            </Typography>
          )}
        </div>
      </InteractivePrimitive>
    </FocusLandmark>
  );

  if (!title && !showResetButton) return field;

  return (
    <div style={{ display: 'flex', flexDirection: 'row', alignItems: 'center', gap: '1.2rem', width: '100%' }}>
      {title && (
        <Typography type="body" disabled={disabled} style={{ flex: 1 }}>
          {title}
        </Typography>
      )}
      {field}
      {showResetButton && (
        <SquareIconButton
          icon="Reset"
          variant="secondary"
          disabled={disabled || isDefault}
          narrationText={`Reset ${title ?? 'keybind'}`}
          onClick={() => {
            if (controlledValue === undefined) setInternalVal(defaultValue);
            onChange?.(defaultValue);
            onReset?.();
          }}
        />
      )}
    </div>
  );
}

/* ==================== 48. Slider ==================== */

export interface SliderProps {
  readonly value?: number;
  readonly defaultValue?: number;
  readonly range?: readonly [number, number];
  readonly step?: number;
  readonly showSteps?: boolean;
  readonly unit?: string;
  readonly valueText?: string;
  readonly minValueText?: string;
  readonly maxValueText?: string;
  readonly fixedFormatDigits?: number;
  readonly label?: React.ReactNode;
  readonly title?: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly hint?: string;
  readonly onChange?: (value: number) => void;
  readonly onFocusChanged?: (focused: boolean) => void;
  readonly disabled?: boolean;
  readonly thumbRole?: SemanticRole;
  readonly trackRole?: SemanticRole;
  readonly trackOverlayRole?: SemanticRole;
  readonly wrapperRole?: SemanticRole;
  readonly indentedPanel?: boolean;
  readonly tooltip?: string;
  readonly bare?: boolean;
  readonly className?: string;
}

/**
 * T1 Element #48: `Slider` (`BaseSlider` Sme/Cme/wme + `Slider` row kme).
 * Continuous or stepped (`showSteps=true` vertical 0.2rem dividers), `clip-path` fill overlay
 * with `0.3s cubic-bezier(0.39,1.34,0.66,1.02)` spring (`0s linear` while dragging),
 * larger invisible Touch hit envelope vs PC precision thumb, and Gamepad A-select -> L/R stepping.
 */
export function BaseSlider({
  value: controlledValue,
  defaultValue = 50,
  range = [0, 100],
  step = 1,
  showSteps = false,
  minValueText,
  maxValueText,
  onChange,
  onFocusChanged,
  disabled = false,
  thumbRole = 'secondary',
  trackRole = 'neutral50',
  trackOverlayRole = 'primary',
  tooltip,
  className,
}: SliderProps): React.ReactElement {
  const [min, max] = range;
  const [internalVal, setInternalVal] = useState(defaultValue);
  const value = Math.min(max, Math.max(min, controlledValue ?? internalVal));
  const [dragging, setDragging] = useState(false);
  const [hovered, setHovered] = useState(false);
  const [focused, setFocused] = useState(false);
  const [gamepadSelected, setGamepadSelected] = useState(false);

  const trackRef = useRef<HTMLDivElement>(null);
  const { allowHover, isTouch, isFocusInput } = useEffectiveInputMode();
  const { playSemantic } = useSound();

  const trackBg = useSemanticTokenClasses(trackRole, 'background', { interactive: true });
  const trackBorder = useSemanticTokenClasses(trackRole, 'border', { interactive: true });
  const fillBg = useSemanticTokenClasses(trackOverlayRole, 'background', { interactive: true });
  const fillBorder = useSemanticTokenClasses(trackOverlayRole, 'border', { interactive: true });
  const thumbBg = useSemanticTokenClasses(thumbRole, 'background', { interactive: true });
  const thumbBorder = useSemanticTokenClasses(thumbRole, 'border', { interactive: true });
  const thumbShadow = useSemanticTokenClasses(thumbRole, 'shadow', { interactive: true });

  const pct = max > min ? ((value - min) / (max - min)) * 100 : 0;

  const commitValue = useCallback(
    (raw: number) => {
      const clamped = Math.min(max, Math.max(min, raw));
      const stepped = step > 0 ? Math.round((clamped - min) / step) * step + min : clamped;
      const finalVal = Number(Math.min(max, Math.max(min, stepped)).toFixed(4));
      if (controlledValue === undefined) setInternalVal(finalVal);
      if (finalVal !== value) {
        onChange?.(finalVal);
      }
    },
    [min, max, step, controlledValue, value, onChange],
  );

  const updateFromClientX = useCallback(
    (clientX: number) => {
      const el = trackRef.current;
      if (!el) return;
      const rect = el.getBoundingClientRect();
      if (rect.width <= 0) return;
      const ratio = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width));
      commitValue(min + ratio * (max - min));
    },
    [min, max, commitValue],
  );

  const stepValues = useMemo(() => {
    if (!showSteps || step <= 0) return [];
    const count = Math.floor((max - min) / step);
    if (count <= 0 || count > 40) return [];
    return Array.from({ length: count + 1 }, (_, i) => min + i * step);
  }, [showSteps, min, max, step]);

  const handlePointerDown = (e: React.PointerEvent<HTMLDivElement>): void => {
    if (disabled) return;
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    e.preventDefault();
    try {
      e.currentTarget.setPointerCapture(e.pointerId);
    } catch (_err) {
      // Ignore synthetic pointer capture errors
    }
    setDragging(true);
    updateFromClientX(e.clientX);
    playSemantic('press', thumbRole);
  };

  const handlePointerMove = (e: React.PointerEvent<HTMLDivElement>): void => {
    if (!dragging || disabled) return;
    if (e.pointerType === 'mouse' && e.buttons === 0) {
      setDragging(false);
      return;
    }
    updateFromClientX(e.clientX);
  };

  const handlePointerUp = (): void => {
    if (dragging) setDragging(false);
  };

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

  const handleKeyDown = (e: React.KeyboardEvent<HTMLDivElement>): void => {
    if (disabled) return;
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      setGamepadSelected((s) => !s);
      playSemantic('press', thumbRole);
      return;
    }
    if (e.key === 'Escape' && gamepadSelected) {
      e.preventDefault();
      setGamepadSelected(false);
      return;
    }
    const deltaStep = step > 0 ? step : (max - min) / 20;
    if (e.key === 'ArrowRight' || e.key === 'ArrowUp') {
      e.preventDefault();
      commitValue(value + deltaStep);
      playSemantic('press', thumbRole);
    } else if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') {
      e.preventDefault();
      commitValue(value - deltaStep);
      playSemantic('press', thumbRole);
    }
  };

  const stateCls = cx(
    hovered && allowHover && 'hovered',
    (focused || gamepadSelected) && 'focused',
    dragging && 'pressed',
    disabled && 'disabled',
  );

  return (
    <div style={{ width: '100%' }}>
      <div
        ref={trackRef}
        role="slider"
        tabIndex={disabled ? -1 : 0}
        aria-valuemin={min}
        aria-valuemax={max}
        aria-valuenow={value}
        aria-disabled={disabled || undefined}
        title={tooltip}
        data-slider-touch={isTouch ? 'true' : 'false'}
        data-slider-gamepad-selected={gamepadSelected ? 'true' : undefined}
        className={cx(
          'ore-slider-root',
          dragging && 'ore-slider-root--dragging',
          disabled && 'ore-slider-root--disabled',
          stateCls,
          className,
        )}
        onPointerDown={handlePointerDown}
        onPointerMove={handlePointerMove}
        onPointerUp={handlePointerUp}
        onPointerCancel={handlePointerUp}
        onLostPointerCapture={handlePointerUp}
        onDragStart={(e) => e.preventDefault()}
        onMouseEnter={() => {
          if (!disabled && allowHover) setHovered(true);
        }}
        onMouseLeave={() => setHovered(false)}
        onFocus={() => {
          setFocused(true);
          onFocusChanged?.(true);
        }}
        onBlur={() => {
          setFocused(false);
          setGamepadSelected(false);
          onFocusChanged?.(false);
        }}
        onKeyDown={handleKeyDown}
      >
        {/* Background Track */}
        <div className={cx('ore-slider-track', trackBg, trackBorder, stateCls)}>
          <LightingEffect effect="bevel" role={trackRole} interactive={!disabled} disabled={disabled} />
          {showSteps && stepValues.length > 2 && (
            <div className="ore-slider-steps">
              {stepValues.slice(1, -1).map((sv) => (
                <div key={sv} className={cx('ore-slider-step-cell', trackBorder)} />
              ))}
              <div className="ore-slider-step-last" />
            </div>
          )}
        </div>

        {/* Filled Overlay Track (clip-path reveal) */}
        <div
          className={cx('ore-slider-fill', fillBg, fillBorder, stateCls)}
          style={{ clipPath: `inset(0 ${(100 - pct).toFixed(2)}% 0 0)` }}
        >
          <LightingEffect effect="bevel" role={trackOverlayRole} interactive={!disabled} disabled={disabled} />
          {showSteps && stepValues.length > 2 && (
            <div className="ore-slider-steps">
              {stepValues.slice(1, -1).map((sv) => (
                <div key={sv} className={cx('ore-slider-step-cell', fillBorder)} />
              ))}
              <div className="ore-slider-step-last" />
            </div>
          )}
        </div>

        {/* 3D Thumb */}
        <div
          className={cx('ore-slider-thumb', thumbBorder, stateCls)}
          style={{ left: `${pct.toFixed(2)}%` }}
        >
          <FocusBorder
            role={thumbRole}
            disabled={disabled}
            forceVisible={(focused || gamepadSelected) && isFocusInput}
          />
          <div className={cx('ore-slider-thumb-face', thumbBg, stateCls)}>
            <LightingEffect effect="specular" role={thumbRole} interactive={!disabled} disabled={disabled} />
          </div>
          <div className={cx('ore-slider-thumb-shadow', thumbShadow, stateCls)} />
        </div>
      </div>

      {(minValueText || maxValueText) && (
        <div className="ore-slider-bounds">
          <Typography type="captionShort" variant="dimmer" disabled={disabled}>
            {minValueText ?? ''}
          </Typography>
          <Typography type="captionShort" variant="dimmer" disabled={disabled} align="right">
            {maxValueText ?? ''}
          </Typography>
        </div>
      )}
    </div>
  );
}

export function Slider(props: SliderProps): React.ReactElement {
  const {
    title,
    label,
    description,
    value: controlledValue,
    defaultValue = 50,
    unit = '',
    valueText,
    fixedFormatDigits,
    disabled = false,
    wrapperRole = 'neutral',
    indentedPanel = false,
    bare = false,
    onChange,
  } = props;

  const [internalVal, setInternalVal] = useState(defaultValue);
  const currentVal = controlledValue ?? internalVal;

  const formattedVal =
    valueText !== undefined && valueText !== ''
      ? valueText
      : `${fixedFormatDigits !== undefined ? currentVal.toFixed(fixedFormatDigits) : currentVal}${unit}`;

  const sliderControl = (
    <BaseSlider
      {...props}
      value={currentVal}
      onChange={(next) => {
        if (controlledValue === undefined) setInternalVal(next);
        onChange?.(next);
      }}
    />
  );

  if (bare) return sliderControl;

  const heading = title ?? label;

  return (
    <OptionPanel role={wrapperRole} indented={indentedPanel}>
      {heading && (
        <div style={{ display: 'flex', flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
          <FormLabel disabled={disabled}>{heading}</FormLabel>
          <Typography type="body" variant="dimmer" disabled={disabled}>
            {formattedVal}
          </Typography>
        </div>
      )}
      <Spacing size={2} />
      {sliderControl}
      {description && (
        <>
          <Spacing size={1} />
          <FormDescription disabled={disabled}>{description}</FormDescription>
        </>
      )}
    </OptionPanel>
  );
}
