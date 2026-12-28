import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react';
import { InputMethod } from '../../core/input';
import { resolveOreUrl } from '../../core/assets';
import type { SemanticRole, SemanticRoleOrInherit } from '../../core/theme';
import type { MenusIconName } from '../../generated/icons_menus';
import { LoadingSpinner, PlayerCountBadge, ProgressBar, Tag } from './feedback';
import {
  OreActionButton,
  OreMaskIcon,
  normalizeRole,
  useRolePalette,
  useSafeInput,
  useSafeSound,
  type InputModeLike,
} from './helpers';
import { Pagination } from './navigation';

/* ==========================================================================
 * 1. Scrollbar (MouseScrollbar + TouchScrollbar + AdaptiveScrollbar)
 * ========================================================================== */

export interface ScrollbarCommonProps {
  readonly scrollingContainerRef: React.RefObject<HTMLElement | null>;
  readonly horizontal?: boolean;
  readonly floating?: boolean;
  readonly alwaysVisible?: boolean;
  readonly darkTheme?: boolean;
  readonly minimalTheme?: boolean;
  readonly nineSlice?: boolean;
  readonly backgroundRole?: SemanticRole;
  readonly disableReflections?: boolean;
  readonly handlerBackgroundColor?: string;
  readonly scrollViewSafeZoneBottom?: number;
  readonly onScroll?: () => void;
  readonly forcedState?: 'visible' | 'hovered' | 'dragging' | 'hidden';
  readonly className?: string;
}

interface ScrollMetrics {
  readonly hasOverflow: boolean;
  readonly thumbRatio: number;
  readonly scrollRatio: number;
}

function useScrollMetrics(
  containerRef: React.RefObject<HTMLElement | null>,
  horizontal: boolean,
  onScrollCb?: () => void,
): { readonly metrics: ScrollMetrics; readonly isScrolling: boolean } {
  const [metrics, setMetrics] = useState<ScrollMetrics>({
    hasOverflow: false,
    thumbRatio: 0.35,
    scrollRatio: 0,
  });
  const [isScrolling, setIsScrolling] = useState(false);
  const fadeTimerRef = useRef<number | undefined>(undefined);

  const measure = useCallback(() => {
    const el = containerRef.current;
    if (!el) return;
    const viewport = horizontal ? el.clientWidth : el.clientHeight;
    const total = horizontal ? el.scrollWidth : el.scrollHeight;
    const offset = horizontal ? el.scrollLeft : el.scrollTop;
    const maxScroll = Math.max(0, total - viewport);
    const hasOverflow = maxScroll > 1;
    const thumbRatio = total > 0 ? Math.max(0.14, Math.min(1, viewport / total)) : 1;
    const scrollRatio = maxScroll > 0 ? Math.max(0, Math.min(1, offset / maxScroll)) : 0;

    setMetrics((prev) => {
      if (
        prev.hasOverflow === hasOverflow &&
        Math.abs(prev.thumbRatio - thumbRatio) < 0.002 &&
        Math.abs(prev.scrollRatio - scrollRatio) < 0.002
      ) {
        return prev;
      }
      return { hasOverflow, thumbRatio, scrollRatio };
    });
  }, [containerRef, horizontal]);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    measure();

    const handleScroll = (): void => {
      measure();
      onScrollCb?.();
      setIsScrolling(true);
      if (fadeTimerRef.current !== undefined) window.clearTimeout(fadeTimerRef.current);
      fadeTimerRef.current = window.setTimeout(() => setIsScrolling(false), 750);
    };

    el.addEventListener('scroll', handleScroll, { passive: true });
    let ro: ResizeObserver | null = null;
    if (typeof ResizeObserver !== 'undefined') {
      ro = new ResizeObserver(measure);
      ro.observe(el);
      if (el.firstElementChild) ro.observe(el.firstElementChild);
    }

    return () => {
      el.removeEventListener('scroll', handleScroll);
      ro?.disconnect();
      if (fadeTimerRef.current !== undefined) window.clearTimeout(fadeTimerRef.current);
    };
  }, [containerRef, measure, onScrollCb]);

  return { metrics, isScrolling };
}

/**
 * MouseScrollbar (official index.js `qp`):
 * Always-visible track + draggable 9-slice/bevel thumb handle for PC Mouse/Keyboard/Gamepad.
 */
export function MouseScrollbar({
  scrollingContainerRef,
  horizontal = false,
  floating = false,
  alwaysVisible = false,
  darkTheme = false,
  minimalTheme = false,
  nineSlice = false,
  backgroundRole = 'neutral60',
  disableReflections = false,
  handlerBackgroundColor,
  scrollViewSafeZoneBottom = 0,
  onScroll,
  forcedState,
  className,
}: ScrollbarCommonProps): React.ReactElement {
  const railRef = useRef<HTMLDivElement>(null);
  const { metrics } = useScrollMetrics(scrollingContainerRef, horizontal, onScroll);
  const palette = useRolePalette(backgroundRole);
  const [dragging, setDragging] = useState(false);

  const visible =
    forcedState === 'hidden'
      ? false
      : forcedState !== undefined || alwaysVisible || metrics.hasOverflow;

  const isDragging = dragging || forcedState === 'dragging';
  const isHovered = forcedState === 'hovered';

  const thumbPct = Math.max(15, Math.min(100, metrics.thumbRatio * 100));
  const offsetPct = metrics.scrollRatio * (100 - thumbPct);

  const suppressTrackClickUntilRef = useRef(0);

  const handleTrackClick = (e: React.MouseEvent<HTMLDivElement>): void => {
    if (Date.now() < suppressTrackClickUntilRef.current) return;
    const el = scrollingContainerRef.current;
    const rail = railRef.current;
    if (!el || !rail) return;
    if ((e.target as HTMLElement).dataset.scrollbarThumb === 'true') return;
    const rect = rail.getBoundingClientRect();
    const ratio = horizontal
      ? (e.clientX - rect.left) / Math.max(1, rect.width)
      : (e.clientY - rect.top) / Math.max(1, rect.height);
    const maxScroll = horizontal
      ? el.scrollWidth - el.clientWidth
      : el.scrollHeight - el.clientHeight;
    if (horizontal) el.scrollLeft = ratio * maxScroll;
    else el.scrollTop = ratio * maxScroll;
  };

  const handleThumbMouseDown = (e: React.MouseEvent<HTMLDivElement>): void => {
    e.preventDefault();
    e.stopPropagation();
    const el = scrollingContainerRef.current;
    const rail = railRef.current;
    if (!el || !rail) return;

    setDragging(true);
    let moved = false;
    const startClient = horizontal ? e.clientX : e.clientY;
    const startScroll = horizontal ? el.scrollLeft : el.scrollTop;
    const railSize = Math.max(1, horizontal ? rail.clientWidth : rail.clientHeight);
    const thumbSize = railSize * (thumbPct / 100);
    const travelPx = Math.max(1, railSize - thumbSize);
    const maxScroll = Math.max(
      1,
      horizontal ? el.scrollWidth - el.clientWidth : el.scrollHeight - el.clientHeight,
    );

    const onUp = (): void => {
      setDragging(false);
      if (moved) suppressTrackClickUntilRef.current = Date.now() + 250;
      window.removeEventListener('mousemove', onMove, true);
      window.removeEventListener('mouseup', onUp, true);
      window.removeEventListener('blur', onUp);
    };

    const onMove = (ev: MouseEvent): void => {
      if (ev.buttons === 0) {
        onUp();
        return;
      }
      moved = true;
      const delta = (horizontal ? ev.clientX : ev.clientY) - startClient;
      const next = Math.max(0, Math.min(maxScroll, startScroll + (delta / travelPx) * maxScroll));
      if (horizontal) el.scrollLeft = next;
      else el.scrollTop = next;
    };

    window.addEventListener('mousemove', onMove, true);
    window.addEventListener('mouseup', onUp, true);
    window.addEventListener('blur', onUp);
  };

  return (
    <div
      data-testid="mouse-scrollbar"
      onClick={handleTrackClick}
      className={[
        'ore-mc-scrollbar-mouse',
        horizontal ? 'is-horizontal' : 'is-vertical',
        floating ? 'is-floating' : '',
        darkTheme ? 'is-dark' : '',
        minimalTheme ? 'is-minimal' : '',
        nineSlice ? 'is-nineslice' : '',
        !visible ? 'is-hidden' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        paddingBottom: scrollViewSafeZoneBottom > 0 ? `${scrollViewSafeZoneBottom}px` : undefined,
      }}
    >
      <div
        className="ore-mc-scrollbar-mouse-track"
        style={!darkTheme && !minimalTheme && !nineSlice ? { backgroundColor: palette.bg } : undefined}
      />
      <div ref={railRef} className="ore-mc-scrollbar-mouse-rail">
        <div
          data-scrollbar-thumb="true"
          onMouseDown={handleThumbMouseDown}
          className={[
            'ore-mc-scrollbar-mouse-thumb',
            isHovered ? 'is-hovered' : '',
            isDragging ? 'is-dragging' : '',
          ]
            .filter(Boolean)
            .join(' ')}
          style={
            horizontal
              ? {
                  width: `${thumbPct}%`,
                  left: `${offsetPct}%`,
                  backgroundColor: !nineSlice ? handlerBackgroundColor : undefined,
                }
              : {
                  height: `${thumbPct}%`,
                  top: `${offsetPct}%`,
                  backgroundColor: !nineSlice ? handlerBackgroundColor : undefined,
                }
          }
        >
          {!disableReflections && !nineSlice && (
            <>
              <div className="ore-mc-scrollbar-mouse-reflection" />
              <div className="ore-mc-scrollbar-mouse-bevel" />
            </>
          )}
        </div>
      </div>
    </div>
  );
}

