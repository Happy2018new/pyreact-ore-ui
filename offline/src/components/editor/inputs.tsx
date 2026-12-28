import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  EditorButton,
  EditorDataImage,
  EditorIcon,
  EditorIconButton,
  EditorKeycapBadge,
  EditorText,
  type EditorDataImageType,
  type EditorIconIdentifier,
} from './primitives';

/* ============================================================================
 * 15. editor.checkbox — EditorCheckbox (editorUI:Boolean Checkbox)
 * ========================================================================== */

export interface EditorCheckboxProps {
  readonly value: boolean;
  readonly onChange?: (next: boolean) => void;
  readonly onClick?: () => void;
  readonly title?: string;
  readonly description?: string;
  readonly disabled?: boolean;
  readonly hideLabel?: boolean;
  readonly icon?: EditorIconIdentifier;
  readonly showIconUnchecked?: boolean;
  readonly size?: number;
  readonly className?: string;
}

export function EditorCheckbox({
  value,
  onChange,
  onClick,
  title,
  description,
  disabled = false,
  hideLabel = false,
  icon = 'checkmarkIconMedium',
  showIconUnchecked = false,
  size = 3.2,
  className,
}: EditorCheckboxProps): React.ReactElement {
  const handleToggle = (): void => {
    if (disabled) return;
    onClick?.();
    onChange?.(!value);
  };

  return (
    <div
      className={['ed-checkbox-row', disabled ? 'is-disabled' : undefined, className]
        .filter(Boolean)
        .join(' ')}
    >
      <button
        type="button"
        role="checkbox"
        aria-checked={value}
        aria-label={title || 'Checkbox'}
        disabled={disabled}
        onClick={handleToggle}
        className={['ed-checkbox-box', value ? 'ed-checkbox-box--checked' : undefined]
          .filter(Boolean)
          .join(' ')}
        style={{ width: `${size}rem`, height: `${size}rem` }}
      >
        {(value || showIconUnchecked) && (
          <EditorIcon
            icon={icon}
            sizeOverride={size * 0.55}
            imageState={disabled ? 'disabled' : value ? 'active' : 'mute'}
          />
        )}
      </button>
      {!hideLabel && (title || description) && (
        <div
          onClick={handleToggle}
          style={{ display: 'flex', flexDirection: 'column', gap: '0.1rem' }}
        >
          {title && (
            <EditorText variant={disabled ? 'primaryDisabled' : 'primaryActive'}>
              {title}
            </EditorText>
          )}
          {description && (
            <EditorText
              variant={disabled ? 'primaryDisabled' : 'primaryMute'}
              style={{ fontSize: 'calc(var(--editorFontSize) * 0.85)' }}
            >
              {description}
            </EditorText>
          )}
        </div>
      )}
    </div>
  );
}

/* ============================================================================
 * 16. editor.toggle_switch — EditorToggleSwitch (editorUI:Boolean ToggleSwitch)
 * ========================================================================== */

export interface EditorToggleSwitchProps {
  readonly title?: string;
  readonly value: boolean;
  readonly onChange?: (next: boolean) => void;
  readonly enable?: boolean;
  readonly disabled?: boolean;
  readonly hideLabel?: boolean;
  readonly tooltip?: string;
  readonly className?: string;
}

export function EditorToggleSwitch({
  title,
  value,
  onChange,
  enable = true,
  disabled = false,
  hideLabel = false,
  tooltip,
  className,
}: EditorToggleSwitchProps): React.ReactElement {
  const isDisabled = disabled || !enable;
  const [animDir, setAnimDir] = useState<'on' | 'off' | null>(null);

  const toggle = (): void => {
    if (isDisabled) return;
    const next = !value;
    setAnimDir(next ? 'on' : 'off');
    onChange?.(next);
  };

  return (
    <div
      className={['ed-prop-row ed-prop-row--inline', className].filter(Boolean).join(' ')}
      title={tooltip}
    >
      {!hideLabel && title && (
        <EditorText variant={isDisabled ? 'primaryDisabled' : 'primaryActive'}>
          {title}
        </EditorText>
      )}
      <button
        type="button"
        role="switch"
        aria-checked={value}
        aria-label={title || 'Toggle switch'}
        disabled={isDisabled}
        onClick={toggle}
        className={[
          'ed-switch',
          value ? 'ed-switch--on' : 'ed-switch--off',
          animDir === 'on' ? 'ed-switch--anim-on' : undefined,
          animDir === 'off' ? 'ed-switch--anim-off' : undefined,
        ]
          .filter(Boolean)
          .join(' ')}
      >
        <span className="ed-switch__thumb" />
      </button>
    </div>
  );
}

export interface EditorBooleanPropertyProps {
  readonly title?: string;
  readonly value: boolean;
  readonly onChange?: (next: boolean) => void;
  readonly variant?: 'Checkbox' | 'ToggleSwitch';
  readonly enable?: boolean;
  readonly hideLabel?: boolean;
  readonly tooltip?: string;
}

export function EditorBooleanProperty({
  variant = 'Checkbox',
  enable = true,
  ...rest
}: EditorBooleanPropertyProps): React.ReactElement {
  if (variant === 'ToggleSwitch') {
    return <EditorToggleSwitch {...rest} enable={enable} />;
  }
  return <EditorCheckbox {...rest} disabled={!enable} />;
}

/* ============================================================================
 * 17. editor.text_field — EditorTextField (editorUI:String)
 * ========================================================================== */

export interface EditorTextFieldProps {
  readonly value: string;
  readonly onChange?: (v: string) => void;
  readonly onSubmitValue?: (v: string) => void;
  readonly title?: string;
  readonly description?: string;
  readonly placeholder?: string;
  readonly disabled?: boolean;
  readonly inlineLabel?: boolean;
  readonly isNumberField?: boolean;
  readonly multilineHeight?: number;
  readonly hasClearButton?: boolean;
  readonly regexPattern?: string;
  readonly centerContent?: boolean;
  readonly shouldBlurOnEnter?: boolean;
  readonly shouldBlurOnEscape?: boolean;
  readonly hasError?: boolean;
  readonly className?: string;
}

