import React, { useEffect, useId, useRef, useState } from 'react';
import { useOptionalAnimation } from '../../core/animations';
import { resolveOreUrl } from '../../core/assets';
import { useSound, type VerifiedOreSoundId } from '../../core/sound';
import type { SemanticRole, SemanticRoleOrInherit } from '../../core/theme';
import type { MenusIconName } from '../../generated/icons_menus';
import { Button, Pressable } from './actions';
import { OptionPanel, Spacing } from './layout';
import { Icon, IconOrImage } from './media';
import {
  cx,
  FocusBorder,
  FocusLandmark,
  InteractivePrimitive,
  LightingEffect,
  SemanticRoleProvider,
  Shortcut,
  useEffectiveInputMode,
  useSemanticTokenClasses,
  type InteractiveForcedState,
} from './primitives';
import { EllipsisText, FormDescription, FormLabel, Typography } from './typography';

/* ==================== 49. Checkbox ==================== */

export interface CheckboxProps {
  readonly value?: boolean;
  readonly defaultValue?: boolean;
  readonly disabled?: boolean;
  readonly narrationText?: string;
  readonly onClick?: (nextValue: boolean) => void;
  readonly soundEffectPressed?: VerifiedOreSoundId | (string & {}) | false;
  readonly checkedRole?: SemanticRole;
  readonly uncheckedRole?: SemanticRole;
  readonly mountFocusBorder?: boolean;
  readonly forceState?: InteractiveForcedState;
  readonly className?: string;
}

/**
 * T1 Element #49: `Checkbox` (`index.js` `_f` / `Bf`).
 * 2.4rem x 2.4rem square checkbox with 0.2rem border, bevel lighting, and centered Checkmark icon.
 * Expands hit area to 4rem x 4rem on Touch devices.
 */
export function Checkbox({
  value: controlledValue,
  defaultValue = false,
  disabled = false,
  narrationText,
  onClick,
  soundEffectPressed,
  checkedRole = 'primary',
  uncheckedRole = 'neutral50',
  mountFocusBorder = true,
  forceState,
  className,
}: CheckboxProps): React.ReactElement {
  const [internalVal, setInternalVal] = useState(defaultValue);
  const checked = controlledValue ?? internalVal;
  const activeRole = checked ? checkedRole : uncheckedRole;

  const bgClass = useSemanticTokenClasses(activeRole, 'background', { interactive: true });
  const borderClass = useSemanticTokenClasses(activeRole, 'border', { interactive: true });

  const toggle = (): void => {
    if (disabled) return;
    const next = !checked;
    if (controlledValue === undefined) setInternalVal(next);
    onClick?.(next);
  };

  return (
    <InteractivePrimitive
      role="checkbox"
      ariaChecked={checked}
      disabled={disabled}
      selected={checked}
      forceState={forceState}
      soundEffectPressed={soundEffectPressed}
      soundRole={activeRole}
      narrationText={narrationText ?? (checked ? 'Checked' : 'Unchecked')}
      onClick={toggle}
      className={cx('ore-checkbox-hit', className)}
    >
      <div className={cx('ore-checkbox', bgClass, borderClass)}>
        {mountFocusBorder && <FocusBorder role={activeRole} disabled={disabled} />}
        <LightingEffect effect="bevel" role={activeRole} interactive={!disabled} disabled={disabled} />
        {checked && (
          <Icon name="Checkmark" role={checkedRole} width="1.6rem" height="1.2rem" disabled={disabled} />
        )}
      </div>
    </InteractivePrimitive>
  );
}

/* ==================== 50. CheckboxRow ==================== */

export interface CheckboxRowProps {
  readonly value?: boolean;
  readonly defaultValue?: boolean;
  readonly onChange?: (next: boolean) => void;
  readonly title: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly disabled?: boolean;
  readonly small?: boolean;
  readonly hintNarration?: string;
  readonly soundEffectPressed?: VerifiedOreSoundId | (string & {}) | false;
  readonly wrapperRole?: SemanticRole;
  readonly className?: string;
}

/**
 * T1 Element #50: `CheckboxRow` (`index.js` `$f`).
 * Full-width clickable settings row (`6.4rem` default / `4.8rem` small) pairing `Checkbox` + title/description.
 */
