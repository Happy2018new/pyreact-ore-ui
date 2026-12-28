import React, { useState } from 'react';
import { InputMethod } from '../../core/input';
import { resolveOreUrl } from '../../core/assets';
import type { SemanticRole, SemanticRoleOrInherit } from '../../core/theme';
import type { MenusIconName } from '../../generated/icons_menus';
import {
  OreActionButton,
  OreButtonGlyph,
  OreMaskIcon,
  normalizeRole,
  useRolePalette,
  useSafeInput,
  useSafeSound,
  type InputModeLike,
  type OreLogicalButton,
} from './helpers';

/* ==========================================================================
 * 1. Banner (Banner, BannerIcon, BannerCloseButton, Banner.Text, Banner.Link)
 * ========================================================================== */

export interface BannerIconProps {
  readonly icon?: MenusIconName;
  readonly children?: React.ReactNode;
  readonly color?: string;
}

export function BannerIcon({
  icon = 'Information',
  children,
  color = 'currentColor',
}: BannerIconProps): React.ReactElement {
  return (
    <div className="ore-mc-banner-icon">
      {children ?? <OreMaskIcon name={icon} sizeRem={2} color={color} />}
    </div>
  );
}

export interface BannerCloseButtonProps {
  readonly onClick?: () => void;
  readonly ariaLabel?: string;
}

export function BannerCloseButton({
  onClick,
  ariaLabel = 'Dismiss banner',
}: BannerCloseButtonProps): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      className="ore-mc-banner-close"
      aria-label={ariaLabel}
      onClick={() => {
        play('random.click');
        onClick?.();
      }}
    >
      <OreMaskIcon name="Cross" sizeRem={1.4} />
    </button>
  );
}

export interface BannerTextProps {
  readonly children: React.ReactNode;
  readonly className?: string;
}

function BannerText({ children, className }: BannerTextProps): React.ReactElement {
  return <span className={className}>{children}</span>;
}

export interface BannerLinkProps {
  readonly children: React.ReactNode;
  readonly onClick?: () => void;
  readonly className?: string;
}

function BannerLink({ children, onClick, className }: BannerLinkProps): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      className={['ore-mc-banner-link', className].filter(Boolean).join(' ')}
      onClick={() => {
        play('random.click');
        onClick?.();
      }}
    >
      {children}
    </button>
  );
}

export interface BannerProps {
  readonly children: React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly align?: 'left' | 'center';
  readonly height?: string;
  readonly callout?: boolean;
  readonly focused?: boolean;
  readonly icon?: MenusIconName | React.ReactNode;
  readonly onClose?: () => void;
  readonly onClick?: () => void;
  readonly disableSpacingTop?: boolean;
  readonly className?: string;
  readonly collectionId?: string;
}

function BannerBase({
  children,
  role = 'informative',
  align = 'left',
  height,
  callout = false,
  focused = false,
  icon,
  onClose,
  onClick,
  disableSpacingTop = false,
  className,
  collectionId,
}: BannerProps): React.ReactElement {
  const resolvedRole = normalizeRole(role, 'informative');
  const palette = useRolePalette(resolvedRole, collectionId);

  return (
    <div
      role="status"
      onClick={onClick}
      className={[
        'ore-mc-base ore-mc-banner',
        callout ? 'is-callout' : '',
        align === 'center' ? 'align-center' : '',
        focused ? 'ore-mc-focus-ring' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        backgroundColor: callout ? undefined : palette.bg,
        borderColor: callout ? undefined : palette.border,
        color: palette.text,
        minHeight: height,
        marginTop: disableSpacingTop ? 0 : '0.4rem',
      }}
    >
      {typeof icon === 'string' ? (
        <BannerIcon icon={icon as MenusIconName} color={palette.text} />
      ) : (
        icon
      )}
      <div className="ore-mc-banner-body">{children}</div>
      {onClose && <BannerCloseButton onClick={onClose} />}
    </div>
  );
}

export const Banner = Object.assign(BannerBase, {
  Icon: BannerIcon,
  CloseButton: BannerCloseButton,
  Text: BannerText,
  Link: BannerLink,
});