/**
 * TouchScrollbar (official index.js `nf`):
 * Slim 0.8rem translucent overlay bar auto-fading over 2s for Mobile Touch.
 */
export function TouchScrollbar({
  scrollingContainerRef,
  horizontal = false,
  alwaysVisible = false,
  onScroll,
  forcedState,
  className,
}: ScrollbarCommonProps): React.ReactElement {
  const { metrics, isScrolling } = useScrollMetrics(scrollingContainerRef, horizontal, onScroll);

  const showPill =
    forcedState === 'hidden'
      ? false
      : forcedState === 'visible' ||
        forcedState === 'hovered' ||
        forcedState === 'dragging' ||
        (metrics.hasOverflow && (isScrolling || alwaysVisible));

  const thumbPct = Math.max(15, Math.min(100, metrics.thumbRatio * 100));
  const offsetPct = metrics.scrollRatio * (100 - thumbPct);

  return (
    <div
      data-testid="touch-scrollbar"
      className={[
        'ore-mc-scrollbar-touch',
        horizontal ? 'is-horizontal' : 'is-vertical',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      aria-hidden="true"
    >
      <div
        className={[
          'ore-mc-scrollbar-touch-pill',
          showPill ? 'is-visible' : 'is-fading',
        ].join(' ')}
        style={
          horizontal
            ? { width: `${thumbPct}%`, left: `${offsetPct}%` }
            : { height: `${thumbPct}%`, top: `${offsetPct}%` }
        }
      />
    </div>
  );
}

export interface AdaptiveScrollbarProps extends ScrollbarCommonProps {
  readonly inputMode?: InputModeLike;
}

/**
 * AdaptiveScrollbar (official index.js `rf`):
 * Automatically switches between MouseScrollbar (PC Mouse/Keyboard/Gamepad)
 * and TouchScrollbar (Mobile Touch) based on `inputMode` / `useInput()`.
 */
export function AdaptiveScrollbar({
  inputMode,
  ...props
}: AdaptiveScrollbarProps): React.ReactElement {
  const { inputMethod } = useSafeInput(inputMode);
  if (inputMethod === InputMethod.Touch) {
    return <TouchScrollbar {...props} />;
  }
  return <MouseScrollbar {...props} />;
}

export const Scrollbar = Object.assign(AdaptiveScrollbar, {
  Mouse: MouseScrollbar,
  Touch: TouchScrollbar,
  Adaptive: AdaptiveScrollbar,
});

/* ==========================================================================
 * 2. ScrollView (+ SafeZoneProvider, SiblingState, useHasScrollbar)
 * ========================================================================== */

interface ScrollViewContextValue {
  readonly hasScrollbar: boolean;
  readonly safeZoneBottom: number;
}

const ScrollViewContext = createContext<ScrollViewContextValue>({
  hasScrollbar: false,
  safeZoneBottom: 0,
});

function useHasScrollbar(): boolean {
  return useContext(ScrollViewContext).hasScrollbar;
}

function ScrollViewSafeZoneProvider({
  safeZoneBottom = 0,
  children,
}: {
  readonly safeZoneBottom?: number;
  readonly children: React.ReactNode;
}): React.ReactElement {
  const parent = useContext(ScrollViewContext);
  return (
    <ScrollViewContext.Provider value={{ ...parent, safeZoneBottom }}>
      {children}
    </ScrollViewContext.Provider>
  );
}

function ScrollViewSiblingState({
  children,
}: {
  readonly children: (hasScrollbar: boolean) => React.ReactNode;
}): React.ReactElement {
  const { hasScrollbar } = useContext(ScrollViewContext);
  return <>{children(hasScrollbar)}</>;
}

export interface ScrollViewProps {
  readonly children: React.ReactNode;
  readonly horizontal?: boolean;
  readonly floatingScrollbar?: boolean;
  readonly alwaysShowScrollbar?: boolean;
  readonly nineSliceScrollbar?: boolean;
  readonly darkScrollbar?: boolean;
  readonly scrollbarBackgroundRole?: SemanticRole;
  readonly showBorder?: boolean;
  readonly loading?: boolean;
  readonly hidden?: boolean;
  readonly emptyFocusable?: boolean;
  readonly narrationText?: string;
  readonly inputMode?: InputModeLike;
  readonly scrollViewRef?: React.RefObject<HTMLDivElement | null>;
  readonly onScroll?: () => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

function ScrollViewBase({
  children,
  horizontal = false,
  floatingScrollbar = false,
  alwaysShowScrollbar = false,
  nineSliceScrollbar = false,
  darkScrollbar = false,
  scrollbarBackgroundRole = 'neutral60',
  showBorder = false,
  loading = false,
  hidden = false,
  emptyFocusable = false,
  narrationText,
  inputMode,
  scrollViewRef,
  onScroll,
  className,
  style,
}: ScrollViewProps): React.ReactElement {
  const internalRef = useRef<HTMLDivElement | null>(null);
  const viewportRef = scrollViewRef ?? internalRef;
  const { metrics } = useScrollMetrics(viewportRef, horizontal, onScroll);
  const parentCtx = useContext(ScrollViewContext);

  const ctxVal = useMemo<ScrollViewContextValue>(
    () => ({ hasScrollbar: metrics.hasOverflow, safeZoneBottom: parentCtx.safeZoneBottom }),
    [metrics.hasOverflow, parentCtx.safeZoneBottom],
  );

  return (
    <ScrollViewContext.Provider value={ctxVal}>
      <div
        data-testid="scroll-view"
        aria-label={narrationText}
        className={[
          'ore-mc-base ore-mc-scrollview',
          horizontal ? 'is-horizontal' : 'is-vertical',
          showBorder ? 'has-border' : '',
          hidden ? 'is-hidden' : '',
          className,
        ]
          .filter(Boolean)
          .join(' ')}
        style={style}
      >
        <div
          ref={viewportRef as React.RefObject<HTMLDivElement>}
          className="ore-mc-scrollview-viewport"
          tabIndex={emptyFocusable ? 0 : undefined}
          data-testid={emptyFocusable ? 'empty-focusable' : undefined}
        >
          {children}
        </div>
        <AdaptiveScrollbar
          scrollingContainerRef={viewportRef}
          horizontal={horizontal}
          floating={floatingScrollbar}
          alwaysVisible={alwaysShowScrollbar}
          nineSlice={nineSliceScrollbar}
          darkTheme={darkScrollbar}
          backgroundRole={scrollbarBackgroundRole}
          scrollViewSafeZoneBottom={parentCtx.safeZoneBottom}
          onScroll={onScroll}
          inputMode={inputMode}
        />
        {loading && (
          <div className="ore-mc-scrollview-loading">
            <LoadingSpinner sizeRem={2.4} />
          </div>
        )}
      </div>
    </ScrollViewContext.Provider>
  );
}

export const ScrollView = Object.assign(ScrollViewBase, {
  SafeZoneProvider: ScrollViewSafeZoneProvider,
  SiblingState: ScrollViewSiblingState,
  useHasScrollbar,
});

/* ==========================================================================
 * 3. ScrollableList & GridList (ScrollableListAndGridList)
 * ========================================================================== */

export interface ScrollableListProps<T> {
  readonly data: readonly T[];
  readonly renderItem: (item: T, index: number) => React.ReactNode;
  readonly horizontal?: boolean;
  readonly header?: React.ReactNode;
  readonly footer?: React.ReactNode;
  readonly emptyMessage?: React.ReactNode;
  readonly itemSeparator?: React.ReactNode;
  readonly loading?: boolean;
  readonly inputMode?: InputModeLike;
  readonly style?: React.CSSProperties;
  readonly className?: string;
}

export function ScrollableList<T>({
  data,
  renderItem,
  horizontal = false,
  header,
  footer,
  emptyMessage,
  itemSeparator,
  loading = false,
  inputMode,
  style,
  className,
}: ScrollableListProps<T>): React.ReactElement {
  return (
    <ScrollView
      horizontal={horizontal}
      loading={loading}
      inputMode={inputMode}
      style={style}
      className={className}
    >
      <div
        style={{
          display: 'flex',
          flexDirection: horizontal ? 'row' : 'column',
          width: horizontal ? 'max-content' : '100%',
          padding: '0.6rem',
          gap: itemSeparator ? 0 : '0.6rem',
        }}
      >
        {header}
        {data.length === 0 && !loading
          ? emptyMessage
          : data.map((item, idx) => (
              <React.Fragment key={idx}>
                {renderItem(item, idx)}
                {itemSeparator && idx < data.length - 1 ? itemSeparator : null}
              </React.Fragment>
            ))}
        {footer}
      </div>
    </ScrollView>
  );
}

export interface GridListProps<T> {
  readonly data: readonly T[];
  readonly renderItem: (
    item: T,
    index: number,
    coords: { readonly row: number; readonly col: number },
  ) => React.ReactNode;
  readonly columns: number;
  readonly header?: React.ReactNode;
  readonly footer?: React.ReactNode;
  readonly emptyMessage?: React.ReactNode;
  readonly gapRem?: number;
  readonly loading?: boolean;
  readonly inputMode?: InputModeLike;
  readonly style?: React.CSSProperties;
}

export function GridList<T>({
  data,
  renderItem,
  columns,
  header,
  footer,
  emptyMessage,
  gapRem = 0.8,
  loading = false,
  inputMode,
  style,
}: GridListProps<T>): React.ReactElement {
  const safeCols = Math.max(1, columns);
  const rows: T[][] = [];
  for (let i = 0; i < data.length; i += safeCols) {
    rows.push(data.slice(i, i + safeCols));
  }

  return (
    <ScrollView loading={loading} inputMode={inputMode} style={style}>
      <div style={{ display: 'flex', flexDirection: 'column', width: '100%', padding: '0.6rem', gap: `${gapRem}rem` }}>
        {header}
        {data.length === 0 && !loading
          ? emptyMessage
          : rows.map((rowItems, rIdx) => (
              <div
                key={rIdx}
                style={{
                  display: 'flex',
                  flexDirection: 'row',
                  width: '100%',
                  gap: `${gapRem}rem`,
                }}
              >
                {rowItems.map((item, cIdx) => (
                  <div key={cIdx} style={{ flex: 1, minWidth: 0 }}>
                    {renderItem(item, rIdx * safeCols + cIdx, { row: rIdx, col: cIdx })}
                  </div>
                ))}
                {rowItems.length < safeCols &&
                  Array.from({ length: safeCols - rowItems.length }).map((_, padIdx) => (
                    <div key={`pad-${padIdx}`} style={{ flex: 1, minWidth: 0 }} />
                  ))}
              </div>
            ))}
        {footer}
      </div>
    </ScrollView>
  );
}

export const ScrollableListAndGridList = {
  ScrollableList,
  GridList,
};

/* ==========================================================================
 * 4. SectionList (SectionList, VirtualizedSectionList, SectionListHeader)
 * ========================================================================== */

export interface SectionListGroup<T> {
  readonly id: string;
  readonly title: string;
  readonly items: readonly T[];
  readonly role?: SemanticRole;
}

export function SectionListHeader({
  label,
  role = 'neutral80',
  collectionId,
}: {
  readonly label: React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly collectionId?: string;
}): React.ReactElement {
  const palette = useRolePalette(normalizeRole(role, 'neutral80'), collectionId);
  return (
    <div
      className="ore-mc-base ore-mc-sectionlist-header"
      style={{
        backgroundColor: palette.bg,
        borderColor: palette.border,
        color: palette.textDimmer,
      }}
    >
      {label}
    </div>
  );
}

export interface SectionListProps<T> {
  readonly data: readonly SectionListGroup<T>[];
  readonly renderItem: (item: T, index: number, section: SectionListGroup<T>) => React.ReactNode;
  readonly renderSectionHeader?: (section: SectionListGroup<T>) => React.ReactNode;
  readonly header?: React.ReactNode;
  readonly footer?: React.ReactNode;
  readonly emptyMessage?: React.ReactNode;
  readonly loading?: boolean;
  readonly inputMode?: InputModeLike;
  readonly style?: React.CSSProperties;
}

export function SectionList<T>({
  data,
  renderItem,
  renderSectionHeader,
  header,
  footer,
  emptyMessage,
  loading = false,
  inputMode,
  style,
}: SectionListProps<T>): React.ReactElement {
  const isEmpty = data.every((sec) => sec.items.length === 0);

  return (
    <ScrollView loading={loading} inputMode={inputMode} style={style}>
      <div style={{ display: 'flex', flexDirection: 'column', width: '100%', padding: '0.6rem', gap: '0.8rem' }}>
        {header}
        {isEmpty && !loading
          ? emptyMessage
          : data.map((section) => (
              <div key={section.id} style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                {renderSectionHeader ? (
                  renderSectionHeader(section)
                ) : (
                  <SectionListHeader label={section.title} role={section.role} />
                )}
                {section.items.map((item, idx) => (
                  <React.Fragment key={`${section.id}-${idx}`}>
                    {renderItem(item, idx, section)}
                  </React.Fragment>
                ))}
              </div>
            ))}
        {footer}
      </div>
    </ScrollView>
  );
}

export const VirtualizedSectionList = SectionList;

/* ==========================================================================
 * 5. VirtualList (Windowed Virtual Viewport, data-testid="glv-container")
 * ========================================================================== */

export interface VirtualListProps<T> {
  readonly data: readonly T[];
  readonly renderItem: (item: T, index: number) => React.ReactNode;
  readonly height: number;
  readonly itemHeightPx?: number;
  readonly overscan?: number;
  readonly renderFromBottom?: boolean;
  readonly loading?: boolean;
  readonly inputMode?: InputModeLike;
}

export function VirtualList<T>({
  data,
  renderItem,
  height,
  itemHeightPx = 44,
  overscan = 3,
  renderFromBottom = false,
  loading = false,
  inputMode,
}: VirtualListProps<T>): React.ReactElement {
  const viewportRef = useRef<HTMLDivElement | null>(null);
  const [scrollTop, setScrollTop] = useState(0);

  const orderedData = useMemo(
    () => (renderFromBottom ? [...data].reverse() : data),
    [data, renderFromBottom],
  );
  const totalHeight = orderedData.length * itemHeightPx;

  useEffect(() => {
    if (renderFromBottom && viewportRef.current) {
      viewportRef.current.scrollTop = Math.max(0, totalHeight - height);
      setScrollTop(viewportRef.current.scrollTop);
    }
  }, [renderFromBottom, totalHeight, height]);

  const handleScroll = useCallback(() => {
    if (viewportRef.current) {
      setScrollTop(viewportRef.current.scrollTop);
    }
  }, []);

  const startIdx = Math.max(0, Math.floor(scrollTop / itemHeightPx) - overscan);
  const visibleCount = Math.ceil(height / itemHeightPx) + overscan * 2;
  const endIdx = Math.min(orderedData.length, startIdx + visibleCount);

  return (
    <ScrollView
      scrollViewRef={viewportRef}
      onScroll={handleScroll}
      loading={loading}
      inputMode={inputMode}
      style={{ height: `${height}px` }}
    >
      <div
        data-testid="glv-container"
        style={{ position: 'relative', width: '100%', height: `${totalHeight}px` }}
      >
        {orderedData.slice(startIdx, endIdx).map((item, offset) => {
          const idx = startIdx + offset;
          return (
            <div
              key={idx}
              style={{
                position: 'absolute',
                top: `${idx * itemHeightPx}px`,
                left: 0,
                right: 0,
                height: `${itemHeightPx}px`,
                padding: '0.2rem 0.4rem',
              }}
            >
              {renderItem(item, idx)}
            </div>
          );
        })}
      </div>
    </ScrollView>
  );
}

/* ==========================================================================
 * 6. VirtualGridList (Multi-Column Windowed Virtual Grid)
 * ========================================================================== */

export interface VirtualGridListProps<T> {
  readonly data: readonly T[];
  readonly renderItem: (item: T, index: number) => React.ReactNode;
  readonly isGrid?: boolean;
  readonly gridColumns?: number;
  readonly gridCellHeightPx?: number;
  readonly height?: number;
  readonly overscanRows?: number;
  readonly loading?: boolean;
  readonly scrollbarBackgroundRole?: SemanticRole;
  readonly inputMode?: InputModeLike;
}

export function VirtualGridList<T>({
  data,
  renderItem,
  isGrid = true,
  gridColumns = 3,
  gridCellHeightPx = 76,
  height = 220,
  overscanRows = 2,
  loading = false,
  scrollbarBackgroundRole = 'neutral60',
  inputMode,
}: VirtualGridListProps<T>): React.ReactElement {
  const viewportRef = useRef<HTMLDivElement | null>(null);
  const [scrollTop, setScrollTop] = useState(0);
  const cols = isGrid ? Math.max(1, gridColumns) : 1;
  const rowCount = Math.ceil(data.length / cols);
  const totalHeight = rowCount * gridCellHeightPx;

  const handleScroll = useCallback(() => {
    if (viewportRef.current) setScrollTop(viewportRef.current.scrollTop);
  }, []);

  const startRow = Math.max(0, Math.floor(scrollTop / gridCellHeightPx) - overscanRows);
  const endRow = Math.min(rowCount, startRow + Math.ceil(height / gridCellHeightPx) + overscanRows * 2);

  const visibleRows: number[] = [];
  for (let r = startRow; r < endRow; r++) visibleRows.push(r);

  return (
    <ScrollView
      scrollViewRef={viewportRef}
      onScroll={handleScroll}
      loading={loading}
      scrollbarBackgroundRole={scrollbarBackgroundRole}
      inputMode={inputMode}
      style={{ height: `${height}px` }}
    >
      <div
        data-testid="glv-container"
        style={{ position: 'relative', width: '100%', height: `${totalHeight}px` }}
      >
        {visibleRows.map((rowIdx) => {
          const start = rowIdx * cols;
          const slice = data.slice(start, start + cols);
          return (
            <div
              key={rowIdx}
              style={{
                position: 'absolute',
                top: `${rowIdx * gridCellHeightPx}px`,
                left: 0,
                right: 0,
                height: `${gridCellHeightPx}px`,
                display: 'flex',
                flexDirection: 'row',
                gap: '0.6rem',
                padding: '0.3rem 0.4rem',
              }}
            >
              {slice.map((item, cIdx) => (
                <div key={start + cIdx} style={{ flex: 1, minWidth: 0, height: '100%' }}>
                  {renderItem(item, start + cIdx)}
                </div>
              ))}
              {slice.length < cols &&
                Array.from({ length: cols - slice.length }).map((_, pad) => (
                  <div key={`pad-${pad}`} style={{ flex: 1, minWidth: 0 }} />
                ))}
            </div>
          );
        })}
      </div>
    </ScrollView>
  );
}

/* ==========================================================================
 * 7. ListItem (9-slice --listItem* all 112 tokens)
 * ========================================================================== */

export type ListItemVisualState =
  | 'default'
  | 'hovered'
  | 'focused'
  | 'pressed'
  | 'pressed_focused'
  | 'disabled'
  | 'disabled_focused';

export interface ListItemProps {
  readonly children: React.ReactNode;
  readonly tall?: boolean;
  readonly small?: boolean;
  readonly baseFocused?: boolean;
  readonly className?: string;
  readonly testId?: string;
}

export interface ListItemActionProps {
  readonly children: React.ReactNode;
  readonly onClick?: () => void;
  readonly disabled?: boolean;
  readonly forcedState?: ListItemVisualState;
  readonly className?: string;
}

function ListItemAction({
  children,
  onClick,
  disabled = false,
  forcedState,
  className,
}: ListItemActionProps): React.ReactElement {
  const { play } = useSafeSound();
  const effDisabled = disabled || forcedState === 'disabled' || forcedState === 'disabled_focused';
  const isHovered = forcedState === 'hovered';
  const isPressed = forcedState === 'pressed' || forcedState === 'pressed_focused';
  const isFocused =
    forcedState === 'focused' ||
    forcedState === 'pressed_focused' ||
    forcedState === 'disabled_focused';

  return (
    <button
      type="button"
      disabled={effDisabled}
      onClick={() => {
        if (effDisabled) {
          play('ui.reject');
          return;
        }
        play('random.click');
        onClick?.();
      }}
      className={[
        'ore-mc-listitem-action',
        isHovered ? 'is-hovered' : '',
        isPressed ? 'is-pressed' : '',
        isFocused ? 'is-focused' : '',
        effDisabled ? 'is-disabled' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {children}
    </button>
  );
}

function ListItemAdditionalAction({
  children,
  onClick,
  forcedState,
  title,
}: {
  readonly children: React.ReactNode;
  readonly onClick?: () => void;
  readonly forcedState?: 'default' | 'hovered' | 'focused' | 'pressed';
  readonly title?: string;
}): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      title={title}
      onClick={() => {
        play('random.click');
        onClick?.();
      }}
      className={[
        'ore-mc-listitem-additional',
        forcedState === 'hovered' ? 'is-hovered' : '',
        forcedState === 'pressed' ? 'is-pressed' : '',
        forcedState === 'focused' ? 'is-focused' : '',
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {children}
    </button>
  );
}

function ListItemMain({ children }: { readonly children: React.ReactNode }): React.ReactElement {
  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        flex: 1,
        minWidth: 0,
        justifyContent: 'center',
        padding: '0 0.8rem',
      }}
    >
      {children}
    </div>
  );
}

function ListItemCell({
  children,
  align = 'center',
}: {
  readonly children: React.ReactNode;
  readonly align?: 'start' | 'center' | 'end';
}): React.ReactElement {
  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: align === 'start' ? 'flex-start' : align === 'end' ? 'flex-end' : 'center',
        padding: '0 0.6rem',
      }}
    >
      {children}
    </div>
  );
}

