import React, { useEffect, useRef, useState } from 'react';
import {
  MINECRAFT_COLOR_CODES,
  MinecraftFormattedText,
  stripMinecraftFormatting,
} from '../../core/locale';
import type { SemanticEmphasis, SemanticRoleOrInherit } from '../../core/theme';
import {
  cx,
  FocusBorder,
  InteractivePrimitive,
  LightingEffect,
  useEffectiveInputMode,
  useSemanticTokenClasses,
} from './primitives';

/* ==================== 10. Typography ==================== */

export const TYPOGRAPHY_TYPES = [
  'header1A',
  'header1B',
  'header2',
  'header3',
  'header4A',
  'header4B',
  'header5A',
  'header5B',
  'header6',
  'sectionHeader',
  'subHeader',
  'body',
  'bodySmall',
  'captionLong',
  'captionShort',
  'primaryButton',
  'secondaryButton',
  'destructiveButton',
  'toastTitle',
  'toastSubtitle',
  'editor',
] as const;

export type TypographyType =
  | (typeof TYPOGRAPHY_TYPES)[number]
  | 'header1'
  | 'subtitle1'
  | 'subtitle2'
  | 'paragraphs'
  | 'captionTiny'
  | 'editorCaption'
  | 'editorHeader';

export type TypographyFontWeight = 'normal' | 'bold' | 'bolder' | 'lighter';

export interface TypographyProps {
  readonly children?: React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly type?: TypographyType;
  readonly variant?: SemanticEmphasis;
  readonly align?: 'left' | 'center' | 'right';
  readonly verticalAlign?: 'top' | 'middle' | 'bottom';
  readonly shadow?: boolean;
  readonly tag?: 'div' | 'p' | 'span';
  readonly fontWeight?: TypographyFontWeight;
  readonly interactive?: boolean;
  readonly disableable?: boolean;
  readonly disabled?: boolean;
  readonly shouldNarrate?: boolean;
  readonly whiteSpace?: 'normal' | 'nowrap' | 'pre' | 'pre-wrap';
  readonly overflowWrap?: 'anywhere' | 'break-word';
  readonly overflowEllipsis?: boolean;
  readonly indent?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly innerRef?: React.RefObject<HTMLElement>;
  readonly 'data-narrate-after'?: string;
  readonly 'data-testid'?: string;
}

function renderFormattedChildren(
  children: React.ReactNode,
  shadow: boolean,
): React.ReactNode {
  if (typeof children === 'string' && children.includes('§')) {
    return <MinecraftFormattedText text={children} shadow={shadow} />;
  }
  if (Array.isArray(children)) {
    return children.map((child, idx) =>
      typeof child === 'string' && child.includes('§') ? (
        <MinecraftFormattedText key={idx} text={child} shadow={shadow} />
      ) : (
        child
      ),
    );
  }
  return children;
}

const DARK_SURFACE_TEXT_ROLES = new Set<SemanticRoleOrInherit>([
  'inherit',
  'neutral',
  'neutral60',
  'neutral80',
  'neutral90',
  'neutral100',
]);

/**
 * T1 Element #10: `Typography` (`index.js` `gu` / `tu`).
 * Implements all 21 official `type` presets (+ `index.js` aliases), 6 semantic emphasis
 * variants, drop shadow, ellipsis, and all 28 Minecraft `§` color/style formatting codes.
 */
function TypographyBase({
  children,
  role = 'inherit',
  type = 'body',
  variant = 'regular',
  align,
  verticalAlign,
  shadow = false,
  tag = 'div',
  fontWeight,
  interactive = false,
  disableable = false,
  disabled = false,
  shouldNarrate,
  whiteSpace,
  overflowWrap,
  overflowEllipsis = false,
  indent = false,
  className,
  style,
  innerRef,
  'data-narrate-after': dataNarrateAfter,
  'data-testid': dataTestId,
}: TypographyProps): React.ReactElement {
  const isDisabledOnDarkSurface = disabled && !interactive && DARK_SURFACE_TEXT_ROLES.has(role);
  const textTokenClass = useSemanticTokenClasses(role, 'text', {
    emphasis: variant,
    interactive: interactive || (disableable && !isDisabledOnDarkSurface),
  });

  const composedClass = cx(
    'ore-typography',
    `ore-type-${type}`,
    textTokenClass,
    shadow && 'ore-text-shadow',
    align && `ore-text-align-${align}`,
    verticalAlign && `ore-text-valign-${verticalAlign}`,
    fontWeight && `ore-text-weight-${fontWeight}`,
    whiteSpace && `ore-text-ws-${whiteSpace}`,
    overflowWrap && `ore-text-wrap-${overflowWrap}`,
    overflowEllipsis && 'ore-text-ellipsis',
    indent && 'ore-text-indent',
    disabled && 'disabled',
    isDisabledOnDarkSurface && 'ore-typography--disabled-dark',
    isDisabledOnDarkSurface &&
      (variant === 'dimmer' || variant === 'dimmest') &&
      'ore-typography--disabled-dimmer',
    className,
  );

  const ariaLabel =
    shouldNarrate && typeof children === 'string'
      ? stripMinecraftFormatting(children)
      : undefined;

  const content = renderFormattedChildren(children, shadow);

  const shared = {
    ref: innerRef as React.RefObject<HTMLDivElement & HTMLParagraphElement & HTMLSpanElement>,
    className: composedClass,
    style,
    'aria-label': ariaLabel,
    'data-narrate-after': dataNarrateAfter,
    'data-testid': dataTestId,
  };

  if (tag === 'span') return <span {...shared}>{content}</span>;
  if (tag === 'p') return <p {...shared}>{content}</p>;
  return <div {...shared}>{content}</div>;
}

