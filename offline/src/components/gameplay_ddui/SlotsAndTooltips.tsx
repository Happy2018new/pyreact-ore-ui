import React, { createContext, useCallback, useContext, useMemo, useRef, useState } from 'react';
import { useOptionalAnimation } from '../../core/animations';
import { buildGeoItemUrl } from '../../core/assets';
import type { Facet } from '../../core/facet';
import {
  GameplayPanel,
  GameplayScopeContainer,
  GameplayTypography,
  PanelSpacing,
  PanelText,
} from './PanelsAndContainers';
import {
  ContainerItemStatusType,
  useGameplayInputMode,
  useMaybeFacet,
  useSafeGameplaySound,
  type BundleColor,
  type BundleTooltipData,
  type ContainerItemData,
  type GameplayInputMode,
  type ItemSlotVariant,
} from './types';

/* ==================== Math Helpers (exact port of gameplay.js ET / CT) ==================== */

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

function hslToRgbCss(hDeg: number, sPct: number, lPct: number): string {
  const h = hDeg / 360;
  const s = sPct / 100;
  const l = lPct / 100;
  if (s === 0) {
    const g = Math.round(l * 255);
    return `rgb(${g}, ${g}, ${g})`;
  }
  const hue2rgb = (p: number, q: number, tIn: number): number => {
    let t = tIn;
    if (t < 0) t += 1;
    if (t > 1) t -= 1;
    if (t < 1 / 6) return p + (q - p) * 6 * t;
    if (t < 0.5) return q;
    if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6;
    return p;
  };
  const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
  const p = 2 * l - q;
  const r = Math.round(hue2rgb(p, q, h + 1 / 3) * 255);
  const g = Math.round(hue2rgb(p, q, h) * 255);
  const b = Math.round(hue2rgb(p, q, h - 1 / 3) * 255);
  return `rgb(${r}, ${g}, ${b})`;
}

function getBundleItemIdForColor(color: BundleColor = 'default'): string {
  switch (color) {
    case 'black': return 'black_bundle';
    case 'blue': return 'blue_bundle';
    case 'brown': return 'brown_bundle';
    case 'cyan': return 'cyan_bundle';
    case 'gray': return 'gray_bundle';
    case 'green': return 'green_bundle';
    case 'lightBlue': return 'light_blue_bundle';
    case 'lightGray': return 'light_gray_bundle';
    case 'lime': return 'lime_bundle';
    case 'magenta': return 'magenta_bundle';
    case 'orange': return 'orange_bundle';
    case 'pink': return 'pink_bundle';
    case 'purple': return 'purple_bundle';
    case 'red': return 'red_bundle';
    case 'white': return 'white_bundle';
    case 'yellow': return 'yellow_bundle';
    case 'default':
    default:
      return 'bundle';
  }
}

function hashItemColor(itemId: string): string {
  const palette = [
    '#3c8527', '#2e6be5', '#c87d2e', '#9a5cc6', '#2cbaa8',
    '#b4684d', '#d3791f', '#ca3636', '#6b8e23', '#5c7c99',
  ];
  let h = 0;
  for (let i = 0; i < itemId.length; i++) {
    h = (h * 31 + itemId.charCodeAt(i)) >>> 0;
  }
  return palette[h % palette.length];
}

function shortItemGlyph(itemId: string): string {
  const clean = itemId.replace(/^minecraft:/, '');
  const parts = clean.split('_').filter(Boolean);
  if (parts.length >= 2) {
    return (parts[0][0] + parts[1][0]).toUpperCase();
  }
  return clean.slice(0, 2).toUpperCase();
}

/* ==================== 10: GeoItemIcon ==================== */