function ListItemIcon({
  icon,
  sizeRem = 2.4,
}: {
  readonly icon: MenusIconName;
  readonly sizeRem?: number;
}): React.ReactElement {
  return (
    <ListItemCell>
      <OreMaskIcon name={icon} sizeRem={sizeRem} />
    </ListItemCell>
  );
}

function ListItemBase({
  children,
  tall = false,
  small = false,
  baseFocused = false,
  className,
  testId,
}: ListItemProps): React.ReactElement {
  return (
    <div
      data-testid={testId}
      className={[
        'ore-mc-base ore-mc-listitem',
        tall ? 'is-tall' : '',
        small ? 'is-small' : '',
        baseFocused ? 'is-base-focused' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {children}
    </div>
  );
}

export const ListItem = Object.assign(ListItemBase, {
  Action: ListItemAction,
  AdditionalAction: ListItemAdditionalAction,
  Main: ListItemMain,
  Cell: ListItemCell,
  Icon: ListItemIcon,
});

/* ==========================================================================
 * 8. SemanticListItem (Semantic Tokens + DragHandle Reordering)
 * ========================================================================== */

export interface SemanticListItemProps {
  readonly children: React.ReactNode;
  readonly tall?: boolean;
  readonly small?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly disabled?: boolean;
  readonly dragging?: boolean;
  readonly focused?: boolean;
  readonly className?: string;
  readonly testId?: string;
  readonly collectionId?: string;
}

function SemanticListItemAction({
  children,
  onClick,
  disabled = false,
  hovered = false,
  pressed = false,
}: {
  readonly children: React.ReactNode;
  readonly onClick?: () => void;
  readonly disabled?: boolean;
  readonly hovered?: boolean;
  readonly pressed?: boolean;
}): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={() => {
        if (disabled) {
          play('ui.reject');
          return;
        }
        play('random.click');
        onClick?.();
      }}
      className={[
        'ore-mc-slistitem-action',
        hovered ? 'is-hovered' : '',
        pressed ? 'is-pressed' : '',
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {children}
    </button>
  );
}

function SemanticListItemDragHandle({
  onMoveUp,
  onMoveDown,
  dragging = false,
}: {
  readonly onMoveUp?: () => void;
  readonly onMoveDown?: () => void;
  readonly dragging?: boolean;
}): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <div
      className="ore-mc-slistitem-drag"
      title="Drag handle (click to reorder)"
      style={dragging ? { backgroundColor: '#3c8527' } : undefined}
      onClick={() => {
        play('random.click');
        if (onMoveUp) onMoveUp();
        else onMoveDown?.();
      }}
    >
      <OreMaskIcon name="DragAndDrop" sizeRem={2} />
    </div>
  );
}

