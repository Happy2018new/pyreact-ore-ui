import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import type { Facet } from '../../core/facet';
import { MinecraftFormattedText } from '../../core/locale';
import {
  useGameplayInputMode,
  useMaybeFacet,
  useSafeGameplaySound,
  type GameplayInputMode,
} from './types';
import './gameplay_ddui.css';

/* ==================== Gameplay Scope Container (57 scopes + touch/pocket) ==================== */

export interface GameplayScopeContainerProps {
  /** Any of the 57 verified `gameplay-theme` scope classes (e.g. 'chest', 'anvil', 'furnace', 'modalForm', 'shulkerBoxBlue', 'red'). */
  readonly colorMode?: string;
  /** Override PC/Mobile input mode; defaults to active `InputProvider` method. */
  readonly inputMode?: GameplayInputMode;
  /** Explicitly force `.largerTouchAreas` (auto-enabled when `inputMode === 'touch'`). */
  readonly largerTouchAreas?: boolean;
  /** Enable `.pocket` animation mode. */
  readonly pocket?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children: React.ReactNode;
}

/**
 * Ensures proper `.gameplay > .scope` CSS cascade matching Bedrock 1.26.71
 * `gameplay-theme-73c7801c2b4664cb356a.css` (all 57 descendant theme scopes).
 */
export function GameplayScopeContainer({
  colorMode,
  inputMode,
  largerTouchAreas,
  pocket = false,
  className,
  style,
  children,
}: GameplayScopeContainerProps): React.ReactElement {
  const { isTouch } = useGameplayInputMode(inputMode);
  const useTouchAreas = largerTouchAreas ?? isTouch;

  const scopeClasses = [
    useTouchAreas ? 'largerTouchAreas' : '',
    pocket ? 'pocket' : '',
    colorMode && colorMode !== 'gameplay' ? colorMode : '',
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <div className={['gameplay gd-scope-root', className].filter(Boolean).join(' ')} style={style}>
      {scopeClasses ? <div className={scopeClasses}>{children}</div> : children}
    </div>
  );
}

/* ==================== 4: GameplayTypography, PanelText & PanelSpacing ==================== */

export interface GameplayTypographyProps {
  readonly text?: string | Facet<string>;
  readonly type?: 'body' | 'header' | Facet<'body' | 'header'>;
  readonly multiline?: boolean;
  readonly hoverable?: boolean;
  readonly 'data-testid'?: string;
  readonly textRef?: React.Ref<HTMLDivElement>;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children?: React.ReactNode;
}

export function GameplayTypography({
  text,
  type = 'body',
  multiline = false,
  hoverable = false,
  'data-testid': testId,
  textRef,
  className,
  style,
  children,
}: GameplayTypographyProps): React.ReactElement {
  const resolvedText = useMaybeFacet(text, '');
  const resolvedType = useMaybeFacet(type, 'body');

  const classes = [
    'gd-gameplay-typo',
    resolvedType === 'header' ? 'gd-gameplay-typo--header' : 'gd-gameplay-typo--body',
    hoverable ? 'gd-gameplay-typo--hoverable' : '',
    className ?? '',
  ]
    .filter(Boolean)
    .join(' ');

  if (children !== undefined && resolvedText === '') {
    return (
      <div ref={textRef} className={classes} data-testid={testId} style={style}>
        {children}
      </div>
    );
  }

  if (multiline) {
    const paragraphs = resolvedText.split('\n');
    return (
      <div ref={textRef} className={classes} data-testid={testId} style={style}>
        {paragraphs.map((line, i) => (
          <p key={i}>
            <MinecraftFormattedText text={line || '\u00A0'} />
          </p>
        ))}
      </div>
    );
  }

  return (
    <div ref={textRef} className={classes} data-testid={testId} style={style}>
      <MinecraftFormattedText text={resolvedText} />
    </div>
  );
}

export interface PanelTextProps {
  readonly text?: string | Facet<string>;
  readonly type?: 'body' | 'header' | Facet<'body' | 'header'>;
  readonly multiline?: boolean;
  readonly hoverable?: boolean;
  readonly 'data-testid'?: string;
  readonly textRef?: React.Ref<HTMLDivElement>;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children?: React.ReactNode;
}

export function PanelText({
  text,
  type = 'body',
  multiline = false,
  hoverable = false,
  'data-testid': testId,
  textRef,
  className,
  style,
  children,
}: PanelTextProps): React.ReactElement {
  return (
    <div className={['gd-panel-text', className].filter(Boolean).join(' ')} style={style}>
      <GameplayTypography
        text={text}
        type={type}
        multiline={multiline}
        hoverable={hoverable}
        data-testid={testId}
        textRef={textRef}
      >
        {children}
      </GameplayTypography>
    </div>
  );
}