export function EditorTextField({
  value,
  onChange,
  onSubmitValue,
  title,
  description,
  placeholder,
  disabled = false,
  inlineLabel = false,
  isNumberField = false,
  multilineHeight,
  hasClearButton = false,
  regexPattern,
  centerContent = false,
  shouldBlurOnEnter = true,
  shouldBlurOnEscape = true,
  hasError = false,
  className,
}: EditorTextFieldProps): React.ReactElement {
  const regexValid = useMemo(() => {
    if (!regexPattern || !value) return true;
    try {
      return new RegExp(regexPattern).test(value);
    } catch {
      return true;
    }
  }, [regexPattern, value]);

  const isInvalid = hasError || !regexValid;

  const handleKeyDown = (
    e: React.KeyboardEvent<HTMLInputElement | HTMLTextAreaElement>,
  ): void => {
    if (e.key === 'Enter' && !multilineHeight) {
      onSubmitValue?.(value);
      if (shouldBlurOnEnter) e.currentTarget.blur();
    } else if (e.key === 'Escape' && shouldBlurOnEscape) {
      e.currentTarget.blur();
    }
  };

  return (
    <div
      className={[
        'ed-prop-row',
        inlineLabel ? 'ed-prop-row--inline' : undefined,
        className,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {title && (
        <div className="ed-prop-label">
          <EditorText variant={disabled ? 'primaryDisabled' : 'primaryDefault'}>
            {title}
          </EditorText>
        </div>
      )}
      <div
        className={[
          'ed-textfield-wrap',
          isInvalid ? 'ed-textfield-wrap--error' : undefined,
          disabled ? 'ed-textfield-wrap--disabled' : undefined,
        ]
          .filter(Boolean)
          .join(' ')}
      >
        {multilineHeight ? (
          <textarea
            value={value}
            placeholder={placeholder}
            disabled={disabled}
            onChange={(e) => onChange?.(e.target.value)}
            onBlur={() => onSubmitValue?.(value)}
            onKeyDown={handleKeyDown}
            className={[
              'ed-textfield-input',
              centerContent ? 'ed-textfield-input--center' : undefined,
            ]
              .filter(Boolean)
              .join(' ')}
            style={{ height: `${multilineHeight}rem`, resize: 'vertical' }}
          />
        ) : (
          <input
            type={isNumberField ? 'text' : 'text'}
            inputMode={isNumberField ? 'decimal' : undefined}
            value={value}
            placeholder={placeholder}
            disabled={disabled}
            onChange={(e) => onChange?.(e.target.value)}
            onBlur={() => onSubmitValue?.(value)}
            onKeyDown={handleKeyDown}
            className={[
              'ed-textfield-input',
              centerContent ? 'ed-textfield-input--center' : undefined,
            ]
              .filter(Boolean)
              .join(' ')}
          />
        )}
        {hasClearButton && value.length > 0 && !disabled && (
          <EditorIconButton
            icon="clearIconMedium"
            variant="mute"
            title="Clear"
            onClick={() => {
              onChange?.('');
              onSubmitValue?.('');
            }}
          />
        )}
      </div>
      {description && (
        <EditorText
          variant={isInvalid ? 'cancel' : 'primaryMute'}
          style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}
        >
          {description}
        </EditorText>
      )}
      {!regexValid && (
        <EditorText
          variant="cancel"
          style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}
        >
          Must match pattern: {regexPattern}
        </EditorText>
      )}
    </div>
  );
}

/* ============================================================================
 * 18. editor.number_input_and_slider — EditorNumberInput & NumberSlider
 * ========================================================================== */

export interface EditorNumberInputProps {
  readonly title?: string;
  readonly value: number;
  readonly onChange?: (v: number) => void;
  readonly min?: number;
  readonly max?: number;
  readonly step?: number;
  readonly isInteger?: boolean;
  readonly displayFormat?: 'Default' | 'Percentage';
  readonly variant?: 'InputField' | 'InputFieldAndSlider';
  readonly enable?: boolean;
  readonly disabled?: boolean;
  readonly hideLabel?: boolean;
  readonly tooltip?: string;
  readonly className?: string;
}

function clampAndRound(
  v: number,
  min: number,
  max: number,
  isInteger: boolean,
): number {
  const clamped = Math.min(max, Math.max(min, v));
  return isInteger ? Math.round(clamped) : Number(clamped.toFixed(3));
}

export function EditorNumberSlider({
  value,
  min = 0,
  max = 100,
  isInteger = false,
  disabled = false,
  onChange,
}: {
  readonly value: number;
  readonly min?: number;
  readonly max?: number;
  readonly isInteger?: boolean;
  readonly disabled?: boolean;
  readonly onChange?: (v: number) => void;
}): React.ReactElement {
  const trackRef = useRef<HTMLDivElement>(null);
  const draggingRef = useRef(false);

  const range = Math.max(1e-6, max - min);
  const pct = Math.max(0, Math.min(100, ((value - min) / range) * 100));

  const updateFromClientX = useCallback(
    (clientX: number) => {
      if (disabled || !trackRef.current) return;
      const rect = trackRef.current.getBoundingClientRect();
      const ratio = Math.max(0, Math.min(1, (clientX - rect.left) / Math.max(1, rect.width)));
      const next = clampAndRound(min + ratio * range, min, max, isInteger);
      onChange?.(next);
    },
    [disabled, min, max, range, isInteger, onChange],
  );

  useEffect(() => {
    const onMove = (e: PointerEvent): void => {
      if (!draggingRef.current) return;
      if (e.pointerType === 'mouse' && e.buttons === 0) {
        draggingRef.current = false;
        return;
      }
      updateFromClientX(e.clientX);
    };
    const onUp = (): void => {
      draggingRef.current = false;
    };
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);
    window.addEventListener('pointercancel', onUp);
    window.addEventListener('mouseup', onUp);
    window.addEventListener('blur', onUp);
    return () => {
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
      window.removeEventListener('pointercancel', onUp);
      window.removeEventListener('mouseup', onUp);
      window.removeEventListener('blur', onUp);
    };
  }, [updateFromClientX]);

  return (
    <div
      ref={trackRef}
      role="slider"
      tabIndex={disabled ? -1 : 0}
      aria-valuemin={min}
      aria-valuemax={max}
      aria-valuenow={value}
      aria-disabled={disabled}
      className={['ed-slider-track', disabled ? 'is-disabled' : undefined]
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
        draggingRef.current = true;
        updateFromClientX(e.clientX);
      }}
      onPointerUp={() => {
        draggingRef.current = false;
      }}
      onPointerCancel={() => {
        draggingRef.current = false;
      }}
      onLostPointerCapture={() => {
        draggingRef.current = false;
      }}
      onDragStart={(e) => e.preventDefault()}
      onKeyDown={(e) => {
        if (disabled) return;
        const delta = isInteger ? 1 : range / 20;
        if (e.key === 'ArrowRight' || e.key === 'ArrowUp') {
          e.preventDefault();
          onChange?.(clampAndRound(value + delta, min, max, isInteger));
        } else if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') {
          e.preventDefault();
          onChange?.(clampAndRound(value - delta, min, max, isInteger));
        }
      }}
    >
      <div className="ed-slider-rail">
        <div className="ed-slider-fill" style={{ width: `${pct}%` }} />
      </div>
      <div className="ed-slider-thumb" style={{ left: `${pct}%` }} />
    </div>
  );
}

export function EditorNumberInput({
  title,
  value,
  onChange,
  min = -1000,
  max = 1000,
  isInteger = false,
  displayFormat = 'Default',
  variant = 'InputFieldAndSlider',
  enable = true,
  disabled = false,
  hideLabel = false,
  tooltip,
  className,
}: EditorNumberInputProps): React.ReactElement {
  const isDisabled = disabled || !enable;
  const [draft, setDraft] = useState<string>(() =>
    displayFormat === 'Percentage' ? `${Math.round(value * 100)}%` : String(value),
  );

  useEffect(() => {
    setDraft(
      displayFormat === 'Percentage' ? `${Math.round(value * 100)}%` : String(value),
    );
  }, [value, displayFormat]);

  const parsedNum = Number(draft.replace(/%$/, ''));
  const normalizedNum = displayFormat === 'Percentage' ? parsedNum / 100 : parsedNum;
  const outOfRange = Number.isNaN(normalizedNum) || normalizedNum < min || normalizedNum > max;

  const commit = (raw: string): void => {
    const cleaned = Number(raw.replace(/%$/, '').trim());
    if (Number.isNaN(cleaned)) {
      setDraft(
        displayFormat === 'Percentage' ? `${Math.round(value * 100)}%` : String(value),
      );
      return;
    }
    const target = displayFormat === 'Percentage' ? cleaned / 100 : cleaned;
    onChange?.(clampAndRound(target, min, max, isInteger));
  };

  return (
    <div className={['ed-prop-row', className].filter(Boolean).join(' ')} title={tooltip}>
      {!hideLabel && title && (
        <div className="ed-prop-label">
          <EditorText variant={isDisabled ? 'primaryDisabled' : 'primaryDefault'}>
            {title}
          </EditorText>
        </div>
      )}
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem', width: '100%' }}>
        {variant === 'InputFieldAndSlider' && (
          <EditorNumberSlider
            value={value}
            min={min}
            max={max}
            isInteger={isInteger}
            disabled={isDisabled}
            onChange={onChange}
          />
        )}
        <div style={{ width: variant === 'InputFieldAndSlider' ? '9rem' : '100%' }}>
          <EditorTextField
            value={draft}
            isNumberField
            centerContent
            disabled={isDisabled}
            hasError={outOfRange}
            onChange={setDraft}
            onSubmitValue={commit}
          />
        </div>
      </div>
    </div>
  );
}