export function CheckboxRow({
  value: controlledValue,
  defaultValue = false,
  onChange,
  title,
  description,
  disabled = false,
  small = false,
  hintNarration,
  soundEffectPressed,
  wrapperRole = 'neutral',
  className,
}: CheckboxRowProps): React.ReactElement {
  const [internalVal, setInternalVal] = useState(defaultValue);
  const checked = controlledValue ?? internalVal;
  const bgClass = useSemanticTokenClasses(wrapperRole, 'background', { interactive: true });
  const borderClass = useSemanticTokenClasses(wrapperRole, 'border');

  const toggle = (): void => {
    if (disabled) return;
    const next = !checked;
    if (controlledValue === undefined) setInternalVal(next);
    onChange?.(next);
  };

  return (
    <InteractivePrimitive
      role="checkbox"
      ariaChecked={checked}
      disabled={disabled}
      selected={checked}
      soundEffectPressed={soundEffectPressed}
      narrationText={[
        typeof title === 'string' ? title : '',
        checked ? 'Checked' : 'Unchecked',
        hintNarration ?? '',
      ]
        .filter(Boolean)
        .join(' . ')}
      onClick={toggle}
      className={cx(
        'ore-checkbox-row ore-option-panel--bordered',
        small && 'ore-checkbox-row--small',
        bgClass,
        borderClass,
        className,
      )}
    >
      <LightingEffect effect="bevel" role={wrapperRole} interactive={false} />
      <FocusBorder role={wrapperRole} inset="edge" disabled={disabled} />
      <div className="ore-checkbox-row-inner">
        <div
          className={cx(
            'ore-checkbox',
            checked ? 'vanilla-primary-background-interactive vanilla-primary-border-interactive' : 'vanilla-neutral50-background-interactive vanilla-neutral50-border-interactive',
            disabled && 'disabled',
          )}
        >
          <LightingEffect effect="bevel" role={checked ? 'primary' : 'neutral50'} interactive={!disabled} disabled={disabled} />
          {checked && <Icon name="Checkmark" role="primary" width="1.6rem" height="1.2rem" disabled={disabled} />}
        </div>
        <div className="ore-checkbox-row-copy">
          <FormLabel disabled={disabled}>{title}</FormLabel>
          {description && (
            <>
              <Spacing size={1} />
              <FormDescription disabled={disabled}>{description}</FormDescription>
            </>
          )}
        </div>
      </div>
    </InteractivePrimitive>
  );
}

/* ==================== 51. BaseSwitch ==================== */

const SWITCH_ON_IMAGE = '/hbui/assets/onImage-b40d0be137ba09eb7464.png';
const SWITCH_OFF_IMAGE = '/hbui/assets/offImage-cc9095b148d166ec7212.png';

export interface BaseSwitchProps {
  readonly value?: boolean;
  readonly defaultValue?: boolean;
  readonly onChange?: (next: boolean) => void;
  readonly disabled?: boolean;
  readonly onFocusChanged?: (focused: boolean) => void;
  readonly showOnOffText?: boolean;
  readonly soundEffectHovered?: VerifiedOreSoundId | (string & {}) | false;
  readonly soundEffectFocused?: VerifiedOreSoundId | (string & {}) | false;
  readonly soundEffectPressed?: VerifiedOreSoundId | (string & {}) | false;
  readonly offNarrationText?: string;
  readonly onNarrationText?: string;
  readonly onRole?: SemanticRole;
  readonly offRole?: SemanticRole;
  readonly thumbRole?: SemanticRole;
  /** Optional custom icon rendered on the thumb face (e.g. Hardcore mode heart) */
  readonly imgSrc?: string;
  readonly tooltip?: string;
  readonly forceState?: InteractiveForcedState;
  readonly className?: string;
}

/**
 * T1 Element #51: `BaseSwitch` (`index.js` `SO`).
 * 6rem x 2.8rem dual-half track (`onImage` / `offImage`) + 3.2rem x 3.2rem elevated 3D thumb
 * animated with 250ms squish keyframes (`a105b6f3afff8c19e69f` / `fb3f380ff3fe1a7abdde`,
 * `cubic-bezier(0.34,1.56,0.64,1)`).
 */
