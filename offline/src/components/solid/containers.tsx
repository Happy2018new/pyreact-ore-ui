import React, { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { resolveOreUrl } from '../../core/assets';
import { SOLID_SHADOW_STYLES_BY_TAG } from '../../generated/solid_shadow_styles';
import { SolidScrollableGrid } from './scrolling';
import { SolidShadowHost } from './shadowHost';
import type {
  SolidContainerIconType,
  SolidScrollbarMode,
  SolidSlotIconDecorationVariant,
  SolidSlotItem,
  SolidSlotProgressVariant,
  SolidVisibleRows,
} from './types';

/* ==================== Shared Container Slot Content (`Fo` in gameplay-solid.js) ==================== */

function SolidSlotContent({ item }: { readonly item?: SolidSlotItem }): React.ReactElement {
  const showImage =
    item !== undefined &&
    (item.shouldShowImage !== undefined ? item.shouldShowImage : Boolean(item.iconUrl));
  const resolvedIcon = item?.iconUrl ? resolveOreUrl(item.iconUrl) : '';

  const showAmount =
    item !== undefined &&
    (item.shouldShowAmount !== undefined
      ? item.shouldShowAmount
      : item.amount !== undefined &&
        item.amount !== '' &&
        item.amount !== 1 &&
        item.amount !== '1');

  const showStatusBar = Boolean(item?.shouldShowStatusBar);
  const statusWidth =
    typeof item?.statusBarWidth === 'number'
      ? `${Math.min(100, Math.max(0, item.statusBarWidth))}%`
      : item?.statusBarWidth ?? '0%';

  return (
    <>
      {showImage && resolvedIcon ? (
        <div
          className="image"
          style={{ backgroundImage: `url("${resolvedIcon}")` }}
        />
      ) : null}
      {showAmount ? <div className="amount">{item?.amount}</div> : null}
      {showStatusBar ? (
        <div className="statusBar">
          <div
            className="statusBarProgress"
            style={{
              width: statusWidth,
              backgroundColor: item?.statusBarColor ?? '#55ff55',
            }}
          />
        </div>
      ) : null}
      <div className="touchSelection" />
    </>
  );
}

function getSlotStateClasses(item?: SolidSlotItem, extra?: {
  touchSelected?: boolean;
  disabled?: boolean;
  ghost?: boolean;
  selected?: boolean;
}): string[] {
  const classes: string[] = [];
  if (extra?.touchSelected ?? item?.isTouchSelected) classes.push('touchSelected');
  if (extra?.disabled ?? item?.isDisabled) classes.push('disabled');
  if (extra?.ghost ?? item?.isGhost) classes.push('ghost');
  if (extra?.selected ?? item?.isSelectedRecipeSlot) classes.push('selected');
  return classes;
}

/* ==================== 1. mc-container-slots ==================== */

const CONTAINER_SLOTS_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-container-slots'].css;

export interface McContainerSlotsProps {
  readonly container?: string;
  readonly items: readonly SolidSlotItem[];
  readonly columns?: number;
  readonly focusHidden?: boolean;
  readonly focusOffsetX?: number | string;
  readonly focusOffsetY?: number | string;
  readonly focusedIndex?: number | null;
  readonly onSlotClick?: (index: number, item: SolidSlotItem, el: HTMLElement) => void;
  readonly onSlotFocus?: (index: number | null, item: SolidSlotItem | null, el: HTMLElement | null) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-container-slots` (`gameplay-solid.js`, Shadow CSS module `56141`).
 * Renders a multi-column item slot grid (`--containerColumns`) with exact hover/focus/touch/disabled/ghost/selected states.
 */
export function McContainerSlots({
  container = '',
  items,
  columns = 9,
  focusHidden = false,
  focusOffsetX = 0,
  focusOffsetY = 0,
  focusedIndex: controlledFocusedIndex,
  onSlotClick,
  onSlotFocus,
  className,
  style,
  hostRef,
}: McContainerSlotsProps): React.ReactElement {
  const [hoveredIndex, setHoveredIndex] = useState<number | null>(null);
  const activeFocused =
    controlledFocusedIndex !== undefined ? controlledFocusedIndex : hoveredIndex;

  const hostStyle = useMemo(
    () =>
      ({
        '--containerColumns': String(columns),
        ...style,
      }) as React.CSSProperties,
    [columns, style],
  );

  return (
    <SolidShadowHost
      tag="mc-container-slots"
      shadowCss={CONTAINER_SLOTS_SHADOW_CSS}
      className={className}
      style={hostStyle}
      hostRef={hostRef}
      hostAttributes={{
        'data-container': container || undefined,
        'focus-hidden': focusHidden ? '' : undefined,
        'focus-offset-x': focusOffsetX,
        'focus-offset-y': focusOffsetY,
      }}
      shadowContent={items.map((item, idx) => {
        const isFocused = activeFocused === idx;
        const classes = ['containerItem', ...getSlotStateClasses(item)].join(' ');
        return (
          <div
            key={idx}
            className={classes}
            data-focused={isFocused ? '' : undefined}
            data-slot-index={idx}
            onMouseEnter={(e) => {
              setHoveredIndex(idx);
              onSlotFocus?.(idx, item, e.currentTarget);
            }}
            onMouseLeave={() => {
              setHoveredIndex((cur) => (cur === idx ? null : cur));
              onSlotFocus?.(null, null, null);
            }}
            onClick={(e) => onSlotClick?.(idx, item, e.currentTarget)}
          >
            <SolidSlotContent item={item} />
          </div>
        );
      })}
    />
  );
}

/* ==================== 2. mc-container ==================== */

export interface McContainerProps {
  readonly container?: string;
  readonly items: readonly SolidSlotItem[];
  readonly columns?: number;
  readonly visibleWidth?: string;
  readonly visibleHeight?: string;
  readonly contentHeight?: string;
  readonly thumbHeight?: string;
  readonly isScrollable?: boolean;
  readonly scrollbarMode?: SolidScrollbarMode;
  readonly focusedIndex?: number | null;
  readonly onSlotClick?: (index: number, item: SolidSlotItem, el: HTMLElement) => void;
  readonly onSlotFocus?: (index: number | null, item: SolidSlotItem | null, el: HTMLElement | null) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-container` (`gameplay-solid.js`, wraps `SolidScrollableGrid` + `McContainerSlots`).
 * Used by Chest, Barrel, Copper Chest, Ender Chest, and Shulker Box screens.
 */
export function McContainer({
  container = '',
  items,
  columns = 9,
  visibleWidth,
  visibleHeight,
  contentHeight,
  thumbHeight,
  isScrollable = false,
  scrollbarMode = 'auto',
  focusedIndex,
  onSlotClick,
  onSlotFocus,
  className,
  style,
}: McContainerProps): React.ReactElement {
  return React.createElement(
    'mc-container',
    {
      className,
      style: { display: 'flex', ...style },
      'data-container': container || undefined,
    },
    <SolidScrollableGrid
      visibleWidth={visibleWidth}
      visibleHeight={visibleHeight}
      contentHeight={contentHeight}
      thumbHeight={thumbHeight}
      isScrollable={isScrollable}
      scrollbarMode={scrollbarMode}
    >
      <McContainerSlots
        container={container}
        items={items}
        columns={columns}
        focusedIndex={focusedIndex}
        onSlotClick={onSlotClick}
        onSlotFocus={onSlotFocus}
      />
    </SolidScrollableGrid>,
  );
}

/* ==================== 3. mc-container-slot ==================== */

const CONTAINER_SLOT_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-container-slot'].css;

export interface McContainerSlotProps {
  readonly container?: string;
  readonly index?: number | string;
  readonly x?: number | string;
  readonly y?: number | string;
  readonly item?: SolidSlotItem;
  readonly focused?: boolean;
  readonly touchSelected?: boolean;
  readonly disabled?: boolean;
  readonly selected?: boolean;
  readonly ghost?: boolean;
  readonly bundleOpen?: boolean;
  /** When `true` (default), positions via `--containerSlotColumn` / `--containerSlotRow` inside `mc-container-fixed-grid`. Set `false` for inline flow. */
  readonly positioned?: boolean;
  readonly onClick?: (e: React.MouseEvent<HTMLElement>) => void;
  readonly onMouseEnter?: (e: React.MouseEvent<HTMLElement>) => void;
  readonly onMouseLeave?: (e: React.MouseEvent<HTMLElement>) => void;
  /** Light DOM children (e.g. `McContainerSlotIconDecoration`, `McContainerSlotProgressDecoration`) */
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-container-slot` (`gameplay-solid.js`, Shadow CSS modules `83984` + `56141`).
 * Supports fixed-grid coordinates `(x, y)`, light-DOM slotted decorations with `isolation: isolate`,
 * and all Bedrock slot visual states (`default`, `hovered/focused`, `selected`, `disabled`, `ghost`, `touchSelected`, `bundleOpen`).
 */
export function McContainerSlot({
  container = '',
  index = 0,
  x = 0,
  y = 0,
  item,
  focused: controlledFocused,
  touchSelected,
  disabled,
  selected,
  ghost,
  bundleOpen = false,
  positioned = true,
  onClick,
  onMouseEnter,
  onMouseLeave,
  children,
  className,
  style,
  hostRef,
}: McContainerSlotProps): React.ReactElement {
  const [hovered, setHovered] = useState(false);
  const isFocused = controlledFocused !== undefined ? controlledFocused : hovered;

  const stateClasses = getSlotStateClasses(item, {
    touchSelected,
    disabled,
    ghost,
    selected,
  });
  if (bundleOpen) stateClasses.push('bundleOpen');

  const mergedClass = [...stateClasses, className ?? ''].filter(Boolean).join(' ') || undefined;

  const hostStyle = useMemo(
    () =>
      ({
        '--containerSlotColumn': String(x),
        '--containerSlotRow': String(y),
        ...(positioned ? {} : { position: 'relative', left: 'auto', top: 'auto' }),
        ...style,
      }) as React.CSSProperties,
    [x, y, positioned, style],
  );

  return (
    <SolidShadowHost
      tag="mc-container-slot"
      shadowCss={CONTAINER_SLOT_SHADOW_CSS}
      className={mergedClass}
      style={hostStyle}
      hostRef={hostRef}
      hostAttributes={{
        'data-container': container || undefined,
        'data-slot-index': String(index),
        'data-focused': isFocused ? '' : undefined,
        'data-bundle-open': bundleOpen ? '' : undefined,
      }}
      onClick={onClick}
      onMouseEnter={(e) => {
        setHovered(true);
        onMouseEnter?.(e);
      }}
      onMouseLeave={(e) => {
        setHovered(false);
        onMouseLeave?.(e);
      }}
      shadowContent={
        <>
          <slot />
          <SolidSlotContent item={item} />
        </>
      }
    >
      {children}
    </SolidShadowHost>
  );
}

/* ==================== 4. mc-container-cursor ==================== */

const CONTAINER_CURSOR_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-container-cursor'].css;

export interface McContainerCursorProps {
  readonly item?: SolidSlotItem;
  readonly visible?: boolean;
  readonly x?: number;
  readonly y?: number;
  /** Tracks live pointer coordinates via `window` `mousemove` listener (default `false` unless explicitly enabled) */
  readonly followMouse?: boolean;
  /** Renders with `position: absolute` inside a preview container instead of `position: fixed` */
  readonly contained?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-container-cursor` (`gameplay-solid.js`, Shadow CSS module `56141`).
 * Floating held item centered on the cursor (`transform: translate3d(-50%, -50%, 0)`, `z-index: 1000`).
 */
export function McContainerCursor({
  item,
  visible = true,
  x,
  y,
  followMouse = false,
  contained = false,
  className,
  style,
}: McContainerCursorProps): React.ReactElement | null {
  const [pos, setPos] = useState<{ left: number; top: number }>({
    left: x ?? 0,
    top: y ?? 0,
  });

  useEffect(() => {
    if (!followMouse || typeof window === 'undefined') return;
    const onMove = (e: MouseEvent): void => {
      setPos({ left: e.clientX, top: e.clientY });
    };
    window.addEventListener('mousemove', onMove);
    return () => window.removeEventListener('mousemove', onMove);
  }, [followMouse]);

  if (!visible || !item) return null;

  const leftPx = followMouse ? pos.left : x;
  const topPx = followMouse ? pos.top : y;

  const hostStyle: React.CSSProperties = {
    ...(contained ? { position: 'absolute', zIndex: 20 } : {}),
    ...(leftPx !== undefined ? { left: `${leftPx}px` } : {}),
    ...(topPx !== undefined ? { top: `${topPx}px` } : {}),
    ...style,
  };

  return (
    <SolidShadowHost
      tag="mc-container-cursor"
      shadowCss={CONTAINER_CURSOR_SHADOW_CSS}
      className={className}
      style={hostStyle}
      shadowContent={<SolidSlotContent item={item} />}
    />
  );
}

/* ==================== 5. mc-container-fixed-grid ==================== */

const CONTAINER_FIXED_GRID_SHADOW_CSS =
  SOLID_SHADOW_STYLES_BY_TAG['mc-container-fixed-grid'].css;

export interface McContainerFixedGridProps {
  readonly rows?: number | string;
  readonly columns?: number | string;
  readonly focusOffsetX?: number | string;
  readonly focusOffsetY?: number | string;
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-container-fixed-grid` (`gameplay-solid.js`, Shadow CSS module `65145`).
 * Fixed coordinate block-actor slot container sized from `rows * --containerItemHeight` x `columns * --containerItemWidth`.
 */
export function McContainerFixedGrid({
  rows = 1,
  columns = 1,
  focusOffsetX = 0,
  focusOffsetY = 0,
  children,
  className,
  style,
  hostRef,
}: McContainerFixedGridProps): React.ReactElement {
  const hostStyle = useMemo(
    () =>
      ({
        '--containerFixedGridColumns': String(columns),
        '--containerFixedGridRows': String(rows),
        ...style,
      }) as React.CSSProperties,
    [columns, rows, style],
  );

  return (
    <SolidShadowHost
      tag="mc-container-fixed-grid"
      shadowCss={CONTAINER_FIXED_GRID_SHADOW_CSS}
      className={className}
      style={hostStyle}
      hostRef={hostRef}
      hostAttributes={{
        rows: String(rows),
        columns: String(columns),
        'focus-offset-x': focusOffsetX,
        'focus-offset-y': focusOffsetY,
      }}
      shadowContent={
        <div className="content">
          <slot />
        </div>
      }
    >
      {children}
    </SolidShadowHost>
  );
}

/* ==================== 6. mc-container-icon ==================== */

const CONTAINER_ICON_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-container-icon'].css;

const CONTAINER_ICON_CLASS_MAP: Readonly<Record<SolidContainerIconType, string>> = {
  arrow: 'arrow',
  plus: 'plus',
  'disabled-cross': 'disabledCross',
};

export interface McContainerIconProps {
  readonly type?: SolidContainerIconType;
  readonly x?: number | string;
  readonly y?: number | string;
  readonly visible?: boolean;
  /** When `true` (default), positions via `--containerSlotColumn` / `--containerSlotRow`. Set `false` for inline display. */
  readonly positioned?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-container-icon` (`gameplay-solid.js`, Shadow CSS modules `83984` + `33969`).
 * Renders `arrow`, `plus`, or `disabled-cross` (`--iconsArrow*`, `--iconsPlus*`, `--iconsDisabledCross*`).
 */
export function McContainerIcon({
  type = 'arrow',
  x = 0,
  y = 0,
  visible = true,
  positioned = true,
  className,
  style,
}: McContainerIconProps): React.ReactElement {
  const hostStyle = useMemo(
    () =>
      ({
        '--containerSlotColumn': String(x),
        '--containerSlotRow': String(y),
        ...(positioned ? {} : { position: 'relative', left: 'auto', top: 'auto', display: 'block' }),
        ...style,
      }) as React.CSSProperties,
    [x, y, positioned, style],
  );

  return (
    <SolidShadowHost
      tag="mc-container-icon"
      shadowCss={CONTAINER_ICON_SHADOW_CSS}
      className={className}
      style={hostStyle}
      shadowContent={visible ? <div className={CONTAINER_ICON_CLASS_MAP[type]} /> : null}
    />
  );
}

/* ==================== 7. mc-container-slot-icon-decoration ==================== */

const SLOT_ICON_DECORATION_SHADOW_CSS =
  SOLID_SHADOW_STYLES_BY_TAG['mc-container-slot-icon-decoration'].css;

export interface McContainerSlotIconDecorationProps {
  readonly variant?: SolidSlotIconDecorationVariant;
  readonly visible?: boolean;
  /** Optional custom icon URL override (`--slotIcon*` token fallback) */
  readonly customIconUrl?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-container-slot-icon-decoration` (`gameplay-solid.js`, Shadow CSS module `91963`).
 * Renders silhouette slot hint icons (`helmet`, `chestplate`, `leggings`, `boots`, `shield`, `banner`, `dye`, `pattern`).
 */
export function McContainerSlotIconDecoration({
  variant = 'helmet',
  visible = true,
  customIconUrl,
  className,
  style,
}: McContainerSlotIconDecorationProps): React.ReactElement {
  return (
    <SolidShadowHost
      tag="mc-container-slot-icon-decoration"
      shadowCss={SLOT_ICON_DECORATION_SHADOW_CSS}
      className={className}
      style={style}
      shadowContent={
        visible ? (
          <div
            className={`icon ${variant}`}
            style={
              customIconUrl
                ? { backgroundImage: `url("${resolveOreUrl(customIconUrl)}")` }
                : undefined
            }
          />
        ) : null
      }
    />
  );
}

/* ==================== 8. mc-container-slot-progress-decoration (Light DOM) ==================== */

const PROGRESS_VARIANT_CLASS: Readonly<Record<SolidSlotProgressVariant, string>> = {
  radial: 'b9515e74ac790573f3d1',
  'linear-decay': 'c37861172edd1f7a1392',
};

export interface McContainerSlotProgressDecorationProps {
  readonly variant?: SolidSlotProgressVariant;
  /**
   * Progress value: accepts normalized `0..1` (0%–100%) OR raw Bedrock ms `>1..99`.
   * Scrubs Bedrock's paused 99ms clip-path keyframe (`--progressRadialAnimation` / `--progressLinearAnimation`).
   */
  readonly progress?: number;
  readonly populated?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

function normalizeProgressToMs(progress: number): number {
  if (!Number.isFinite(progress) || progress <= 0) return 0;
  const rawMs = progress <= 1 ? progress * 99 : progress;
  // Clamp below 99ms so infinite 99ms animation never wraps back to 0% at full completion
  return Math.min(Math.max(rawMs, 0), 98.9);
}

/**
 * Bedrock 1.26.71 `mc-container-slot-progress-decoration` (`gameplay-solid.js`, Light DOM `shadow_dom: false`).
 * Renders furnace/smoker/blastFurnace radial smelt ring & linear-decay fuel flame bar,
 * responding to both desktop (`.gameplay`) and mobile pocket (`.gameplay .pocket` + `.largerTouchAreas`) keyframes.
 */
export function McContainerSlotProgressDecoration({
  variant = 'radial',
  progress = 0,
  populated = true,
  className,
  style,
}: McContainerSlotProgressDecorationProps): React.ReactElement {
  const fillRef = useRef<HTMLDivElement | null>(null);
  const timeMs = normalizeProgressToMs(progress);
  const isActive = timeMs > 0;

  useLayoutEffect(() => {
    const el = fillRef.current;
    if (!el || typeof el.getAnimations !== 'function') return;
    const anim = el.getAnimations().find((a) => 'animationName' in a);
    if (anim) {
      anim.currentTime = timeMs;
    }
  }, [timeMs, variant]);

  const wrapperClasses = [
    'eb942cb513691bdc700e',
    'b3a7ad43e46770123a59',
    PROGRESS_VARIANT_CLASS[variant],
    isActive ? 'f8dcf4eab9337e845559' : '',
    populated ? 'e83bcc3940594a099d01' : '',
    className ?? '',
  ]
    .filter(Boolean)
    .join(' ');

  return React.createElement(
    'mc-container-slot-progress-decoration',
    {
      style: { display: 'contents' },
    },
    <div className={wrapperClasses} style={style}>
      <div className="ec2b471911496f5c4bb0" />
      <div
        ref={fillRef}
        className="c55dd3a4041b2da211a8"
        style={{
          animationDelay: `${-timeMs}ms`,
        }}
      />
    </div>,
  );
}

/* ==================== 9. mc-virtual-container ==================== */

const VIRTUAL_CONTAINER_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-virtual-container'].css;

export interface McVirtualContainerProps {
  readonly container?: string;
  readonly items: readonly SolidSlotItem[];
  readonly columns?: number;
  /** Total logical slot count (defaults to `items.length`) */
  readonly slotCount?: number;
  readonly scrollViewTop?: number;
  readonly scrollViewHeight?: number;
  readonly overscanRows?: number;
  readonly focusOffsetX?: number | string;
  readonly focusOffsetY?: number | string;
  readonly focusedIndex?: number | null;
  readonly onVisibleRowsChange?: (rows: SolidVisibleRows) => void;
  readonly onSlotClick?: (index: number, item: SolidSlotItem, el: HTMLElement) => void;
  readonly onSlotFocus?: (index: number | null, item: SolidSlotItem | null, el: HTMLElement | null) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-virtual-container` (`gameplay-solid.js`, Shadow CSS modules `56141` + `47259`).
 * Virtualized recipe book slot grid using `.rowProbe` measurement, `--virtualContainerRows`,
 * and windowed cell positioning (`--containerSlotColumn` / `--containerSlotRow` + `.emptyCellDOMNode`).
 */
export function McVirtualContainer({
  container = '',
  items,
  columns = 9,
  slotCount: explicitSlotCount,
  scrollViewTop = 0,
  scrollViewHeight = 0,
  overscanRows = 1,
  focusOffsetX = 0,
  focusOffsetY = 0,
  focusedIndex: controlledFocusedIndex,
  onVisibleRowsChange,
  onSlotClick,
  onSlotFocus,
  className,
  style,
  hostRef,
}: McVirtualContainerProps): React.ReactElement {
  const rowProbeRef = useRef<HTMLDivElement | null>(null);
  const [rowHeightPx, setRowHeightPx] = useState<number>(38);
  const [hoveredIndex, setHoveredIndex] = useState<number | null>(null);
  const lastReportRef = useRef<SolidVisibleRows | null>(null);
  const rowsCallbackRef = useRef(onVisibleRowsChange);
  rowsCallbackRef.current = onVisibleRowsChange;

  const safeCols = Math.max(1, Math.floor(columns));
  const totalSlots = explicitSlotCount ?? items.length;
  const totalRows = Math.ceil(totalSlots / safeCols);

  useEffect(() => {
    const probe = rowProbeRef.current;
    if (!probe) return;
    const measure = (): void => {
      const h = probe.offsetHeight;
      if (h > 0) setRowHeightPx(h);
    };
    const ro = new ResizeObserver(measure);
    ro.observe(probe);
    measure();
    return () => ro.disconnect();
  }, []);

  const firstRow =
    scrollViewHeight > 0 && rowHeightPx > 0
      ? Math.max(0, Math.floor(scrollViewTop / rowHeightPx))
      : 0;
  const visibleRowCount =
    scrollViewHeight > 0 && rowHeightPx > 0
      ? Math.ceil(scrollViewHeight / rowHeightPx) + 1
      : Math.max(totalRows, 1);

  useEffect(() => {
    if (scrollViewHeight <= 0 || rowHeightPx <= 0) return;
    const next: SolidVisibleRows = {
      columns: safeCols,
      firstRow,
      rowCount: visibleRowCount,
    };
    const prev = lastReportRef.current;
    if (
      prev &&
      prev.columns === next.columns &&
      prev.firstRow === next.firstRow &&
      prev.rowCount === next.rowCount
    ) {
      return;
    }
    lastReportRef.current = next;
    rowsCallbackRef.current?.(next);
  }, [safeCols, firstRow, visibleRowCount, scrollViewHeight, rowHeightPx]);

  const startRow = Math.max(0, firstRow - overscanRows);
  const endRow = Math.min(totalRows, firstRow + visibleRowCount + overscanRows);
  const renderedIndices = useMemo(() => {
    const indices: number[] = [];
    for (let r = startRow; r < endRow; r++) {
      for (let c = 0; c < safeCols; c++) {
        indices.push(r * safeCols + c);
      }
    }
    return indices;
  }, [startRow, endRow, safeCols]);

  const activeFocused =
    controlledFocusedIndex !== undefined ? controlledFocusedIndex : hoveredIndex;

  const hostStyle = useMemo(
    () =>
      ({
        '--containerColumns': String(safeCols),
        '--virtualContainerRows': String(totalRows),
        ...style,
      }) as React.CSSProperties,
    [safeCols, totalRows, style],
  );

  const handleMouseEnter = useCallback(
    (idx: number, item: SolidSlotItem, el: HTMLElement) => {
      setHoveredIndex(idx);
      onSlotFocus?.(idx, item, el);
    },
    [onSlotFocus],
  );

  const handleMouseLeave = useCallback(
    (idx: number) => {
      setHoveredIndex((cur) => (cur === idx ? null : cur));
      onSlotFocus?.(null, null, null);
    },
    [onSlotFocus],
  );

  return (
    <SolidShadowHost
      tag="mc-virtual-container"
      shadowCss={VIRTUAL_CONTAINER_SHADOW_CSS}
      className={className}
      style={hostStyle}
      hostRef={hostRef}
      hostAttributes={{
        'data-container': container || undefined,
        'focus-offset-x': focusOffsetX,
        'focus-offset-y': focusOffsetY,
      }}
      shadowContent={
        <>
          <div ref={rowProbeRef} className="rowProbe" />
          {renderedIndices.map((slotIndex) => {
            const row = Math.floor(slotIndex / safeCols);
            const col = slotIndex % safeCols;
            const isEmpty = slotIndex >= totalSlots;
            const item = items[slotIndex] ?? {};
            const classes = [
              'containerItem',
              isEmpty ? 'emptyCellDOMNode' : '',
              ...getSlotStateClasses(item),
            ]
              .filter(Boolean)
              .join(' ');
            const cellStyle = {
              '--containerSlotColumn': String(col),
              '--containerSlotRow': String(row),
            } as React.CSSProperties;

            return (
              <div
                key={slotIndex}
                className={classes}
                style={cellStyle}
                data-focused={!isEmpty && activeFocused === slotIndex ? '' : undefined}
                data-virtual-slot-index={slotIndex}
                onMouseEnter={
                  isEmpty
                    ? undefined
                    : (e) => handleMouseEnter(slotIndex, item, e.currentTarget)
                }
                onMouseLeave={isEmpty ? undefined : () => handleMouseLeave(slotIndex)}
                onClick={
                  isEmpty
                    ? undefined
                    : (e) => onSlotClick?.(slotIndex, item, e.currentTarget)
                }
              >
                {!isEmpty ? <SolidSlotContent item={item} /> : null}
              </div>
            );
          })}
        </>
      }
    />
  );
}