/* ============================================================================
 * 19. editor.vector_input — EditorVector2 & EditorVector3 Input
 * ========================================================================== */

export interface EditorVector3Value {
  readonly x: number;
  readonly y: number;
  readonly z: number;
}

export interface EditorVectorInputProps {
  readonly label?: string;
  readonly value: EditorVector3Value;
  readonly onChange?: (next: EditorVector3Value) => void;
  readonly minX?: number;
  readonly maxX?: number;
  readonly minY?: number;
  readonly maxY?: number;
  readonly minZ?: number;
  readonly maxZ?: number;
  readonly defaultX?: number;
  readonly defaultY?: number;
  readonly defaultZ?: number;
  readonly isInteger?: boolean;
  readonly hideYAxis?: boolean;
  readonly hideZAxis?: boolean;
  readonly showClearButton?: boolean;
  readonly disabled?: boolean;
  readonly tooltip?: string;
  readonly className?: string;
}

export function EditorVector3Input({
  label,
  value,
  onChange,
  minX = -10000,
  maxX = 10000,
  minY = -10000,
  maxY = 10000,
  minZ = -10000,
  maxZ = 10000,
  defaultX = 0,
  defaultY = 0,
  defaultZ = 0,
  isInteger = false,
  hideYAxis = false,
  hideZAxis = false,
  showClearButton = false,
  disabled = false,
  tooltip,
  className,
}: EditorVectorInputProps): React.ReactElement {
  const axes: Array<{
    key: 'x' | 'y' | 'z';
    label: string;
    badgeClass: string;
    min: number;
    max: number;
    hidden: boolean;
  }> = [
    { key: 'x', label: 'X', badgeClass: 'ed-vector-badge--x', min: minX, max: maxX, hidden: false },
    { key: 'y', label: 'Y', badgeClass: 'ed-vector-badge--y', min: minY, max: maxY, hidden: hideYAxis },
    { key: 'z', label: 'Z', badgeClass: 'ed-vector-badge--z', min: minZ, max: maxZ, hidden: hideZAxis },
  ];

  const handleAxisChange = (axis: 'x' | 'y' | 'z', raw: string, min: number, max: number): void => {
    const parsed = Number(raw);
    if (Number.isNaN(parsed)) return;
    onChange?.({
      ...value,
      [axis]: clampAndRound(parsed, min, max, isInteger),
    });
  };

  return (
    <div className={['ed-prop-row', className].filter(Boolean).join(' ')} title={tooltip}>
      {label && (
        <EditorText variant={disabled ? 'primaryDisabled' : 'primaryDefault'}>
          {label}
        </EditorText>
      )}
      <div className="ed-vector-row">
        {axes
          .filter((a) => !a.hidden)
          .map((axis) => (
            <div key={axis.key} className="ed-vector-axis">
              <span className={`ed-vector-badge ${axis.badgeClass}`}>{axis.label}</span>
              <div
                className={[
                  'ed-textfield-wrap',
                  disabled ? 'ed-textfield-wrap--disabled' : undefined,
                ]
                  .filter(Boolean)
                  .join(' ')}
                style={{ minHeight: '3.2rem' }}
              >
                <input
                  type="number"
                  step={isInteger ? 1 : 0.1}
                  value={value[axis.key]}
                  disabled={disabled}
                  onChange={(e) => handleAxisChange(axis.key, e.target.value, axis.min, axis.max)}
                  className="ed-textfield-input ed-textfield-input--center"
                  aria-label={`${label ?? 'Vector'} ${axis.label}`}
                />
              </div>
            </div>
          ))}
        {showClearButton && !disabled && (
          <EditorIconButton
            icon="clearIconMedium"
            title="Reset vector"
            onClick={() => onChange?.({ x: defaultX, y: defaultY, z: defaultZ })}
          />
        )}
      </div>
    </div>
  );
}

export function EditorVector2Input(
  props: Omit<EditorVectorInputProps, 'hideZAxis'>,
): React.ReactElement {
  return <EditorVector3Input {...props} hideZAxis />;
}

/* ============================================================================
 * 20. editor.keybinding_field — EditorKeybindingField
 * ========================================================================== */

export type EditorKeyModifier = 'None' | 'Alt' | 'Control' | 'Shift' | 'Any';

export interface EditorKeybindingFieldProps {
  readonly title?: string;
  readonly keyCode: string;
  readonly modifier?: EditorKeyModifier;
  readonly exclusive?: boolean;
  readonly status?: 'idle' | 'confirm' | 'error';
  readonly statusMessage?: string;
  readonly disabled?: boolean;
  readonly testId?: string;
  readonly onBindingChanged?: (next: {
    readonly keyCode: string;
    readonly modifier: EditorKeyModifier;
    readonly exclusive: boolean;
  }) => void;
}