export function BaseSwitch({
  value: controlledValue,
  defaultValue = false,
  onChange,
  disabled = false,
  onFocusChanged,
  showOnOffText = false,
  soundEffectHovered,
  soundEffectFocused,
  soundEffectPressed,
  offNarrationText = 'Off',
  onNarrationText = 'On',
  onRole = 'primary',
  offRole = 'neutral50',
  thumbRole = 'secondary',
  imgSrc,
  tooltip,
  forceState,
  className,
}: BaseSwitchProps): React.ReactElement {
  const [internalVal, setInternalVal] = useState(defaultValue);
  const value = controlledValue ?? internalVal;
  const [animDir, setAnimDir] = useState<'none' | 'on' | 'off'>('none');
  const prevValRef = useRef(value);
  const anim = useOptionalAnimation();
  const animOn = anim ? anim.screenAnimationEnabled : true;

  useEffect(() => {
    if (prevValRef.current !== value) {
      if (animOn) {
        setAnimDir(value ? 'on' : 'off');
      }
      prevValRef.current = value;
    }
  }, [value, animOn]);

  const onBg = useSemanticTokenClasses(onRole, 'background', { interactive: false });
  const offBg = useSemanticTokenClasses(offRole, 'background', { interactive: false });
  const trackBorder = useSemanticTokenClasses(offRole, 'border', { interactive: true });
  const thumbBg = useSemanticTokenClasses(thumbRole, 'background', { interactive: true });
  const thumbBorder = useSemanticTokenClasses(thumbRole, 'border', { interactive: true });
  const thumbShadow = useSemanticTokenClasses(thumbRole, 'shadow', { interactive: true });
  const labelText = useSemanticTokenClasses('neutral', 'text', { interactive: true });

  const handleToggle = (): void => {
    if (disabled) return;
    const next = !value;
    if (controlledValue === undefined) setInternalVal(next);
    if (animOn) setAnimDir(next ? 'on' : 'off');
    onChange?.(next);
  };

  return (
    <InteractivePrimitive
      role="switch"
      ariaChecked={value}
      disabled={disabled}
      forceState={forceState}
      onClick={handleToggle}
      onFocusChanged={onFocusChanged}
      soundEffectHovered={soundEffectHovered}
      soundEffectFocused={soundEffectFocused}
      soundEffectPressed={soundEffectPressed}
      soundRole={value ? onRole : offRole}
      narrationText={value ? onNarrationText : offNarrationText}
      inputLegend="Toggle"
      tooltip={tooltip}
      className={cx('ore-switch-root', className)}
    >
      {showOnOffText && (
        <span
          className={cx('ore-switch-onoff-label ore-switch-off-text', labelText)}
          style={{ opacity: value ? 0.6 : 1 }}
        >
          OFF
        </span>
      )}

      <div className={cx('ore-switch-track', trackBorder, disabled && 'disabled')}>
        <FocusBorder role={thumbRole} disabled={disabled} />
        <div className="ore-switch-track-halves">
          <div className={cx('ore-switch-half', onBg, disabled && 'disabled')}>
            <img src={SWITCH_ON_IMAGE} alt="" className="ore-switch-img-on" />
            <LightingEffect effect="bevel" role={onRole} interactive={false} right={false} disabled={disabled} />
          </div>
          <div className={cx('ore-switch-half', offBg, disabled && 'disabled')}>
            <img src={SWITCH_OFF_IMAGE} alt="" className="ore-switch-img-off" />
            <LightingEffect effect="bevel" role={offRole} interactive={false} left={false} disabled={disabled} />
          </div>
        </div>

        <div
          key={animDir === 'none' ? 'static' : `${animDir}-${String(value)}`}
          className={cx(
            'ore-switch-thumb-pos',
            animDir === 'on'
              ? 'ore-switch-thumb-pos--anim-on'
              : animDir === 'off'
                ? 'ore-switch-thumb-pos--anim-off'
                : value
                  ? 'ore-switch-thumb-pos--on'
                  : 'ore-switch-thumb-pos--off',
          )}
        >
          <div className={cx('ore-switch-thumb-inner', thumbBorder)}>
            <div className={cx('ore-switch-thumb-face', thumbBg)}>
              <LightingEffect effect="specular" role={thumbRole} interactive={!disabled} disabled={disabled} />
              {imgSrc && (
                <img
                  src={resolveOreUrl(imgSrc)}
                  alt=""
                  className="ore-image-pixelated"
                  style={{ width: '2rem', height: '2rem', position: 'relative', zIndex: 2 }}
                />
              )}
            </div>
            <div className={cx('ore-switch-thumb-shadow', thumbShadow)} />
          </div>
        </div>
      </div>

      {showOnOffText && (
        <span
          className={cx('ore-switch-onoff-label ore-switch-on-text', labelText)}
          style={{ opacity: value ? 1 : 0.6 }}
        >
          ON
        </span>
      )}
    </InteractivePrimitive>
  );
}

/* ==================== 52. Switch ==================== */

export interface SwitchProps extends BaseSwitchProps {
  readonly title: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly wrapperRole?: SemanticRole;
  readonly indentedPanel?: boolean;
  readonly 'data-testid'?: string;
}

/**
 * T1 Element #52: `Switch` (`index.js` `PO`).
 * `OptionPanel` settings row pairing left title/description with right-aligned `BaseSwitch`.
 */
export function Switch({
  title,
  description,
  value: controlledValue,
  defaultValue = false,
  onChange,
  disabled = false,
  wrapperRole = 'neutral',
  indentedPanel = false,
  'data-testid': dataTestId,
  ...rest
}: SwitchProps): React.ReactElement {
  const [internalVal, setInternalVal] = useState(defaultValue);
  const value = controlledValue ?? internalVal;

  const handleChange = (next: boolean): void => {
    if (controlledValue === undefined) setInternalVal(next);
    onChange?.(next);
  };

  return (
    <OptionPanel role={wrapperRole} indented={indentedPanel} data-testid={dataTestId}>
      <div
        className="ore-switch-row"
        onClick={() => {
          if (!disabled) handleChange(!value);
        }}
        style={{ cursor: disabled ? 'not-allowed' : 'pointer' }}
      >
        <div className="ore-switch-row-copy">
          <FormLabel disabled={disabled}>{title}</FormLabel>
          {description && (
            <>
              <Spacing size={1} />
              <FormDescription disabled={disabled}>{description}</FormDescription>
            </>
          )}
        </div>
        <div onClick={(e) => e.stopPropagation()}>
          <BaseSwitch
            {...rest}
            value={value}
            disabled={disabled}
            onChange={handleChange}
          />
        </div>
      </div>
    </OptionPanel>
  );
}