export interface GeoItemIconProps {
  readonly itemID?: string | Facet<string>;
  readonly width?: number;
  readonly height?: number;
  readonly floating?: boolean;
  readonly hideShadow?: boolean;
  readonly bag?: string | Record<string, unknown>;
  readonly inline?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function GeoItemIcon({
  itemID,
  width = 64,
  height = 64,
  floating = false,
  hideShadow = false,
  bag,
  inline = false,
  className,
  style,
}: GeoItemIconProps): React.ReactElement | null {
  const resolvedId = useMaybeFacet(itemID, '');
  const [imgFailed, setImgFailed] = useState(false);

  const src = useMemo(() => {
    if (!resolvedId) return '';
    let parsedBag: Record<string, unknown> | undefined;
    if (typeof bag === 'string') {
      try {
        parsedBag = JSON.parse(bag) as Record<string, unknown>;
      } catch {
        parsedBag = undefined;
      }
    } else {
      parsedBag = bag;
    }
    return buildGeoItemUrl(resolvedId, { width, height, bag: parsedBag });
  }, [resolvedId, width, height, bag]);

  if (!resolvedId) {
    return <span className="gd-geo-item-icon gd-geo-item-icon--hidden" aria-hidden="true" />;
  }

  if (imgFailed) {
    return (
      <span
        className={[
          'gd-geo-item-fallback',
          inline ? 'gd-geo-item-icon--inline' : '',
          className ?? '',
        ]
          .filter(Boolean)
          .join(' ')}
        style={{ backgroundColor: hashItemColor(resolvedId), ...style }}
        title={resolvedId}
      >
        {shortItemGlyph(resolvedId)}
      </span>
    );
  }

  return (
    <img
      src={src}
      alt={resolvedId}
      draggable={false}
      onError={() => setImgFailed(true)}
      className={[
        'gd-geo-item-icon',
        inline ? 'gd-geo-item-icon--inline' : '',
        !hideShadow && !floating ? 'gd-geo-item-icon--shadow' : '',
        !hideShadow && floating ? 'gd-geo-item-icon--floating-shadow' : '',
        className ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
      style={style}
    />
  );
}

/* ==================== 11: ItemStackDisplay (Amount, StatusBar, OpenBundleOverlay) ==================== */

export interface ItemAmountBadgeProps {
  readonly amount?: number | Facet<number>;
}

export function ItemAmountBadge({ amount }: ItemAmountBadgeProps): React.ReactElement {
  const resolvedAmount = useMaybeFacet(amount, 0);
  const hidden = resolvedAmount < 2;
  const label = resolvedAmount > 100 ? '99+' : String(resolvedAmount);

  return (
    <div className={['gd-item-amount', hidden ? 'gd-item-amount--hidden' : ''].filter(Boolean).join(' ')}>
      {label}
    </div>
  );
}

export interface ItemStatusBarProps {
  readonly statusType: ContainerItemStatusType;
  readonly statusValue: number;
  readonly statusMax: number;
}

export function ItemStatusBar({
  statusType,
  statusValue,
  statusMax,
}: ItemStatusBarProps): React.ReactElement | null {
  if (statusType === ContainerItemStatusType.None || statusValue <= 0 || statusMax <= 0) {
    return null;
  }
  const t = Math.min(1, Math.max(0, statusValue / statusMax));

  let widthPct = '0%';
  let bgColor = '';

  if (statusType === ContainerItemStatusType.Damage) {
    // Exact Bedrock 15-step Damage durability bar (hue 106 -> 14)
    widthPct = `${lerp(100, 0, Math.floor(15 * t) / 15)}%`;
    const hue = lerp(106, 14, t);
    bgColor = hslToRgbCss(hue, 100, 50);
  } else if (statusType === ContainerItemStatusType.Fullness) {
    // Exact Bedrock 15-step Bundle fullness bar
    widthPct = `${lerp(0, 100, Math.ceil(15 * t) / 15)}%`;
    bgColor = t >= 1 ? 'rgb(255, 102, 102)' : 'rgb(102, 102, 255)';
  }

  return (
    <div className="gd-item-status-track">
      <div className="gd-item-status-fill" style={{ width: widthPct, backgroundColor: bgColor }} />
    </div>
  );
}

export interface OpenBundleSlotOverlayProps {
  readonly color?: BundleColor | Facet<BundleColor>;
  readonly children?: React.ReactNode;
}

export function OpenBundleSlotOverlay({
  color = 'default',
  children,
}: OpenBundleSlotOverlayProps): React.ReactElement {
  const resolvedColor = useMaybeFacet(color, 'default');
  const bundleId = getBundleItemIdForColor(resolvedColor);

  return (
    <>
      <div className="gd-open-bundle-layer">
        <GeoItemIcon itemID={bundleId} bag='{"#should_show_bundle_open_back":true}' />
      </div>
      <div className="gd-open-bundle-content">{children}</div>
      <div className="gd-open-bundle-layer">
        <GeoItemIcon itemID={bundleId} bag='{"#should_show_bundle_open_front":true}' />
      </div>
    </>
  );
}

export interface ItemStackDisplayProps {
  readonly item?: ContainerItemData | Facet<ContainerItemData>;
  readonly floating?: boolean;
  readonly color?: BundleColor;
}

export function ItemStackDisplay({
  item,
  floating = false,
  color,
}: ItemStackDisplayProps): React.ReactElement {
  const resolvedItem = useMaybeFacet<ContainerItemData>(item, { id: '', amount: 0 });
  const amount = resolvedItem.amount ?? 0;
  const statusType = resolvedItem.statusType ?? ContainerItemStatusType.None;
  const statusValue = resolvedItem.statusValue ?? 0;
  const statusMax = resolvedItem.statusMax ?? 1;

  const iconEl = <GeoItemIcon itemID={resolvedItem.id} floating={floating} />;

  return (
    <>
      {resolvedItem.isOpenBundle ? (
        <OpenBundleSlotOverlay color={color ?? resolvedItem.bundleColor ?? 'default'}>
          {iconEl}
        </OpenBundleSlotOverlay>
      ) : (
        iconEl
      )}
      <ItemAmountBadge amount={amount} />
      {statusValue > 0 && statusType !== ContainerItemStatusType.None && (
        <ItemStatusBar statusType={statusType} statusValue={statusValue} statusMax={statusMax} />
      )}
    </>
  );
}

/* ==================== 9: ItemSlot ==================== */

export interface ItemSlotProps {
  readonly item?: ContainerItemData | Facet<ContainerItemData>;
  readonly variant?: ItemSlotVariant;
  /** Optional fixed-grid column index (0..9). */
  readonly x?: number;
  /** Optional fixed-grid row index (0..3). */
  readonly y?: number;
  readonly container?: string;
  readonly index?: number;
  readonly disabled?: boolean;
  readonly selected?: boolean;
  readonly ghostItem?: boolean;
  readonly hovered?: boolean;
  readonly focused?: boolean;
  readonly touchSelected?: boolean;
  readonly inputMode?: GameplayInputMode;
  readonly onClick?: () => void;
  readonly onLongPress?: () => void;
  readonly onHoverChange?: (hovered: boolean) => void;
  readonly 'data-testid'?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly children?: React.ReactNode;
}

export function ItemSlot({
  item,
  variant = 'input',
  x,
  y,
  container,
  index,
  disabled = false,
  selected,
  ghostItem,
  hovered: controlledHovered,
  focused = false,
  touchSelected = false,
  inputMode,
  onClick,
  onLongPress,
  onHoverChange,
  'data-testid': testId,
  className,
  style,
  children,
}: ItemSlotProps): React.ReactElement {
  const resolvedItem = useMaybeFacet<ContainerItemData>(item, { id: '', amount: 0 });
  const { isTouch } = useGameplayInputMode(inputMode);
  const playSound = useSafeGameplaySound();
  const [internalHovered, setInternalHovered] = useState(false);
  const longPressTimerRef = useRef<number | null>(null);

  const isHovered = controlledHovered ?? internalHovered;
  const isSelected = selected ?? Boolean(resolvedItem.isSelectedRecipeSlot);
  const isGhost = ghostItem ?? Boolean(resolvedItem.isGhostItem);
  const isPositioned = x !== undefined && y !== undefined;

  const gridStyle: React.CSSProperties | undefined = isPositioned
    ? {
        transform: `translate3d(calc(var(--containerItemFullWidth) * ${x} + var(--outputOffsetX)), calc(var(--containerItemFullHeight) * ${y} + var(--outputOffsetY)), 0)`,
      }
    : undefined;

  const clearLongPress = (): void => {
    if (longPressTimerRef.current !== null) {
      window.clearTimeout(longPressTimerRef.current);
      longPressTimerRef.current = null;
    }
  };

  return (
    <div
      className={[
        'gd-item-slot',
        isPositioned ? 'gd-item-slot--grid-positioned' : '',
        variant === 'output' ? 'gd-item-slot--output' : '',
        variant === 'hotbar' ? 'gd-item-slot--hotbar' : '',
        disabled ? 'gd-item-slot--disabled' : '',
        isSelected ? 'gd-item-slot--selected' : '',
        isGhost ? 'gd-item-slot--ghost' : '',
        isHovered ? 'gd-item-slot--hovered' : '',
        focused ? 'gd-item-slot--focused' : '',
        touchSelected ? 'gd-item-slot--touch-selected' : '',
        className ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
      data-container={container}
      data-slot-index={index}
      data-testid={testId}
      style={{ ...gridStyle, ...style }}
      onMouseEnter={() => {
        setInternalHovered(true);
        onHoverChange?.(true);
      }}
      onMouseLeave={() => {
        setInternalHovered(false);
        onHoverChange?.(false);
        clearLongPress();
      }}
      onPointerDown={() => {
        if (isTouch && onLongPress && !disabled) {
          clearLongPress();
          longPressTimerRef.current = window.setTimeout(() => {
            onLongPress();
          }, 350);
        }
      }}
      onPointerUp={clearLongPress}
      onPointerCancel={clearLongPress}
      onClick={() => {
        if (disabled) return;
        playSound('random.click');
        onClick?.();
      }}
    >
      <ItemStackDisplay item={resolvedItem} />
      {touchSelected && <div className="gd-item-slot-touch-selection" />}
      {children}
    </div>
  );
}

/* ==================== 7: ContainerInventory & DetachedHotbar ==================== */

export interface DetachedHotbarProps {
  readonly items?: readonly (ContainerItemData | undefined)[];
  readonly selectedIndex?: number;
  readonly onSlotClick?: (index: number) => void;
  readonly absolute?: boolean;
  readonly inputMode?: GameplayInputMode;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function DetachedHotbar({
  items = [],
  selectedIndex,
  onSlotClick,
  absolute = false,
  inputMode,
  className,
  style,
}: DetachedHotbarProps): React.ReactElement {
  return (
    <div
      className={['gd-detached-hotbar', absolute ? 'gd-detached-hotbar--absolute' : '', className ?? '']
        .filter(Boolean)
        .join(' ')}
      style={style}
    >
      {Array.from({ length: 9 }, (_, i) => (
        <ItemSlot
          key={i}
          variant="hotbar"
          container="HotbarContainer"
          index={i}
          item={items[i]}
          selected={selectedIndex === i}
          inputMode={inputMode}
          onClick={() => onSlotClick?.(i)}
        />
      ))}
    </div>
  );
}

export interface ContainerInventoryProps {
  readonly detachedHotbar?: boolean;
  readonly stacked?: boolean;
  readonly title?: string;
  readonly colorMode?: string;
  readonly inventoryItems?: readonly (ContainerItemData | undefined)[];
  readonly hotbarItems?: readonly (ContainerItemData | undefined)[];
  readonly selectedSlot?: { readonly section: 'inventory' | 'hotbar'; readonly index: number } | null;
  readonly onSlotClick?: (section: 'inventory' | 'hotbar', index: number) => void;
  readonly inputMode?: GameplayInputMode;
  readonly 'data-testid'?: string;
}

export function ContainerInventory({
  detachedHotbar = false,
  stacked = true,
  title = 'Inventory',
  colorMode,
  inventoryItems = [],
  hotbarItems = [],
  selectedSlot = null,
  onSlotClick,
  inputMode,
  'data-testid': testId = 'container-inventory',
}: ContainerInventoryProps): React.ReactElement {
  const { isTouch } = useGameplayInputMode(inputMode);

  return (
    <div data-testid={testId} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: detachedHotbar ? '0.8rem' : 0 }}>
      <GameplayPanel colorMode={colorMode} stacked={stacked} inputMode={inputMode}>
        <PanelText text={title} />
        <PanelSpacing />
        {[0, 1, 2].map((row) => (
          <div key={row} className="gd-container-inventory-row">
            {Array.from({ length: 9 }, (_, col) => {
              const idx = row * 9 + col;
              const isSelected = selectedSlot?.section === 'inventory' && selectedSlot.index === idx;
              return (
                <ItemSlot
                  key={idx}
                  container="InventoryContainer"
                  index={idx}
                  item={inventoryItems[idx]}
                  touchSelected={isTouch && isSelected}
                  selected={!isTouch && isSelected}
                  inputMode={inputMode}
                  onClick={() => onSlotClick?.('inventory', idx)}
                />
              );
            })}
          </div>
        ))}
        {!detachedHotbar && (
          <>
            <PanelSpacing />
            <div className="gd-container-inventory-row">
              {Array.from({ length: 9 }, (_, col) => {
                const isSelected = selectedSlot?.section === 'hotbar' && selectedSlot.index === col;
                return (
                  <ItemSlot
                    key={col}
                    container="HotbarContainer"
                    index={col}
                    item={hotbarItems[col]}
                    touchSelected={isTouch && isSelected}
                    selected={!isTouch && isSelected}
                    inputMode={inputMode}
                    onClick={() => onSlotClick?.('hotbar', col)}
                  />
                );
              })}
            </div>
          </>
        )}
      </GameplayPanel>
      {detachedHotbar && (
        <GameplayScopeContainer colorMode={colorMode} inputMode={inputMode}>
          <DetachedHotbar
            items={hotbarItems}
            selectedIndex={selectedSlot?.section === 'hotbar' ? selectedSlot.index : undefined}
            onSlotClick={(i) => onSlotClick?.('hotbar', i)}
            inputMode={inputMode}
          />
        </GameplayScopeContainer>
      )}
    </div>
  );
}

/* ==================== 12: FloatingCursorItem & ItemTransferAnimator ==================== */

export interface FloatingCursorItemProps {
  readonly item?: ContainerItemData | Facet<ContainerItemData>;
  readonly x: number;
  readonly y: number;
  readonly mouseActive?: boolean;
  readonly contained?: boolean;
  readonly itemAnimationComponent?: React.ComponentType<{ readonly item: ContainerItemData }>;
}

export function FloatingCursorItem({
  item,
  x,
  y,
  mouseActive = true,
  contained = false,
  itemAnimationComponent: CustomAnim,
}: FloatingCursorItemProps): React.ReactElement {
  const resolvedItem = useMaybeFacet<ContainerItemData>(item, { id: '', amount: 0 });
  const visible = Boolean(resolvedItem.id) && (resolvedItem.amount ?? 1) !== 0;

  return (
    <div
      className={[
        'gd-floating-cursor-item',
        contained ? 'gd-floating-cursor-item--contained' : '',
        mouseActive ? 'gd-floating-cursor-item--mouse' : '',
        visible ? 'gd-floating-cursor-item--visible' : '',
      ]
        .filter(Boolean)
        .join(' ')}
      style={{ left: `${x}px`, top: `${y}px` }}
    >
      {CustomAnim ? <CustomAnim item={resolvedItem} /> : <ItemStackDisplay item={resolvedItem} floating />}
    </div>
  );
}

export interface ItemTransferAnimatorProps {
  readonly item: ContainerItemData;
  readonly from: { readonly x: number; readonly y: number };
  readonly to: { readonly x: number; readonly y: number };
  readonly active: boolean;
}

export function ItemTransferAnimator({
  item,
  from,
  to,
  active,
}: ItemTransferAnimatorProps): React.ReactElement {
  const anim = useOptionalAnimation();
  const animEnabled = anim ? anim.screenAnimationEnabled : true;
  const pos = active ? to : from;

  return (
    <div
      className="gd-item-transfer-ghost"
      style={{
        transform: `translate3d(${pos.x}px, ${pos.y}px, 0)`,
        opacity: active ? 1 : 0,
        transition: animEnabled ? 'transform 150ms cubic-bezier(0.29, 0.71, 0.48, 1), opacity 150ms ease-out' : 'none',
      }}
    >
      <ItemStackDisplay item={item} floating />
    </div>
  );
}

/* ==================== 13: GameplayTooltip ==================== */

const GameplayTooltipContext = createContext<{
  readonly text: string;
  readonly setText: (text: string) => void;
}>({
  text: '',
  setText: () => undefined,
});

export function GameplayTooltipProvider({
  children,
}: {
  readonly children: React.ReactNode;
}): React.ReactElement {
  const [text, setText] = useState('');
  const value = useMemo(() => ({ text, setText }), [text]);
  return (
    <GameplayTooltipContext.Provider value={value}>
      {children}
    </GameplayTooltipContext.Provider>
  );
}

export function useGameplayTooltipContext(): {
  readonly text: string;
  readonly setText: (text: string) => void;
} {
  return useContext(GameplayTooltipContext);
}

export interface GameplayTooltipProps {
  readonly text: string | Facet<string>;
  readonly innerRef?: React.Ref<HTMLDivElement>;
  readonly inputMode?: GameplayInputMode;
  /** Override touch suppression (useful for gallery preview). */
  readonly forceShow?: boolean;
  readonly 'data-testid'?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

function GameplayTooltipBase({
  text,
  innerRef,
  inputMode,
  forceShow = false,
  'data-testid': testId = 'gameplay-tooltip',
  className,
  style,
}: GameplayTooltipProps): React.ReactElement | null {
  const resolvedText = useMaybeFacet(text, '');
  const { isTouch } = useGameplayInputMode(inputMode);

  if (!resolvedText || (isTouch && !forceShow)) {
    return null;
  }

  return (
    <GameplayScopeContainer colorMode="tooltip" inputMode={inputMode}>
      <div
        ref={innerRef}
        className={['gd-gameplay-tooltip', className].filter(Boolean).join(' ')}
        data-testid={testId}
        style={style}
      >
        <GameplayTypography text={resolvedText} multiline />
      </div>
    </GameplayScopeContainer>
  );
}

export const GameplayTooltip = Object.assign(GameplayTooltipBase, {
  Provider: GameplayTooltipProvider,
});

/* ==================== 16: ProgressBarSlider ==================== */

export interface ProgressBarSliderProps {
  readonly semantic?: 'positive' | 'negative';
  readonly amount: number | Facet<number>;
  readonly max: number | Facet<number>;
  readonly isActive?: boolean | Facet<boolean>;
  readonly labelFormatter?: (amount: number, max: number) => string;
  readonly onChange?: (amount: number) => void;
  readonly 'data-testid'?: string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function ProgressBarSlider({
  semantic = 'positive',
  amount,
  max,
  isActive = false,
  labelFormatter,
  onChange,
  'data-testid': testId,
  className,
  style,
}: ProgressBarSliderProps): React.ReactElement {
  const resolvedAmount = useMaybeFacet(amount, 0);
  const resolvedMax = Math.max(1, useMaybeFacet(max, 64));
  const resolvedActive = useMaybeFacet(isActive, false);
  const barRef = useRef<HTMLDivElement>(null);

  const clamped = Math.min(resolvedMax, Math.max(0, resolvedAmount));
  const pct = (clamped / resolvedMax) * 100;
  const label = labelFormatter ? labelFormatter(clamped, resolvedMax) : `${clamped} / ${resolvedMax}`;

  const updateFromClientX = useCallback(
    (clientX: number) => {
      if (!onChange || !barRef.current) return;
      const rect = barRef.current.getBoundingClientRect();
      if (rect.width <= 0) return;
      const ratio = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width));
      onChange(Math.round(ratio * resolvedMax));
    },
    [onChange, resolvedMax],
  );

  return (
    <div
      ref={barRef}
      className={[
        'gd-progress-bar-slider',
        semantic === 'negative' ? 'gd-progress-bar-slider--negative' : '',
        resolvedActive ? 'gd-progress-bar-slider--active' : '',
        className ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
      data-testid={testId}
      style={{ cursor: onChange ? 'ew-resize' : undefined, ...style }}
      onPointerDown={(e) => {
        if (!onChange) return;
        e.currentTarget.setPointerCapture(e.pointerId);
        updateFromClientX(e.clientX);
      }}
      onPointerMove={(e) => {
        if (!onChange || e.buttons === 0) return;
        updateFromClientX(e.clientX);
      }}
    >
      <div
        className="gd-progress-bar-slider-fill"
        style={{
          width: `${pct}%`,
          opacity: clamped <= 0 ? 0 : 1,
        }}
      />
      <div className="gd-progress-bar-slider-label">{label}</div>
    </div>
  );
}

/* ==================== 14: BundleTooltip / BundlePanel / BundleItem ==================== */

export interface BundleItemProps {
  readonly item?: { readonly id: string; readonly name?: string; readonly amount?: number };
  readonly onClick?: () => void;
}

export function BundleItem({ item, onClick }: BundleItemProps): React.ReactElement {
  const playSound = useSafeGameplaySound();
  const amount = item?.amount ?? 0;

  return (
    <div
      className="gd-bundle-item-slot"
      title={item?.name ?? item?.id}
      onClick={() => {
        if (!item?.id) return;
        playSound('random.click');
        onClick?.();
      }}
    >
      {item?.id && <GeoItemIcon itemID={item.id} />}
      {amount >= 2 && <div className="gd-bundle-item-amount">{amount > 100 ? '99+' : amount}</div>}
    </div>
  );
}

export interface BundleTooltipProps {
  readonly bundle: BundleTooltipData;
  readonly inline?: boolean;
  readonly inputMode?: GameplayInputMode;
  readonly onSelectItem?: (index: number) => void;
  readonly 'data-testid'?: string;
}

export function BundleTooltip({
  bundle,
  inline = true,
  inputMode,
  onSelectItem,
  'data-testid': testId = 'bundle-tooltip',
}: BundleTooltipProps): React.ReactElement {
  const dyeScope = bundle.colorMode && bundle.colorMode !== 'default' ? bundle.colorMode : undefined;
  const isFull = bundle.weight >= bundle.capacity;
  const isEmpty = bundle.weight <= 0;

  // 4-column x up to 4-row grid (newest items at top-right via row-reverse)
  const visibleItems = bundle.items.slice(0, 16);
  const rowCount = Math.max(1, Math.min(4, Math.ceil(visibleItems.length / 4)));
  const rows: (typeof visibleItems[number] | undefined)[][] = [];
  for (let r = 0; r < rowCount; r++) {
    const row: (typeof visibleItems[number] | undefined)[] = [];
    for (let c = 0; c < 4; c++) {
      row.push(visibleItems[r * 4 + c]);
    }
    rows.push(row);
  }

  const anchorStyle: React.CSSProperties | undefined =
    !inline && bundle.anchor
      ? { left: `${bundle.anchor.x}px`, top: `${bundle.anchor.y}px` }
      : undefined;

  return (
    <GameplayScopeContainer colorMode={dyeScope} inputMode={inputMode}>
      <div
        className={['gd-bundle-tooltip-anchor', inline ? 'gd-bundle-tooltip-anchor--inline' : '']
          .filter(Boolean)
          .join(' ')}
        style={anchorStyle}
        data-testid={testId}
      >
        <div className="gd-bundle-tooltip-offset">
          <div className="gd-bundle-panel">
            <div className="gd-bundle-knot" aria-hidden="true" />
            <div className="gd-bundle-title">{bundle.name}</div>
            {visibleItems.length > 0 && (
              <>
                <div className="gd-bundle-spacing" />
                <div className="gd-bundle-grid">
                  {rows.map((row, rIdx) => (
                    <div key={rIdx} className="gd-bundle-row">
                      {row.map((it, cIdx) => (
                        <BundleItem
                          key={cIdx}
                          item={it}
                          onClick={() => onSelectItem?.(rIdx * 4 + cIdx)}
                        />
                      ))}
                    </div>
                  ))}
                </div>
              </>
            )}
            <div className="gd-bundle-spacing" />
            <ProgressBarSlider
              semantic={isFull ? 'negative' : 'positive'}
              amount={bundle.weight}
              max={bundle.capacity}
              isActive={isFull}
              labelFormatter={(amt, maxVal) =>
                isEmpty ? 'Empty' : amt >= maxVal ? 'Full' : `${amt}/${maxVal}`
              }
            />
          </div>
        </div>
      </div>
    </GameplayScopeContainer>
  );
}

/* ==================== 15: SplitAmountSelector ==================== */

export interface SplitAmountSelectorProps {
  readonly amount: number | Facet<number>;
  readonly max: number | Facet<number>;
  readonly isActive?: boolean | Facet<boolean>;
  readonly anchored?: boolean;
  readonly onChange?: (amount: number) => void;
  readonly 'data-testid'?: string;
}

export function SplitAmountSelector({
  amount,
  max,
  isActive = true,
  anchored = false,
  onChange,
  'data-testid': testId = 'split-amount-selector',
}: SplitAmountSelectorProps): React.ReactElement | null {
  const resolvedAmount = useMaybeFacet(amount, 1);
  const resolvedMax = Math.max(1, useMaybeFacet(max, 64));
  const resolvedActive = useMaybeFacet(isActive, true);

  if (!resolvedActive) return null;

  return (
    <div
      className={['gd-split-amount-selector', anchored ? 'gd-split-amount-selector--anchored' : '']
        .filter(Boolean)
        .join(' ')}
      data-testid={testId}
    >
      <ProgressBarSlider
        semantic="positive"
        amount={resolvedAmount}
        max={resolvedMax}
        isActive
        onChange={onChange}
        labelFormatter={(amt) => String(amt)}
      />
    </div>
  );
}

/* ==================== 17: ContainerProgressBar & ContainerText ==================== */

export interface ContainerProgressBarProps {
  readonly value: number | Facet<number>;
  readonly x?: number;
  readonly y?: number;
  readonly visible?: boolean | Facet<boolean>;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function ContainerProgressBar({
  value,
  x,
  y,
  visible = true,
  className,
  style,
}: ContainerProgressBarProps): React.ReactElement | null {
  const resolvedVal = Math.min(1, Math.max(0, useMaybeFacet(value, 0)));
  const isVisible = useMaybeFacet(visible, true);
  if (!isVisible) return null;

  const isPositioned = x !== undefined && y !== undefined;
  const posStyle: React.CSSProperties | undefined = isPositioned
    ? {
        position: 'absolute',
        top: 0,
        left: 0,
        transform: `translate3d(calc(var(--containerItemFullWidth) * ${x}), calc(var(--containerItemFullHeight) * ${y}), 0)`,
      }
    : undefined;

  return (
    <div
      className={['gd-container-progress-bar', className].filter(Boolean).join(' ')}
      style={{ ...posStyle, ...style }}
    >
      <div className="gd-container-progress-bar-fill" style={{ width: `${resolvedVal * 100}%` }} />
    </div>
  );
}

export interface ContainerTextProps {
  readonly text: string | Facet<string>;
  readonly x?: number;
  readonly y?: number;
  readonly hidden?: boolean | Facet<boolean>;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function ContainerText({
  text,
  x,
  y,
  hidden = false,
  className,
  style,
}: ContainerTextProps): React.ReactElement {
  const resolvedText = useMaybeFacet(text, '');
  const resolvedHidden = useMaybeFacet(hidden, false);
  const isPositioned = x !== undefined && y !== undefined;
  const posStyle: React.CSSProperties | undefined = isPositioned
    ? {
        position: 'absolute',
        top: 0,
        left: 0,
        transform: `translate3d(calc(var(--containerItemFullWidth) * ${x}), calc(var(--containerItemFullHeight) * ${y}), 0)`,
      }
    : undefined;

  return (
    <div
      className={[
        'gd-container-text',
        resolvedHidden ? 'gd-container-text--hidden' : '',
        className ?? '',
      ]
        .filter(Boolean)
        .join(' ')}
      style={{ ...posStyle, ...style }}
    >
      {resolvedText}
    </div>
  );
}

/* ==================== 18: OreProgressBar ==================== */

export interface OreProgressBarProps {
  readonly percentage: number | Facet<number>;
  readonly tall?: boolean;
  readonly fillColor?: string;
  readonly fillColorThresholds?: Readonly<Record<number, string>>;
  readonly fillComplement?: boolean | string;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

export function OreProgressBar({
  percentage,
  tall = false,
  fillColor,
  fillColorThresholds,
  fillComplement = false,
  className,
  style,
}: OreProgressBarProps): React.ReactElement {
  const resolvedPct = Math.min(1, Math.max(0, useMaybeFacet(percentage, 0)));

  let effectiveColor = fillColor ?? '#8cb3ff';
  if (fillColorThresholds) {
    const thresholds = Object.keys(fillColorThresholds)
      .map(Number)
      .filter((n) => !Number.isNaN(n))
      .sort((a, b) => a - b);
    for (const th of thresholds) {
      if (resolvedPct >= th) {
        effectiveColor = fillColorThresholds[th];
      }
    }
  }

  const complementColor =
    typeof fillComplement === 'string'
      ? fillComplement
      : fillComplement
        ? '#ffb366'
        : null;

  return (
    <div
      className={['gd-ore-progress-track', tall ? 'gd-ore-progress-track--tall' : '', className ?? '']
        .filter(Boolean)
        .join(' ')}
      style={style}
    >
      <div
        className="gd-ore-progress-fill"
        style={{ width: `${resolvedPct * 100}%`, backgroundColor: effectiveColor }}
      />
      {complementColor && resolvedPct < 1 && (
        <div
          className="gd-ore-progress-complement"
          style={{ width: `${(1 - resolvedPct) * 100}%`, backgroundColor: complementColor }}
        />
      )}
    </div>
  );
}

/* ==================== 19: GamepadFocusIndicator ==================== */

export interface GamepadFocusIndicatorProps {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
  readonly variant?: 'default' | 'inverted';
  readonly hidden?: boolean | Facet<boolean>;
  readonly animated?: boolean;
  readonly 'data-testid'?: string;
  readonly style?: React.CSSProperties;
}

export function GamepadFocusIndicator({
  x,
  y,
  width,
  height,
  variant = 'default',
  hidden = false,
  animated = true,
  'data-testid': testId = 'gamepad-focus-indicator',
  style,
}: GamepadFocusIndicatorProps): React.ReactElement {
  const resolvedHidden = useMaybeFacet(hidden, false);
  const anim = useOptionalAnimation();
  const animEnabled = animated && (anim ? anim.screenAnimationEnabled : true);

  return (
    <div
      className={[
        'gd-gamepad-focus-indicator',
        !resolvedHidden ? 'gd-gamepad-focus-indicator--visible' : '',
        animEnabled ? 'gd-gamepad-focus-indicator--animated' : '',
        variant === 'inverted' ? 'gd-gamepad-focus-indicator--inverted' : '',
      ]
        .filter(Boolean)
        .join(' ')}
      data-testid={testId}
      style={{
        left: `${x}px`,
        top: `${y}px`,
        width: `${width}px`,
        height: `${height}px`,
        ...style,
      }}
    />
  );
}