/* ==========================================================================
 * 2. InlineMessage (InlineMessage, InlineMessage.Text, InlineMessage.Link)
 * ========================================================================== */

export interface InlineMessageProps {
  readonly children: React.ReactNode;
  readonly icon?: MenusIconName | React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly focusable?: boolean;
  readonly focused?: boolean;
  readonly onClick?: () => void;
  readonly testId?: string;
  readonly className?: string;
  readonly collectionId?: string;
}

function InlineMessageText({ children }: { readonly children: React.ReactNode }): React.ReactElement {
  return <span>{children}</span>;
}

function InlineMessageLink({
  children,
  onClick,
}: {
  readonly children: React.ReactNode;
  readonly onClick?: () => void;
}): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      className="ore-mc-banner-link"
      style={{ marginLeft: '0.6rem', color: '#8cb3ff' }}
      onClick={() => {
        play('random.click');
        onClick?.();
      }}
    >
      {children}
    </button>
  );
}

function InlineMessageBase({
  children,
  icon = 'Information',
  role = 'neutral80',
  focusable = false,
  focused = false,
  onClick,
  testId,
  className,
  collectionId,
}: InlineMessageProps): React.ReactElement {
  const palette = useRolePalette(normalizeRole(role, 'neutral80'), collectionId);
  return (
    <div
      data-testid={testId}
      tabIndex={focusable ? 0 : undefined}
      onClick={onClick}
      className={[
        'ore-mc-base ore-mc-inlinemsg',
        focused ? 'ore-mc-focus-ring' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        backgroundColor: palette.bg,
        borderColor: palette.border,
        color: palette.text,
      }}
    >
      {icon && (
        <div className="ore-mc-inlinemsg-icon">
          {typeof icon === 'string' ? (
            <OreMaskIcon name={icon as MenusIconName} sizeRem={2.2} color={palette.text} />
          ) : (
            icon
          )}
        </div>
      )}
      <div className="ore-mc-inlinemsg-content">{children}</div>
    </div>
  );
}

export const InlineMessage = Object.assign(InlineMessageBase, {
  Text: InlineMessageText,
  Link: InlineMessageLink,
});

/* ==========================================================================
 * 3. CountBadge
 * ========================================================================== */

export interface CountBadgeProps {
  readonly role?: SemanticRoleOrInherit;
  readonly children?: number | string | React.ReactNode;
  readonly overflowCount?: number;
  readonly disableAlignSelf?: boolean;
  readonly className?: string;
  readonly collectionId?: string;
}

export function CountBadge({
  role = 'primary',
  children,
  overflowCount = 99,
  disableAlignSelf = false,
  className,
  collectionId,
}: CountBadgeProps): React.ReactElement {
  const palette = useRolePalette(normalizeRole(role, 'primary'), collectionId);

  if (children === undefined || children === null || children === '') {
    return (
      <span
        className={['ore-mc-countbadge-dot', className].filter(Boolean).join(' ')}
        style={{
          backgroundColor: palette.bg,
          borderBottomColor: palette.shadow,
          alignSelf: disableAlignSelf ? 'center' : 'flex-start',
        }}
        aria-label="Notification dot"
      />
    );
  }

  let display: React.ReactNode = children;
  if (typeof children === 'number' && children > overflowCount) {
    display = `+${overflowCount}`;
  }

  return (
    <span
      className={['ore-mc-base ore-mc-countbadge-pill', className].filter(Boolean).join(' ')}
      style={{
        backgroundColor: palette.bg,
        borderColor: palette.border,
        borderBottomColor: palette.shadow,
        color: palette.text,
        alignSelf: disableAlignSelf ? 'center' : 'flex-start',
      }}
    >
      {display}
    </span>
  );
}

/* ==========================================================================
 * 4. Tag & TagList
 * ========================================================================== */

export interface TagProps {
  readonly children: React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly icon?: MenusIconName | React.ReactNode;
  readonly align?: 'start' | 'center' | 'end';
  readonly bordered?: boolean;
  readonly spacious?: boolean;
  readonly fixedHeight?: boolean;
  readonly className?: string;
  readonly collectionId?: string;
}