/* ==================== 53. RadioBox ==================== */

export interface RadioBoxProps {
  readonly checked?: boolean;
  readonly onClick?: () => void;
  readonly label?: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly disabled?: boolean;
  readonly onFocusChanged?: (focused: boolean) => void;
  readonly checkedRole?: SemanticRole;
  readonly uncheckedRole?: SemanticRole;
  readonly textRole?: SemanticRoleOrInherit;
  readonly soundEffectPressed?: VerifiedOreSoundId | (string & {}) | false;
  readonly forceState?: InteractiveForcedState;
  readonly className?: string;
}

/**
 * T1 Element #53: `RadioBox` (`index.js` `nY` / `tY`).
 * Iconic Minecraft 45-degree rotated diamond radio button (`2rem x 2rem`) with faceted 3D core.
 */
export function RadioBox({
  checked = false,
  onClick,
  label,
  description,
  disabled = false,
  onFocusChanged,
  checkedRole = 'primary',
  uncheckedRole = 'neutral50',
  textRole = 'neutral',
  soundEffectPressed,
  forceState,
  className,
}: RadioBoxProps): React.ReactElement {
  const activeRole = checked ? checkedRole : uncheckedRole;
  const bgClass = useSemanticTokenClasses(activeRole, 'background', { interactive: true });
  const borderClass = useSemanticTokenClasses(activeRole, 'border', { interactive: true });

  return (
    <InteractivePrimitive
      role="radio"
      ariaChecked={checked}
      disabled={disabled}
      selected={checked}
      forceState={forceState}
      onClick={onClick}
      onFocusChanged={onFocusChanged}
      soundEffectPressed={soundEffectPressed}
      narrationText={typeof label === 'string' ? `${label} . ${checked ? 'Selected' : 'Unselected'}` : undefined}
      className={cx('ore-radio-row', className)}
    >
      <div className={cx('ore-radio-diamond', bgClass, borderClass)}>
        <FocusBorder role={activeRole} disabled={disabled} />
        <LightingEffect effect="specular" role={activeRole} interactive={!disabled} disabled={disabled} />
        {checked && (
          <div className="ore-radio-inner-core">
            <div className="ore-radio-core-left" />
            <div className="ore-radio-core-right" />
          </div>
        )}
      </div>
      {(label !== undefined || description !== undefined) && (
        <div className="ore-radio-label">
          {label !== undefined && (
            <FormLabel role={textRole} disabled={disabled}>
              {label}
            </FormLabel>
          )}
          {description !== undefined && (
            <FormDescription role={textRole} disabled={disabled}>
              {description}
            </FormDescription>
          )}
        </div>
      )}
    </InteractivePrimitive>
  );
}

/* ==================== 54. RadioGroup ==================== */

export interface RadioGroupOption<T extends string = string> {
  readonly value: T;
  readonly label: React.ReactNode;
  readonly description?: React.ReactNode;
}

export interface RadioGroupProps<T extends string = string> {
  readonly options: readonly RadioGroupOption<T>[];
  readonly title?: React.ReactNode;
  readonly value?: T;
  readonly defaultValue?: T;
  readonly onChange?: (value: T) => void;
  readonly disabled?: boolean;
  readonly disabledValues?: readonly T[];
  readonly onFocusChanged?: (focused: boolean) => void;
  readonly checkedRole?: SemanticRole;
  readonly uncheckedRole?: SemanticRole;
  readonly wrapperRole?: SemanticRole;
  readonly soundEffectPressed?: VerifiedOreSoundId | (string & {}) | false;
  readonly indentedPanel?: boolean;
  readonly compact?: boolean;
  readonly className?: string;
}

/**
 * T1 Element #54: `RadioGroup` (`index.js` `oY`).
 * `OptionPanel` vertical list of `RadioBox` options supporting `disabledValues` & `compact` mode.
 */