export function EditorKeybindingField({
  title = 'Action Shortcut',
  keyCode,
  modifier = 'None',
  exclusive = false,
  status = 'idle',
  statusMessage,
  disabled = false,
  testId,
  onBindingChanged,
}: EditorKeybindingFieldProps): React.ReactElement {
  const [recording, setRecording] = useState(false);

  const handleKeyDown = (e: React.KeyboardEvent<HTMLButtonElement>): void => {
    if (!recording || disabled) return;
    e.preventDefault();
    e.stopPropagation();
    if (e.key === 'Escape') {
      setRecording(false);
      return;
    }
    if (['Control', 'Shift', 'Alt', 'Meta'].includes(e.key)) return;
    const mod: EditorKeyModifier = e.ctrlKey
      ? 'Control'
      : e.altKey
        ? 'Alt'
        : e.shiftKey
          ? 'Shift'
          : 'None';
    const prettyKey = e.key.length === 1 ? e.key.toUpperCase() : e.key;
    onBindingChanged?.({ keyCode: prettyKey, modifier: mod, exclusive });
    setRecording(false);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', width: '100%' }} data-testid={testId}>
      <div className="ed-keybind-row">
        <div style={{ width: '32%', flexShrink: 0 }}>
          <EditorText variant={disabled ? 'primaryDisabled' : 'primaryActive'}>
            {title}
          </EditorText>
        </div>
        <button
          type="button"
          disabled={disabled}
          onClick={() => setRecording((r) => !r)}
          onBlur={() => setRecording(false)}
          onKeyDown={handleKeyDown}
          className={[
            'ed-keybind-btn',
            recording ? 'ed-keybind-btn--recording' : undefined,
            status === 'confirm' ? 'ed-keybind-btn--confirm' : undefined,
            status === 'error' ? 'ed-keybind-btn--error' : undefined,
          ]
            .filter(Boolean)
            .join(' ')}
        >
          {recording ? (
            <EditorText inline variant="primaryMute">
              Press any key...
            </EditorText>
          ) : (
            <>
              {modifier !== 'None' && <EditorKeycapBadge label={modifier} />}
              <EditorKeycapBadge label={keyCode || 'Unbound'} />
            </>
          )}
        </button>
        <EditorCheckbox
          value={exclusive}
          title="Excl."
          disabled={disabled}
          size={2.6}
          onChange={(nextExcl) =>
            onBindingChanged?.({ keyCode, modifier, exclusive: nextExcl })
          }
        />
        <EditorIconButton
          icon="clearIconMedium"
          disabled={disabled}
          title="Clear shortcut"
          onClick={() =>
            onBindingChanged?.({ keyCode: '', modifier: 'None', exclusive })
          }
        />
      </div>
      {status !== 'idle' && (
        <>
          <div className={`ed-keybind-status ed-keybind-status--${status}`} />
          {statusMessage && (
            <EditorText
              variant={status === 'error' ? 'cancel' : 'confirm'}
              style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)', marginTop: '0.2rem' }}
            >
              {statusMessage}
            </EditorText>
          )}
        </>
      )}
    </div>
  );
}

/* ============================================================================
 * 21. editor.dropdown — EditorDropdown (editorUI:Dropdown + MenuOnly)
 * ========================================================================== */

export interface EditorDropdownOption<T extends string | number = string> {
  readonly value: T;
  readonly label: string;
  readonly icon?: EditorIconIdentifier;
  readonly image?: string;
  readonly imageType?: EditorDataImageType;
  readonly disabled?: boolean;
}

export interface EditorDropdownProps<T extends string | number = string> {
  readonly title?: string;
  readonly options: readonly EditorDropdownOption<T>[];
  readonly value?: T;
  readonly onChange?: (value: T) => void;
  readonly menuOnly?: boolean;
  readonly maxVisibleOptionCount?: number;
  readonly disabled?: boolean;
  readonly placeholder?: string;
  readonly className?: string;
}