export function Tag({
  children,
  role = 'neutral100',
  icon,
  align = 'start',
  bordered = false,
  spacious = false,
  fixedHeight = true,
  className,
  collectionId,
}: TagProps): React.ReactElement {
  const palette = useRolePalette(normalizeRole(role, 'neutral100'), collectionId);
  const alignSelf =
    align === 'end' ? 'flex-end' : align === 'center' ? 'center' : 'flex-start';

  return (
    <div
      className={[
        'ore-mc-base ore-mc-tag',
        bordered ? 'is-bordered' : '',
        spacious ? 'is-spacious' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        alignSelf,
        height: fixedHeight ? undefined : 'auto',
      }}
    >
      <div
        className="ore-mc-tag-inner"
        style={{
          backgroundColor: palette.bg,
          borderColor: palette.border,
          color: palette.text,
        }}
      >
        {icon && (
          <span className="ore-mc-tag-icon">
            {typeof icon === 'string' ? (
              <OreMaskIcon name={icon as MenusIconName} small sizeRem={1.4} color={palette.text} />
            ) : (
              icon
            )}
          </span>
        )}
        <span>{children}</span>
      </div>
    </div>
  );
}

export interface TagListItem {
  readonly label: string;
  readonly role?: SemanticRole;
  readonly icon?: MenusIconName;
  readonly bordered?: boolean;
}

export interface TagListProps {
  readonly tags: readonly TagListItem[];
  readonly spacious?: boolean;
  readonly className?: string;
  readonly collectionId?: string;
}

export function TagList({
  tags,
  spacious = false,
  className,
  collectionId,
}: TagListProps): React.ReactElement {
  return (
    <div className={['ore-mc-taglist', className].filter(Boolean).join(' ')}>
      {tags.map((t, i) => (
        <Tag
          key={`${t.label}-${i}`}
          role={t.role ?? 'neutral100'}
          icon={t.icon}
          bordered={t.bordered}
          spacious={spacious}
          collectionId={collectionId}
        >
          {t.label}
        </Tag>
      ))}
    </div>
  );
}

/* ==========================================================================
 * 5. Bubble (9-slice --bubbleBaseDefault*)
 * ========================================================================== */

export interface BubbleProps {
  readonly children: React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly className?: string;
  readonly narrationString?: string;
  readonly gamepadAlias?: string;
  readonly collectionId?: string;
}

export function Bubble({
  children,
  role = 'neutral',
  className,
  narrationString,
  gamepadAlias,
  collectionId,
}: BubbleProps): React.ReactElement {
  const palette = useRolePalette(normalizeRole(role, 'neutral'), collectionId);
  return (
    <div
      className={['ore-mc-base ore-mc-bubble', className].filter(Boolean).join(' ')}
      aria-label={narrationString}
      data-gamepad-alias={gamepadAlias}
      style={{ color: palette.text }}
    >
      {children}
    </div>
  );
}

/* ==========================================================================
 * 6. TutorialBubble (Stepped Pixel-Art Callout)
 * ========================================================================== */

export type TutorialBubbleHandleLocation = 'top' | 'bottom' | 'left' | 'right' | 'none';

export interface TutorialBubbleProps {
  readonly children: React.ReactNode;
  readonly hideSideEdges?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly handleLocation?: TutorialBubbleHandleLocation;
  readonly className?: string;
  readonly collectionId?: string;
}