export interface PanelSpacingProps {
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function PanelSpacing({ className, style }: PanelSpacingProps): React.ReactElement {
  return <div className={['gd-panel-spacing', className].filter(Boolean).join(' ')} style={style} />;
}

/* ==================== 2: PanelCloseButton ==================== */

export interface PanelCloseButtonProps {
  readonly onClick?: () => void;
  readonly soundEffectPressed?: string;
  /** Enable KeyE shortcut matching official `JT.CloseButton` (off by default in multi-card galleries unless opted in). */
  readonly enableKeyEShortcut?: boolean;
  readonly 'data-testid'?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function PanelCloseButton({
  onClick,
  soundEffectPressed = 'random.click',
  enableKeyEShortcut = false,
  'data-testid': testId = 'panel-close-button',
  className,
  style,
}: PanelCloseButtonProps): React.ReactElement {
  const playSound = useSafeGameplaySound();

  const handleActivate = useCallback(() => {
    playSound(soundEffectPressed);
    onClick?.();
  }, [playSound, soundEffectPressed, onClick]);

  useEffect(() => {
    if (!enableKeyEShortcut || typeof document === 'undefined') return;
    const onKeyDown = (e: KeyboardEvent): void => {
      if (e.code === 'KeyE') {
        const active = document.activeElement;
        if (active && (active.tagName === 'INPUT' || active.tagName === 'TEXTAREA')) return;
        handleActivate();
      }
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, [enableKeyEShortcut, handleActivate]);

  return (
    <button
      type="button"
      className={['gd-panel-close', className].filter(Boolean).join(' ')}
      onClick={handleActivate}
      data-testid={testId}
      aria-label="Close"
      title="Close (E / Gamepad B)"
      style={style}
    >
      <GameplayTypography text="x" hoverable />
    </button>
  );
}

/* ==================== 3: PanelDecoration & PanelVisualEffects ==================== */

export interface PanelDecorationProps {
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function PanelDecoration({ className, style }: PanelDecorationProps): React.ReactElement {
  return (
    <div
      className={['gd-panel-decoration', className].filter(Boolean).join(' ')}
      aria-hidden="true"
      style={style}
    />
  );
}

export function PanelVisualEffects({ className, style }: PanelDecorationProps): React.ReactElement {
  return (
    <div
      className={['gd-panel-visual-effects', className].filter(Boolean).join(' ')}
      aria-hidden="true"
      style={style}
    />
  );
}

/* ==================== 1: GameplayPanel ==================== */

export interface GameplayPanelProps {
  readonly children?: React.ReactNode;
  readonly stacked?: boolean;
  readonly colorMode?: string | Facet<string>;
  readonly inputMode?: GameplayInputMode;
  readonly pocket?: boolean;
  readonly showDecoration?: boolean;
  readonly showVisualEffects?: boolean;
  readonly 'data-testid'?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

function GameplayPanelBase({
  children,
  stacked = false,
  colorMode,
  inputMode,
  pocket = false,
  showDecoration = false,
  showVisualEffects = false,
  'data-testid': testId,
  className,
  style,
}: GameplayPanelProps): React.ReactElement {
  const resolvedColorMode = useMaybeFacet(colorMode, '');
  const { isTouch } = useGameplayInputMode(inputMode);

  const panelInner = (
    <div
      className={['gd-panel', stacked ? 'gd-panel--stacked' : '', className ?? '']
        .filter(Boolean)
        .join(' ')}
      data-testid={testId}
      style={style}
    >
      {showDecoration && <PanelDecoration />}
      {showVisualEffects && <PanelVisualEffects />}
      {children}
    </div>
  );

  const scopeClasses = [
    isTouch ? 'largerTouchAreas' : '',
    pocket ? 'pocket' : '',
    resolvedColorMode && resolvedColorMode !== 'gameplay' ? resolvedColorMode : '',
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <div className="gameplay gd-scope-root">
      {scopeClasses ? <div className={scopeClasses}>{panelInner}</div> : panelInner}
    </div>
  );
}

export const GameplayPanel = Object.assign(GameplayPanelBase, {
  CloseButton: PanelCloseButton,
  Decoration: PanelDecoration,
  VisualEffects: PanelVisualEffects,
  Text: PanelText,
  Spacing: PanelSpacing,
});

/* ==================== 5: InternalPanel & IndentProvider ==================== */

const InternalPanelIndentContext = createContext<boolean>(false);

export interface InternalPanelIndentProviderProps {
  readonly indented?: boolean;
  readonly children: React.ReactNode;
}

export function InternalPanelIndentProvider({
  indented = true,
  children,
}: InternalPanelIndentProviderProps): React.ReactElement {
  return (
    <InternalPanelIndentContext.Provider value={indented}>
      {children}
    </InternalPanelIndentContext.Provider>
  );
}

export interface InternalPanelProps {
  readonly children?: React.ReactNode;
  readonly isTransparent?: boolean;
  readonly compact?: boolean;
  readonly focusable?: boolean;
  readonly role?: string;
  readonly disabled?: boolean;
  readonly border?: boolean;
  readonly indented?: boolean;
  readonly onClick?: () => void;
  readonly inputLegend?: string | false;
  readonly shouldDisplayFocus?: boolean;
  readonly 'data-testid'?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

function InternalPanelBase({
  children,
  isTransparent = false,
  compact = false,
  focusable = false,
  role = 'neutral',
  disabled = false,
  border = false,
  indented,
  onClick,
  inputLegend,
  shouldDisplayFocus = true,
  'data-testid': testId,
  className,
  style,
}: InternalPanelProps): React.ReactElement {
  const ctxIndented = useContext(InternalPanelIndentContext);
  const effectiveIndented = indented ?? ctxIndented;
  const [focused, setFocused] = useState(false);

  const handleClick = (): void => {
    if (disabled) return;
    onClick?.();
  };

  return (
    <div
      className={[
        'gd-internal-panel',
        compact ? 'gd-internal-panel--compact' : '',
        isTransparent ? 'gd-internal-panel--transparent' : '',
        border ? 'gd-internal-panel--border' : '',
        effectiveIndented ? 'gd-internal-panel--indented' : '',
        focusable ? 'gd-internal-panel--focusable' : '',
        focused && shouldDisplayFocus ? 'gd-internal-panel--focused' : '',
        disabled ? 'gd-internal-panel--disabled' : '',
        className ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
      data-role={role}
      data-input-legend={typeof inputLegend === 'string' ? inputLegend : undefined}
      data-testid={testId}
      tabIndex={focusable && !disabled ? 0 : undefined}
      onFocus={() => setFocused(true)}
      onBlur={() => setFocused(false)}
      onClick={handleClick}
      onKeyDown={(e) => {
        if (focusable && !disabled && (e.key === 'Enter' || e.key === ' ')) {
          e.preventDefault();
          handleClick();
        }
      }}
      style={style}
    >
      {children}
    </div>
  );
}

export const InternalPanel = Object.assign(InternalPanelBase, {
  IndentProvider: InternalPanelIndentProvider,
});

/* ==================== 6: ContainerLayout ==================== */

export interface ContainerLayoutProps {
  readonly children?: React.ReactNode;
  readonly horizontal?: boolean;
  readonly fullscreen?: boolean;
  readonly colorMode?: string;
  readonly inputMode?: GameplayInputMode;
  readonly largerTouchAreas?: boolean;
  readonly pocket?: boolean;
  readonly layoutRef?: React.Ref<HTMLDivElement>;
  readonly 'data-testid'?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function ContainerLayout({
  children,
  horizontal = false,
  fullscreen = false,
  colorMode,
  inputMode,
  largerTouchAreas,
  pocket = false,
  layoutRef,
  'data-testid': testId = 'container-layout',
  className,
  style,
}: ContainerLayoutProps): React.ReactElement {
  return (
    <GameplayScopeContainer
      colorMode={colorMode}
      inputMode={inputMode}
      largerTouchAreas={largerTouchAreas}
      pocket={pocket}
    >
      <div
        ref={layoutRef}
        className={[
          'gd-container-layout',
          fullscreen ? 'gd-container-layout--fullscreen' : '',
          horizontal ? 'gd-container-layout--horizontal' : '',
          className ?? '',
        ]
          .filter(Boolean)
          .join(' ')}
        data-testid={testId}
        style={style}
      >
        <div className="gd-container-layout-inner">{children}</div>
      </div>
    </GameplayScopeContainer>
  );
}

/* ==================== 8: ContainerFixedGridLayout ==================== */

export interface ContainerFixedGridLayoutProps {
  readonly children?: React.ReactNode;
  readonly columns?: number;
  readonly rows?: number;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function ContainerFixedGridLayout({
  children,
  columns = 9,
  rows = 3,
  className,
  style,
}: ContainerFixedGridLayoutProps): React.ReactElement {
  return (
    <div className={['gd-fixed-grid-outer', className].filter(Boolean).join(' ')} style={style}>
      <div
        className="gd-fixed-grid-inner"
        style={{
          width: `calc(var(--containerItemFullWidth) * ${columns})`,
          height: `calc(var(--containerItemFullHeight) * ${rows})`,
        }}
      >
        {children}
      </div>
    </div>
  );
}
