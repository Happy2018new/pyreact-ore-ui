import React, { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { resolveOreUrl } from '../../core/assets';
import { MinecraftFormattedText } from './formatting';
import type { SolidBundleColorMode, SolidBundleTooltipItem } from './types';

/**
 * Exact Bedrock 1.26.71 overlay anchor placement algorithm (`ps` in `gameplay-solid.js`):
 * centers horizontally above target rect, clamps `[8, viewportWidth - overlayWidth - 8]`,
 * and flips below target rect when `target.y - overlayHeight <= 8`.
 */
export function computeOverlayAnchorPosition(
  anchorRect: Pick<DOMRect, 'x' | 'y' | 'width' | 'height'>,
  overlayRect: Pick<DOMRect, 'width' | 'height'>,
  viewportWidth: number,
): { readonly left: number; readonly top: number } {
  const centeredLeft = anchorRect.x + anchorRect.width / 2 - overlayRect.width / 2;
  const aboveTop = anchorRect.y - overlayRect.height;
  return {
    left: Math.round(Math.min(viewportWidth - overlayRect.width - 8, Math.max(8, centeredLeft))),
    top: Math.round(aboveTop > 8 ? aboveTop : anchorRect.y + anchorRect.height),
  };
}

/* ==================== 1. floating_focus_indicator (`gs`) ==================== */

export interface SolidFloatingFocusRect {
  readonly left: number;
  readonly top: number;
  readonly width: number;
  readonly height: number;
}

export interface SolidFloatingFocusIndicatorProps {
  /** Target DOM element to track via RAF (or pass explicit `rect`) */
  readonly targetElement?: HTMLElement | null;
  /** Explicit coordinates (relative to viewport when `contained=false`, or offset parent when `contained=true`) */
  readonly rect?: SolidFloatingFocusRect | null;
  readonly visible?: boolean;
  /** Uses `position: absolute` inside a relative preview stage instead of `position: fixed` */
  readonly contained?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `SolidFloatingFocusIndicator` (`gameplay-solid.js` `gs`, `gameplay-solid.css`
 * `.b9a906f2527a16512f9f` / `.c18fae39293b1ecc8151`).
 * Smooth 80ms `ease-in-out` transition across `left`, `top`, `width`, `height` with 9-slice
 * `--floatingFocusIndicatorBorderImage*` frame outset (`-0.4rem` top/left, `-0.2rem` right/bottom).
 */
export function SolidFloatingFocusIndicator({
  targetElement,
  rect: explicitRect,
  visible = true,
  contained = false,
  className,
  style,
}: SolidFloatingFocusIndicatorProps): React.ReactElement {
  const [measuredRect, setMeasuredRect] = useState<SolidFloatingFocusRect | null>(
    explicitRect ?? null,
  );

  useLayoutEffect(() => {
    if (explicitRect !== undefined) {
      setMeasuredRect(explicitRect);
      return;
    }
    if (!targetElement) {
      setMeasuredRect(null);
      return;
    }

    let rafId1: number | undefined;
    let rafId2: number | undefined;

    const measure = (): void => {
      if (!targetElement.isConnected) {
        setMeasuredRect(null);
        return;
      }
      const r = targetElement.getBoundingClientRect();
      setMeasuredRect({
        left: r.left,
        top: r.top,
        width: r.width,
        height: r.height,
      });
    };

    const scheduleDoubleRaf = (): void => {
      if (rafId1 !== undefined) cancelAnimationFrame(rafId1);
      if (rafId2 !== undefined) cancelAnimationFrame(rafId2);
      rafId1 = requestAnimationFrame(() => {
        rafId2 = requestAnimationFrame(() => {
          measure();
        });
      });
    };

    measure();
    window.addEventListener('resize', scheduleDoubleRaf);
    window.addEventListener('scroll', scheduleDoubleRaf, true);

    return () => {
      if (rafId1 !== undefined) cancelAnimationFrame(rafId1);
      if (rafId2 !== undefined) cancelAnimationFrame(rafId2);
      window.removeEventListener('resize', scheduleDoubleRaf);
      window.removeEventListener('scroll', scheduleDoubleRaf, true);
    };
  }, [targetElement, explicitRect]);

  const activeRect = explicitRect !== undefined ? explicitRect : measuredRect;
  const shouldShow = visible && activeRect !== null && activeRect.width > 0 && activeRect.height > 0;

  return (
    <div
      className={['b9a906f2527a16512f9f', className ?? ''].filter(Boolean).join(' ')}
      style={{
        position: contained ? 'absolute' : 'fixed',
        display: shouldShow ? 'block' : 'none',
        left: activeRect ? `${activeRect.left}px` : undefined,
        top: activeRect ? `${activeRect.top}px` : undefined,
        width: activeRect ? `${activeRect.width}px` : undefined,
        height: activeRect ? `${activeRect.height}px` : undefined,
        ...style,
      }}
    >
      <div className="c18fae39293b1ecc8151" />
    </div>
  );
}

/* ==================== 2. bundle_tooltip (`hs`) ==================== */

export interface SolidBundleTooltipProps {
  readonly name?: string;
  /** Any of the 16 Bedrock dye color modes or `''` (uncolored bundle) */
  readonly colorMode?: SolidBundleColorMode;
  readonly items?: readonly SolidBundleTooltipItem[];
  readonly hiddenAmount?: number;
  readonly selectedSlot?: number;
  readonly isEmpty?: boolean;
  readonly isFull?: boolean;
  /** CSS width string (e.g. `'62%'`) or 0..100 numeric percent */
  readonly fillWidth?: string | number;
  readonly fillLabel?: string;
  readonly emptyDescription?: string;
  readonly visible?: boolean;
  readonly anchorElement?: HTMLElement | null;
  /** Renders inline in document flow for gallery / card inspection */
  readonly contained?: boolean;
  readonly onSelectSlot?: (index: number) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `SolidBundleTooltip` (`gameplay-solid.js` `hs`, `data-testid="bundle-tooltip"`).
 * Supports all 16 dye color modes, 4-column `row-reverse / wrap-reverse` slot grid, `+N` overflow badge,
 * selected-slot highlight, empty hint, and fullness progress slider (normal / full-negative / empty).
 */
export function SolidBundleTooltip({
  name = 'Bundle',
  colorMode = '',
  items = [],
  hiddenAmount = 0,
  selectedSlot = 0,
  isEmpty: explicitEmpty,
  isFull = false,
  fillWidth = '50%',
  fillLabel = '32 / 64',
  emptyDescription = 'Can hold a mixed stack of items',
  visible = true,
  anchorElement = null,
  contained = false,
  onSelectSlot,
  className,
  style,
}: SolidBundleTooltipProps): React.ReactElement {
  const rootRef = useRef<HTMLDivElement | null>(null);
  const [transform, setTransform] = useState<string | undefined>(undefined);
  const [positioned, setPositioned] = useState<boolean>(contained);

  const isEmpty = explicitEmpty ?? items.length === 0;
  const resolvedFillWidth =
    typeof fillWidth === 'number'
      ? `${Math.min(100, Math.max(0, fillWidth))}%`
      : fillWidth;

  useLayoutEffect(() => {
    if (contained) {
      setPositioned(true);
      setTransform(undefined);
      return;
    }
    if (!visible || !anchorElement || !rootRef.current) {
      setPositioned(false);
      return;
    }
    let raf1 = 0;
    let raf2 = 0;
    raf1 = requestAnimationFrame(() => {
      raf2 = requestAnimationFrame(() => {
        if (!anchorElement || !rootRef.current) return;
        const pos = computeOverlayAnchorPosition(
          anchorElement.getBoundingClientRect(),
          rootRef.current.getBoundingClientRect(),
          window.innerWidth,
        );
        setTransform(`translate3d(${pos.left}px, ${pos.top}px, 0)`);
        setPositioned(true);
      });
    });
    return () => {
      cancelAnimationFrame(raf1);
      cancelAnimationFrame(raf2);
    };
  }, [contained, visible, anchorElement, items.length, colorMode, name]);

  const panelClasses = ['e60b1025ddf47f293eb4', colorMode || ''].filter(Boolean).join(' ');
  const gridClasses = ['fc37a1cfcc4508363a9e', isEmpty ? 'a20e0b6e29af128182ea' : '']
    .filter(Boolean)
    .join(' ');
  const progressClasses = [
    'dfdaf178ef09ef9e9f88',
    isFull ? 'f4a1cabc72d736be0c96' : '',
    isEmpty ? 'bff84a7c4a8456d1423c' : '',
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <div
      ref={rootRef}
      data-testid="bundle-tooltip"
      className={['a6ab0ca082e2331631f3', contained ? 'solid-contained' : '', className ?? '']
        .filter(Boolean)
        .join(' ')}
      style={{
        opacity: visible && positioned ? 1 : 0,
        transform,
        ...style,
      }}
    >
      <div className={panelClasses} data-color-mode={colorMode || undefined}>
        <div className="d544b33f947bd74343af" />
        <div className="b14f1a6823948b5448b6">{name}</div>
        <div className="f27a611223eb5b3f6cf7" />
        <div className={gridClasses}>
          {hiddenAmount > 0 ? (
            <div className="ac562b9f900e0952d788">{`+${hiddenAmount}`}</div>
          ) : null}
          {items.map((item, idx) => {
            const isSelected = idx === selectedSlot;
            const showImg =
              item.shouldShowImage !== undefined ? item.shouldShowImage : Boolean(item.iconUrl);
            const showAmt =
              item.shouldShowAmount !== undefined
                ? item.shouldShowAmount
                : item.amount !== undefined && item.amount !== 1 && item.amount !== '1';
            return (
              <div
                key={idx}
                data-testid={`$.minecraft.bundle.slots[${idx}]`}
                className={['a87eee7b4c58a500f4fc', isSelected ? 'f0aee919fc148a14dc59' : '']
                  .filter(Boolean)
                  .join(' ')}
                style={onSelectSlot ? { cursor: 'pointer', pointerEvents: 'auto' } : undefined}
                onClick={onSelectSlot ? () => onSelectSlot(idx) : undefined}
              >
                {showImg && item.iconUrl ? (
                  <div
                    className="c681c3ee95fdc8d69926"
                    style={{ backgroundImage: `url("${resolveOreUrl(item.iconUrl)}")` }}
                  />
                ) : null}
                {showAmt ? <div className="eaa4d69ceb75622f9666">{item.amount}</div> : null}
              </div>
            );
          })}
        </div>
        {isEmpty ? <div className="a3d398aa8adf9153729b">{emptyDescription}</div> : null}
        <div className="f27a611223eb5b3f6cf7" />
        <div className={progressClasses}>
          <div className="ca777a1cc24118177da0" style={{ width: resolvedFillWidth }} />
          <div className="cc577941f171653052c1">{fillLabel}</div>
        </div>
      </div>
    </div>
  );
}

/* ==================== 3. split_amount_selector (`ys`) ==================== */

export interface SolidSplitAmountSelectorProps {
  /** CSS width string (e.g. `'50%'`) or 0..100 numeric percent */
  readonly fillWidth?: string | number;
  readonly amount?: number | string;
  readonly visible?: boolean;
  readonly anchorElement?: HTMLElement | null;
  /** Renders inline in document flow for gallery / card inspection */
  readonly contained?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `SolidSplitAmountSelector` (`gameplay-solid.js` `ys`).
 * 10.8rem progress slider showing active stack split fill width & numeric amount.
 */
export function SolidSplitAmountSelector({
  fillWidth = '50%',
  amount = 32,
  visible = true,
  anchorElement = null,
  contained = false,
  className,
  style,
}: SolidSplitAmountSelectorProps): React.ReactElement {
  const rootRef = useRef<HTMLDivElement | null>(null);
  const [transform, setTransform] = useState<string | undefined>(undefined);

  const resolvedFillWidth =
    typeof fillWidth === 'number'
      ? `${Math.min(100, Math.max(0, fillWidth))}%`
      : fillWidth;

  useLayoutEffect(() => {
    if (contained || !visible || !anchorElement || !rootRef.current) {
      setTransform(undefined);
      return;
    }
    const pos = computeOverlayAnchorPosition(
      anchorElement.getBoundingClientRect(),
      rootRef.current.getBoundingClientRect(),
      window.innerWidth,
    );
    setTransform(`translate3d(${pos.left}px, ${pos.top}px, 0)`);
  }, [contained, visible, anchorElement, amount, resolvedFillWidth]);

  const isVisible = visible && (contained || anchorElement !== null);

  return (
    <div
      ref={rootRef}
      className={['e61f0f8ad2a56a43c6ca', contained ? 'solid-contained' : '', className ?? '']
        .filter(Boolean)
        .join(' ')}
      style={{
        opacity: isVisible ? 1 : 0,
        transform,
        ...style,
      }}
    >
      <div className="bf6a954b94b234b4b034">
        <div className="a4e33b8ac94634cd0665" style={{ width: resolvedFillWidth }} />
        <div className="ec53dd45e72d28c85d4e">{amount}</div>
      </div>
    </div>
  );
}

/* ==================== 4. gameplay_tooltip (`Cs`) ==================== */

export interface SolidGameplayTooltipProps {
  /** Supports Bedrock `§0`–`§v` formatting codes, `§k` obfuscation, `§r` reset, and `\n` paragraphs */
  readonly text: string;
  readonly visible?: boolean;
  /** Bedrock 1.26.71 default hover delay is `400`ms; pass `0` for immediate display */
  readonly delayMs?: number;
  readonly anchorElement?: HTMLElement | null;
  /** Renders inline in document flow for gallery / card inspection */
  readonly contained?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `SolidGameplayTooltip` (`gameplay-solid.js` `Cs`).
 * 400ms hover delay + 28-code `§` formatting engine (`xs` tooltip palette) + 9-slice `--tooltipBorderImage*`.
 */
export function SolidGameplayTooltip({
  text,
  visible = true,
  delayMs = 400,
  anchorElement = null,
  contained = false,
  className,
  style,
}: SolidGameplayTooltipProps): React.ReactElement {
  const rootRef = useRef<HTMLDivElement | null>(null);
  const [delayElapsed, setDelayElapsed] = useState<boolean>(delayMs <= 0 || contained);
  const [transform, setTransform] = useState<string | undefined>(undefined);

  useEffect(() => {
    if (!visible || text === '') {
      setDelayElapsed(false);
      return;
    }
    if (delayMs <= 0) {
      setDelayElapsed(true);
      return;
    }
    setDelayElapsed(false);
    const id = window.setTimeout(() => setDelayElapsed(true), delayMs);
    return () => window.clearTimeout(id);
  }, [visible, text, anchorElement, delayMs]);

  const show = visible && delayElapsed && text !== '' && (contained || anchorElement !== null);

  useLayoutEffect(() => {
    if (contained || !show || !anchorElement || !rootRef.current) {
      setTransform(undefined);
      return;
    }
    const pos = computeOverlayAnchorPosition(
      anchorElement.getBoundingClientRect(),
      rootRef.current.getBoundingClientRect(),
      window.innerWidth,
    );
    setTransform(`translate3d(${pos.left}px, ${pos.top}px, 0)`);
  }, [contained, show, anchorElement, text]);

  return (
    <div
      ref={rootRef}
      className={['ac1f39c52a262a90b571', contained ? 'solid-contained' : '', className ?? '']
        .filter(Boolean)
        .join(' ')}
      style={{
        opacity: show ? 1 : 0,
        transform,
        ...style,
      }}
    >
      <div className="b30b2d7990b39fa4e114">
        {text !== '' ? <MinecraftFormattedText text={text} palette="tooltip" /> : null}
      </div>
    </div>
  );
}