export function TutorialBubble({
  children,
  hideSideEdges = false,
  role = 'informative',
  handleLocation = 'bottom',
  className,
  collectionId,
}: TutorialBubbleProps): React.ReactElement {
  const palette = useRolePalette(normalizeRole(role, 'informative'), collectionId);

  return (
    <div className={['ore-mc-base ore-mc-tutbubble-wrap', className].filter(Boolean).join(' ')}>
      <div
        className="ore-mc-tutbubble-step-top"
        style={{ backgroundColor: palette.bg, borderColor: palette.border }}
      />
      <div
        className={['ore-mc-tutbubble-body', hideSideEdges ? 'hide-sides' : '']
          .filter(Boolean)
          .join(' ')}
        style={{
          backgroundColor: palette.bg,
          borderColor: palette.border,
          color: palette.text,
        }}
      >
        {children}
        {handleLocation !== 'none' && (
          <div className={`ore-mc-tutbubble-tail pos-${handleLocation}`} aria-hidden="true">
            <div
              style={{
                width: '1.6rem',
                height: '0.4rem',
                backgroundColor: palette.bg,
                borderLeft: `0.2rem solid ${palette.border}`,
                borderRight: `0.2rem solid ${palette.border}`,
              }}
            />
            <div
              style={{
                width: '1.2rem',
                height: '0.4rem',
                backgroundColor: palette.bg,
                borderLeft: `0.2rem solid ${palette.border}`,
                borderRight: `0.2rem solid ${palette.border}`,
              }}
            />
            <div
              style={{
                width: '0.6rem',
                height: '0.4rem',
                backgroundColor: palette.bg,
                borderLeft: `0.2rem solid ${palette.border}`,
                borderRight: `0.2rem solid ${palette.border}`,
                borderBottom: `0.2rem solid ${palette.border}`,
              }}
            />
          </div>
        )}
      </div>
      <div
        className="ore-mc-tutbubble-step-bottom"
        style={{ backgroundColor: palette.bg, borderColor: palette.border }}
      />
    </div>
  );
}

/* ==========================================================================
 * 7. ProgressBar
 * ========================================================================== */

export interface ProgressThreshold {
  readonly minPercentage: number;
  readonly color: string;
}

export interface ProgressBarProps {
  readonly percentage: number;
  readonly tall?: boolean;
  readonly fillColor?: string;
  readonly fillColorThresholds?: readonly ProgressThreshold[];
  readonly fillComplement?: {
    readonly percentage: number;
    readonly color?: string;
  };
  readonly steppedGradient?: boolean;
  readonly className?: string;
}

export function ProgressBar({
  percentage,
  tall = false,
  fillColor,
  fillColorThresholds,
  fillComplement,
  steppedGradient = false,
  className,
}: ProgressBarProps): React.ReactElement {
  const clamped = Math.max(0, Math.min(100, percentage));

  let resolvedFill = fillColor ?? '#8cb3ff';
  if (!fillColor && fillColorThresholds && fillColorThresholds.length > 0) {
    const sorted = [...fillColorThresholds].sort((a, b) => a.minPercentage - b.minPercentage);
    for (const t of sorted) {
      if (clamped >= t.minPercentage) {
        resolvedFill = t.color;
      }
    }
  }

  const compPct = fillComplement
    ? Math.max(0, Math.min(100 - clamped, fillComplement.percentage))
    : 0;

  return (
    <div
      role="progressbar"
      aria-valuenow={Math.round(clamped)}
      aria-valuemin={0}
      aria-valuemax={100}
      className={['ore-mc-progress-track', tall ? 'is-tall' : '', className]
        .filter(Boolean)
        .join(' ')}
      style={
        steppedGradient
          ? {
              background:
                'linear-gradient(90deg, #454545 6%, #5d5d5d 0, #5d5d5d 95%, #454545 0)',
            }
          : undefined
      }
    >
      <div
        className="ore-mc-progress-fill"
        style={{
          width: `${clamped}%`,
          background: steppedGradient
            ? 'linear-gradient(90deg, #bb1313 6%, #ff1313 0, #ff1313 95%, #bb1313 0)'
            : resolvedFill,
        }}
      />
      {compPct > 0 && (
        <div
          className="ore-mc-progress-complement"
          style={{
            width: `${compPct}%`,
            backgroundColor: fillComplement?.color ?? '#6cc349',
          }}
        />
      )}
    </div>
  );
}

/* ==========================================================================
 * 8. LoadingSpinner
 * ========================================================================== */

export const LOADING_SPINNER_GIF_URL = '/hbui/assets/animation-074ed0ba8c16bb30e36c.gif';

export interface LoadingSpinnerProps {
  readonly sizeRem?: number;
  readonly className?: string;
}