export interface TypographyListProps {
  readonly items: readonly React.ReactNode[];
  readonly ordered?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly type?: TypographyType;
  readonly className?: string;
}

function TypographyList({
  items,
  ordered = false,
  role = 'inherit',
  type = 'body',
  className,
}: TypographyListProps): React.ReactElement {
  return (
    <div className={cx('ore-typography-list', className)} style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
      {items.map((item, idx) => (
        <div key={idx} style={{ display: 'flex', flexDirection: 'row', gap: '0.8rem', alignItems: 'flex-start' }}>
          <TypographyBase role={role} type={type} tag="span">
            {ordered ? `${idx + 1}.` : '•'}
          </TypographyBase>
          <TypographyBase role={role} type={type} tag="div" style={{ flex: 1 }}>
            {item}
          </TypographyBase>
        </div>
      ))}
    </div>
  );
}

export const Typography = Object.assign(TypographyBase, {
  FontWeight: {
    Normal: 'normal',
    Bold: 'bold',
    Bolder: 'bolder',
    Lighter: 'lighter',
  } as const,
  List: TypographyList,
  FormattingCodes: MINECRAFT_COLOR_CODES,
});

/* ==================== 11. EllipsisText ==================== */

export interface EllipsisTextProps {
  readonly children?: React.ReactNode;
  readonly innerRef?: React.RefObject<HTMLDivElement>;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #11: `EllipsisText` (`index.js` `eu` / `Zd`).
 * Single-line text truncation; `.WithTooltip` measures overflow and attaches a hover/focus tooltip.
 */
function EllipsisTextBase({
  children,
  innerRef,
  className,
  style,
}: EllipsisTextProps): React.ReactElement {
  return (
    <div ref={innerRef} className={cx('ore-ellipsis-text', className)} style={style}>
      {typeof children === 'string' && children.includes('§') ? (
        <MinecraftFormattedText text={children} />
      ) : (
        children
      )}
    </div>
  );
}

export interface EllipsisTextWithTooltipProps extends EllipsisTextProps {
  readonly tooltipText?: string;
  readonly forceTooltipOpen?: boolean;
}

function EllipsisTextWithTooltip({
  children,
  tooltipText,
  forceTooltipOpen = false,
  className,
  style,
}: EllipsisTextWithTooltipProps): React.ReactElement {
  const textRef = useRef<HTMLDivElement>(null);
  const [isTruncated, setIsTruncated] = useState(false);
  const [showTip, setShowTip] = useState(false);
  const { allowHover } = useEffectiveInputMode();

  useEffect(() => {
    const el = textRef.current;
    if (!el) return;
    const measure = (): void => {
      setIsTruncated(el.scrollWidth > el.clientWidth + 1);
    };
    measure();
    if (typeof ResizeObserver !== 'undefined') {
      const ro = new ResizeObserver(measure);
      ro.observe(el);
      return () => ro.disconnect();
    }
    window.addEventListener('resize', measure);
    return () => window.removeEventListener('resize', measure);
  }, [children]);

  const fullText = tooltipText ?? (typeof children === 'string' ? stripMinecraftFormatting(children) : '');
  const visible = (forceTooltipOpen || (showTip && isTruncated)) && Boolean(fullText);

  return (
    <div
      className={cx('ore-ellipsis-wrapper', className)}
      style={style}
      tabIndex={isTruncated ? 0 : undefined}
      onMouseEnter={() => {
        if (allowHover) setShowTip(true);
      }}
      onMouseLeave={() => setShowTip(false)}
      onFocus={() => setShowTip(true)}
      onBlur={() => setShowTip(false)}
    >
      <EllipsisTextBase innerRef={textRef}>{children}</EllipsisTextBase>
      {visible && (
        <div className="ore-ellipsis-tooltip" role="tooltip">
          {fullText}
        </div>
      )}
    </div>
  );
}

export const EllipsisText = Object.assign(EllipsisTextBase, {
  WithTooltip: EllipsisTextWithTooltip,
});

/* ==================== 12. InlineParagraph ==================== */

export interface InlineParagraphProps {
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #12: `InlineParagraph` (`index.js` `zG`).
 * Zero-margin paragraph allowing inline Typography spans, Icons, and Images to wrap on one baseline.
 */
export function InlineParagraph({
  children,
  className,
  style,
}: InlineParagraphProps): React.ReactElement {
  return (
    <p className={cx('ore-inline-paragraph', className)} style={style}>
      {children}
    </p>
  );
}

/* ==================== 13. FormLabelAndDescription ==================== */

export interface FormLabelProps {
  readonly children?: React.ReactNode;
  readonly disabled?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly className?: string;
}

export function FormLabel({
  children,
  disabled = false,
  role = 'inherit',
  className,
}: FormLabelProps): React.ReactElement | null {
  if (children === undefined || children === null || children === '') return null;
  const isDarkSurface = DARK_SURFACE_TEXT_ROLES.has(role);
  const textClass = useSemanticTokenClasses(role, 'text', {
    emphasis: 'regular',
    interactive: !isDarkSurface,
  });
  return (
    <div
      className={cx(
        'ore-form-label',
        textClass,
        disabled && 'disabled',
        disabled && isDarkSurface && 'ore-form-label--disabled',
        className,
      )}
    >
      {typeof children === 'string' && children.includes('§') ? (
        <MinecraftFormattedText text={children} />
      ) : (
        children
      )}
    </div>
  );
}

export interface FormDescriptionProps {
  readonly children?: React.ReactNode;
  readonly disabled?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly className?: string;
}

export function FormDescription({
  children,
  disabled = false,
  role = 'inherit',
  className,
}: FormDescriptionProps): React.ReactElement | null {
  if (children === undefined || children === null || children === '') return null;
  const isDarkSurface = DARK_SURFACE_TEXT_ROLES.has(role);
  const textClass = useSemanticTokenClasses(role, 'text', {
    emphasis: 'dimmer',
    interactive: !isDarkSurface,
  });
  return (
    <div
      className={cx(
        'ore-form-description',
        textClass,
        disabled && 'disabled',
        disabled && isDarkSurface && 'ore-form-description--disabled',
        className,
      )}
    >
      {typeof children === 'string' && children.includes('§') ? (
        <MinecraftFormattedText text={children} />
      ) : (
        children
      )}
    </div>
  );
}

export interface FormFieldWrapperProps {
  readonly label?: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly disabled?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly wrapperRole?: SemanticRoleOrInherit;
  readonly transparent?: boolean;
  readonly indented?: boolean;
  readonly focusGridIndex?: number;
  readonly disabledNarrationText?: string;
  readonly getEnumerationSuffix?: () => string;
  readonly className?: string;
  readonly children?: React.ReactNode;
}

/**
 * T1 Element #13: `FormLabelAndDescription` (`FormLabel` Rg / `FormDescription` Ng / `FormFieldWrapper` Og).
 */
export function FormFieldWrapper({
  label,
  description,
  disabled = false,
  role = 'inherit',
  wrapperRole = 'neutral',
  transparent = false,
  indented = false,
  focusGridIndex,
  disabledNarrationText,
  getEnumerationSuffix,
  className,
  children,
}: FormFieldWrapperProps): React.ReactElement {
  const bgClass = useSemanticTokenClasses(wrapperRole, 'background');
  const borderClass = useSemanticTokenClasses(wrapperRole, 'border');

  return (
    <InteractivePrimitive.Maybe
      isInteractive={disabled && Boolean(disabledNarrationText)}
      focusGridIndex={focusGridIndex}
      narrationText={disabledNarrationText}
      getEnumerationSuffix={getEnumerationSuffix}
      className={cx(
        'ore-option-panel ore-option-panel--bordered',
        !transparent && bgClass,
        borderClass,
        transparent && 'ore-option-panel--transparent',
        indented && 'ore-option-panel--indented',
        className,
      )}
    >
      {!transparent && <LightingEffect effect="bevel" role={wrapperRole} interactive={false} />}
      {disabled && disabledNarrationText && <FocusBorder role={wrapperRole} inset="edge" />}
      {label && (
        <div style={{ marginBottom: '0.4rem' }}>
          <FormLabel disabled={disabled} role={role}>
            {label}
          </FormLabel>
        </div>
      )}
      {children}
      {description && (
        <div style={{ marginTop: '0.4rem' }}>
          <FormDescription disabled={disabled} role={role}>
            {description}
          </FormDescription>
        </div>
      )}
    </InteractivePrimitive.Maybe>
  );
}

export const FormLabelAndDescription = Object.assign(FormFieldWrapper, {
  Label: FormLabel,
  Description: FormDescription,
  Wrapper: FormFieldWrapper,
});