export function EditorDropdown<T extends string | number = string>({
  title,
  options,
  value,
  onChange,
  menuOnly = false,
  maxVisibleOptionCount = 5,
  disabled = false,
  placeholder = 'Select...',
  className,
}: EditorDropdownProps<T>): React.ReactElement {
  const [open, setOpen] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onOutside = (e: MouseEvent): void => {
      if (rootRef.current && !rootRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', onOutside);
    return () => document.removeEventListener('mousedown', onOutside);
  }, []);

  const selected = options.find((o) => o.value === value);

  return (
    <div ref={rootRef} className={['ed-prop-row', className].filter(Boolean).join(' ')}>
      {title && !menuOnly && (
        <EditorText variant={disabled ? 'primaryDisabled' : 'primaryDefault'}>
          {title}
        </EditorText>
      )}
      <div className="ed-dropdown">
        {menuOnly ? (
          <EditorIconButton
            icon="optionsVerticalIconMedium"
            disabled={disabled}
            title={title || 'Context Menu'}
            onClick={() => setOpen((o) => !o)}
          />
        ) : (
          <button
            type="button"
            disabled={disabled}
            aria-expanded={open}
            aria-haspopup="listbox"
            className="ed-dropdown-trigger"
            onClick={() => setOpen((o) => !o)}
          >
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.6rem', overflow: 'hidden' }}>
              {selected?.icon && <EditorIcon icon={selected.icon} sizeOverride={1.6} imageState="active" />}
              {selected?.image && (
                <EditorDataImage
                  value={selected.image}
                  type={selected.imageType ?? 'Block'}
                  size={2.2}
                />
              )}
              <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {selected ? selected.label : placeholder}
              </span>
            </span>
            <EditorIcon
              icon={open ? 'chevronUpIconMedium' : 'chevronDownIconMedium'}
              iconSize="Medium"
              imageState={disabled ? 'disabled' : 'active'}
            />
          </button>
        )}

        {open && !disabled && (
          <div
            role="listbox"
            className="ed-dropdown-menu"
            style={{
              maxHeight: `${maxVisibleOptionCount * 3.4}rem`,
              minWidth: menuOnly ? '16rem' : undefined,
            }}
          >
            {options.map((opt) => {
              const isSelected = opt.value === value;
              return (
                <button
                  key={String(opt.value)}
                  type="button"
                  role="option"
                  aria-selected={isSelected}
                  disabled={opt.disabled}
                  className={[
                    'ed-dropdown-item',
                    isSelected ? 'ed-dropdown-item--selected' : undefined,
                  ]
                    .filter(Boolean)
                    .join(' ')}
                  onClick={() => {
                    onChange?.(opt.value);
                    setOpen(false);
                  }}
                >
                  {opt.icon && <EditorIcon icon={opt.icon} sizeOverride={1.6} imageState="active" />}
                  {opt.image && (
                    <EditorDataImage
                      value={opt.image}
                      type={opt.imageType ?? 'Block'}
                      size={2.2}
                    />
                  )}
                  <span style={{ flex: 1 }}>{opt.label}</span>
                  {isSelected && (
                    <EditorIcon icon="checkmarkIconMedium" iconSize="Medium" imageState="active" />
                  )}
                </button>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}

/* ============================================================================
 * 22. editor.combobox_list_search — EditorListSearchField & ComboBox
 * ========================================================================== */

export interface EditorComboBoxEntry {
  readonly value: string;
  readonly label: string;
  readonly image?: string;
}

export interface EditorComboBoxProps {
  readonly title?: string;
  readonly value: string;
  readonly onChange?: (v: string) => void;
  readonly dataType?: 'Custom' | 'Block' | 'Entity';
  readonly entries: readonly EditorComboBoxEntry[];
  readonly defaultValue?: string;
  readonly showImage?: boolean;
  readonly enable?: boolean;
  readonly hideLabel?: boolean;
  readonly tooltip?: string;
}

export function EditorComboBox({
  title,
  value,
  onChange,
  dataType = 'Custom',
  entries,
  defaultValue,
  showImage = true,
  enable = true,
  hideLabel = false,
  tooltip,
}: EditorComboBoxProps): React.ReactElement {
  const [query, setQuery] = useState(value);
  const [open, setOpen] = useState(false);
  const wrapRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setQuery(value);
  }, [value]);

  useEffect(() => {
    const onOutside = (e: MouseEvent): void => {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', onOutside);
    return () => document.removeEventListener('mousedown', onOutside);
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return entries;
    return entries.filter(
      (e) =>
        e.label.toLowerCase().includes(q) || e.value.toLowerCase().includes(q),
    );
  }, [entries, query]);

  const imgType: EditorDataImageType = dataType === 'Block' ? 'Block' : 'Default';

  return (
    <div ref={wrapRef} className="ed-prop-row" title={tooltip}>
      {!hideLabel && title && (
        <EditorText variant={enable ? 'primaryDefault' : 'primaryDisabled'}>
          {title}
        </EditorText>
      )}
      <div className="ed-dropdown" style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
        {showImage && dataType !== 'Custom' && (
          <EditorDataImage value={value} type={imgType} size={3.2} hasBorder disabled={!enable} />
        )}
        <div style={{ flex: 1, position: 'relative' }}>
          <div
            className={['ed-textfield-wrap', !enable ? 'ed-textfield-wrap--disabled' : undefined]
              .filter(Boolean)
              .join(' ')}
          >
            <span style={{ display: 'inline-flex', alignItems: 'center', paddingLeft: '0.6rem' }}>
              <EditorIcon icon="searchIcon" sizeOverride={1.6} imageState="mute" />
            </span>
            <input
              type="text"
              value={query}
              disabled={!enable}
              placeholder={`Search ${dataType.toLowerCase()}...`}
              onFocus={() => setOpen(true)}
              onChange={(e) => {
                setQuery(e.target.value);
                setOpen(true);
              }}
              className="ed-textfield-input"
            />
            {enable && query && (
              <EditorIconButton
                icon="clearIconMedium"
                variant="mute"
                title="Clear search"
                onClick={() => {
                  const fallback = defaultValue ?? '';
                  setQuery(fallback);
                  onChange?.(fallback);
                }}
              />
            )}
          </div>

          {open && enable && (
            <div className="ed-dropdown-menu" style={{ maxHeight: '18rem' }}>
              {filtered.length === 0 ? (
                <div style={{ padding: '0.8rem' }}>
                  <EditorText variant="primaryMute">No results found</EditorText>
                </div>
              ) : (
                filtered.map((entry) => (
                  <button
                    key={entry.value}
                    type="button"
                    className={[
                      'ed-dropdown-item',
                      entry.value === value ? 'ed-dropdown-item--selected' : undefined,
                    ]
                      .filter(Boolean)
                      .join(' ')}
                    onClick={() => {
                      setQuery(entry.value);
                      onChange?.(entry.value);
                      setOpen(false);
                    }}
                  >
                    {showImage && (entry.image || dataType === 'Block') && (
                      <EditorDataImage
                        value={entry.image ?? entry.value}
                        type={imgType}
                        size={2.2}
                      />
                    )}
                    <span style={{ flex: 1 }}>{entry.label}</span>
                    <EditorText
                      inline
                      variant="primaryMute"
                      style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}
                    >
                      {entry.value}
                    </EditorText>
                  </button>
                ))
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export const EditorListSearchField = EditorComboBox;

/* ============================================================================
 * 23. editor.color_picker — EditorColorPicker (HSV Hue Rainbow + 2D SV Gradient)
 * ========================================================================== */

export interface EditorRgbaColor {
  readonly red: number;
  readonly green: number;
  readonly blue: number;
  readonly alpha: number;
}

function rgbToHsv(r: number, g: number, b: number): [number, number, number] {
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const d = max - min;
  let h = 0;
  if (d !== 0) {
    if (max === r) h = ((g - b) / d + (g < b ? 6 : 0)) / 6;
    else if (max === g) h = ((b - r) / d + 2) / 6;
    else h = ((r - g) / d + 4) / 6;
  }
  const s = max === 0 ? 0 : d / max;
  return [h * 360, s, max];
}

function hsvToRgb(hDeg: number, s: number, v: number): [number, number, number] {
  const h = (((hDeg % 360) + 360) % 360) / 60;
  const c = v * s;
  const x = c * (1 - Math.abs((h % 2) - 1));
  const m = v - c;
  let r = 0;
  let g = 0;
  let b = 0;
  if (h < 1) [r, g, b] = [c, x, 0];
  else if (h < 2) [r, g, b] = [x, c, 0];
  else if (h < 3) [r, g, b] = [0, c, x];
  else if (h < 4) [r, g, b] = [0, x, c];
  else if (h < 5) [r, g, b] = [x, 0, c];
  else [r, g, b] = [c, 0, x];
  return [r + m, g + m, b + m];
}

export function rgbaToCssString(c: EditorRgbaColor): string {
  const r = Math.round(Math.max(0, Math.min(1, c.red)) * 255);
  const g = Math.round(Math.max(0, Math.min(1, c.green)) * 255);
  const b = Math.round(Math.max(0, Math.min(1, c.blue)) * 255);
  const a = Number(Math.max(0, Math.min(1, c.alpha)).toFixed(2));
  return `rgba(${r}, ${g}, ${b}, ${a})`;
}

export function rgbaToHex(c: EditorRgbaColor, includeAlpha = false): string {
  const toHex = (v: number): string =>
    Math.round(Math.max(0, Math.min(1, v)) * 255)
      .toString(16)
      .padStart(2, '0');
  const base = `#${toHex(c.red)}${toHex(c.green)}${toHex(c.blue)}`;
  return includeAlpha ? `${base}${toHex(c.alpha)}` : base;
}

export interface EditorColorPickerProps {
  readonly title?: string;
  readonly value: EditorRgbaColor;
  readonly onChange?: (next: EditorRgbaColor) => void;
  readonly variant?: 'default' | 'inline' | 'expanded' | 'swatch';
  readonly hideAlpha?: boolean;
  readonly hideGradient?: boolean;
  readonly hideLabel?: boolean;
  readonly disabled?: boolean;
  readonly tooltip?: string;
}

export function EditorColorPicker({
  title,
  value,
  onChange,
  variant = 'default',
  hideAlpha = false,
  hideGradient = false,
  hideLabel = false,
  disabled = false,
  tooltip,
}: EditorColorPickerProps): React.ReactElement {
  const [popupOpen, setPopupOpen] = useState(variant === 'expanded' || variant === 'inline');
  const [h, s, v] = useMemo(
    () => rgbToHsv(value.red, value.green, value.blue),
    [value.red, value.green, value.blue],
  );
  const [hueCache, setHueCache] = useState(h);
  useEffect(() => {
    if (s > 0.001 && v > 0.001) setHueCache(h);
  }, [h, s, v]);

  const activeHue = s > 0.001 && v > 0.001 ? h : hueCache;
  const svRef = useRef<HTMLDivElement>(null);
  const hueRef = useRef<HTMLDivElement>(null);
  const alphaRef = useRef<HTMLDivElement>(null);
  const dragMode = useRef<'sv' | 'hue' | 'alpha' | null>(null);

  const emitHsv = useCallback(
    (nextH: number, nextS: number, nextV: number, nextA: number) => {
      const [r, g, b] = hsvToRgb(nextH, nextS, nextV);
      onChange?.({ red: r, green: g, blue: b, alpha: nextA });
    },
    [onChange],
  );

  const handlePointer = useCallback(
    (clientX: number, clientY: number) => {
      if (disabled) return;
      if (dragMode.current === 'sv' && svRef.current) {
        const rect = svRef.current.getBoundingClientRect();
        const nextS = Math.max(0, Math.min(1, (clientX - rect.left) / Math.max(1, rect.width)));
        const nextV = Math.max(0, Math.min(1, 1 - (clientY - rect.top) / Math.max(1, rect.height)));
        emitHsv(activeHue, nextS, nextV, value.alpha);
      } else if (dragMode.current === 'hue' && hueRef.current) {
        const rect = hueRef.current.getBoundingClientRect();
        const ratio = Math.max(0, Math.min(1, (clientX - rect.left) / Math.max(1, rect.width)));
        const nextH = ratio * 360;
        setHueCache(nextH);
        emitHsv(nextH, s, v, value.alpha);
      } else if (dragMode.current === 'alpha' && alphaRef.current) {
        const rect = alphaRef.current.getBoundingClientRect();
        const nextA = Math.max(0, Math.min(1, (clientX - rect.left) / Math.max(1, rect.width)));
        onChange?.({ ...value, alpha: Number(nextA.toFixed(2)) });
      }
    },
    [disabled, activeHue, s, v, value, emitHsv, onChange],
  );

  useEffect(() => {
    const onMove = (e: PointerEvent): void => {
      if (dragMode.current) handlePointer(e.clientX, e.clientY);
    };
    const onUp = (): void => {
      dragMode.current = null;
    };
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);
    return () => {
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
    };
  }, [handlePointer]);

  const pureHueCss = `hsl(${Math.round(activeHue)}, 100%, 50%)`;
  const showPanel =
    !hideGradient &&
    (variant === 'expanded' || variant === 'inline' || (popupOpen && !disabled));

  const renderGradientPanel = (): React.ReactElement => (
    <div className="ed-color-popup" style={variant === 'inline' ? { width: '100%' } : undefined}>
      {/* 2D Saturation / Value Plane */}
      <div
        ref={svRef}
        className="ed-color-sv"
        style={{ background: `linear-gradient(to right, #ffffff, ${pureHueCss})` }}
        onPointerDown={(e) => {
          if (disabled) return;
          dragMode.current = 'sv';
          handlePointer(e.clientX, e.clientY);
        }}
      >
        <div className="ed-color-sv__overlay" />
        <div
          className="ed-color-sv__cursor"
          style={{ left: `${s * 100}%`, top: `${(1 - v) * 100}%` }}
        />
      </div>

      {/* 13-stop HSV Hue Rainbow Slider */}
      <div
        ref={hueRef}
        className="ed-color-bar ed-color-bar--hue"
        onPointerDown={(e) => {
          if (disabled) return;
          dragMode.current = 'hue';
          handlePointer(e.clientX, e.clientY);
        }}
      >
        <div
          className="ed-color-bar__handle"
          style={{ left: `${(activeHue / 360) * 100}%` }}
        />
      </div>

      {/* Optional Alpha Slider */}
      {!hideAlpha && (
        <div
          ref={alphaRef}
          className="ed-color-bar ed-color-bar--alpha"
          onPointerDown={(e) => {
            if (disabled) return;
            dragMode.current = 'alpha';
            handlePointer(e.clientX, e.clientY);
          }}
        >
          <div
            className="ed-color-bar__handle"
            style={{ left: `${value.alpha * 100}%` }}
          />
        </div>
      )}

      {/* Channel readouts */}
      <div style={{ display: 'flex', gap: '0.6rem', alignItems: 'center' }}>
        {(['red', 'green', 'blue'] as const).map((ch, idx) => (
          <div key={ch} style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
            <EditorText
              variant={idx === 0 ? 'coordinate1' : idx === 1 ? 'coordinate2' : 'coordinate3'}
              style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}
            >
              {ch[0].toUpperCase()}
            </EditorText>
            <div className="ed-textfield-wrap" style={{ minHeight: '2.8rem' }}>
              <input
                type="number"
                min={0}
                max={255}
                disabled={disabled}
                value={Math.round(value[ch] * 255)}
                onChange={(e) => {
                  const n = Math.max(0, Math.min(255, Number(e.target.value) || 0));
                  onChange?.({ ...value, [ch]: n / 255 });
                }}
                className="ed-textfield-input ed-textfield-input--center"
              />
            </div>
          </div>
        ))}
        {!hideAlpha && (
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
            <EditorText
              variant="primaryMute"
              style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}
            >
              A
            </EditorText>
            <div className="ed-textfield-wrap" style={{ minHeight: '2.8rem' }}>
              <input
                type="number"
                min={0}
                max={100}
                disabled={disabled}
                value={Math.round(value.alpha * 100)}
                onChange={(e) => {
                  const n = Math.max(0, Math.min(100, Number(e.target.value) || 0));
                  onChange?.({ ...value, alpha: n / 100 });
                }}
                className="ed-textfield-input ed-textfield-input--center"
              />
            </div>
          </div>
        )}
      </div>
    </div>
  );

  return (
    <div className="ed-prop-row" title={tooltip}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
        <button
          type="button"
          disabled={disabled}
          aria-label={title || 'Pick color'}
          className="ed-color-swatch"
          style={disabled ? { borderColor: 'var(--disableOutline)', cursor: 'not-allowed' } : undefined}
          onClick={() => {
            if (variant === 'default' || variant === 'swatch') {
              setPopupOpen((o) => !o);
            }
          }}
        >
          <span
            className="ed-color-swatch__fill"
            style={{ backgroundColor: rgbaToCssString(value) }}
          />
        </button>
        {!hideLabel && variant !== 'swatch' && (
          <div style={{ display: 'flex', flexDirection: 'column', flex: 1 }}>
            {title && (
              <EditorText variant={disabled ? 'primaryDisabled' : 'primaryActive'}>
                {title}
              </EditorText>
            )}
            <EditorText
              variant="primaryMute"
              style={{ fontSize: 'calc(var(--editorFontSize) * 0.85)', fontFamily: 'monospace' }}
            >
              {rgbaToHex(value, !hideAlpha).toUpperCase()}
            </EditorText>
          </div>
        )}
      </div>
      {showPanel && renderGradientPanel()}
    </div>
  );
}

/* ============================================================================
 * 24. editor.tag_container — EditorTagContainer (editorUI:TagContainer)
 * ========================================================================== */

export interface EditorTagContainerProps {
  readonly title?: string;
  readonly tags: readonly string[];
  readonly tagsPool?: readonly string[];
  readonly variant?: 'Primary' | 'Inverted';
  readonly canAddNewTag?: boolean;
  readonly menuLocation?: 'left' | 'right';
  readonly disabled?: boolean;
  readonly onTagAdded?: (tag: string) => void;
  readonly onTagRemoved?: (tag: string) => void;
}

export function EditorTagContainer({
  title,
  tags,
  tagsPool = [],
  variant = 'Primary',
  canAddNewTag = true,
  menuLocation = 'left',
  disabled = false,
  onTagAdded,
  onTagRemoved,
}: EditorTagContainerProps): React.ReactElement {
  const [menuOpen, setMenuOpen] = useState(false);
  const [newTag, setNewTag] = useState('');

  const availablePool = tagsPool.filter((t) => !tags.includes(t));

  const submitNewTag = (): void => {
    const clean = newTag.trim();
    if (!clean || tags.includes(clean)) return;
    onTagAdded?.(clean);
    setNewTag('');
  };

  return (
    <div className="ed-prop-row">
      {title && (
        <EditorText variant={disabled ? 'primaryDisabled' : 'primaryDefault'}>
          {title}
        </EditorText>
      )}
      <div style={{ position: 'relative' }}>
        <div className="ed-tags-box">
          {tags.map((tag) => (
            <span
              key={tag}
              className={[
                'ed-tag-chip',
                variant === 'Inverted' ? 'ed-tag-chip--inverted' : undefined,
              ]
                .filter(Boolean)
                .join(' ')}
            >
              <span>{tag}</span>
              {!disabled && (
                <button
                  type="button"
                  aria-label={`Remove ${tag}`}
                  onClick={() => onTagRemoved?.(tag)}
                  style={{
                    background: 'transparent',
                    border: 'none',
                    padding: 0,
                    cursor: 'pointer',
                    display: 'inline-flex',
                  }}
                >
                  <EditorIcon
                    icon="closeIconMedium"
                    iconSize="Medium"
                    maskColor={variant === 'Inverted' ? 'var(--secondaryDefault)' : 'var(--primaryActive)'}
                  />
                </button>
              )}
            </span>
          ))}
          {!disabled && (
            <EditorIconButton
              icon="plusIcon"
              sizeOverride={1.6}
              title="Add tag"
              onClick={() => setMenuOpen((o) => !o)}
            />
          )}
        </div>

        {menuOpen && !disabled && (
          <div
            className="ed-dropdown-menu"
            style={{
              width: '22rem',
              left: menuLocation === 'left' ? 0 : 'auto',
              right: menuLocation === 'right' ? 0 : 'auto',
              padding: '0.6rem',
              gap: '0.4rem',
            }}
          >
            {availablePool.length > 0 && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                {availablePool.map((poolTag) => (
                  <button
                    key={poolTag}
                    type="button"
                    className="ed-dropdown-item"
                    onClick={() => {
                      onTagAdded?.(poolTag);
                      setMenuOpen(false);
                    }}
                  >
                    <EditorIcon icon="plusIcon" sizeOverride={1.4} imageState="active" />
                    <span>{poolTag}</span>
                  </button>
                ))}
              </div>
            )}
            {canAddNewTag && (
              <div style={{ display: 'flex', gap: '0.4rem', alignItems: 'center' }}>
                <EditorTextField
                  value={newTag}
                  placeholder="New tag..."
                  onChange={setNewTag}
                  onSubmitValue={submitNewTag}
                />
                <EditorButton variant="confirmation" height={3.2} onClick={submitNewTag}>
                  Add
                </EditorButton>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

/* ============================================================================
 * 25. editor.data_picker_modal — EditorDataPickerModal (Name vs Color Search)
 * ========================================================================== */

export interface EditorDataPickerEntry {
  readonly id: string;
  readonly name: string;
  readonly averageColor: string;
}

export const SAMPLE_PICKER_BLOCKS: readonly EditorDataPickerEntry[] = [
  { id: 'minecraft:grass_block', name: 'Grass Block', averageColor: '#5d9b3b' },
  { id: 'minecraft:stone', name: 'Stone', averageColor: '#7d7d7d' },
  { id: 'minecraft:oak_planks', name: 'Oak Planks', averageColor: '#a2824e' },
  { id: 'minecraft:diamond_block', name: 'Diamond Block', averageColor: '#62ede4' },
  { id: 'minecraft:redstone_block', name: 'Redstone Block', averageColor: '#b31b12' },
  { id: 'minecraft:gold_block', name: 'Gold Block', averageColor: '#f6d03d' },
  { id: 'minecraft:obsidian', name: 'Obsidian', averageColor: '#1b1328' },
  { id: 'minecraft:deepslate_bricks', name: 'Deepslate Bricks', averageColor: '#48484c' },
];

function hexToRgbTuple(hex: string): [number, number, number] {
  const clean = hex.replace('#', '');
  const n = parseInt(clean.length === 6 ? clean : '808080', 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

export interface EditorDataPickerModalProps {
  readonly dataType?: 'Block' | 'Entity' | 'Structure';
  readonly items?: readonly EditorDataPickerEntry[];
  readonly recentlyUsed?: readonly string[];
  readonly selectedId?: string;
  readonly initialViewMode?: 'Name' | 'Color';
  readonly onDataPicked?: (id: string) => void;
  readonly onClosed?: () => void;
  readonly onMakeList?: () => void;
}

export function EditorDataPickerModal({
  dataType = 'Block',
  items = SAMPLE_PICKER_BLOCKS,
  recentlyUsed = ['minecraft:grass_block', 'minecraft:stone', 'minecraft:diamond_block'],
  selectedId,
  initialViewMode = 'Name',
  onDataPicked,
  onClosed,
  onMakeList,
}: EditorDataPickerModalProps): React.ReactElement {
  const [viewMode, setViewMode] = useState<'Name' | 'Color'>(initialViewMode);
  const [search, setSearch] = useState('');
  const [targetColor, setTargetColor] = useState<EditorRgbaColor>({
    red: 0.36,
    green: 0.61,
    blue: 0.23,
    alpha: 1,
  });

  const filteredItems = useMemo(() => {
    if (viewMode === 'Name') {
      const q = search.trim().toLowerCase();
      if (!q) return items;
      return items.filter(
        (it) => it.name.toLowerCase().includes(q) || it.id.toLowerCase().includes(q),
      );
    }
    const tr = targetColor.red * 255;
    const tg = targetColor.green * 255;
    const tb = targetColor.blue * 255;
    return [...items].sort((a, b) => {
      const [ar, ag, ab] = hexToRgbTuple(a.averageColor);
      const [br, bg, bb] = hexToRgbTuple(b.averageColor);
      const da = (ar - tr) ** 2 + (ag - tg) ** 2 + (ab - tb) ** 2;
      const db = (br - tr) ** 2 + (bg - tg) ** 2 + (bb - tb) ** 2;
      return da - db;
    });
  }, [items, viewMode, search, targetColor]);

  const imgType: EditorDataImageType =
    dataType === 'Structure' ? 'Structure' : 'Block';

  return (
    <div className="ed-picker-modal">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <EditorText bold variant="primaryActive">
          Pick {dataType}
        </EditorText>
        <div style={{ display: 'flex', gap: '0.4rem' }}>
          <EditorButton
            height={3}
            icon="searchIcon"
            iconSizeOverride={1.6}
            variant={viewMode === 'Name' ? 'confirmation' : 'primary'}
            onClick={() => setViewMode('Name')}
          >
            Name
          </EditorButton>
          <EditorButton
            height={3}
            icon="paletteIcon"
            iconSizeOverride={1.6}
            variant={viewMode === 'Color' ? 'confirmation' : 'primary'}
            onClick={() => setViewMode('Color')}
          >
            Color
          </EditorButton>
          {onClosed && (
            <EditorIconButton icon="closeIconMedium" title="Close" onClick={onClosed} />
          )}
        </div>
      </div>

      {viewMode === 'Name' ? (
        <EditorTextField
          value={search}
          placeholder={`Filter ${dataType.toLowerCase()} by name...`}
          hasClearButton
          onChange={setSearch}
        />
      ) : (
        <EditorColorPicker
          title="Sort by Color Proximity"
          value={targetColor}
          hideAlpha
          variant="default"
          onChange={setTargetColor}
        />
      )}

      {recentlyUsed.length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.3rem' }}>
          <EditorText
            variant="primaryMute"
            style={{ fontSize: 'calc(var(--editorFontSize) * 0.8)' }}
          >
            Recently Used
          </EditorText>
          <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
            {recentlyUsed.map((recentId) => (
              <button
                key={recentId}
                type="button"
                className={[
                  'ed-hotbar-slot',
                  selectedId === recentId ? 'ed-hotbar-slot--selected' : undefined,
                ]
                  .filter(Boolean)
                  .join(' ')}
                title={recentId}
                onClick={() => onDataPicked?.(recentId)}
              >
                <EditorDataImage value={recentId} type={imgType} size={3} />
              </button>
            ))}
          </div>
        </div>
      )}

      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          gap: '0.3rem',
          maxHeight: '18rem',
          overflowY: 'auto',
        }}
      >
        {filteredItems.map((entry) => (
          <button
            key={entry.id}
            type="button"
            className={[
              'ed-picker-item',
              selectedId === entry.id ? 'ed-picker-item--selected' : undefined,
            ]
              .filter(Boolean)
              .join(' ')}
            onClick={() => onDataPicked?.(entry.id)}
          >
            <EditorDataImage value={entry.id} type={imgType} size={2.8} hasBorder />
            <div style={{ flex: 1 }}>
              <EditorText variant="primaryActive">{entry.name}</EditorText>
              <EditorText
                variant="primaryMute"
                style={{ fontSize: 'calc(var(--editorFontSize) * 0.78)' }}
              >
                {entry.id}
              </EditorText>
            </div>
            <span
              title={`Average color: ${entry.averageColor}`}
              style={{
                width: '2rem',
                height: '2rem',
                backgroundColor: entry.averageColor,
                border: '0.2rem solid var(--panelBorder)',
                flexShrink: 0,
              }}
            />
          </button>
        ))}
      </div>

      {onMakeList && (
        <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
          <EditorButton variant="secondary" icon="listIcon" onClick={onMakeList}>
            Make List
          </EditorButton>
        </div>
      )}
    </div>
  );
}

/* ============================================================================
 * 26. editor.block_list_and_table — BlockList, BlockTable & PaletteItem
 * ========================================================================== */

export interface EditorWeightedBlock {
  readonly blockId: string;
  readonly weight: number;
  readonly color?: string;
}

export type EditorPaletteItemData =
  | { readonly type: 'Simple'; readonly blockId: string }
  | { readonly type: 'Probability'; readonly blocks: readonly EditorWeightedBlock[] };

export function EditorPaletteItem({
  data,
  size = 4,
}: {
  readonly data: EditorPaletteItemData;
  readonly size?: number;
}): React.ReactElement {
  if (data.type === 'Simple') {
    return (
      <span className="ed-palette-item" style={{ width: `${size}rem`, height: `${size}rem` }}>
        <EditorDataImage value={data.blockId} type="Block" size={size - 0.6} />
      </span>
    );
  }
  const total = Math.max(
    1,
    data.blocks.reduce((sum, b) => sum + Math.max(0, b.weight), 0),
  );
  const lead = data.blocks[0];
  return (
    <span
      className="ed-palette-item"
      style={{ width: `${size}rem`, height: `${size}rem` }}
      title={data.blocks
        .map((b) => `${b.blockId} (${Math.round((b.weight / total) * 100)}%)`)
        .join(', ')}
    >
      {lead && <EditorDataImage value={lead.blockId} type="Block" size={size - 0.8} />}
      <span className="ed-palette-item__prob-strip">
        {data.blocks.map((b, i) => (
          <span
            key={`${b.blockId}-${i}`}
            style={{
              flex: Math.max(0.01, b.weight),
              backgroundColor:
                b.color ??
                (i === 0
                  ? 'var(--coordinate1)'
                  : i === 1
                    ? 'var(--coordinate2)'
                    : 'var(--coordinate3)'),
            }}
          />
        ))}
      </span>
    </span>
  );
}

export interface EditorBlockListProps {
  readonly title?: string;
  readonly blockList: readonly EditorWeightedBlock[];
  readonly onChange?: (next: readonly EditorWeightedBlock[]) => void;
  readonly showWeights?: boolean;
}

export function EditorBlockList({
  title = 'Block List',
  blockList,
  onChange,
  showWeights = true,
}: EditorBlockListProps): React.ReactElement {
  return (
    <div className="ed-prop-row">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <EditorText bold variant="primaryActive">
          {title} ({blockList.length})
        </EditorText>
        <div style={{ display: 'flex', gap: '0.4rem' }}>
          <EditorIconButton
            icon="plusIcon"
            title="Add block"
            onClick={() =>
              onChange?.([
                ...blockList,
                { blockId: 'minecraft:stone', weight: 1, color: '#7d7d7d' },
              ])
            }
          />
          <EditorIconButton
            icon="trashCanIcon"
            title="Clear all"
            disabled={blockList.length === 0}
            onClick={() => onChange?.([])}
          />
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
        {blockList.map((item, idx) => (
          <div key={`${item.blockId}-${idx}`} className="ed-block-list-row">
            <EditorDataImage value={item.blockId} type="Block" size={2.8} hasBorder />
            <div style={{ flex: 1 }}>
              <EditorText variant="primaryActive">{item.blockId}</EditorText>
            </div>
            {showWeights && (
              <div style={{ width: '6.4rem' }}>
                <EditorNumberInput
                  value={item.weight}
                  min={1}
                  max={100}
                  isInteger
                  hideLabel
                  variant="InputField"
                  onChange={(w) => {
                    const next = [...blockList];
                    next[idx] = { ...item, weight: w };
                    onChange?.(next);
                  }}
                />
              </div>
            )}
            <EditorIconButton
              icon="closeIconMedium"
              title="Remove block"
              onClick={() => onChange?.(blockList.filter((_, i) => i !== idx))}
            />
          </div>
        ))}
      </div>
    </div>
  );
}

export interface EditorBlockTableProps {
  readonly blocks: readonly string[];
  readonly selectedIndex?: number;
  readonly numOfItems?: number;
  readonly showMenuButton?: boolean;
  readonly onSelect?: (index: number, blockId: string) => void;
  readonly onMenuClick?: (index: number) => void;
}

export function EditorBlockTable({
  blocks,
  selectedIndex = 0,
  numOfItems = 15,
  showMenuButton = true,
  onSelect,
  onMenuClick,
}: EditorBlockTableProps): React.ReactElement {
  const slots = Array.from({ length: numOfItems }, (_, i) => blocks[i]);

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
      {slots.map((blockId, idx) => (
        <div key={idx} style={{ position: 'relative' }}>
          <button
            type="button"
            className={[
              'ed-hotbar-slot',
              selectedIndex === idx ? 'ed-hotbar-slot--selected' : undefined,
            ]
              .filter(Boolean)
              .join(' ')}
            title={blockId || `Empty slot ${idx + 1}`}
            onClick={() => blockId && onSelect?.(idx, blockId)}
          >
            {blockId ? (
              <EditorDataImage value={blockId} type="Block" size={3.2} />
            ) : (
              <EditorIcon icon="plusIcon" sizeOverride={1.4} imageState="mute" />
            )}
          </button>
          {showMenuButton && blockId && (
            <button
              type="button"
              aria-label={`Slot ${idx + 1} options`}
              onClick={() => onMenuClick?.(idx)}
              style={{
                position: 'absolute',
                right: '0.1rem',
                bottom: '0.1rem',
                width: '1.2rem',
                height: '1.2rem',
                padding: 0,
                background: 'var(--panelBackground)',
                border: '0.1rem solid var(--panelBorder)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
              }}
            >
              <EditorIcon icon="caretDownRightIconSmall" iconSize="Small" imageState="active" />
            </button>
          )}
        </div>
      ))}
    </div>
  );
}