export function LoadingSpinner({
  sizeRem = 2,
  className,
}: LoadingSpinnerProps): React.ReactElement {
  return (
    <img
      src={resolveOreUrl(LOADING_SPINNER_GIF_URL)}
      alt="Loading"
      className={['ore-mc-spinner', className].filter(Boolean).join(' ')}
      style={{ width: `${sizeRem}rem`, height: `${sizeRem}rem` }}
    />
  );
}

/* ==========================================================================
 * 9. IntegratedLoadingPane
 * ========================================================================== */

export interface IntegratedLoadingPaneProps {
  readonly children: React.ReactNode;
  readonly loadingIds?: readonly string[];
  readonly loading?: boolean;
  readonly label?: string;
  readonly className?: string;
}

export function IntegratedLoadingPane({
  children,
  loadingIds,
  loading,
  label,
  className,
}: IntegratedLoadingPaneProps): React.ReactElement {
  const isLoading = loading ?? Boolean(loadingIds && loadingIds.length > 0);

  return (
    <div className={['ore-mc-base ore-mc-loadingpane', className].filter(Boolean).join(' ')}>
      <div style={{ display: isLoading ? 'none' : 'flex', flexDirection: 'column', flex: 1 }}>
        {children}
      </div>
      {isLoading && (
        <div
          data-testid="IntegratedLoadingPane-Spinner"
          className="ore-mc-loadingpane-box"
        >
          <LoadingSpinner sizeRem={2.4} />
          {label && <span style={{ color: '#d0d1d4', fontSize: '1.4rem' }}>{label}</span>}
        </div>
      )}
    </div>
  );
}

/* ==========================================================================
 * 10. EmptyStateMessage (+ Compound Subcomponents)
 * ========================================================================== */

export interface EmptyStateButtonSpec {
  readonly label: string;
  readonly role?: SemanticRole;
  readonly onClick?: () => void;
}

export interface EmptyStateMessageProps {
  readonly title?: React.ReactNode;
  readonly text?: React.ReactNode;
  readonly imgSrc?: string;
  readonly imgClass?: string;
  readonly buttons?: readonly EmptyStateButtonSpec[];
  readonly borderless?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly hideSpacingAroundImage?: boolean;
  readonly customButtonWrapperWidth?: string;
  readonly testId?: string;
  readonly children?: React.ReactNode;
  readonly collectionId?: string;
}

function EmptyStateWrapper({
  children,
  borderless = false,
  role = 'neutral80',
  testId,
  collectionId,
}: {
  readonly children: React.ReactNode;
  readonly borderless?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly testId?: string;
  readonly collectionId?: string;
}): React.ReactElement {
  const palette = useRolePalette(normalizeRole(role, 'neutral80'), collectionId);
  return (
    <div
      data-testid={testId}
      className={['ore-mc-base ore-mc-emptystate', borderless ? 'is-borderless' : '']
        .filter(Boolean)
        .join(' ')}
      style={
        borderless
          ? { color: palette.text }
          : { backgroundColor: palette.bg, borderColor: palette.border, color: palette.text }
      }
    >
      {children}
    </div>
  );
}

function EmptyStateTitle({ children }: { readonly children: React.ReactNode }): React.ReactElement {
  return (
    <div className="ore-mc-heading" style={{ fontSize: '1.8rem', color: '#ffffff' }}>
      {children}
    </div>
  );
}

function EmptyStateImage({
  src,
  className,
  hideSpacing = false,
}: {
  readonly src: string;
  readonly className?: string;
  readonly hideSpacing?: boolean;
}): React.ReactElement {
  return (
    <img
      src={resolveOreUrl(src)}
      alt=""
      className={['ore-mc-emptystate-img', className].filter(Boolean).join(' ')}
      style={{ margin: hideSpacing ? 0 : '0.6rem 0' }}
    />
  );
}

function EmptyStateText({ children }: { readonly children: React.ReactNode }): React.ReactElement {
  return (
    <div style={{ color: '#d0d1d4', maxWidth: '46rem', fontSize: '1.4rem', lineHeight: '2rem' }}>
      {children}
    </div>
  );
}