function SemanticListItemAdditionalAction({
  children,
  onClick,
  title,
}: {
  readonly children: React.ReactNode;
  readonly onClick?: () => void;
  readonly title?: string;
}): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      title={title}
      onClick={() => {
        play('random.click');
        onClick?.();
      }}
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        width: '5.6rem',
        border: 0,
        borderLeft: '0.2rem solid #1e1e1f',
        backgroundColor: 'rgba(0,0,0,0.16)',
        color: '#ffffff',
        cursor: 'pointer',
      }}
    >
      {children}
    </button>
  );
}

function SemanticListItemBase({
  children,
  tall = false,
  small = false,
  role = 'neutral',
  disabled = false,
  dragging = false,
  focused = false,
  className,
  testId,
  collectionId,
}: SemanticListItemProps): React.ReactElement {
  const palette = useRolePalette(normalizeRole(role, 'neutral'), collectionId);
  return (
    <div
      data-testid={testId}
      className={[
        'ore-mc-base ore-mc-slistitem',
        tall ? 'is-tall' : '',
        small ? 'is-small' : '',
        dragging ? 'is-dragging' : '',
        focused ? 'ore-mc-focus-ring' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        backgroundColor: disabled ? palette.bgDisabled : palette.bg,
        borderColor: palette.border,
        color: disabled ? palette.textDisabled : palette.text,
      }}
    >
      {children}
    </div>
  );
}