export function RadioGroup<T extends string = string>({
  options,
  title,
  value: controlledValue,
  defaultValue,
  onChange,
  disabled = false,
  disabledValues = [],
  onFocusChanged,
  checkedRole = 'primary',
  uncheckedRole = 'neutral50',
  wrapperRole = 'neutral',
  soundEffectPressed,
  indentedPanel = false,
  compact = false,
  className,
}: RadioGroupProps<T>): React.ReactElement {
  const [internalVal, setInternalVal] = useState<T | undefined>(defaultValue ?? options[0]?.value);
  const selectedVal = controlledValue ?? internalVal;

  return (
    <OptionPanel role={wrapperRole} indented={indentedPanel} compact={compact} className={className}>
      {title && (
        <>
          <FormLabel disabled={disabled}>{title}</FormLabel>
          <Spacing size={1} />
        </>
      )}
      <div role="radiogroup" style={{ display: 'flex', flexDirection: 'column', gap: compact ? '0.2rem' : '0.4rem' }}>
        {options.map((opt) => {
          const itemDisabled = disabled || disabledValues.includes(opt.value);
          return (
            <RadioBox
              key={opt.value}
              checked={selectedVal === opt.value}
              label={opt.label}
              description={opt.description}
              disabled={itemDisabled}
              checkedRole={checkedRole}
              uncheckedRole={uncheckedRole}
              soundEffectPressed={soundEffectPressed}
              onFocusChanged={onFocusChanged}
              onClick={() => {
                if (itemDisabled) return;
                if (controlledValue === undefined) setInternalVal(opt.value);
                onChange?.(opt.value);
              }}
            />
          );
        })}
      </div>
    </OptionPanel>
  );
}

/* ==================== 55. ToggleButton ==================== */

export interface ToggleButtonProps {
  readonly children?: React.ReactNode;
  readonly Icon?: MenusIconName | React.ReactNode;
  readonly selected?: boolean;
  readonly disabled?: boolean;
  readonly onClick?: () => void;
  readonly onFocusChanged?: (focused: boolean) => void;
  readonly wrapText?: boolean;
  readonly gamepadAlias?: string;
  readonly soundEffectPressed?: VerifiedOreSoundId | (string & {}) | false;
  readonly onRole?: SemanticRole;
  readonly offRole?: SemanticRole;
  readonly forceState?: InteractiveForcedState;
  readonly className?: string;
}

/**
 * T1 Element #55: `ToggleButton` (`index.js` `GX` / `$X` ToggleSkeleton).
 * Elevated 3D segmented toggle (`5.2rem` height) — green `primary` depressed with bottom
 * indicator bar when selected, light `secondary` raised when unselected.
 */
export function ToggleButton({
  children,
  Icon: iconProp,
  selected = false,
  disabled = false,
  onClick,
  onFocusChanged,
  wrapText = false,
  gamepadAlias,
  soundEffectPressed,
  onRole = 'primary',
  offRole = 'secondary',
  forceState,
  className,
}: ToggleButtonProps): React.ReactElement {
  const activeRole = selected ? onRole : offRole;
  const borderClass = useSemanticTokenClasses(offRole, 'border', { interactive: false });
  const bgClass = useSemanticTokenClasses(activeRole, 'background', { interactive: !selected });
  const textClass = useSemanticTokenClasses(activeRole, 'text', { interactive: !selected });
  const iconBarClass = useSemanticTokenClasses(onRole, 'icon', { interactive: false });
  const shadowClass = useSemanticTokenClasses(offRole, 'shadow', { interactive: true });

  return (
    <InteractivePrimitive
      disabled={disabled}
      selected={selected}
      forceState={forceState}
      gamepadAlias={gamepadAlias}
      soundEffectPressed={soundEffectPressed}
      soundRole={activeRole}
      inputLegend="Select"
      onClick={onClick}
      onFocusChanged={onFocusChanged}
      className={cx(
        'ore-toggle-btn',
        borderClass,
        selected && 'ore-toggle-btn--selected',
        className,
      )}
    >
      <SemanticRoleProvider role={activeRole}>
        <FocusBorder role={activeRole} disabled={disabled} />
        <div
          data-testid="toggle"
          className={cx('ore-toggle-btn-face', bgClass, textClass, disabled && 'disabled')}
        >
          <LightingEffect
            effect="bevel"
            role={activeRole}
            interactive={!selected}
            disabled={disabled}
          />
          <div style={{ display: 'flex', flexDirection: 'row', alignItems: 'center', justifyContent: 'center', maxWidth: '100%', gap: '0.6rem' }}>
            {iconProp && <IconOrImage icon={iconProp} disabled={disabled} role={activeRole} />}
            <Typography
              type="body"
              role={activeRole}
              align="center"
              disableable
              interactive={!selected}
              disabled={disabled}
              whiteSpace={wrapText ? 'normal' : 'nowrap'}
            >
              {wrapText ? children : <EllipsisText>{children}</EllipsisText>}
            </Typography>
          </div>
          {selected && (
            <div className={cx('ore-toggle-btn-indicator', iconBarClass, disabled && 'disabled')} />
          )}
        </div>
        <div className={cx('ore-toggle-btn-shadow', shadowClass, disabled && 'disabled')} />
      </SemanticRoleProvider>
    </InteractivePrimitive>
  );
}

export function ToggleSkeleton(): React.ReactElement {
  return <div className="ore-toggle-skeleton" aria-busy="true" />;
}

/* ==================== 57. BaseDropdown ==================== */