function EmptyStateButtonsWrapper({
  children,
  maxWidth,
}: {
  readonly children: React.ReactNode;
  readonly maxWidth?: string;
}): React.ReactElement {
  return (
    <div className="ore-mc-emptystate-btns" style={maxWidth ? { maxWidth } : undefined}>
      {children}
    </div>
  );
}

function EmptyStateButtonSpacer(): React.ReactElement {
  return <div style={{ width: '0.8rem', height: '0.8rem' }} />;
}

function EmptyStateMessageBase({
  title,
  text,
  imgSrc = '/hbui/assets/no-worlds-yet-art-446b1f244c652ef1c166.png',
  imgClass,
  buttons,
  borderless = false,
  role = 'neutral80',
  hideSpacingAroundImage = false,
  customButtonWrapperWidth,
  testId,
  children,
  collectionId,
}: EmptyStateMessageProps): React.ReactElement {
  if (children) {
    return (
      <EmptyStateWrapper
        borderless={borderless}
        role={role}
        testId={testId}
        collectionId={collectionId}
      >
        {children}
      </EmptyStateWrapper>
    );
  }

  return (
    <EmptyStateWrapper
      borderless={borderless}
      role={role}
      testId={testId}
      collectionId={collectionId}
    >
      {imgSrc && (
        <EmptyStateImage
          src={imgSrc}
          className={imgClass}
          hideSpacing={hideSpacingAroundImage}
        />
      )}
      {title && <EmptyStateTitle>{title}</EmptyStateTitle>}
      {text && <EmptyStateText>{text}</EmptyStateText>}
      {buttons && buttons.length > 0 && (
        <EmptyStateButtonsWrapper maxWidth={customButtonWrapperWidth}>
          {buttons.map((b, i) => (
            <OreActionButton
              key={`${b.label}-${i}`}
              role={b.role ?? (i === 0 ? 'primary' : 'secondary')}
              onClick={b.onClick}
              collectionId={collectionId}
            >
              {b.label}
            </OreActionButton>
          ))}
        </EmptyStateButtonsWrapper>
      )}
    </EmptyStateWrapper>
  );
}

export const EmptyStateMessage = Object.assign(EmptyStateMessageBase, {
  Wrapper: EmptyStateWrapper,
  Title: EmptyStateTitle,
  Image: EmptyStateImage,
  Text: EmptyStateText,
  ButtonsWrapper: EmptyStateButtonsWrapper,
  Button: OreActionButton,
  ButtonSpacer: EmptyStateButtonSpacer,
});

/* ==========================================================================
 * 11. PingAndPlayerIndicators
 * ========================================================================== */

export type PingLevel = 'high' | 'medium' | 'low' | 'none' | 'searching';

export interface PingIndicatorProps {
  readonly pingStatus: PingLevel;
  readonly label?: string;
}

export function PingSearchingAnimation(): React.ReactElement {
  return (
    <div
      className="ore-mc-ping-searching"
      role="status"
      aria-label="Searching for ping"
    />
  );
}

export function PingIndicator({ pingStatus, label }: PingIndicatorProps): React.ReactElement {
  if (pingStatus === 'searching') {
    return (
      <div className="ore-mc-base ore-mc-indicator-row">
        <PingSearchingAnimation />
        {label && <span style={{ color: '#d0d1d4', fontSize: '1.3rem' }}>{label}</span>}
      </div>
    );
  }

  const iconMap: Record<Exclude<PingLevel, 'searching'>, { icon: MenusIconName; color: string }> = {
    high: { icon: 'SignalHigh', color: '#6cc349' },
    medium: { icon: 'SignalMed', color: '#ffe866' },
    low: { icon: 'SignalLow', color: '#ff8080' },
    none: { icon: 'SignalEmpty', color: '#b1b2b5' },
  };
  const cfg = iconMap[pingStatus];

  return (
    <div className="ore-mc-base ore-mc-indicator-row">
      <OreMaskIcon name={cfg.icon} sizeRem={2} color={cfg.color} />
      {label && <span style={{ color: '#d0d1d4', fontSize: '1.3rem' }}>{label}</span>}
    </div>
  );
}