export const SemanticListItem = Object.assign(SemanticListItemBase, {
  Action: SemanticListItemAction,
  AdditionalAction: SemanticListItemAdditionalAction,
  DragHandle: SemanticListItemDragHandle,
  Main: ListItemMain,
  Cell: ListItemCell,
  Icon: ListItemIcon,
});

/* ==========================================================================
 * 9. Accordion & SwitchAccordion (100ms height + 225ms spring chevron)
 * ========================================================================== */

export interface AccordionProps {
  readonly label: React.ReactNode;
  readonly count?: number;
  readonly children: React.ReactNode;
  readonly expanded?: boolean;
  readonly defaultExpanded?: boolean;
  readonly onChange?: (expanded: boolean) => void;
  readonly collapsible?: boolean;
  readonly forcedState?: 'collapsed' | 'expanded' | 'hovered' | 'focused' | 'pressed';
  readonly testId?: string;
  readonly className?: string;
}

export function Accordion({
  label,
  count,
  children,
  expanded: controlledExpanded,
  defaultExpanded = false,
  onChange,
  collapsible = true,
  forcedState,
  testId = 'accordion-pressable',
  className,
}: AccordionProps): React.ReactElement {
  const [internalExpanded, setInternalExpanded] = useState(defaultExpanded);
  const contentRef = useRef<HTMLDivElement>(null);
  const [measuredHeight, setMeasuredHeight] = useState<number>(0);
  const { play } = useSafeSound();

  const isExpanded =
    forcedState === 'expanded'
      ? true
      : forcedState === 'collapsed'
        ? false
        : (controlledExpanded ?? internalExpanded);

  useEffect(() => {
    const el = contentRef.current;
    if (!el) return;
    setMeasuredHeight(el.scrollHeight);
  }, [children, isExpanded]);

  const toggle = (): void => {
    if (!collapsible) return;
    const next = !isExpanded;
    play('random.click');
    if (controlledExpanded === undefined) setInternalExpanded(next);
    onChange?.(next);
  };

  return (
    <div className={['ore-mc-base ore-mc-accordion', className].filter(Boolean).join(' ')}>
      <button
        type="button"
        data-testid={testId}
        aria-expanded={isExpanded}
        onClick={toggle}
        className={[
          'ore-mc-accordion-header',
          forcedState === 'hovered' ? 'is-hovered' : '',
          forcedState === 'focused' ? 'is-focused' : '',
          forcedState === 'pressed' ? 'is-pressed' : '',
        ]
          .filter(Boolean)
          .join(' ')}
      >
        <div style={{ display: 'flex', alignItems: 'center' }}>
          <span>{label}</span>
          {count !== undefined && <span className="ore-mc-accordion-count">({count})</span>}
        </div>
        {collapsible && (
          <span
            className={['ore-mc-accordion-chevron', isExpanded ? 'is-expanded' : '']
              .filter(Boolean)
              .join(' ')}
          >
            <OreMaskIcon name="ChevronDown" sizeRem={1.6} />
          </span>
        )}
      </button>
      <div
        className="ore-mc-accordion-body"
        style={{ height: isExpanded ? `${Math.max(measuredHeight, 48)}px` : '0px' }}
      >
        <div ref={contentRef} className="ore-mc-accordion-inner">
          {children}
        </div>
      </div>
    </div>
  );
}

export interface SwitchAccordionProps {
  readonly label: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly children: React.ReactNode;
  readonly checked?: boolean;
  readonly defaultChecked?: boolean;
  readonly onChange?: (checked: boolean) => void;
  readonly className?: string;
}

export function SwitchAccordion({
  label,
  description,
  children,
  checked: controlledChecked,
  defaultChecked = false,
  onChange,
  className,
}: SwitchAccordionProps): React.ReactElement {
  const [internalChecked, setInternalChecked] = useState(defaultChecked);
  const contentRef = useRef<HTMLDivElement>(null);
  const [measuredHeight, setMeasuredHeight] = useState(0);
  const { play } = useSafeSound();
  const isOn = controlledChecked ?? internalChecked;

  useEffect(() => {
    if (contentRef.current) setMeasuredHeight(contentRef.current.scrollHeight);
  }, [children, isOn]);

  const toggle = (): void => {
    const next = !isOn;
    play('random.click');
    if (controlledChecked === undefined) setInternalChecked(next);
    onChange?.(next);
  };

  return (
    <div className={['ore-mc-base ore-mc-accordion', className].filter(Boolean).join(' ')}>
      <div className="ore-mc-accordion-header" onClick={toggle}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
          <span>{label}</span>
          {description && (
            <span style={{ fontSize: '1.2rem', color: '#b1b2b5' }}>{description}</span>
          )}
        </div>
        <button
          type="button"
          role="switch"
          aria-checked={isOn}
          onClick={(e) => {
            e.stopPropagation();
            toggle();
          }}
          className={['ore-mc-switch-track', isOn ? 'is-on' : ''].filter(Boolean).join(' ')}
        >
          <span className="ore-mc-switch-thumb" />
        </button>
      </div>
      <div
        className="ore-mc-accordion-body"
        style={{ height: isOn ? `${Math.max(measuredHeight, 48)}px` : '0px' }}
      >
        <div ref={contentRef} className="ore-mc-accordion-inner">
          {children}
        </div>
      </div>
    </div>
  );
}

/* ==========================================================================
 * 10. SectionHeader (SectionHeader, SettingsSectionHeader, TitledSectionHeader)
 * ========================================================================== */

export interface SectionHeaderProps {
  readonly title: React.ReactNode;
  readonly action?: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly indented?: boolean;
  readonly showRule?: boolean;
  readonly focused?: boolean;
  readonly className?: string;
}