export interface DropdownOptionItem<T extends string = string> {
  readonly value: T;
  readonly label: string;
  readonly description?: string;
  readonly Icon?: MenusIconName | React.ReactNode;
  readonly disabled?: boolean;
}

export interface BaseDropdownProps<T extends string = string> {
  readonly options: readonly DropdownOptionItem<T>[];
  readonly value?: T;
  readonly defaultValue?: T;
  readonly onChange?: (value: T) => void;
  readonly disabled?: boolean;
  readonly placeholder?: string;
  readonly isOpen?: boolean;
  readonly onOpenClose?: (open: boolean) => void;
  readonly footer?: React.ReactNode;
  readonly gamepadAlias?: string;
  readonly isElevated?: boolean;
  readonly hideDownArrow?: boolean;
  readonly menuRole?: SemanticRole;
  readonly itemRole?: SemanticRole;
  readonly buttonRole?: SemanticRole;
  readonly tooltip?: string;
  readonly className?: string;
}

/**
 * T1 Element #57: `BaseDropdown` (`index.js` `uK` / `ZX` / `jU`).
 * Elevated/flat trigger button + scrollable `max-height: 30rem` popover menu (`4.8rem` rows).
 */
export function BaseDropdown<T extends string = string>({
  options,
  value: controlledValue,
  defaultValue,
  onChange,
  disabled = false,
  placeholder = 'Select an option...',
  isOpen: controlledOpen,
  onOpenClose,
  footer,
  gamepadAlias,
  isElevated = true,
  hideDownArrow = false,
  menuRole = 'secondary',
  itemRole = 'neutral60',
  buttonRole = 'secondary',
  tooltip,
  className,
}: BaseDropdownProps<T>): React.ReactElement {
  const [internalVal, setInternalVal] = useState<T | undefined>(defaultValue);
  const [internalOpen, setInternalOpen] = useState(false);
  const wrapRef = useRef<HTMLDivElement>(null);
  const { playSemantic } = useSound();
  const menuId = useId();

  const selectedVal = controlledValue ?? internalVal;
  const open = controlledOpen ?? internalOpen;
  const selectedOpt = options.find((o) => o.value === selectedVal);

  const setOpen = (next: boolean): void => {
    if (disabled && next) return;
    if (controlledOpen === undefined) setInternalOpen(next);
    onOpenClose?.(next);
    playSemantic(next ? 'expand' : 'contract', menuRole);
  };

  // Close on outside click
  useEffect(() => {
    if (!open) return;
    const onDocPointer = (e: MouseEvent): void => {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', onDocPointer);
    return () => document.removeEventListener('mousedown', onDocPointer);
  }, [open]);

  const menuBorder = useSemanticTokenClasses(menuRole, 'border');
  const itemBg = useSemanticTokenClasses(itemRole, 'background', { interactive: true });
  const itemBorder = useSemanticTokenClasses(itemRole, 'border');
  const itemText = useSemanticTokenClasses(itemRole, 'text', { interactive: true });

  return (
    <div ref={wrapRef} className={cx('ore-dropdown-wrap', className)}>
      {open && (
        <Shortcut options={{ key: 'Escape', button: 'B', inputLegend: 'Close' }} onClick={() => setOpen(false)} />
      )}
      <Pressable
        variant={buttonRole}
        isElevated={isElevated}
        disabled={disabled}
        gamepadAlias={gamepadAlias}
        tooltip={tooltip}
        onClick={() => setOpen(!open)}
        aria-expanded={open}
      >
        <div className="ore-dropdown-trigger-inner">
          <div style={{ display: 'flex', flexDirection: 'row', alignItems: 'center', gap: '0.8rem', flex: 1, minWidth: 0 }}>
            {selectedOpt?.Icon && (
              <IconOrImage icon={selectedOpt.Icon} disabled={disabled} role={buttonRole} />
            )}
            <Typography
              type="body"
              role={buttonRole}
              disabled={disabled}
              overflowEllipsis
              className={!selectedOpt ? 'ore-dropdown-placeholder' : undefined}
            >
              {selectedOpt ? selectedOpt.label : placeholder}
            </Typography>
          </div>
          {!hideDownArrow && (
            <Icon
              name="ChevronDown"
              role={buttonRole}
              disabled={disabled}
              className={cx('ore-dropdown-chevron', open && 'ore-dropdown-chevron--open')}
            />
          )}
        </div>
      </Pressable>

      {open && (
        <FocusLandmark shouldBindFocus className={cx('ore-dropdown-menu', menuBorder)}>
          <div id={menuId} role="listbox">
            {options.map((opt) => {
              const isSelected = opt.value === selectedVal;
              return (
                <InteractivePrimitive
                  key={opt.value}
                  role="option"
                  disabled={opt.disabled}
                  selected={isSelected}
                  onClick={() => {
                    if (opt.disabled) return;
                    if (controlledValue === undefined) setInternalVal(opt.value);
                    onChange?.(opt.value);
                    setOpen(false);
                  }}
                  className={cx('ore-dropdown-item', itemBg, itemBorder, itemText)}
                >
                  <FocusBorder role={itemRole} inset="inside" disabled={opt.disabled} />
                  <div style={{ display: 'flex', flexDirection: 'row', alignItems: 'center', gap: '0.8rem', flex: 1, minWidth: 0 }}>
                    {opt.Icon && <IconOrImage icon={opt.Icon} disabled={opt.disabled} role={itemRole} />}
                    <EllipsisText>{opt.label}</EllipsisText>
                  </div>
                  {isSelected && <Icon name="Checkmark" role="primaryTint" width="1.6rem" height="1.2rem" />}
                </InteractivePrimitive>
              );
            })}
            {footer && <div style={{ padding: '0.8rem 1.2rem', backgroundColor: '#313233' }}>{footer}</div>}
          </div>
        </FocusLandmark>
      )}
    </div>
  );
}

/* ==================== 58. Dropdown (+ ModalMenuDropdown / DropdownOption) ==================== */

export interface DropdownProps<T extends string = string> extends BaseDropdownProps<T> {
  readonly label?: React.ReactNode;
  readonly title?: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly wrapperRole?: SemanticRole;
  readonly indentedPanel?: boolean;
  /** Uses modal menu sheet instead of inline popover (Bedrock `ModalMenuDropdown` vK / Touch picker) */
  readonly modalMode?: boolean;
}

/**
 * T1 Element #58: `Dropdown` (`NEe`/`OEe` inline + `ModalMenuDropdown` vK + `DropdownOption` CK).
 */
export function Dropdown<T extends string = string>({
  label,
  title,
  description,
  wrapperRole = 'neutral',
  indentedPanel = false,
  modalMode,
  disabled = false,
  options,
  value: controlledValue,
  defaultValue,
  onChange,
  placeholder = 'Select...',
  ...rest
}: DropdownProps<T>): React.ReactElement {
  const { isTouch } = useEffectiveInputMode();
  const [internalVal, setInternalVal] = useState<T | undefined>(defaultValue);
  const [modalOpen, setModalOpen] = useState(false);

  const selectedVal = controlledValue ?? internalVal;
  const heading = title ?? label;
  const useModal = modalMode ?? false;
  const selectedOpt = options.find((o) => o.value === selectedVal);

  const handleSelect = (next: T): void => {
    if (controlledValue === undefined) setInternalVal(next);
    onChange?.(next);
  };

  return (
    <OptionPanel role={wrapperRole} indented={indentedPanel}>
      {heading && (
        <>
          <FormLabel disabled={disabled}>{heading}</FormLabel>
          <Spacing size={1} />
        </>
      )}

      {useModal ? (
        <>
          <Pressable
            variant={rest.buttonRole ?? 'secondary'}
            isElevated={rest.isElevated ?? true}
            disabled={disabled}
            onClick={() => setModalOpen(true)}
          >
            <div className="ore-dropdown-trigger-inner">
              <Typography type="body" role={rest.buttonRole ?? 'secondary'} disabled={disabled} overflowEllipsis>
                {selectedOpt ? selectedOpt.label : placeholder}
              </Typography>
              <Icon name="ChevronDown" role={rest.buttonRole ?? 'secondary'} disabled={disabled} />
            </div>
          </Pressable>
          {modalOpen && (
            <div className="ore-inline-modal-backdrop" role="dialog" aria-modal="true" onClick={() => setModalOpen(false)}>
              <div className="ore-inline-modal-card" onClick={(e) => e.stopPropagation()}>
                <div className="ore-inline-modal-header">
                  <Typography type="header5A" role="neutral20">
                    {heading ?? 'Select Option'}
                  </Typography>
                </div>
                <div className="ore-inline-modal-body">
                  {options.map((opt) => (
                    <Button
                      key={opt.value}
                      variant={opt.value === selectedVal ? 'primary' : 'secondary'}
                      disabled={opt.disabled}
                      fullWidth
                      onClick={() => {
                        handleSelect(opt.value);
                        setModalOpen(false);
                      }}
                    >
                      {opt.label}
                    </Button>
                  ))}
                </div>
                <div className="ore-inline-modal-footer">
                  <Button variant="secondary" onClick={() => setModalOpen(false)}>
                    Close
                  </Button>
                </div>
              </div>
            </div>
          )}
        </>
      ) : (
        <BaseDropdown
          {...rest}
          options={options}
          value={selectedVal}
          onChange={handleSelect}
          disabled={disabled}
          placeholder={placeholder}
          isElevated={isTouch ? true : rest.isElevated}
        />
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

/* ==================== 56. Toggles (Segmented Control with Narrow Auto-Collapse) ==================== */

export interface TogglesOption<T extends string = string> {
  readonly value: T;
  readonly label: string;
  readonly description?: string;
  readonly Icon?: MenusIconName | React.ReactNode;
  readonly disabled?: boolean;
}

export interface TogglesProps<T extends string = string> {
  readonly options: readonly TogglesOption<T>[];
  readonly title?: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly value?: T;
  readonly defaultValue?: T;
  readonly onChange?: (value: T) => void;
  readonly disabled?: boolean;
  readonly wrapToggleText?: boolean;
  readonly lockToToggles?: boolean;
  /** Forces narrow mode collapse to Dropdown (or measured automatically when width < 15rem * options.length) */
  readonly narrow?: boolean;
  readonly soundEffectPressed?: VerifiedOreSoundId | (string & {}) | false;
  readonly wrapperRole?: SemanticRole;
  readonly indentedPanel?: boolean;
  readonly skeleton?: boolean;
  readonly className?: string;
}

/**
 * T1 Element #56: `Toggles` (`index.js` `IK` / `xK` / `RK` / `que` AdaptiveOptionSelector).
 * Horizontal segmented control with green (`primary`) selected / light (`secondary`) unselected
 * `ToggleButton`s — AND automatically collapses to `Dropdown` when `narrow=true`,
 * container width `< 15rem * options.length`, or `options.length > 5` (unless `lockToToggles=true`)!
 */
function TogglesBase<T extends string = string>({
  options,
  title,
  description,
  value: controlledValue,
  defaultValue,
  onChange,
  disabled = false,
  wrapToggleText = false,
  lockToToggles = false,
  narrow: forcedNarrow,
  soundEffectPressed,
  wrapperRole = 'neutral',
  indentedPanel = false,
  skeleton = false,
  className,
}: TogglesProps<T>): React.ReactElement {
  const [internalVal, setInternalVal] = useState<T | undefined>(defaultValue ?? options[0]?.value);
  const hostRef = useRef<HTMLDivElement>(null);
  const [measuredCollapse, setMeasuredCollapse] = useState(false);

  const selectedVal = controlledValue ?? internalVal;
  const selectedOpt = options.find((o) => o.value === selectedVal);

  useEffect(() => {
    if (lockToToggles || forcedNarrow === true) return;
    const el = hostRef.current;
    if (!el) return;
    const measure = (): void => {
      const remPx = Number.parseFloat(getComputedStyle(document.documentElement).fontSize) || 10;
      const neededPx = options.length * 11 * remPx;
      setMeasuredCollapse(el.clientWidth > 0 && el.clientWidth < neededPx);
    };
    measure();
    if (typeof ResizeObserver !== 'undefined') {
      const ro = new ResizeObserver(measure);
      ro.observe(el);
      return () => ro.disconnect();
    }
    window.addEventListener('resize', measure);
    return () => window.removeEventListener('resize', measure);
  }, [lockToToggles, forcedNarrow, options.length]);

  const shouldCollapseToDropdown =
    !lockToToggles &&
    (forcedNarrow === true ||
      measuredCollapse ||
      options.length > 5 ||
      options.some((o) => o.label.length > (forcedNarrow ? 26 : 40)));

  const handleSelect = (next: T): void => {
    if (controlledValue === undefined) setInternalVal(next);
    onChange?.(next);
  };

  if (shouldCollapseToDropdown && !skeleton) {
    return (
      <div ref={hostRef} data-toggles-collapsed="dropdown" className={className}>
        <Dropdown
          title={title}
          description={selectedOpt?.description ?? description}
          options={options}
          value={selectedVal}
          onChange={handleSelect}
          disabled={disabled}
          wrapperRole={wrapperRole}
          indentedPanel={indentedPanel}
        />
      </div>
    );
  }

  return (
    <div ref={hostRef} data-toggles-collapsed="segmented" className={className} style={{ width: '100%' }}>
      <OptionPanel role={wrapperRole} indented={indentedPanel}>
        {title && (
          <>
            <FormLabel disabled={disabled}>{title}</FormLabel>
            <Spacing size={1} />
          </>
        )}

        {skeleton ? (
          <ToggleSkeleton />
        ) : (
          <div className="ore-toggles-bar" role="radiogroup">
            {options.map((opt) => {
              const isSelected = opt.value === selectedVal;
              return (
                <ToggleButton
                  key={opt.value}
                  Icon={opt.Icon}
                  selected={isSelected}
                  disabled={disabled || opt.disabled}
                  wrapText={wrapToggleText}
                  soundEffectPressed={isSelected ? false : soundEffectPressed}
                  onClick={() => handleSelect(opt.value)}
                >
                  {opt.label}
                </ToggleButton>
              );
            })}
          </div>
        )}

        {(selectedOpt?.description || description) && (
          <>
            <Spacing size={1} />
            <FormDescription disabled={disabled}>
              {selectedOpt?.description ?? description}
            </FormDescription>
          </>
        )}
      </OptionPanel>
    </div>
  );
}

export const Toggles = Object.assign(TogglesBase, {
  Toggle: ToggleButton,
  Skeleton: ToggleSkeleton,
});
