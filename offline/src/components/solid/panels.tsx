import React, { useCallback, useState } from 'react';
import { SOLID_SHADOW_STYLES_BY_TAG } from '../../generated/solid_shadow_styles';
import { SolidShadowHost } from './shadowHost';
import type { SolidLabelSentiment, SolidPanelColorMode } from './types';

/* ==================== 1. mc-panel ==================== */

const PANEL_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-panel'].css;

export interface McPanelProps {
  /** Applies Bedrock `.gameplay .<colorMode>` theme class directly on the `<mc-panel>` host */
  readonly colorMode?: SolidPanelColorMode | string;
  readonly slot?: string;
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-panel` (`gameplay-solid.js`, Shadow CSS module `84776`).
 * 9-slice themed container panel supporting all Bedrock `.gameplay .<colorMode>` scopes.
 */
export function McPanel({
  colorMode = '',
  slot,
  children,
  className,
  style,
  hostRef,
}: McPanelProps): React.ReactElement {
  const mergedClass = [colorMode, className].filter(Boolean).join(' ') || undefined;

  return (
    <SolidShadowHost
      tag="mc-panel"
      shadowCss={PANEL_SHADOW_CSS}
      className={mergedClass}
      style={style}
      hostRef={hostRef}
      hostAttributes={{
        'data-color-mode': colorMode || undefined,
        slot,
      }}
      onMouseUp={(e) => e.stopPropagation()}
      shadowContent={<slot />}
    >
      {children}
    </SolidShadowHost>
  );
}

/* ==================== 2. mc-panel-spacing ==================== */

const PANEL_SPACING_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-panel-spacing'].css;

export interface McPanelSpacingProps {
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-panel-spacing` (`gameplay-solid.js`, Shadow CSS module `77132`).
 * Exact `--panelSpacingSize` x `--panelSpacingSize` flex spacer.
 */
export function McPanelSpacing({
  className,
  style,
}: McPanelSpacingProps): React.ReactElement {
  return (
    <SolidShadowHost
      tag="mc-panel-spacing"
      shadowCss={PANEL_SPACING_SHADOW_CSS}
      className={className}
      style={style}
      shadowContent={null}
    />
  );
}

/* ==================== 3. mc-panel-text ==================== */

const PANEL_TEXT_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-panel-text'].css;

export interface McPanelTextProps {
  readonly text?: string;
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-panel-text` (`gameplay-solid.js`, Shadow CSS module `14124`).
 * Themed panel heading / body typography with baseline-aligned `-0.2rem` bottom margin.
 */
export function McPanelText({
  text = '',
  children,
  className,
  style,
}: McPanelTextProps): React.ReactElement {
  return (
    <SolidShadowHost
      tag="mc-panel-text"
      shadowCss={PANEL_TEXT_SHADOW_CSS}
      className={className}
      style={style}
      shadowContent={<div>{children ?? text}</div>}
    />
  );
}

/* ==================== 4. mc-panel-close-button ==================== */

const PANEL_CLOSE_SHADOW_CSS = `${SOLID_SHADOW_STYLES_BY_TAG['mc-panel-close-button'].css}
:host(:hover) { color: var(--typographyHoverableColor, #ebebeb); }
:host(:active) { opacity: 0.75; }
`;

export interface McPanelCloseButtonProps {
  readonly onClose?: () => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-panel-close-button` (`gameplay-solid.js`, Shadow CSS module `41584`).
 * Top-right `"x"` close button inside `mc-panel`.
 */
export function McPanelCloseButton({
  onClose,
  className,
  style,
  hostRef,
}: McPanelCloseButtonProps): React.ReactElement {
  const [pressed, setPressed] = useState(false);

  const handleClick = useCallback(() => {
    onClose?.();
  }, [onClose]);

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent<HTMLElement>) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        onClose?.();
      }
    },
    [onClose],
  );