export function SectionHeader({
  title,
  action,
  description,
  indented = false,
  showRule = false,
  focused = false,
  className,
}: SectionHeaderProps): React.ReactElement {
  return (
    <div
      className={[
        'ore-mc-base ore-mc-sectionheader',
        indented ? 'is-indented' : '',
        focused ? 'ore-mc-focus-ring' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <div className="ore-mc-sectionheader-row">
        <span className="ore-mc-heading" style={{ fontSize: '1.6rem', color: '#ffffff' }}>
          {title}
        </span>
        {showRule && <span className="ore-mc-sectionheader-rule" />}
        {action && <div>{action}</div>}
      </div>
      {description && (
        <div style={{ fontSize: '1.3rem', color: '#d0d1d4', lineHeight: '1.8rem' }}>
          {description}
        </div>
      )}
    </div>
  );
}

export function SettingsSectionHeader(props: SectionHeaderProps): React.ReactElement {
  return <SectionHeader {...props} indented />;
}

export function TitledSectionHeader(props: SectionHeaderProps): React.ReactElement {
  return <SectionHeader {...props} showRule />;
}

/* ==========================================================================
 * 11. DescriptionList (DescriptionList, .Pair, .Progress)
 * ========================================================================== */

function DescriptionListPair({
  icon,
  label,
  value,
  role = 'neutral80',
  collectionId,
}: {
  readonly icon?: MenusIconName;
  readonly label: React.ReactNode;
  readonly value: React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly collectionId?: string;
}): React.ReactElement {
  const palette = useRolePalette(normalizeRole(role, 'neutral80'), collectionId);
  return (
    <div
      className="ore-mc-desclist-pair"
      style={{ backgroundColor: palette.bg, borderColor: palette.border, color: palette.text }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
        {icon && <OreMaskIcon name={icon} sizeRem={1.8} color={palette.textDimmer} />}
        <span style={{ color: palette.textDimmer, fontSize: '1.4rem' }}>{label}</span>
      </div>
      <span style={{ fontSize: '1.5rem', color: palette.text }}>{value}</span>
    </div>
  );
}

function DescriptionListProgress({
  icon,
  label,
  value,
  total,
  fillColor = '#6cc349',
}: {
  readonly icon?: MenusIconName;
  readonly label: React.ReactNode;
  readonly value: number;
  readonly total: number;
  readonly fillColor?: string;
}): React.ReactElement {
  const pct = total > 0 ? Math.min(100, Math.round((value / total) * 100)) : 0;
  return (
    <div className="ore-mc-desclist-progress">
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
          {icon && <OreMaskIcon name={icon} sizeRem={1.8} color="#d0d1d4" />}
          <span style={{ color: '#d0d1d4', fontSize: '1.4rem' }}>{label}</span>
        </div>
        <span style={{ fontSize: '1.4rem', color: '#ffffff' }}>
          {value} / {total} ({pct}%)
        </span>
      </div>
      <ProgressBar percentage={pct} tall fillColor={fillColor} />
    </div>
  );
}

function DescriptionListBase({
  children,
  className,
}: {
  readonly children: React.ReactNode;
  readonly className?: string;
}): React.ReactElement {
  return (
    <div className={['ore-mc-base ore-mc-desclist', className].filter(Boolean).join(' ')}>
      {children}
    </div>
  );
}

export const DescriptionList = Object.assign(DescriptionListBase, {
  Pair: DescriptionListPair,
  Progress: DescriptionListProgress,
});

/* ==========================================================================
 * 12. Card (Card, Card.Information)
 * ========================================================================== */

export interface CardProps {
  readonly children: React.ReactNode;
  readonly role?: SemanticRoleOrInherit;
  readonly onClick?: () => void;
  readonly hideShadow?: boolean;
  readonly fillShadow?: boolean;
  readonly decreasedHeightOnPress?: boolean;
  readonly forcedState?: 'default' | 'hovered' | 'focused' | 'pressed';
  readonly className?: string;
  readonly testId?: string;
  readonly collectionId?: string;
}

function CardInformation({
  children,
  className,
}: {
  readonly children: React.ReactNode;
  readonly className?: string;
}): React.ReactElement {
  return (
    <div className={['ore-mc-card-info', className].filter(Boolean).join(' ')}>{children}</div>
  );
}

function CardBase({
  children,
  role = 'neutral',
  onClick,
  hideShadow = false,
  fillShadow = false,
  decreasedHeightOnPress = false,
  forcedState,
  className,
  testId,
  collectionId,
}: CardProps): React.ReactElement {
  const palette = useRolePalette(normalizeRole(role, 'neutral'), collectionId);
  const { play } = useSafeSound();

  const bg =
    forcedState === 'pressed'
      ? palette.bgPress
      : forcedState === 'hovered'
        ? palette.bgHover
        : palette.bg;

  return (
    <div
      data-testid={testId}
      role={onClick ? 'button' : undefined}
      tabIndex={onClick ? 0 : undefined}
      onClick={() => {
        if (onClick) {
          play('random.click');
          onClick();
        }
      }}
      className={[
        'ore-mc-base ore-mc-card',
        forcedState === 'hovered' ? 'is-hovered' : '',
        forcedState === 'pressed' ? 'is-pressed' : '',
        forcedState === 'focused' ? 'ore-mc-focus-ring' : '',
        decreasedHeightOnPress ? 'decrease-on-press' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        backgroundColor: bg,
        borderColor: palette.border,
        color: palette.text,
      }}
    >
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>{children}</div>
      {!hideShadow && (
        <div
          className="ore-mc-card-shadow"
          style={{ backgroundColor: fillShadow ? palette.bg : palette.shadow }}
        />
      )}
    </div>
  );
}

export const Card = Object.assign(CardBase, {
  Information: CardInformation,
});

/* ==========================================================================
 * 13. DetailedCard (9-slice --detailedCard* all 104 tokens)
 * ========================================================================== */

function DetailedCardAction({
  children,
  onClick,
  disabled = false,
  forcedState,
}: {
  readonly children: React.ReactNode;
  readonly onClick?: () => void;
  readonly disabled?: boolean;
  readonly forcedState?: ListItemVisualState;
}): React.ReactElement {
  const { play } = useSafeSound();
  const effDisabled = disabled || forcedState === 'disabled' || forcedState === 'disabled_focused';
  const isHovered = forcedState === 'hovered';
  const isPressed = forcedState === 'pressed' || forcedState === 'pressed_focused';
  const isFocused =
    forcedState === 'focused' ||
    forcedState === 'pressed_focused' ||
    forcedState === 'disabled_focused';

  return (
    <button
      type="button"
      disabled={effDisabled}
      onClick={() => {
        if (effDisabled) {
          play('ui.reject');
          return;
        }
        play('random.click');
        onClick?.();
      }}
      className={[
        'ore-mc-dcard-action',
        isHovered ? 'is-hovered' : '',
        isPressed ? 'is-pressed' : '',
        isFocused ? 'is-focused' : '',
        effDisabled ? 'is-disabled' : '',
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {children}
    </button>
  );
}

function DetailedCardAdditionalAction({
  children,
  onClick,
  forcedState,
}: {
  readonly children: React.ReactNode;
  readonly onClick?: () => void;
  readonly forcedState?: 'default' | 'hovered' | 'focused' | 'pressed';
}): React.ReactElement {
  const { play } = useSafeSound();
  return (
    <button
      type="button"
      onClick={() => {
        play('random.click');
        onClick?.();
      }}
      className={[
        'ore-mc-dcard-additional',
        forcedState === 'hovered' ? 'is-hovered' : '',
        forcedState === 'focused' ? 'is-focused' : '',
        forcedState === 'pressed' ? 'is-pressed' : '',
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {children}
    </button>
  );
}

function DetailedCardBase({
  children,
  className,
  testId,
}: {
  readonly children: React.ReactNode;
  readonly className?: string;
  readonly testId?: string;
}): React.ReactElement {
  return (
    <div
      data-testid={testId}
      className={['ore-mc-base ore-mc-dcard', className].filter(Boolean).join(' ')}
    >
      {children}
    </div>
  );
}

export const DetailedCard = Object.assign(DetailedCardBase, {
  Action: DetailedCardAction,
  Information: CardInformation,
  AdditionalAction: DetailedCardAdditionalAction,
});

/* ==========================================================================
 * 14. HeroMediaCard
 * ========================================================================== */

export interface HeroMediaCardProps {
  readonly title: React.ReactNode;
  readonly subtitle?: React.ReactNode;
  readonly description?: React.ReactNode;
  readonly imageSrc?: string;
  readonly gifSrc?: string;
  readonly displayContent?: React.ReactNode;
  readonly textSide?: 'left' | 'right';
  readonly buttonProps?: {
    readonly label: string;
    readonly role?: SemanticRole;
    readonly onClick?: () => void;
  };
  readonly interactive?: boolean;
  readonly focused?: boolean;
  readonly showBorder?: boolean;
  readonly narrow?: boolean;
  readonly role?: SemanticRoleOrInherit;
  readonly className?: string;
  readonly collectionId?: string;
}

export function HeroMediaCard({
  title,
  subtitle,
  description,
  imageSrc = '/hbui/assets/realms-plus-banner-image-74c840233d67065e784d.png',
  gifSrc,
  displayContent,
  textSide = 'left',
  buttonProps,
  interactive = false,
  focused = false,
  showBorder = true,
  narrow = false,
  role = 'neutral80',
  className,
  collectionId,
}: HeroMediaCardProps): React.ReactElement {
  const palette = useRolePalette(normalizeRole(role, 'neutral80'), collectionId);
  const mediaUrl = gifSrc ?? imageSrc;

  return (
    <div
      tabIndex={interactive ? 0 : undefined}
      className={[
        'ore-mc-base ore-mc-herocard',
        textSide === 'right' ? 'text-right' : '',
        !showBorder ? 'no-border' : '',
        narrow ? 'is-narrow' : '',
        focused ? 'ore-mc-focus-ring' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
      style={{ backgroundColor: palette.bg, borderColor: palette.border, color: palette.text }}
    >
      <div className="ore-mc-herocard-text">
        {subtitle && (
          <div style={{ fontSize: '1.2rem', color: '#6cc349', textTransform: 'uppercase' }}>
            {subtitle}
          </div>
        )}
        <div className="ore-mc-heading" style={{ fontSize: '2rem' }}>
          {title}
        </div>
        {description && (
          <div style={{ fontSize: '1.4rem', color: palette.textDimmer, lineHeight: '2rem' }}>
            {description}
          </div>
        )}
        {buttonProps && (
          <div style={{ marginTop: '0.4rem' }}>
            <OreActionButton
              role={buttonProps.role ?? 'primary'}
              onClick={buttonProps.onClick}
              collectionId={collectionId}
            >
              {buttonProps.label}
            </OreActionButton>
          </div>
        )}
      </div>

      <div className="ore-mc-herocard-media">
        {displayContent ?? (
          <>
            <img
              src={resolveOreUrl(mediaUrl)}
              alt=""
              style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
            />
            <div
              style={{
                position: 'absolute',
                inset: 0,
                background: 'linear-gradient(90deg, rgba(0, 0, 0, 0) 60%, rgba(0, 0, 0, 0.45) 100%)',
                pointerEvents: 'none',
              }}
            />
          </>
        )}
      </div>
    </div>
  );
}

/* ==========================================================================
 * 15. WorldCardAndListItem (WorldCard, WorldListItem, HardcoreHeart/Border, CloudSync)
 * ========================================================================== */

export function HardcoreHeart({
  dead = false,
  sizeRem = 2,
}: {
  readonly dead?: boolean;
  readonly sizeRem?: number;
}): React.ReactElement {
  const src = dead
    ? '/hbui/assets/hardcore-heart-dead-7809197628d8fcebb566.png'
    : '/hbui/assets/hardcore-heart-4e8a8866426c2f94f270.png';
  return (
    <img
      src={resolveOreUrl(src)}
      alt={dead ? 'Hardcore dead' : 'Hardcore'}
      style={{
        width: `${sizeRem}rem`,
        height: `${sizeRem}rem`,
        imageRendering: 'pixelated',
        display: 'inline-block',
      }}
    />
  );
}

export function HardcoreBorder({
  dead = false,
}: {
  readonly dead?: boolean;
}): React.ReactElement {
  return (
    <div
      className={['ore-mc-hardcore-border-overlay', dead ? 'is-dead' : ''].filter(Boolean).join(' ')}
      aria-hidden="true"
    />
  );
}

export function CloudSyncBadge({ synced = true }: { readonly synced?: boolean }): React.ReactElement {
  return (
    <span
      title={synced ? 'Cloud synced' : 'Local only'}
      style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}
    >
      <img
        src={resolveOreUrl('/hbui/assets/cloud-sync-default-c5ac686895fcd8b97a26.png')}
        alt=""
        style={{
          width: '1.6rem',
          height: '1.6rem',
          imageRendering: 'pixelated',
          opacity: synced ? 1 : 0.45,
        }}
      />
    </span>
  );
}

export interface WorldItemProps {
  readonly id?: string;
  readonly title: string;
  readonly subtitle?: string;
  readonly dateText?: string;
  readonly sizeText?: string;
  readonly imageSrc?: string;
  readonly gameMode?: string;
  readonly isExperimental?: boolean;
  readonly isHardcore?: boolean;
  readonly playerHasDied?: boolean;
  readonly cloudSynced?: boolean;
  readonly isMultiplayerWorld?: boolean;
  readonly amountOfPlayersOnline?: number;
  readonly capacity?: number;
  readonly disabled?: boolean;
  readonly forcedState?: 'default' | 'hovered' | 'focused' | 'pressed' | 'disabled';
  readonly onWorldClick?: () => void;
  readonly onEdit?: () => void;
  readonly testId?: string;
  readonly collectionId?: string;
}

export function WorldCard({
  title,
  subtitle = '1.26.71',
  dateText = 'Dec 27, 2026',
  sizeText = '42.6 MB',
  imageSrc = '/hbui/assets/world-preview-default-fancy-244ff8a43e3f54c321e0.jpeg',
  gameMode = 'Survival',
  isExperimental = false,
  isHardcore = false,
  playerHasDied = false,
  cloudSynced = true,
  isMultiplayerWorld = false,
  amountOfPlayersOnline = 0,
  capacity = 8,
  disabled = false,
  forcedState,
  onWorldClick,
  onEdit,
  testId,
  collectionId,
}: WorldItemProps): React.ReactElement {
  const { play } = useSafeSound();
  const isDisabled = disabled || forcedState === 'disabled';

  return (
    <div
      data-testid={testId}
      className={[
        'ore-mc-base ore-mc-worldcard',
        isHardcore ? 'is-hardcore' : '',
        forcedState === 'focused' ? 'ore-mc-focus-ring' : '',
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        opacity: isDisabled ? 0.6 : 1,
        backgroundColor:
          forcedState === 'hovered'
            ? '#58585a'
            : forcedState === 'pressed'
              ? '#313233'
              : '#48494a',
      }}
    >
      <div
        className="ore-mc-worldcard-thumbwrap"
        onClick={() => {
          if (isDisabled) return;
          play('random.click');
          onWorldClick?.();
        }}
        style={{ cursor: isDisabled ? 'default' : 'pointer' }}
      >
        <img
          src={resolveOreUrl(imageSrc)}
          alt={title}
          style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
        />
        {isHardcore && <HardcoreBorder dead={playerHasDied} />}

        <div className="ore-mc-world-ribbon">
          {isHardcore && <HardcoreHeart dead={playerHasDied} sizeRem={1.8} />}
          {cloudSynced && <CloudSyncBadge synced />}
          {isMultiplayerWorld && (
            <PlayerCountBadge amountOfPlayersOnline={amountOfPlayersOnline} capacity={capacity} />
          )}
        </div>

        <div className="ore-mc-world-meta-strip">
          <div className="ore-mc-world-meta-cell">{gameMode}</div>
          {isHardcore && (
            <div className="ore-mc-world-meta-cell" style={{ color: '#ff8080' }}>
              {playerHasDied ? 'Spectator' : 'Hardcore'}
            </div>
          )}
          <div className="ore-mc-world-meta-cell" style={{ color: '#d0d1d4' }}>
            {dateText}
          </div>
        </div>
      </div>

      <div
        style={{
          display: 'flex',
          flexDirection: 'row',
          alignItems: 'center',
          padding: '0.8rem',
          gap: '0.8rem',
        }}
      >
        <div
          style={{ flex: 1, minWidth: 0, cursor: isDisabled ? 'default' : 'pointer' }}
          onClick={() => {
            if (isDisabled) return;
            play('random.click');
            onWorldClick?.();
          }}
        >
          <div
            style={{
              fontSize: '1.5rem',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
              whiteSpace: 'nowrap',
            }}
          >
            {title}
          </div>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '0.4rem',
              marginTop: '0.4rem',
              fontSize: '1.2rem',
              color: '#d0d1d4',
            }}
          >
            <span>{subtitle}</span>
            <span>•</span>
            <span>{sizeText}</span>
            {isExperimental && (
              <Tag role="noticeTint" bordered collectionId={collectionId}>
                Experimental
              </Tag>
            )}
          </div>
        </div>

        <OreActionButton
          role="secondary"
          iconOnly
          disabled={isDisabled}
          title="Edit World"
          collectionId={collectionId}
          onClick={onEdit}
        >
          <OreMaskIcon name="Edit" sizeRem={1.8} />
        </OreActionButton>
      </div>
    </div>
  );
}

export function WorldListItem({
  title,
  subtitle = '1.26.71',
  dateText = 'Dec 27, 2026',
  sizeText = '42.6 MB',
  imageSrc = '/hbui/assets/world-preview-default-fancy-donkey-623ff659becc0a619cc9.jpeg',
  gameMode = 'Survival',
  isExperimental = false,
  isHardcore = false,
  playerHasDied = false,
  cloudSynced = true,
  isMultiplayerWorld = false,
  amountOfPlayersOnline = 0,
  capacity = 8,
  disabled = false,
  forcedState,
  onWorldClick,
  onEdit,
  testId,
  collectionId,
}: WorldItemProps): React.ReactElement {
  const { play } = useSafeSound();
  const isDisabled = disabled || forcedState === 'disabled';

  return (
    <div
      data-testid={testId}
      className={[
        'ore-mc-base ore-mc-worldlist-row',
        isHardcore ? 'is-hardcore' : '',
        forcedState === 'focused' ? 'ore-mc-focus-ring' : '',
      ]
        .filter(Boolean)
        .join(' ')}
      style={{
        opacity: isDisabled ? 0.6 : 1,
        backgroundColor:
          forcedState === 'hovered'
            ? '#58585a'
            : forcedState === 'pressed'
              ? '#313233'
              : '#48494a',
      }}
    >
      <div
        onClick={() => {
          if (isDisabled) return;
          play('random.click');
          onWorldClick?.();
        }}
        style={{
          display: 'flex',
          flex: 1,
          flexDirection: 'row',
          alignItems: 'center',
          padding: '0.6rem',
          gap: '1rem',
          cursor: isDisabled ? 'default' : 'pointer',
          minWidth: 0,
        }}
      >
        <div
          style={{
            position: 'relative',
            width: '10.4rem',
            height: '5.8rem',
            flex: '0 0 auto',
            border: '0.2rem solid #1e1e1f',
            overflow: 'hidden',
            backgroundColor: '#1e1e1f',
          }}
        >
          <img
            src={resolveOreUrl(imageSrc)}
            alt={title}
            style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
          />
          {isHardcore && <HardcoreBorder dead={playerHasDied} />}
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', flex: 1, minWidth: 0, gap: '0.3rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <span
              style={{
                fontSize: '1.5rem',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                whiteSpace: 'nowrap',
              }}
            >
              {title}
            </span>
            {isHardcore && <HardcoreHeart dead={playerHasDied} sizeRem={1.6} />}
            {cloudSynced && <CloudSyncBadge synced />}
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '0.4rem' }}>
            <Tag role={isHardcore ? 'destructiveTint' : 'neutral100'} collectionId={collectionId}>
              {isHardcore ? 'Hardcore' : gameMode}
            </Tag>
            {isExperimental && (
              <Tag role="noticeTint" collectionId={collectionId}>
                Experimental
              </Tag>
            )}
            <span style={{ fontSize: '1.2rem', color: '#d0d1d4' }}>
              {dateText} • {sizeText} • {subtitle}
            </span>
          </div>
        </div>

        {isMultiplayerWorld && (
          <PlayerCountBadge amountOfPlayersOnline={amountOfPlayersOnline} capacity={capacity} />
        )}
      </div>

      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '0.6rem',
          borderLeft: '0.2rem solid #1e1e1f',
        }}
      >
        <OreActionButton
          role="secondary"
          iconOnly
          disabled={isDisabled}
          title="Edit World"
          collectionId={collectionId}
          onClick={onEdit}
        >
          <OreMaskIcon name="Edit" sizeRem={1.8} />
        </OreActionButton>
      </div>
    </div>
  );
}

export const WorldCardAndListItem = {
  WorldCard,
  WorldListItem,
  HardcoreHeart,
  HardcoreBorder,
  CloudSyncBadge,
};

/* ==========================================================================
 * 16. MarketplaceContentCard
 * ========================================================================== */

export interface MarketplaceItemData {
  readonly id: string;
  readonly title: string;
  readonly creator: string;
  readonly imageSrc?: string;
  readonly rating?: number;
  readonly priceCoins: number;
  readonly salePriceCoins?: number;
  readonly saleCountdown?: string;
  readonly isNew?: boolean;
  readonly isAddOn?: boolean;
  readonly isMarketplacePass?: boolean;
  readonly customTopLeftBadge?: string;
}

export interface MarketplaceContentCardProps {
  readonly item: MarketplaceItemData;
  readonly onClick?: () => void;
  readonly forcedState?: 'default' | 'hovered' | 'focused' | 'pressed';
  readonly collectionId?: string;
}

export function MarketplaceContentCard({
  item,
  onClick,
  forcedState,
  collectionId,
}: MarketplaceContentCardProps): React.ReactElement {
  const onSale = item.salePriceCoins !== undefined && item.salePriceCoins < item.priceCoins;
  const discountPct = onSale
    ? Math.round(((item.priceCoins - (item.salePriceCoins ?? 0)) / Math.max(1, item.priceCoins)) * 100)
    : 0;

  return (
    <div className="ore-mc-mpcard">
      <Card
        onClick={onClick}
        forcedState={forcedState}
        decreasedHeightOnPress
        collectionId={collectionId}
      >
        <div className="ore-mc-mpcard-media">
          <img
            src={resolveOreUrl(
              item.imageSrc ?? '/hbui/assets/preset-Overworld-100a433571a272bb55b7.jpeg',
            )}
            alt={item.title}
            style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
          />

          {item.customTopLeftBadge && (
            <div className="ore-mc-mpcard-corner tl">
              <Tag role="informative" bordered collectionId={collectionId}>
                {item.customTopLeftBadge}
              </Tag>
            </div>
          )}

          {(item.isNew || onSale) && (
            <div className="ore-mc-mpcard-corner tr">
              {item.isNew && (
                <Tag role="primaryTint" bordered collectionId={collectionId}>
                  NEW
                </Tag>
              )}
              {onSale && (
                <Tag role="destructive" bordered collectionId={collectionId}>
                  -{discountPct}%
                </Tag>
              )}
            </div>
          )}

          {item.isAddOn && (
            <div className="ore-mc-mpcard-corner bl">
              <Tag role="neutralAlpha60" icon="AddOns" collectionId={collectionId}>
                ADD-ON
              </Tag>
            </div>
          )}

          {item.isMarketplacePass && (
            <div className="ore-mc-mpcard-corner br">
              <div className="ore-mc-minecoin-shimmer">PASS</div>
            </div>
          )}
        </div>

        <Card.Information>
          <div
            style={{
              fontSize: '1.4rem',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
              whiteSpace: 'nowrap',
            }}
          >
            {item.title}
          </div>
          <div style={{ fontSize: '1.2rem', color: '#b1b2b5' }}>by {item.creator}</div>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              marginTop: '0.2rem',
            }}
          >
            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem', fontSize: '1.2rem' }}>
              <OreMaskIcon name="Rate" sizeRem={1.4} color="#ffe866" />
              <span>{(item.rating ?? 4.7).toFixed(1)}</span>
            </div>
            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', fontSize: '1.3rem' }}>
              {onSale && (
                <span style={{ textDecoration: 'line-through', color: '#b1b2b5', fontSize: '1.1rem' }}>
                  {item.priceCoins}
                </span>
              )}
              <span style={{ color: '#ffe866' }}>
                {onSale ? item.salePriceCoins : item.priceCoins} MC
              </span>
            </div>
          </div>
          {onSale && item.saleCountdown && (
            <div style={{ fontSize: '1.1rem', color: '#ff8080' }}>Ends in {item.saleCountdown}</div>
          )}
        </Card.Information>
      </Card>
    </div>
  );
}

