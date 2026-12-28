import React, { useCallback, useEffect, useRef, useState } from 'react';
import { InputMethod, useInput } from '../../core/input';
import {
  SOLID_INTERNAL_HELPER_STYLES,
  SOLID_SHADOW_STYLES_BY_TAG,
} from '../../generated/solid_shadow_styles';
import { SolidShadowHost } from './shadowHost';
import type { SolidScrollbarMode, SolidVisibleArea } from './types';

function clampRange(value: number, max: number): number {
  return Math.min(Math.max(value, 0), max);
}

/**
 * Touch scroll indicator rules paired cleanly alongside Bedrock's exact PC mouse track
 * (module `791` `.track / .rail / .thumb`), enabling seamless PC mouse vs mobile touch
 * scrollbar rendering inside Shadow DOM.
 */
const TOUCH_SCROLLBAR_EXTRA_CSS = `
.track.touchMode {
  width: 0.6rem;
  margin-left: 0.2rem;
  border-image-source: none;
  border-width: 0;
  background-color: rgba(0, 0, 0, 0.22);
  pointer-events: none;
  transition: opacity 220ms ease-in-out;
}
.track.touchMode.touchIdle {
  opacity: 0.32;
}
.track.touchMode.touchActive {
  opacity: 0.95;
}
.track.touchMode .thumb {
  border-image-source: none;
  border-width: 0;
  background-color: rgba(255, 255, 255, 0.78);
  min-height: 1.6rem;
}
`;

const SCROLLBAR_SHADOW_CSS = `${SOLID_INTERNAL_HELPER_STYLES.ContainerScrollBar.css}\n${TOUCH_SCROLLBAR_EXTRA_CSS}`;

/* ==================== 1. internal_scrollbar_track (ContainerScrollBar / go) ==================== */

