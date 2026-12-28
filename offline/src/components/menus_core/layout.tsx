import React, { createContext, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { computeSafeAreaInsets, type SafeAreaInsets } from '../../core/display';
import { useFacetUnwrap, type Facet } from '../../core/facet';
import type { SemanticRoleOrInherit } from '../../core/theme';
import { MENUS_ICONS } from '../../generated/icons_menus';
import {
  cx,
  FocusBorder,
  FocusContainer,
  InteractivePrimitive,
  LightingEffect,
  Shortcut,
  useEffectiveInputMode,
  useSemanticTokenClasses,
} from './primitives';
import { FormDescription, FormLabel, Typography } from './typography';

/* ==================== 14. Spacing ==================== */

export type SpacingSize = 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8;

export interface SpacingProps {
  readonly size: SpacingSize;
  readonly className?: string;
}

/**
 * T1 Element #14: `Spacing` (`index.js` `iu` / `iu.Facet`).
 * Sizes 1..8 -> 0.4rem, 0.8rem, 1.2rem, 1.6rem, 2.0rem, 2.4rem, 3.2rem, 6.4rem.
 */
function SpacingBase({ size, className }: SpacingProps): React.ReactElement {
  return <div aria-hidden="true" className={cx('ore-spacing', `ore-spacing-${size}`, className)} />;
}

function SpacingFacet({ size }: { readonly size: Facet<SpacingSize> }): React.ReactElement {
  const val = useFacetUnwrap(size, 4);
  return <SpacingBase size={val} />;
}

export const Spacing = Object.assign(SpacingBase, {
  Facet: SpacingFacet,
});

/* ==================== 15. Divider ==================== */

export interface DividerProps {
  readonly role?: SemanticRoleOrInherit;
  readonly reversed?: boolean;
  readonly orientation?: 'horizontal' | 'vertical' | 'sideMenu';
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #15: `Divider` (`index.js` `dj` / `EN.Divider` / `kX.Divider`).
 * 2-tone pixel seam using semantic bevel colors.
 */
export function Divider({
  role = 'neutral',
  reversed = false,
  orientation = 'horizontal',
  className,
  style,
}: DividerProps): React.ReactElement {
  const bevelClass = useSemanticTokenClasses(role, 'bevel', {
    interactive: false,
    reversed,
  });

  if (orientation === 'vertical') {
    return (
      <div
        role="separator"
        aria-orientation="vertical"
        className={cx('ore-divider-vertical', bevelClass, className)}
        style={style}
      />
    );
  }

  return (
    <div
      role="separator"
      aria-orientation="horizontal"
      className={cx('ore-divider-horizontal', className)}
      style={orientation === 'sideMenu' ? { margin: '0.6rem 0', ...style } : style}
    >
      <div className={cx('ore-divider-seam', bevelClass)} />
    </div>
  );
}

/* ==================== 16. Grid ==================== */

interface GridContextValue {
  readonly isNarrow: boolean;
  readonly noGutters: boolean;
}

const GridContext = createContext<GridContextValue>({
  isNarrow: false,
  noGutters: false,
});

export function useColumnWidthPercentage(wideSize: number, narrowSize?: number): number {
  const { isNarrow } = useContext(GridContext);
  if (isNarrow) {
    const n = narrowSize ?? Math.min(8, Math.round((wideSize / 12) * 8));
    return Math.max(0, Math.min(8, n)) * 12.5;
  }
  return (Math.max(0, Math.min(12, wideSize)) / 12) * 100;
}

export interface GridProps {
  readonly children?: React.ReactNode;
  readonly narrowBreakpointWidth?: number;
  readonly narrow?: boolean;
  readonly noGutters?: boolean;
  readonly centerContentVertically?: boolean;
  readonly maxWidth?: string | number;
  readonly nonFullScreen?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #16: `Grid` (`index.js` `rw` / `ZC` / `rw.Row` / `rw.Column`).
 * 12-column desktop / 8-column narrow responsive flexbox grid (default maxWidth: 128rem).
 */
function GridBase({
  children,
  narrowBreakpointWidth = 720,
  narrow: forcedNarrow,
  noGutters = false,
  centerContentVertically = false,
  maxWidth = '128rem',
  nonFullScreen = false,
  className,
  style,
}: GridProps): React.ReactElement {
  const hostRef = useRef<HTMLDivElement>(null);
  const [measuredNarrow, setMeasuredNarrow] = useState(false);

  useEffect(() => {
    if (forcedNarrow !== undefined) return;
    const el = hostRef.current;
    if (!el) return;
    const update = (): void => {
      setMeasuredNarrow(el.clientWidth > 0 && el.clientWidth < narrowBreakpointWidth);
    };
    update();
    if (typeof ResizeObserver !== 'undefined') {
      const ro = new ResizeObserver(update);
      ro.observe(el);
      return () => ro.disconnect();
    }
    window.addEventListener('resize', update);
    return () => window.removeEventListener('resize', update);
  }, [forcedNarrow, narrowBreakpointWidth]);

  const isNarrow = forcedNarrow ?? measuredNarrow;
  const ctx = useMemo(() => ({ isNarrow, noGutters }), [isNarrow, noGutters]);

  return (
    <GridContext.Provider value={ctx}>
      <div
        ref={hostRef}
        data-grid-mode={isNarrow ? 'narrow-8col' : 'wide-12col'}
        className={cx(
          'ore-grid',
          isNarrow && 'ore-grid--narrow',
          noGutters && 'ore-grid--no-gutters',
          centerContentVertically && 'ore-grid--center-v',
          className,
        )}
        style={{
          maxWidth: nonFullScreen ? '100%' : maxWidth,
          ...style,
        }}
      >
        {children}
      </div>
    </GridContext.Provider>
  );
}

export interface GridRowProps {
  readonly children?: React.ReactNode;
  readonly noWrap?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

function GridRow({ children, noWrap = false, className, style }: GridRowProps): React.ReactElement {
  return (
    <div
      className={cx('ore-grid-row', className)}
      style={{ flexWrap: noWrap ? 'nowrap' : 'wrap', ...style }}
    >
      {children}
    </div>
  );
}

export interface GridColumnProps {
  readonly wideSize?: number;
  readonly narrowSize?: number;
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

function GridColumn({
  wideSize = 12,
  narrowSize,
  children,
  className,
  style,
}: GridColumnProps): React.ReactElement | null {
  const pct = useColumnWidthPercentage(wideSize, narrowSize);
  if (pct <= 0) return null;
  return (
    <div
      className={cx('ore-grid-col', className)}
      style={{ width: `${Number(pct.toFixed(5))}%`, ...style }}
    >
      {children}
    </div>
  );
}

export const Grid = Object.assign(GridBase, {
  Row: GridRow,
  Column: GridColumn,
  useColumnWidthPercentage,
});

/* ==================== 17. ResponsiveGrid ==================== */

export interface ResponsiveGridProps<T> {
  readonly items: readonly T[];
  readonly renderItem: (item: T, index: number) => React.ReactNode;
  readonly enablePagination?: boolean;
  readonly itemsPerPage?: number;
  readonly maxColumns?: number;
  readonly hasPendingContinuation?: boolean;
  readonly emptyContent?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #17: `ResponsiveGrid` (`index.js` `boe`/`Eoe`/`moe` ResponsiveColumnProbe).
 * Measures available container width to adapt column counts (18rem tile basis) and
 * optionally paginates with LB/RB keyboard/gamepad shortcuts.
 */
export function ResponsiveGrid<T>({
  items,
  renderItem,
  enablePagination = false,
  itemsPerPage = 6,
  maxColumns = 6,
  hasPendingContinuation = false,
  emptyContent,
  className,
  style,
}: ResponsiveGridProps<T>): React.ReactElement {
  const containerRef = useRef<HTMLDivElement>(null);
  const [columns, setColumns] = useState(3);
  const [page, setPage] = useState(0);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const measure = (): void => {
      const remPx = Number.parseFloat(getComputedStyle(document.documentElement).fontSize) || 10;
      const tilePx = 18 * remPx;
      const gapPx = 1.6 * remPx;
      const w = el.clientWidth || tilePx;
      const count = Math.max(1, Math.min(maxColumns, Math.floor((w + gapPx) / (tilePx + gapPx))));
      setColumns(count);
    };
    measure();
    if (typeof ResizeObserver !== 'undefined') {
      const ro = new ResizeObserver(measure);
      ro.observe(el);
      return () => ro.disconnect();
    }
    window.addEventListener('resize', measure);
    return () => window.removeEventListener('resize', measure);
  }, [maxColumns]);

  const totalPages = enablePagination ? Math.max(1, Math.ceil(items.length / itemsPerPage)) : 1;
  const safePage = Math.min(page, totalPages - 1);
  const visibleItems = enablePagination
    ? items.slice(safePage * itemsPerPage, (safePage + 1) * itemsPerPage)
    : items;

  const prevPage = (): void => setPage((p) => Math.max(0, p - 1));
  const nextPage = (): void => setPage((p) => Math.min(totalPages - 1, p + 1));

  return (
    <div
      ref={containerRef}
      className={cx('ore-resp-grid-root', className)}
      style={style}
      data-measured-columns={columns}
    >
      {enablePagination && totalPages > 1 && (
        <>
          <Shortcut options={{ key: '[', button: 'LB', inputLegend: 'Previous Page' }} onClick={prevPage} />
          <Shortcut options={{ key: ']', button: 'RB', inputLegend: 'Next Page' }} onClick={nextPage} />
        </>
      )}

      {items.length === 0 ? (
        emptyContent ?? (
          <Typography type="body" variant="dimmer" align="center" style={{ padding: '2.4rem' }}>
            No items available
          </Typography>
        )
      ) : (
        <div
          className="ore-resp-grid-wrap"
          style={{
            display: 'grid',
            gridTemplateColumns: `repeat(${columns}, minmax(0, 1fr))`,
            gap: '1.6rem',
          }}
        >
          {visibleItems.map((item, idx) => (
            <div key={idx} className="ore-resp-grid-cell">
              {renderItem(item, safePage * itemsPerPage + idx)}
            </div>
          ))}
        </div>
      )}

      {hasPendingContinuation && (
        <Typography type="captionShort" variant="dimmer" align="center" style={{ marginTop: '1.2rem' }}>
          Loading more items...
        </Typography>
      )}

      {enablePagination && totalPages > 1 && (
        <div className="ore-resp-grid-pagination">
          <InteractivePrimitive
            disabled={safePage === 0}
            onClick={prevPage}
            className="ore-pressable vanilla-secondary-background-interactive vanilla-secondary-border-interactive vanilla-secondary-text-interactive"
            style={{ padding: '0.4rem 1.2rem' }}
          >
            <FocusBorder role="secondary" />
            <Typography type="secondaryButton" role="secondary">
              ◀ Prev
            </Typography>
          </InteractivePrimitive>
          <Typography type="body" variant="dimmer">
            Page {safePage + 1} / {totalPages} ({columns} cols)
          </Typography>
          <InteractivePrimitive
            disabled={safePage >= totalPages - 1}
            onClick={nextPage}
            className="ore-pressable vanilla-secondary-background-interactive vanilla-secondary-border-interactive vanilla-secondary-text-interactive"
            style={{ padding: '0.4rem 1.2rem' }}
          >
            <FocusBorder role="secondary" />
            <Typography type="secondaryButton" role="secondary">
              Next ▶
            </Typography>
          </InteractivePrimitive>
        </div>
      )}
    </div>
  );
}

/* ==================== 18. OptionPanel ==================== */

const OptionPanelIndentContext = createContext<boolean>(false);

export interface OptionPanelProps {
  readonly children?: React.ReactNode;
  readonly isTransparent?: boolean;
  readonly compact?: boolean;
  readonly focusable?: boolean;
  readonly narrationText?: string;
  readonly getNarrationText?: () => string;
  readonly getEnumerationSuffix?: () => string;
  readonly inputLegend?: string | false;
  readonly shouldDisplayFocus?: boolean;
  readonly onClick?: () => void;
  readonly role?: SemanticRoleOrInherit;
  readonly disabled?: boolean;
  readonly border?: boolean;
  readonly indented?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly 'data-testid'?: string;
}

/**
 * T1 Element #18: `OptionPanel` (`index.js` `kg` / `yg` / `kg.IndentProvider`).
 * Standard settings row container with semantic surface, 3D bevel, optional indent & border.
 */
function OptionPanelBase({
  children,
  isTransparent = false,
  compact = false,
  focusable = false,
  narrationText,
  getNarrationText,
  getEnumerationSuffix,
  inputLegend,
  shouldDisplayFocus = true,
  onClick,
  role = 'neutral',
  disabled = false,
  border = true,
  indented: indentedProp,
  className,
  style,
  'data-testid': dataTestId,
}: OptionPanelProps): React.ReactElement {
  const inheritedIndent = useContext(OptionPanelIndentContext);
  const indented = indentedProp ?? inheritedIndent;

  const effectiveRole: SemanticRoleOrInherit = indented && role === 'neutral' ? 'neutral80' : role;
  const bgClass = useSemanticTokenClasses(effectiveRole, 'background');
  const borderClass = useSemanticTokenClasses(effectiveRole, 'border');

  return (
    <InteractivePrimitive.Maybe
      isInteractive={focusable}
      disabled={disabled}
      onClick={onClick}
      narrationText={narrationText}
      getNarrationText={getNarrationText}
      getEnumerationSuffix={getEnumerationSuffix}
      inputLegend={inputLegend}
      data-testid={dataTestId}
      className={cx(
        'ore-option-panel',
        !isTransparent && bgClass,
        border && 'ore-option-panel--bordered',
        border && borderClass,
        compact && 'ore-option-panel--compact',
        isTransparent && 'ore-option-panel--transparent',
        indented && 'ore-option-panel--indented',
        className,
      )}
      style={style}
    >
      {!isTransparent && <LightingEffect effect="bevel" role={effectiveRole} interactive={false} />}
      {focusable && shouldDisplayFocus && <FocusBorder role={effectiveRole} inset="edge" />}
      {children}
    </InteractivePrimitive.Maybe>
  );
}

export const OptionPanel = Object.assign(OptionPanelBase, {
  IndentProvider: ({
    indented = true,
    children,
  }: {
    readonly indented?: boolean;
    readonly children: React.ReactNode;
  }) => (
    <OptionPanelIndentContext.Provider value={indented}>
      {children}
    </OptionPanelIndentContext.Provider>
  ),
});

/* ==================== 19. PanelWithAction ==================== */

export interface PanelWithActionProps {
  readonly title?: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly buttons?: React.ReactNode;
  readonly stackedButtons?: boolean;
  readonly border?: boolean;
  readonly buttonPosition?: 'right' | 'bottom';
  readonly wrapperRole?: SemanticRoleOrInherit;
  readonly focusable?: boolean;
  readonly indentedPanel?: boolean;
  readonly fullNarrationOverride?: string;
  readonly className?: string;
}

/**
 * T1 Element #19: `PanelWithAction` (`index.js` `qK` / `KK` / `qK.ButtonSpacing`).
 * OptionPanel pairing title/description with right-aligned or bottom-stacked actions.
 */
function PanelWithActionBase({
  title,
  description,
  buttons,
  stackedButtons = false,
  border = true,
  buttonPosition = 'right',
  wrapperRole = 'neutral',
  focusable = false,
  indentedPanel = false,
  fullNarrationOverride,
  className,
}: PanelWithActionProps): React.ReactElement {
  return (
    <OptionPanel
      role={wrapperRole}
      border={border}
      focusable={focusable}
      indented={indentedPanel}
      narrationText={fullNarrationOverride}
      className={className}
    >
      <div
        className={cx(
          'ore-panel-action-row',
          buttonPosition === 'bottom' && 'ore-panel-action-row--bottom',
        )}
      >
        <div className="ore-panel-action-copy">
          {title && <FormLabel>{title}</FormLabel>}
          {description && (
            <>
              <Spacing size={1} />
              <FormDescription>{description}</FormDescription>
            </>
          )}
        </div>
        {buttons && (
          <div
            className={cx(
              'ore-panel-action-buttons',
              stackedButtons && 'ore-panel-action-buttons--stacked',
            )}
          >
            {buttons}
          </div>
        )}
      </div>
    </OptionPanel>
  );
}

export const PanelWithAction = Object.assign(PanelWithActionBase, {
  ButtonSpacing: () => <Spacing size={2} />,
});

/* ==================== 20. CenteredPageLayout ==================== */

export interface CenteredPageLayoutProps {
  readonly children?: React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly className?: string;
  readonly centerContentVertically?: boolean;
  readonly narrow?: boolean;
  readonly transparent?: boolean;
  readonly align?: 'left' | 'center';
  readonly noBorder?: boolean;
  readonly title?: React.ReactNode;
  readonly disableBackButton?: boolean;
  readonly onBack?: () => void;
  readonly footer?: React.ReactNode;
}

function SimpleBackChevronButton({
  onClick,
  disabled,
}: {
  readonly onClick?: () => void;
  readonly disabled?: boolean;
}): React.ReactElement {
  const iconUrl = MENUS_ICONS.ArrowLeft.default;
  return (
    <InteractivePrimitive
      disabled={disabled}
      onClick={onClick}
      narrationText="Back"
      className="ore-icon-button vanilla-neutral20-background-interactive"
      style={{ width: '3.6rem', height: '3.6rem', margin: 0 }}
    >
      <FocusBorder role="neutral20" inset="edge" />
      <div
        className="ore-icon"
        style={{
          width: '2rem',
          height: '2rem',
          backgroundColor: '#1e1e1f',
          maskImage: `url("${iconUrl}")`,
          WebkitMaskImage: `url("${iconUrl}")`,
          maskSize: 'contain',
          WebkitMaskSize: 'contain',
        }}
      />
    </InteractivePrimitive>
  );
}

/**
 * T1 Element #20: `CenteredPageLayout` (`index.js` `iZ` / `.Root` / `.BareBonesRoot` / `.Body` / `.Footer`).
 */
function CenteredPageLayoutBase({
  children,
  role = 'neutral',
  className,
  centerContentVertically = false,
  narrow = true,
  transparent = false,
  align = 'left',
  noBorder = false,
  title,
  disableBackButton = false,
  onBack,
  footer,
}: CenteredPageLayoutProps): React.ReactElement {
  const bgClass = useSemanticTokenClasses(role, 'background');
  const borderClass = useSemanticTokenClasses(role, 'border');

  return (
    <div
      className={cx(
        'ore-centered-page-root',
        centerContentVertically && 'ore-centered-page-root--center-v',
        className,
      )}
    >
      {!disableBackButton && onBack && (
        <Shortcut options={{ key: 'Escape', button: 'B', inputLegend: 'Back' }} onClick={onBack} />
      )}
      <div
        className={cx(
          'ore-centered-page-card',
          !transparent && bgClass,
          borderClass,
          narrow && 'ore-centered-page-card--narrow',
          noBorder && 'ore-centered-page-card--no-border',
          transparent && 'ore-centered-page-card--transparent',
        )}
      >
        {!transparent && <LightingEffect effect="bevel" role={role} interactive={false} />}
        {(title !== undefined || (!disableBackButton && onBack)) && (
          <div className="ore-centered-page-header vanilla-neutral20-background">
            {!disableBackButton && <SimpleBackChevronButton onClick={onBack} />}
            <Typography type="header5A" role="neutral20" align={align} style={{ flex: 1 }}>
              {title}
            </Typography>
          </div>
        )}
        <div
          className="ore-centered-page-body"
          style={{ alignItems: align === 'center' ? 'center' : 'stretch' }}
        >
          {children}
        </div>
        {footer && <div className={cx('ore-centered-page-footer', borderClass)}>{footer}</div>}
      </div>
    </div>
  );
}

export const CenteredPageLayout = Object.assign(CenteredPageLayoutBase, {
  Root: CenteredPageLayoutBase,
  BareBonesRoot: (props: CenteredPageLayoutProps) => (
    <CenteredPageLayoutBase {...props} noBorder transparent disableBackButton />
  ),
  Body: ({ children, className }: { readonly children?: React.ReactNode; readonly className?: string }) => (
    <div className={cx('ore-centered-page-body', className)}>{children}</div>
  ),
  Footer: ({ children, className }: { readonly children?: React.ReactNode; readonly className?: string }) => (
    <div className={cx('ore-centered-page-footer vanilla-neutral-border', className)}>{children}</div>
  ),
});

/* ==================== 21. VanillaScreenLayout ==================== */

export interface VanillaScreenLayoutProps {
  readonly title?: React.ReactNode;
  readonly children?: React.ReactNode;
  readonly onBack?: () => void;
  readonly disableBackButton?: boolean;
  readonly navbarRight?: React.ReactNode;
  readonly footer?: React.ReactNode;
  readonly friendsDrawer?: React.ReactNode;
  readonly debugDrawer?: React.ReactNode;
  readonly toggleDebugDrawer?: () => void;
  readonly isDebugDrawerOpen?: boolean;
  readonly gamepadAlias?: string;
  readonly narrationText?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * T1 Element #21: `VanillaScreenLayout` (`index.js` `R$`).
 * Full-screen menu scaffold combining Top NavigationBar, BackButton + B shortcut,
 * SafeArea body, optional Friends/Debug slide drawers, and sticky Footer.
 */
export function VanillaScreenLayout({
  title,
  children,
  onBack,
  disableBackButton = false,
  navbarRight,
  footer,
  friendsDrawer,
  debugDrawer,
  toggleDebugDrawer,
  isDebugDrawerOpen = false,
  gamepadAlias,
  narrationText,
  className,
  style,
}: VanillaScreenLayoutProps): React.ReactElement {
  const [friendsOpen, setFriendsOpen] = useState(false);
  const { isGamepad } = useEffectiveInputMode();

  return (
    <FocusContainer alias={gamepadAlias} className={cx('ore-vanilla-screen', className)} style={style}>
      {!disableBackButton && onBack && (
        <Shortcut options={{ key: 'Escape', button: 'B', inputLegend: 'Back' }} onClick={onBack} />
      )}
      <div className="ore-vanilla-navbar" aria-label={narrationText}>
        <div className="ore-vanilla-navbar-left">
          {!disableBackButton && <SimpleBackChevronButton onClick={onBack} />}
          {isGamepad && !disableBackButton && (
            <Typography type="captionShort" role="neutral20">
              [B] Back
            </Typography>
          )}
        </div>
        <div className="ore-vanilla-navbar-title">
          <Typography type="header5A" role="neutral20" align="center" overflowEllipsis>
            {title}
          </Typography>
        </div>
        <div className="ore-vanilla-navbar-right">
          {navbarRight}
          {friendsDrawer && (
            <InteractivePrimitive
              onClick={() => setFriendsOpen((v) => !v)}
              className="ore-nav-friends-btn vanilla-neutral20-background-interactive"
              selected={friendsOpen}
            >
              <FocusBorder role="neutral20" inset="edge" />
              <div
                className="ore-icon"
                style={{
                  width: '2rem',
                  height: '2rem',
                  backgroundColor: '#1e1e1f',
                  maskImage: `url("${MENUS_ICONS.Friends.default}")`,
                  WebkitMaskImage: `url("${MENUS_ICONS.Friends.default}")`,
                  maskSize: 'contain',
                  WebkitMaskSize: 'contain',
                }}
              />
              <span className="ore-nav-count-badge">3</span>
            </InteractivePrimitive>
          )}
          {debugDrawer && toggleDebugDrawer && (
            <InteractivePrimitive
              onClick={toggleDebugDrawer}
              className="ore-icon-button vanilla-neutral20-background-interactive"
              style={{ width: '3.6rem', height: '3.6rem', margin: 0 }}
              selected={isDebugDrawerOpen}
            >
              <FocusBorder role="neutral20" inset="edge" />
              <div
                className="ore-icon"
                style={{
                  width: '2rem',
                  height: '2rem',
                  backgroundColor: '#1e1e1f',
                  maskImage: `url("${MENUS_ICONS.Settings.default}")`,
                  WebkitMaskImage: `url("${MENUS_ICONS.Settings.default}")`,
                  maskSize: 'contain',
                  WebkitMaskSize: 'contain',
                }}
              />
            </InteractivePrimitive>
          )}
        </div>
      </div>

      <div className="ore-vanilla-screen-body">{children}</div>

      {friendsDrawer && friendsOpen && (
        <aside className="ore-vanilla-drawer" aria-label="Friends Drawer">
          {friendsDrawer}
        </aside>
      )}
      {debugDrawer && isDebugDrawerOpen && (
        <aside className="ore-vanilla-drawer" aria-label="Debug Drawer">
          {debugDrawer}
        </aside>
      )}

      {footer && <div className="ore-vanilla-screen-footer">{footer}</div>}
    </FocusContainer>
  );
}

/* ==================== 22. SafeAreaProviderAndOverlay ==================== */

const LocalSafeAreaContext = createContext<SafeAreaInsets>({
  marginTop: 0,
  marginBottom: 0,
  marginLeft: 0,
  marginRight: 0,
});

export function useLocalSafeArea(): SafeAreaInsets {
  return useContext(LocalSafeAreaContext);
}

export interface SafeAreaProviderProps {
  readonly children?: React.ReactNode;
  readonly safeAreaX?: number;
  readonly safeAreaY?: number;
  readonly screenPositionX?: number;
  readonly screenPositionY?: number;
  readonly showOverlay?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export interface ScreenSafeAreaOverlayProps {
  readonly sizeX?: number;
  readonly sizeY?: number;
  readonly offsetXPct?: number;
  readonly offsetYPct?: number;
  readonly className?: string;
}

/**
 * Overscan calibration 9-slice frame using official `/hbui/assets/screen-safe-area-border-a17c15d1d3ebc9875307.png`.
 */
export function ScreenSafeAreaOverlay({
  sizeX = 0.92,
  sizeY = 0.9,
  offsetXPct = 0,
  offsetYPct = 0,
  className,
}: ScreenSafeAreaOverlayProps): React.ReactElement {
  const insetX = Math.max(0, (1 - sizeX) * 50);
  const insetY = Math.max(0, (1 - sizeY) * 50);
  return (
    <div className={cx('ore-safe-area-overlay', className)} aria-hidden="true">
      <div
        className="ore-safe-area-frame"
        style={{
          left: `${insetX + offsetXPct}%`,
          right: `${insetX - offsetXPct}%`,
          top: `${insetY + offsetYPct}%`,
          bottom: `${insetY - offsetYPct}%`,
        }}
      />
    </div>
  );
}

/**
 * T1 Element #22: `SafeAreaProviderAndOverlay` (`SafeAreaProvider` Uc + `ScreenSafeAreaOverlay` MLe).
 */
export function SafeAreaProvider({
  children,
  safeAreaX = 0.94,
  safeAreaY = 0.92,
  screenPositionX = 0,
  screenPositionY = 0,
  showOverlay = false,
  className,
  style,
}: SafeAreaProviderProps): React.ReactElement {
  const hostRef = useRef<HTMLDivElement>(null);
  const [dims, setDims] = useState({ width: 640, height: 360 });

  useEffect(() => {
    const el = hostRef.current;
    if (!el) return;
    const measure = (): void => {
      if (el.clientWidth > 0 && el.clientHeight > 0) {
        setDims({ width: el.clientWidth, height: el.clientHeight });
      }
    };
    measure();
    if (typeof ResizeObserver !== 'undefined') {
      const ro = new ResizeObserver(measure);
      ro.observe(el);
      return () => ro.disconnect();
    }
    return undefined;
  }, []);

  const insets = useMemo(
    () =>
      computeSafeAreaInsets(
        { safeAreaX, safeAreaY, screenPositionX, screenPositionY },
        dims.width,
        dims.height,
      ),
    [safeAreaX, safeAreaY, screenPositionX, screenPositionY, dims.width, dims.height],
  );

  return (
    <LocalSafeAreaContext.Provider value={insets}>
      <div
        ref={hostRef}
        className={cx('ore-safe-area-host', className)}
        style={{
          paddingTop: insets.marginTop,
          paddingBottom: insets.marginBottom,
          paddingLeft: insets.marginLeft,
          paddingRight: insets.marginRight,
          ...style,
        }}
      >
        {children}
        {showOverlay && (
          <ScreenSafeAreaOverlay
            sizeX={safeAreaX}
            sizeY={safeAreaY}
            offsetXPct={screenPositionX * 50}
            offsetYPct={screenPositionY * 50}
          />
        )}
      </div>
    </LocalSafeAreaContext.Provider>
  );
}

export const SafeAreaProviderAndOverlay = Object.assign(SafeAreaProvider, {
  Provider: SafeAreaProvider,
  Overlay: ScreenSafeAreaOverlay,
});