/* ==========================================================================
 * 17. ResponsiveShelf (row | row-see-more | row-carousel)
 * ========================================================================== */

export type ResponsiveShelfVariant = 'row' | 'row-see-more' | 'row-carousel';

export interface ResponsiveShelfProps<T> {
  readonly variant?: ResponsiveShelfVariant;
  readonly title: React.ReactNode;
  readonly items: readonly T[];
  readonly renderItem: (item: T, index: number) => React.ReactNode;
  readonly maxItems?: number;
  readonly tileWidth?: number;
  readonly onSeeMore?: () => void;
  readonly narrow?: boolean;
  readonly className?: string;
}

export function ResponsiveShelf<T>({
  variant = 'row',
  title,
  items,
  renderItem,
  maxItems,
  tileWidth,
  onSeeMore,
  narrow = false,
  className,
}: ResponsiveShelfProps<T>): React.ReactElement {
  const [page, setPage] = useState(1);
  const perPage = maxItems ?? (narrow ? 2 : 3);
  const totalPages = Math.max(1, Math.ceil(items.length / perPage));
  const safePage = Math.min(page, totalPages);

  const visibleItems =
    variant === 'row-carousel'
      ? items.slice((safePage - 1) * perPage, safePage * perPage)
      : items.slice(0, perPage);

  const headerAction =
    variant === 'row-see-more' ? (
      <OreActionButton role="secondary" onClick={onSeeMore}>
        See More
      </OreActionButton>
    ) : variant === 'row-carousel' ? (
      <Pagination
        currentPage={safePage}
        totalPages={totalPages}
        onChange={setPage}
        counterStyle="index-counter-no-border"
      />
    ) : undefined;

  return (
    <section className={['ore-mc-base ore-mc-shelf', className].filter(Boolean).join(' ')}>
      <SectionHeader title={title} action={headerAction} />
      <div className="ore-mc-shelf-row">
        {visibleItems.map((item, idx) => (
          <div
            key={idx}
            className="ore-mc-shelf-slot"
            style={tileWidth ? { maxWidth: `${tileWidth}rem` } : undefined}
          >
            {renderItem(item, (safePage - 1) * perPage + idx)}
          </div>
        ))}
      </div>
    </section>
  );
}