export interface PlayerCountBadgeProps {
  readonly amountOfPlayersOnline: number;
  readonly capacity: number;
  readonly online?: boolean;
}

export function PlayerCountBadge({
  amountOfPlayersOnline,
  capacity,
  online = true,
}: PlayerCountBadgeProps): React.ReactElement {
  return (
    <div className="ore-mc-base ore-mc-indicator-row">
      <OreMaskIcon
        name={online ? 'PlayerOnline' : 'Player'}
        sizeRem={1.8}
        color={online ? '#6cc349' : '#b1b2b5'}
      />
      <span style={{ color: '#d0d1d4', fontSize: '1.4rem' }}>
        {amountOfPlayersOnline}/{capacity}
      </span>
    </div>
  );
}

export interface ServerCapacityIndicatorProps {
  readonly playerCount: number;
  readonly maximumCapacity: number;
  readonly fullLabel?: string;
}

export function ServerCapacityIndicator({
  playerCount,
  maximumCapacity,
  fullLabel = 'Full',
}: ServerCapacityIndicatorProps): React.ReactElement {
  const isFull = playerCount >= maximumCapacity && maximumCapacity > 0;
  return (
    <div className="ore-mc-base ore-mc-indicator-row">
      <PlayerCountBadge amountOfPlayersOnline={playerCount} capacity={maximumCapacity} />
      {isFull && (
        <Tag role="destructiveTint" bordered>
          {fullLabel}
        </Tag>
      )}
    </div>
  );
}

export const PingAndPlayerIndicators = {
  PingIndicator,
  PingSearchingAnimation,
  PlayerCountBadge,
  ServerCapacityIndicator,
};

/* ==========================================================================
 * 12. InputLegend (all 13 --inputLegend* tokens, z-index: 99999)
 * ========================================================================== */

export interface InputLegendHintItem {
  readonly button: OreLogicalButton;
  readonly label: string;
  readonly onClick?: () => void;
}

export interface InputLegendHintProps {
  readonly button: OreLogicalButton;
  readonly label: string;
  readonly inputMethod?: InputMethod;
  readonly swapABButtons?: boolean;
  readonly swapXYButtons?: boolean;
  readonly isClickable?: boolean;
  readonly onClick?: () => void;
}

function InputLegendIcon({
  button,
  inputMethod = InputMethod.Gamepad,
  swapABButtons = false,
  swapXYButtons = false,
}: {
  readonly button: OreLogicalButton;
  readonly inputMethod?: InputMethod;
  readonly swapABButtons?: boolean;
  readonly swapXYButtons?: boolean;
}): React.ReactElement | null {
  return (
    <OreButtonGlyph
      button={button}
      inputMethod={inputMethod}
      swapAB={swapABButtons}
      swapXY={swapXYButtons}
      sizeRem={2.2}
    />
  );
}

function InputLegendInputHint({
  button,
  label,
  inputMethod = InputMethod.Gamepad,
  swapABButtons = false,
  swapXYButtons = false,
  isClickable = false,
  onClick,
}: InputLegendHintProps): React.ReactElement {
  const { play } = useSafeSound();
  const handleClick = (): void => {
    if (!isClickable && !onClick) return;
    play('random.click');
    onClick?.();
  };

  if (isClickable || onClick) {
    return (
      <button
        type="button"
        className="ore-mc-inputlegend-hint is-clickable"
        onClick={handleClick}
      >
        <InputLegendIcon
          button={button}
          inputMethod={inputMethod}
          swapABButtons={swapABButtons}
          swapXYButtons={swapXYButtons}
        />
        <span className="ore-mc-inputlegend-label">{label}</span>
      </button>
    );
  }

  return (
    <div className="ore-mc-inputlegend-hint">
      <InputLegendIcon
        button={button}
        inputMethod={inputMethod}
        swapABButtons={swapABButtons}
        swapXYButtons={swapXYButtons}
      />
      <span className="ore-mc-inputlegend-label">{label}</span>
    </div>
  );
}