export interface SolidScrollbarTrackProps {
  /** Scrollable viewport element (e.g. `.scrollView` or `.view`) */
  readonly viewRef: React.RefObject<HTMLElement | null>;
  /** Inner scrollable content element (e.g. `.grid` or `.content`) */
  readonly contentRef: React.RefObject<HTMLElement | null>;
  /** Optional explicit CSS thumb height (matches `DeviceLayoutModel.*.thumbHeight`); auto-computed when omitted */
  readonly thumbHeight?: string;
  /** `'mouse'` = PC 9-slice draggable track; `'touch'` = slim auto-fading mobile touch bar; `'auto'` follows `useInput()` */
  readonly mode?: SolidScrollbarMode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `SolidScrollbarTrack` (`gameplay-solid.js` `go`, Shadow CSS module `791`).
 * Supports BOTH PC mouse draggable 9-slice track/thumb AND mobile touch slim indicator bar.
 */
export function SolidScrollbarTrack({
  viewRef,
  contentRef,
  thumbHeight,
  mode = 'auto',
  className,
  style,
}: SolidScrollbarTrackProps): React.ReactElement {
  const { inputMethod } = useInput();
  const effectiveMode: 'mouse' | 'touch' =
    mode === 'auto' ? (inputMethod === InputMethod.Touch ? 'touch' : 'mouse') : mode;

  const railRef = useRef<HTMLDivElement | null>(null);
  const thumbRef = useRef<HTMLDivElement | null>(null);

  const metricsRef = useRef({
    viewHeight: 0,
    contentHeight: 0,
    railHeight: 0,
    thumbHeightPx: 0,
    thumbY: 0,
  });

  const [thumbHidden, setThumbHidden] = useState<boolean>(thumbHeight === undefined);
  const [computedThumbHeightPx, setComputedThumbHeightPx] = useState<number | null>(null);
  const [thumbY, setThumbY] = useState<number>(0);
  const [dragging, setDragging] = useState<boolean>(false);
  const [touchActive, setTouchActive] = useState<boolean>(false);
  const touchFadeTimerRef = useRef<number | null>(null);
  const cleanupDragRef = useRef<(() => void) | null>(null);

  const isAutoHeight = thumbHeight === undefined;

  const syncThumbPosition = useCallback(() => {
    const view = viewRef.current;
    const m = metricsRef.current;
    const maxScroll = Math.max(m.contentHeight - m.viewHeight, 0);
    const maxTravel = Math.max(m.railHeight - m.thumbHeightPx, 0);
    const nextY = view && maxScroll > 0 ? clampRange(view.scrollTop / maxScroll, 1) * maxTravel : 0;
    m.thumbY = nextY;
    setThumbY(nextY);
  }, [viewRef]);

  const setScrollFromThumbY = useCallback(
    (targetThumbY: number) => {
      const view = viewRef.current;
      if (!view) return;
      const m = metricsRef.current;
      const maxScroll = Math.max(m.contentHeight - m.viewHeight, 0);
      const maxTravel = Math.max(m.railHeight - m.thumbHeightPx, 0);
      view.scrollTop = maxTravel > 0 ? (clampRange(targetThumbY, maxTravel) / maxTravel) * maxScroll : 0;
    },
    [viewRef],
  );

  useEffect(() => {
    const view = viewRef.current;
    const content = contentRef.current;
    const rail = railRef.current;
    const thumb = thumbRef.current;
    if (!view || !content || !rail || !thumb) return;

    const recompute = (): void => {
      const m = metricsRef.current;
      m.viewHeight = view.clientHeight;
      m.contentHeight = content.offsetHeight;
      m.railHeight = rail.clientHeight;

      if (isAutoHeight) {
        const canScroll = m.contentHeight > m.viewHeight + 1;
        setThumbHidden(!canScroll);
        const rawH = canScroll ? (m.viewHeight / m.contentHeight) * m.railHeight : m.railHeight;
        setComputedThumbHeightPx(rawH);
        m.thumbHeightPx = Math.max(rawH, thumb.offsetHeight);
      } else {
        setThumbHidden(false);
        m.thumbHeightPx = thumb.offsetHeight;
      }
      syncThumbPosition();
    };

    const onScroll = (): void => {
      syncThumbPosition();
      if (effectiveMode === 'touch') {
        setTouchActive(true);
        if (touchFadeTimerRef.current !== null) {
          window.clearTimeout(touchFadeTimerRef.current);
        }
        touchFadeTimerRef.current = window.setTimeout(() => {
          setTouchActive(false);
          touchFadeTimerRef.current = null;
        }, 900);
      }
    };

    const ro = new ResizeObserver(recompute);
    ro.observe(view);
    ro.observe(content);
    ro.observe(rail);
    ro.observe(thumb);
    view.addEventListener('scroll', onScroll, { passive: true });
    recompute();

    return () => {
      ro.disconnect();
      view.removeEventListener('scroll', onScroll);
      if (touchFadeTimerRef.current !== null) {
        window.clearTimeout(touchFadeTimerRef.current);
        touchFadeTimerRef.current = null;
      }
    };
  }, [viewRef, contentRef, isAutoHeight, effectiveMode, syncThumbPosition]);

  useEffect(() => {
    return () => {
      cleanupDragRef.current?.();
      cleanupDragRef.current = null;
    };
  }, []);

  const handleTrackMouseDown = useCallback(
    (e: React.MouseEvent<HTMLDivElement>) => {
      if (effectiveMode === 'touch') return;
      const m = metricsRef.current;
      const maxScroll = Math.max(m.contentHeight - m.viewHeight, 0);
      if (e.button !== 0 || maxScroll <= 0) return;

      e.preventDefault();
      e.stopPropagation();
      cleanupDragRef.current?.();

      const rail = railRef.current;
      if (!rail) return;
      const railTop = rail.getBoundingClientRect().top;
      const pointerOffset = e.clientY - railTop;
      const grabOffset =
        pointerOffset >= m.thumbY && pointerOffset < m.thumbY + m.thumbHeightPx
          ? pointerOffset - m.thumbY
          : m.thumbHeightPx / 2;

      setDragging(true);
      setScrollFromThumbY(pointerOffset - grabOffset);

      let rafId: number | undefined;
      let latestY = e.clientY;

      const onMouseMove = (ev: MouseEvent): void => {
        latestY = ev.clientY;
        if (rafId === undefined) {
          rafId = requestAnimationFrame(() => {
            rafId = undefined;
            setScrollFromThumbY(latestY - railTop - grabOffset);
          });
        }
      };

      const onMouseUp = (ev: MouseEvent): void => {
        if (ev.button !== 0) return;
        ev.stopPropagation();
        if (rafId !== undefined) {
          cancelAnimationFrame(rafId);
          rafId = undefined;
          setScrollFromThumbY(latestY - railTop - grabOffset);
        }
        cleanupDragRef.current?.();
      };

      window.addEventListener('mousemove', onMouseMove);
      window.addEventListener('mouseup', onMouseUp, true);

      cleanupDragRef.current = () => {
        if (rafId !== undefined) cancelAnimationFrame(rafId);
        window.removeEventListener('mousemove', onMouseMove);
        window.removeEventListener('mouseup', onMouseUp, true);
        cleanupDragRef.current = null;
        setDragging(false);
      };
    },
    [effectiveMode, setScrollFromThumbY],
  );

  const trackClasses = [
    'track',
    effectiveMode === 'touch' ? 'touchMode' : '',
    effectiveMode === 'touch' ? (touchActive ? 'touchActive' : 'touchIdle') : '',
    dragging ? 'dragging' : '',
    className ?? '',
  ]
    .filter(Boolean)
    .join(' ');

  const thumbClasses = ['thumb', thumbHidden ? 'hidden' : ''].filter(Boolean).join(' ');
  const resolvedThumbHeight =
    thumbHeight !== undefined
      ? thumbHeight
      : computedThumbHeightPx !== null
        ? `${computedThumbHeightPx}px`
        : undefined;

  return (
    <div
      className={trackClasses}
      style={style}
      data-scrollbar-mode={effectiveMode}
      data-dragging={dragging ? 'true' : undefined}
      onMouseDown={handleTrackMouseDown}
    >
      <div className="rail" ref={railRef}>
        <div
          ref={thumbRef}
          className={thumbClasses}
          style={{
            height: resolvedThumbHeight,
            transform: `translateY(${thumbY}px)`,
          }}
        />
      </div>
    </div>
  );
}

/**
 * Standalone Shadow-DOM mounted `SolidScrollbarTrack` host for direct T1 inspection & external usage.
 */
export function SolidScrollbarTrackHost(props: SolidScrollbarTrackProps): React.ReactElement {
  return (
    <SolidShadowHost
      tag="div"
      shadowCss={SCROLLBAR_SHADOW_CSS}
      style={{ display: 'flex', height: '100%', ...props.style }}
      shadowContent={<SolidScrollbarTrack {...props} style={{ height: '100%' }} />}
    />
  );
}

/* ==================== 2. internal_scrollable_grid (ContainerScrollableGrid / ho) ==================== */

const SCROLLABLE_GRID_SHADOW_CSS = `${SOLID_INTERNAL_HELPER_STYLES.ContainerScrollableGrid.css}\n${SCROLLBAR_SHADOW_CSS}\n.scrollView { scrollbar-width: none; }\n.scrollView::-webkit-scrollbar { display: none; }\n`;

export interface SolidScrollableGridProps {
  readonly visibleWidth?: string;
  readonly visibleHeight?: string;
  readonly contentHeight?: string;
  readonly thumbHeight?: string;
  readonly isScrollable?: boolean;
  readonly scrollbarMode?: SolidScrollbarMode;
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `SolidScrollableGrid` (`gameplay-solid.js` `ho`, Shadow CSS modules `3894` + `791`).
 * Scrollable container slot grid wrapper with inset 9-slice `.borderOverlay` + `SolidScrollbarTrack`.
 */
export function SolidScrollableGrid({
  visibleWidth,
  visibleHeight,
  contentHeight,
  thumbHeight,
  isScrollable = true,
  scrollbarMode = 'auto',
  children,
  className,
  style,
}: SolidScrollableGridProps): React.ReactElement {
  const viewRef = useRef<HTMLDivElement | null>(null);
  const contentRef = useRef<HTMLDivElement | null>(null);

  return (
    <SolidShadowHost
      tag="div"
      shadowCss={SCROLLABLE_GRID_SHADOW_CSS}
      className={className}
      style={{ display: 'flex', ...style }}
      shadowContent={
        <div className={['scrollableGrid', isScrollable ? 'scrollable' : ''].filter(Boolean).join(' ')}>
          <div className="scrollViewContainer">
            <div
              ref={viewRef}
              className="scrollView"
              style={{ height: visibleHeight }}
            >
              <div
                ref={contentRef}
                className="grid"
                style={{ width: visibleWidth, height: contentHeight }}
              >
                <slot />
              </div>
            </div>
            <div className="borderOverlay" />
          </div>
          <SolidScrollbarTrack
            viewRef={viewRef}
            contentRef={contentRef}
            thumbHeight={thumbHeight}
            mode={scrollbarMode}
          />
        </div>
      }
    >
      {children}
    </SolidShadowHost>
  );
}

/* ==================== 3. mc-scrollable ==================== */

const MC_SCROLLABLE_SHADOW_CSS = `${SOLID_SHADOW_STYLES_BY_TAG['mc-scrollable'].css}\n${SCROLLBAR_SHADOW_CSS}\n.view::-webkit-scrollbar { display: none; }\n`;

export interface McScrollableProps {
  readonly scrollbarMode?: SolidScrollbarMode;
  readonly onVisibleAreaChange?: (area: SolidVisibleArea) => void;
  readonly children?: React.ReactNode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-scrollable` (`gameplay-solid.js`, Shadow CSS modules `18139` + `791`).
 * Shadow-DOM scroll viewport with 9-slice `.border`, `visibleareachange` reporting, and `SolidScrollbarTrack`.
 */
export function McScrollable({
  scrollbarMode = 'auto',
  onVisibleAreaChange,
  children,
  className,
  style,
  hostRef,
}: McScrollableProps): React.ReactElement {
  const viewRef = useRef<HTMLDivElement | null>(null);
  const contentRef = useRef<HTMLDivElement | null>(null);
  const lastAreaRef = useRef<SolidVisibleArea | null>(null);
  const callbackRef = useRef(onVisibleAreaChange);
  callbackRef.current = onVisibleAreaChange;

  useEffect(() => {
    const view = viewRef.current;
    if (!view) return;

    const emitArea = (): void => {
      const top = view.scrollTop;
      const height = view.clientHeight;
      const prev = lastAreaRef.current;
      if (prev && prev.top === top && prev.height === height) return;
      const next = { top, height };
      lastAreaRef.current = next;
      callbackRef.current?.(next);
    };

    const ro = new ResizeObserver(emitArea);
    ro.observe(view);
    view.addEventListener('scroll', emitArea, { passive: true });
    emitArea();

    return () => {
      ro.disconnect();
      view.removeEventListener('scroll', emitArea);
    };
  }, []);

  return (
    <SolidShadowHost
      tag="mc-scrollable"
      shadowCss={MC_SCROLLABLE_SHADOW_CSS}
      className={className}
      style={style}
      hostRef={hostRef}
      shadowContent={
        <>
          <div className="viewport">
            <div ref={viewRef} className="view">
              <div ref={contentRef} className="content">
                <slot />
              </div>
            </div>
            <div className="border" />
          </div>
          <SolidScrollbarTrack
            viewRef={viewRef}
            contentRef={contentRef}
            mode={scrollbarMode}
          />
        </>
      }
    >
      {children}
    </SolidShadowHost>
  );
}