  return (
    <SolidShadowHost
      tag="mc-panel-close-button"
      shadowCss={PANEL_CLOSE_SHADOW_CSS}
      className={className}
      style={style}
      hostRef={hostRef}
      role="button"
      tabIndex={0}
      aria-label="Close"
      onClick={handleClick}
      onMouseDown={() => setPressed(true)}
      onMouseUp={() => setPressed(false)}
      onMouseLeave={() => setPressed(false)}
      onKeyDown={handleKeyDown}
      hostAttributes={{
        'data-pressed': pressed ? '' : undefined,
      }}
      shadowContent="x"
    />
  );
}

/* ==================== 5. mc-panel-decoration ==================== */

const PANEL_DECORATION_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-panel-decoration'].css;

export interface McPanelDecorationProps {
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-panel-decoration` (`gameplay-solid.js`, Shadow CSS module `52333`).
 * Top-centered latch/trim decoration for chest, copper chest, and ender chest panels.
 */
export function McPanelDecoration({
  className,
  style,
}: McPanelDecorationProps): React.ReactElement {
  return (
    <SolidShadowHost
      tag="mc-panel-decoration"
      shadowCss={PANEL_DECORATION_SHADOW_CSS}
      className={className}
      style={style}
      shadowContent={null}
    />
  );
}

/* ==================== 6. mc-label ==================== */

const LABEL_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-label'].css;

export interface McLabelProps {
  readonly text?: string;
  readonly sentiment?: SolidLabelSentiment;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-label` (`gameplay-solid.js`, Shadow CSS module `14776`).
 * 9-slice `--labelBorderImage*` pill with `default`, `positive`, and `negative` sentiments (e.g. Anvil XP cost).
 */
export function McLabel({
  text = '',
  sentiment = '',
  className,
  style,
}: McLabelProps): React.ReactElement {
  const labelClasses = [
    'label',
    sentiment === 'positive' ? 'positive' : '',
    sentiment === 'negative' ? 'negative' : '',
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <SolidShadowHost
      tag="mc-label"
      shadowCss={LABEL_SHADOW_CSS}
      className={className}
      style={style}
      shadowContent={
        <div className={labelClasses}>
          <div>{text}</div>
        </div>
      }
    />
  );
}

/* ==================== 7. mc-focus-grid ==================== */

const FOCUS_GRID_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-focus-grid'].css;

export interface McFocusGridProps {
  readonly columns?: number;
  readonly rowSpan?: number;
  readonly focusOffsetX?: number | string;
  readonly focusOffsetY?: number | string;
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-focus-grid` (`gameplay-solid.js`, Shadow CSS module `17961`).
 * 2D gamepad/keyboard focus navigation grid container with `<slot>` flex distribution.
 */
export function McFocusGrid({
  columns = 1,
  rowSpan = 1,
  focusOffsetX = 0,
  focusOffsetY = 0,
  children,
  className,
  style,
  hostRef,
}: McFocusGridProps): React.ReactElement {
  return (
    <SolidShadowHost
      tag="mc-focus-grid"
      shadowCss={FOCUS_GRID_SHADOW_CSS}
      className={className}
      style={style}
      hostRef={hostRef}
      hostAttributes={{
        columns,
        'row-span': rowSpan,
        'focus-offset-x': focusOffsetX,
        'focus-offset-y': focusOffsetY,
      }}
      shadowContent={<slot />}
    >
      {children}
    </SolidShadowHost>
  );
}

/* ==================== 8. mc-layout ==================== */

const LAYOUT_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-layout'].css;

export interface McLayoutProps {
  readonly sidePanel?: boolean;
  readonly withRecipeBook?: boolean;
  readonly isNarrowScreen?: boolean;
  readonly inventoryReplaced?: boolean;
  /** Toggles `.largerTouchAreas` on `<mc-layout>` matching `DeviceLayoutModel.hints.hasLargeSlots` */
  readonly hasLargeSlots?: boolean;
  readonly focusOffsetX?: number | string;
  readonly focusOffsetY?: number | string;
  /** Renders with `position: relative` inside a preview box instead of viewport-locking `position: fixed` */
  readonly contained?: boolean;
  readonly safeZoneStyle?: React.CSSProperties;
  readonly recipeBookSlot?: React.ReactNode;
  readonly sidePanelSlot?: React.ReactNode;
  readonly inventorySlot?: React.ReactNode;
  readonly detachedRecipeBookToggle?: React.ReactNode;
  readonly detachedHotbar?: React.ReactNode;
  readonly cursor?: React.ReactNode;
  /** Primary block-actor slot content */
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-layout` (`gameplay-solid.js`, Shadow CSS module `65392`).
 * Safe-zone gameplay shell hosting blockActor, inventory, recipe-book, side-panel,
 * narrow-screen detached hotbar area, and floating cursor.
 */
export function McLayout({
  sidePanel = false,
  withRecipeBook = false,
  isNarrowScreen = false,
  inventoryReplaced = false,
  hasLargeSlots = false,
  focusOffsetX = 0,
  focusOffsetY = 0,
  contained = false,
  safeZoneStyle,
  recipeBookSlot,
  sidePanelSlot,
  inventorySlot,
  detachedRecipeBookToggle,
  detachedHotbar,
  cursor,
  children,
  className,
  style,
  hostRef,
}: McLayoutProps): React.ReactElement {
  const areasClasses = [
    'areas',
    withRecipeBook ? 'withRecipeBook' : '',
    sidePanel ? 'withSidePanel' : '',
    inventoryReplaced ? 'inventoryReplaced' : '',
  ]
    .filter(Boolean)
    .join(' ');

  const layoutClasses = ['layout', isNarrowScreen ? 'sideBySide' : ''].filter(Boolean).join(' ');
  const hostClasses = [hasLargeSlots ? 'largerTouchAreas' : '', className]
    .filter(Boolean)
    .join(' ') || undefined;

  const containedStyle: React.CSSProperties | undefined = contained
    ? { position: 'relative', inset: 'auto', ...style }
    : style;

  return (
    <SolidShadowHost
      tag="mc-layout"
      shadowCss={LAYOUT_SHADOW_CSS}
      className={hostClasses}
      style={containedStyle}
      hostRef={hostRef}
      hostAttributes={{
        'focus-offset-x': focusOffsetX,
        'focus-offset-y': focusOffsetY,
      }}
      shadowContent={
        <>
          <div
            className="safeZone"
            style={{
              ...(contained ? { position: 'relative' } : {}),
              ...safeZoneStyle,
            }}
          >
            <div className={layoutClasses}>
              <McFocusGrid className={areasClasses} columns={2}>
                <slot name="recipe-book" className="recipeBook" />
                <slot name="side-panel" className="sidePanel" />
                <McFocusGrid
                  className="blockActorAndInventory"
                  columns={isNarrowScreen ? 2 : 1}
                >
                  <slot className="blockActor" />
                  <slot name="inventory" className="inventory" />
                </McFocusGrid>
              </McFocusGrid>

              {isNarrowScreen && (
                <div className="detachedHotbarArea">
                  <div className="besideHotbar">{detachedRecipeBookToggle}</div>
                  {detachedHotbar}
                  <div className="besideHotbar" />
                </div>
              )}
            </div>
          </div>
          {cursor}
        </>
      }
    >
      {recipeBookSlot ? <div slot="recipe-book" style={{ display: 'contents' }}>{recipeBookSlot}</div> : null}
      {sidePanelSlot ? <div slot="side-panel" style={{ display: 'contents' }}>{sidePanelSlot}</div> : null}
      {children}
      {inventorySlot ? <div slot="inventory" style={{ display: 'contents' }}>{inventorySlot}</div> : null}
    </SolidShadowHost>
  );
}