function InputLegendSpace({ extraSpace = 0 }: { readonly extraSpace?: number }): React.ReactElement {
  return (
    <div
      className="ore-mc-inputlegend-space"
      style={extraSpace > 0 ? { height: `${4 + extraSpace}rem` } : undefined}
    />
  );
}

export interface InputLegendProps {
  readonly left?: readonly InputLegendHintItem[];
  readonly right?: readonly InputLegendHintItem[];
  readonly enableMouseInputLegend?: boolean;
  readonly enableKeyboardInputLegend?: boolean;
  readonly isClickable?: boolean;
  readonly visible?: boolean;
  readonly swapABButtons?: boolean;
  readonly swapXYButtons?: boolean;
  readonly safeZone?: boolean;
  readonly gameplayTransparent?: boolean;
  readonly contained?: boolean;
  readonly inputMode?: InputModeLike;
  readonly className?: string;
}

function InputLegendWrapper({
  children,
  gameplayTransparent = false,
  contained = false,
  safeZone = false,
  className,
}: {
  readonly children: React.ReactNode;
  readonly gameplayTransparent?: boolean;
  readonly contained?: boolean;
  readonly safeZone?: boolean;
  readonly className?: string;
}): React.ReactElement {
  return (
    <div
      className={[
        'ore-mc-base ore-mc-inputlegend',
        contained ? 'is-contained' : '',
        gameplayTransparent ? 'is-gameplay' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={safeZone ? { paddingBottom: '0.8rem' } : undefined}
    >
      {children}
    </div>
  );
}

function InputLegendBase({
  left = [],
  right = [],
  enableMouseInputLegend = true,
  enableKeyboardInputLegend = true,
  isClickable = false,
  visible = true,
  swapABButtons = false,
  swapXYButtons = false,
  safeZone = false,
  gameplayTransparent = false,
  contained = false,
  inputMode,
  className,
}: InputLegendProps): React.ReactElement | null {
  const { inputMethod } = useSafeInput(inputMode);
  const [lastTriggered, setLastTriggered] = useState<string | null>(null);

  if (!visible) return null;

  // Official Bedrock behavior: Touch auto-hides InputLegend; Mouse/Keyboard gated by flags
  if (inputMethod === InputMethod.Touch) return null;
  if (inputMethod === InputMethod.Mouse && !enableMouseInputLegend) return null;
  if (inputMethod === InputMethod.Keyboard && !enableKeyboardInputLegend) return null;

  return (
    <InputLegendWrapper
      gameplayTransparent={gameplayTransparent}
      contained={contained}
      safeZone={safeZone}
      className={className}
    >
      <div className="ore-mc-inputlegend-row" data-last-hint={lastTriggered ?? undefined}>
        <div className="ore-mc-inputlegend-side left">
          {left.map((item, i) => (
            <InputLegendInputHint
              key={`l-${item.button}-${i}`}
              button={item.button}
              label={item.label}
              inputMethod={inputMethod}
              swapABButtons={swapABButtons}
              swapXYButtons={swapXYButtons}
              isClickable={isClickable}
              onClick={
                isClickable || item.onClick
                  ? () => {
                      setLastTriggered(item.label);
                      item.onClick?.();
                    }
                  : undefined
              }
            />
          ))}
        </div>
        <div className="ore-mc-inputlegend-side right">
          {right.map((item, i) => (
            <InputLegendInputHint
              key={`r-${item.button}-${i}`}
              button={item.button}
              label={item.label}
              inputMethod={inputMethod}
              swapABButtons={swapABButtons}
              swapXYButtons={swapXYButtons}
              isClickable={isClickable}
              onClick={
                isClickable || item.onClick
                  ? () => {
                      setLastTriggered(item.label);
                      item.onClick?.();
                    }
                  : undefined
              }
            />
          ))}
        </div>
      </div>
    </InputLegendWrapper>
  );
}

export const InputLegend = Object.assign(InputLegendBase, {
  Wrapper: InputLegendWrapper,
  Space: InputLegendSpace,
  InputHint: InputLegendInputHint,
  Icon: InputLegendIcon,
});
