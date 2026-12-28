import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { buildPaperDollUrl, resolveOreUrl } from '../../core/assets';
import {
  BUTTON_ICON_SOLID_GAMEPAD_GLYPHS,
  type SolidGamepadPlatform,
} from '../../generated/icons_menus';
import {
  getSolidShadowCss,
  SOLID_INTERNAL_HELPER_STYLES,
  SOLID_SHADOW_STYLES_BY_TAG,
} from '../../generated/solid_shadow_styles';
import {
  McContainerFixedGrid,
  McContainerIcon,
  McContainerSlot,
  McContainerSlotIconDecoration,
  McContainerSlots,
  McVirtualContainer,
} from './containers';
import { McPanel, McPanelSpacing, McPanelText } from './panels';
import { McPrimitiveInputText } from './primitives';
import { McScrollable, SolidScrollableGrid } from './scrolling';
import { SolidShadowHost } from './shadowHost';
import {
  SolidRecipeBookTabId,
  type SolidInputLegendEntry,
  type SolidLoomPattern,
  type SolidPanelColorMode,
  type SolidRecipeBookTab,
  type SolidRecipeBookToggleVariant,
  type SolidScrollbarMode,
  type SolidSlotItem,
  type SolidVisibleArea,
} from './types';

/* ==================== 1. internal_hotbar (SolidHotbar / Ga) ==================== */

const HOTBAR_SHADOW_CSS = SOLID_INTERNAL_HELPER_STYLES.SolidHotbar.css;

export interface SolidHotbarProps {
  readonly items: readonly SolidSlotItem[];
  readonly detached?: boolean;
  readonly focusedIndex?: number | null;
  readonly onSlotClick?: (index: number, item: SolidSlotItem, el: HTMLElement) => void;
  readonly onSlotFocus?: (index: number | null, item: SolidSlotItem | null, el: HTMLElement | null) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `SolidHotbar` (`gameplay-solid.js` `Ga`, Shadow CSS module `26239`).
 * Supports integrated inventory hotbar AND `.hotbar.detached` 9-slice floating hotbar (`--containerDetachedHotbar*`).
 */
export function SolidHotbar({
  items,
  detached = false,
  focusedIndex,
  onSlotClick,
  onSlotFocus,
  className,
  style,
}: SolidHotbarProps): React.ReactElement {
  return (
    <SolidShadowHost
      tag="div"
      shadowCss={HOTBAR_SHADOW_CSS}
      className={className}
      style={{ display: 'flex', ...style }}
      shadowContent={
        <div className={['hotbar', detached ? 'detached' : ''].filter(Boolean).join(' ')}>
          <McContainerSlots
            container="hotbarContainerItemsModel"
            items={items}
            columns={9}
            focusOffsetY="0.32"
            focusedIndex={focusedIndex}
            onSlotClick={onSlotClick}
            onSlotFocus={onSlotFocus}
          />
        </div>
      }
    />
  );
}

/* ==================== 2. mc-inventory ==================== */

const INVENTORY_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-inventory'].css;

export interface McInventoryProps {
  readonly title?: string;
  readonly inventoryItems: readonly SolidSlotItem[];
  readonly hotbarItems: readonly SolidSlotItem[];
  readonly columns?: number;
  readonly isNarrowScreen?: boolean;
  readonly isInventoryReplacedByRecipeBook?: boolean;
  readonly isScrollable?: boolean;
  readonly visibleHeight?: string;
  readonly scrollbarMode?: SolidScrollbarMode;
  readonly slot?: string;
  readonly onInventorySlotClick?: (index: number, item: SolidSlotItem, el: HTMLElement) => void;
  readonly onHotbarSlotClick?: (index: number, item: SolidSlotItem, el: HTMLElement) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-inventory` (`gameplay-solid.js`, Shadow CSS module `52834`).
 * Player inventory panel (`McPanel` + `McPanelText` + `SolidScrollableGrid`/`McContainerSlots` + integrated `SolidHotbar`).
 */
export function McInventory({
  title = 'Inventory',
  inventoryItems,
  hotbarItems,
  columns = 9,
  isNarrowScreen = false,
  isInventoryReplacedByRecipeBook = false,
  isScrollable = false,
  visibleHeight,
  scrollbarMode = 'auto',
  slot,
  onInventorySlotClick,
  onHotbarSlotClick,
  className,
  style,
}: McInventoryProps): React.ReactElement {
  return (
    <SolidShadowHost
      tag="mc-inventory"
      shadowCss={INVENTORY_SHADOW_CSS}
      className={className}
      style={style}
      hostAttributes={{ slot }}
      shadowContent={
        <McPanel>
          <McPanelText text={title} />
          <McPanelSpacing />
          <SolidScrollableGrid
            isScrollable={isScrollable}
            visibleHeight={visibleHeight}
            scrollbarMode={scrollbarMode}
          >
            <McContainerSlots
              container="inventoryContainerItemsModel"
              items={inventoryItems}
              columns={columns}
              focusHidden={isInventoryReplacedByRecipeBook}
              focusOffsetY="2"
              onSlotClick={onInventorySlotClick}
            />
          </SolidScrollableGrid>
          {!isNarrowScreen ? (
            <div>
              <div className="hotbarArea">
                <McPanelSpacing />
                <SolidHotbar
                  items={hotbarItems}
                  onSlotClick={onHotbarSlotClick}
                />
              </div>
            </div>
          ) : null}
        </McPanel>
      }
    />
  );
}

/* ==================== 3. mc-recipebook-open-close-toggle ==================== */

const RECIPEBOOK_TOGGLE_SHADOW_CSS =
  SOLID_SHADOW_STYLES_BY_TAG['mc-recipebook-open-close-toggle'].css;

const BOOK_FRAME_COUNT = 12;
const BOOK_FRAME_MS = 50;

export interface McRecipeBookOpenCloseToggleProps {
  readonly x?: number | string;
  readonly y?: number | string;
  readonly variant?: SolidRecipeBookToggleVariant;
  readonly detached?: boolean;
  readonly checked?: boolean;
  readonly defaultChecked?: boolean;
  readonly positioned?: boolean;
  readonly focused?: boolean;
  readonly onChange?: (open: boolean) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-recipebook-open-close-toggle` (`gameplay-solid.js`, Shadow CSS modules `83984` + `96140`).
 * Exact 12-frame (`1200% 100%`, `50ms/frame`) animated recipe book sprite toggle (`0 -> 6` open, `6 -> 11 -> 0` close).
 */
export function McRecipeBookOpenCloseToggle({
  x = 0,
  y = 0,
  variant = 'crafting-table',
  detached = false,
  checked: controlledChecked,
  defaultChecked = false,
  positioned = true,
  focused = false,
  onChange,
  className,
  style,
  hostRef,
}: McRecipeBookOpenCloseToggleProps): React.ReactElement {
  const [internalChecked, setInternalChecked] = useState(defaultChecked);
  const isOpen = controlledChecked !== undefined ? controlledChecked : internalChecked;

  const frameRef = useRef<number>(isOpen ? 6 : 0);
  const rafRef = useRef<number | null>(null);
  const userTriggeredRef = useRef<boolean>(false);
  const [bgPos, setBgPos] = useState<string>(() => `${((isOpen ? 6 : 0) / 11) * 100}% 0%`);

  const setFrame = useCallback((frame: number) => {
    frameRef.current = frame;
    setBgPos(`${(frame / (BOOK_FRAME_COUNT - 1)) * 100}% 0%`);
  }, []);

  useEffect(() => {
    const targetFrame = isOpen ? 6 : 0;
    const animate = userTriggeredRef.current;
    userTriggeredRef.current = false;

    if (rafRef.current !== null) {
      cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
    }

    const startFrame = animate ? (BOOK_FRAME_COUNT - frameRef.current) % BOOK_FRAME_COUNT : targetFrame;
    const delta = (targetFrame - startFrame + BOOK_FRAME_COUNT) % BOOK_FRAME_COUNT;
    if (delta === 0) {
      setFrame(targetFrame);
      return;
    }

    const stepCount = delta + 1;
    const totalDuration = BOOK_FRAME_MS * stepCount;
    const startTime = performance.now();

    const tick = (now: number): void => {
      const progress = Math.min(Math.max((now - startTime) / totalDuration, 0), 1);
      const step = Math.min(Math.floor(progress * stepCount), delta);
      setFrame((startFrame + step) % BOOK_FRAME_COUNT);
      if (progress < 1) {
        rafRef.current = requestAnimationFrame(tick);
      } else {
        rafRef.current = null;
      }
    };
    rafRef.current = requestAnimationFrame(tick);

    return () => {
      if (rafRef.current !== null) {
        cancelAnimationFrame(rafRef.current);
        rafRef.current = null;
      }
    };
  }, [isOpen, setFrame]);

  const toggle = useCallback(() => {
    const next = !isOpen;
    userTriggeredRef.current = true;
    if (controlledChecked === undefined) {
      setInternalChecked(next);
    }
    onChange?.(next);
  }, [isOpen, controlledChecked, onChange]);

  const hostClasses = [
    variant === 'inventory' ? 'inventory' : '',
    detached ? 'detached' : '',
    className ?? '',
  ]
    .filter(Boolean)
    .join(' ') || undefined;

  const hostStyle = useMemo(
    () =>
      ({
        '--containerSlotColumn': String(x),
        '--containerSlotRow': String(y),
        ...(positioned || detached ? {} : { position: 'relative', left: 'auto', top: 'auto' }),
        ...style,
      }) as React.CSSProperties,
    [x, y, positioned, detached, style],
  );

  return (
    <SolidShadowHost
      tag="mc-recipebook-open-close-toggle"
      shadowCss={RECIPEBOOK_TOGGLE_SHADOW_CSS}
      className={hostClasses}
      style={hostStyle}
      hostRef={hostRef}
      role="button"
      tabIndex={0}
      aria-label="Toggle Recipe Book"
      onClick={toggle}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          toggle();
        }
      }}
      hostAttributes={{
        'data-focused': focused ? '' : undefined,
      }}
      shadowContent={
        <>
          <div className="book" style={{ backgroundPosition: bgPos }} />
          <div className={['hitArea', isOpen ? 'open' : ''].filter(Boolean).join(' ')} />
        </>
      }
    />
  );
}

/* ==================== 4. mc-inventory-crafting ==================== */

const INVENTORY_CRAFTING_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-inventory-crafting'].css;

export interface McInventoryCraftingProps {
  readonly x?: number | string;
  readonly y?: number | string;
  readonly title?: string;
  readonly inputItems?: readonly [
    SolidSlotItem?,
    SolidSlotItem?,
    SolidSlotItem?,
    SolidSlotItem?,
  ];
  readonly outputItem?: SolidSlotItem;
  readonly recipeBookOpen?: boolean;
  readonly onToggleRecipeBook?: (open: boolean) => void;
  readonly onInputSlotClick?: (index: number) => void;
  readonly onOutputSlotClick?: () => void;
  readonly positioned?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-inventory-crafting` (`gameplay-solid.js`, Shadow CSS modules `83984` + `71315`).
 * 2x2 player crafting grid + inventory recipe book toggle + crafting arrow + preview output slot.
 */
export function McInventoryCrafting({
  x = 0,
  y = 0,
  title = 'Crafting',
  inputItems = [],
  outputItem,
  recipeBookOpen = false,
  onToggleRecipeBook,
  onInputSlotClick,
  onOutputSlotClick,
  positioned = true,
  className,
  style,
}: McInventoryCraftingProps): React.ReactElement {
  const hostStyle = useMemo(
    () =>
      ({
        '--containerSlotColumn': String(x),
        '--containerSlotRow': String(y),
        ...(positioned
          ? {}
          : {
              position: 'relative',
              left: 'auto',
              top: 'auto',
              width: 'calc(var(--containerItemWidth) * 4)',
              height: 'calc(var(--containerItemHeight) * 4)',
              display: 'block',
            }),
        ...style,
      }) as React.CSSProperties,
    [x, y, positioned, style],
  );

  return (
    <SolidShadowHost
      tag="mc-inventory-crafting"
      shadowCss={INVENTORY_CRAFTING_SHADOW_CSS}
      className={className}
      style={hostStyle}
      shadowContent={
        <>
          <div className="title">
            <McPanelText text={title} />
          </div>
          <div className="grid">
            <McContainerFixedGrid rows={3} columns={2} focusOffsetY="1">
              <McContainerSlot
                container="craftingInputContainerItemsModel"
                index={0}
                x={0}
                y={0}
                item={inputItems[0]}
                onClick={() => onInputSlotClick?.(0)}
              />
              <McContainerSlot
                container="craftingInputContainerItemsModel"
                index={1}
                x={1}
                y={0}
                item={inputItems[1]}
                onClick={() => onInputSlotClick?.(1)}
              />
              <McContainerSlot
                container="craftingInputContainerItemsModel"
                index={2}
                x={0}
                y={1}
                item={inputItems[2]}
                onClick={() => onInputSlotClick?.(2)}
              />
              <McContainerSlot
                container="craftingInputContainerItemsModel"
                index={3}
                x={1}
                y={1}
                item={inputItems[3]}
                onClick={() => onInputSlotClick?.(3)}
              />
              <McRecipeBookOpenCloseToggle
                x={0}
                y={2}
                variant="inventory"
                checked={recipeBookOpen}
                onChange={onToggleRecipeBook}
              />
            </McContainerFixedGrid>
          </div>
          <div className="arrow">
            <McContainerIcon type="arrow" />
          </div>
          <div className="output">
            <McContainerFixedGrid rows={1} columns={1} focusOffsetX="1" focusOffsetY="1">
              <McContainerSlot
                container="craftingOutputPreviewContainerItemsModel"
                index={0}
                x={0}
                y={0}
                item={outputItem}
                onClick={onOutputSlotClick}
              />
            </McContainerFixedGrid>
          </div>
        </>
      }
    />
  );
}

/* ==================== 5. mc-inventory-equipment (Light DOM) ==================== */

const ARMOR_SLOTS = ['helmet', 'chestplate', 'leggings', 'boots'] as const;

export interface McInventoryEquipmentProps {
  readonly x?: number | string;
  readonly y?: number | string;
  readonly items?: readonly [
    SolidSlotItem?,
    SolidSlotItem?,
    SolidSlotItem?,
    SolidSlotItem?,
  ];
  readonly positioned?: boolean;
  readonly onSlotClick?: (index: number) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-inventory-equipment` (`gameplay-solid.js`, Light DOM `.c0d6d901ea5613c5f0cd`).
 * 4-slot vertical armor column (helmet, chestplate, leggings, boots) with empty silhouette decorations.
 */
export function McInventoryEquipment({
  x = 0,
  y = 0,
  items = [],
  positioned = true,
  onSlotClick,
  className,
  style,
}: McInventoryEquipmentProps): React.ReactElement {
  const hostStyle = {
    '--containerSlotColumn': String(x),
    '--containerSlotRow': String(y),
    ...(positioned
      ? {}
      : {
          position: 'relative',
          left: 'auto',
          top: 'auto',
          width: 'var(--containerItemWidth)',
          height: 'calc(var(--containerItemHeight) * 4)',
          display: 'block',
        }),
    ...style,
  } as React.CSSProperties;

  return React.createElement(
    'mc-inventory-equipment',
    {
      className: ['c0d6d901ea5613c5f0cd', className ?? ''].filter(Boolean).join(' '),
      style: hostStyle,
    },
    ARMOR_SLOTS.map((variant, idx) => {
      const item = items[idx];
      const hasItem = Boolean(item?.iconUrl && item.shouldShowImage !== false);
      return (
        <McContainerSlot
          key={variant}
          container="armorContainerItemsModel"
          index={idx}
          x={0}
          y={idx}
          item={item}
          onClick={() => onSlotClick?.(idx)}
        >
          <McContainerSlotIconDecoration variant={variant} visible={!hasItem} />
        </McContainerSlot>
      );
    }),
  );
}

/* ==================== 6. mc-inventory-offhand-slot (Light DOM) ==================== */

export interface McInventoryOffhandSlotProps {
  readonly x?: number | string;
  readonly y?: number | string;
  readonly item?: SolidSlotItem;
  readonly positioned?: boolean;
  readonly onClick?: () => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-inventory-offhand-slot` (`gameplay-solid.js`, Light DOM `.f002dae163545d7f4bbd`).
 * Single offhand container slot with shield silhouette decoration when empty.
 */
export function McInventoryOffhandSlot({
  x = 0,
  y = 0,
  item,
  positioned = true,
  onClick,
  className,
  style,
}: McInventoryOffhandSlotProps): React.ReactElement {
  const hasItem = Boolean(item?.iconUrl && item.shouldShowImage !== false);
  return React.createElement(
    'mc-inventory-offhand-slot',
    {
      className: [positioned ? 'f002dae163545d7f4bbd' : '', className ?? '']
        .filter(Boolean)
        .join(' ') || undefined,
      style: positioned
        ? style
        : { position: 'relative', display: 'inline-block', ...style },
    },
    <McContainerSlot
      container="offhandContainerItemsModel"
      index={0}
      x={x}
      y={y}
      positioned={positioned}
      item={item}
      onClick={onClick}
    >
      <McContainerSlotIconDecoration variant="shield" visible={!hasItem} />
    </McContainerSlot>,
  );
}

/* ==================== 7. mc-paperdoll ==================== */

const PAPERDOLL_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-paperdoll'].css;

export interface McPaperdollProps {
  readonly x?: number | string;
  readonly y?: number | string;
  readonly skinKey?: string;
  readonly widthPx?: number;
  readonly heightPx?: number;
  readonly positioned?: boolean;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-paperdoll` (`gameplay-solid.js`, Shadow CSS modules `83984` + `43181`).
 * 3x4 slot area (`--containerPaperdollBorderImage*`) hosting live `paperdoll://` rendered player preview.
 */
export function McPaperdoll({
  x = 0,
  y = 0,
  skinKey = 'player',
  widthPx = 104,
  heightPx = 152,
  positioned = true,
  className,
  style,
}: McPaperdollProps): React.ReactElement {
  const dollUrl = useMemo(
    () =>
      buildPaperDollUrl(skinKey, {
        id: heightPx,
        width: widthPx,
        height: heightPx,
        referenceHeight: heightPx,
        bag: {
          use_live_player: true,
          rotation: 'custom_y_head_follow_mouse',
        },
      }),
    [skinKey, widthPx, heightPx],
  );

  const hostStyle = useMemo(
    () =>
      ({
        '--containerSlotColumn': String(x),
        '--containerSlotRow': String(y),
        ...(positioned
          ? {}
          : { position: 'relative', left: 'auto', top: 'auto', display: 'block' }),
        ...style,
      }) as React.CSSProperties,
    [x, y, positioned, style],
  );

  return (
    <SolidShadowHost
      tag="mc-paperdoll"
      shadowCss={PAPERDOLL_SHADOW_CSS}
      className={className}
      style={hostStyle}
      shadowContent={
        <img
          className="doll"
          src={dollUrl}
          alt="Player Paperdoll"
          style={{ objectFit: 'contain', imageRendering: 'pixelated' }}
        />
      }
    />
  );
}

/* ==================== 8. mc-anvil-name-input ==================== */

const ANVIL_NAME_INPUT_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-anvil-name-input'].css;

export interface McAnvilNameInputProps {
  readonly value?: string;
  readonly defaultValue?: string;
  readonly hasInputItem?: boolean;
  readonly placeholder?: string;
  readonly onInput?: (value: string) => void;
  readonly onChange?: (value: string) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-anvil-name-input` (`gameplay-solid.js`, Shadow CSS module `61785`).
 * 9-slot-wide (`calc(var(--containerItemWidth) * 9)`) anvil item rename bar wrapping `mc-primitive-input-text`.
 */
export function McAnvilNameInput({
  value,
  defaultValue = '',
  hasInputItem = true,
  placeholder = 'Item name',
  onInput,
  onChange,
  className,
  style,
}: McAnvilNameInputProps): React.ReactElement {
  return (
    <SolidShadowHost
      tag="mc-anvil-name-input"
      shadowCss={ANVIL_NAME_INPUT_SHADOW_CSS}
      className={className}
      style={style}
      shadowContent={
        <McPrimitiveInputText
          value={value}
          defaultValue={defaultValue}
          disabled={!hasInputItem}
          placeholder={placeholder}
          onInput={onInput}
          onChange={onChange}
        />
      }
    />
  );
}

/* ==================== 9. mc-loom-patterns ==================== */

const LOOM_PATTERNS_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-loom-patterns'].css;

export interface McLoomPatternsProps {
  readonly patterns: readonly SolidLoomPattern[];
  readonly selectedIndex?: number | null;
  readonly columns?: number;
  readonly onSelectPattern?: (index: number, pattern: SolidLoomPattern) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-loom-patterns` (`gameplay-solid.js`, Shadow CSS module `40777`).
 * 6-column banner pattern grid with `.pattern`, `[data-focused]`, `.selected`, and `.image`.
 */
export function McLoomPatterns({
  patterns,
  selectedIndex,
  columns = 6,
  onSelectPattern,
  className,
  style,
}: McLoomPatternsProps): React.ReactElement {
  const [hoveredIdx, setHoveredIdx] = useState<number | null>(null);

  const hostStyle = useMemo(
    () =>
      ({
        '--loomPatternColumns': String(columns),
        ...style,
      }) as React.CSSProperties,
    [columns, style],
  );

  return (
    <SolidShadowHost
      tag="mc-loom-patterns"
      shadowCss={LOOM_PATTERNS_SHADOW_CSS}
      className={className}
      style={hostStyle}
      shadowContent={patterns.map((pattern, idx) => {
        const isSelected =
          selectedIndex !== undefined ? selectedIndex === idx : Boolean(pattern.isSelected);
        const isFocused = hoveredIdx === idx;
        return (
          <div
            key={pattern.id}
            className={['pattern', isSelected ? 'selected' : ''].filter(Boolean).join(' ')}
            data-focused={isFocused ? '' : undefined}
            title={pattern.name}
            onMouseEnter={() => setHoveredIdx(idx)}
            onMouseLeave={() => setHoveredIdx((cur) => (cur === idx ? null : cur))}
            onClick={() => onSelectPattern?.(idx, pattern)}
          >
            <div
              className="image"
              style={{ backgroundImage: `url("${resolveOreUrl(pattern.iconUrl)}")` }}
            />
          </div>
        );
      })}
    />
  );
}

/* ==================== 10. mc-input-legend ==================== */

const INPUT_LEGEND_SHADOW_CSS = getSolidShadowCss('mc-input-legend');

export interface McInputLegendProps {
  readonly entries: readonly SolidInputLegendEntry[];
  readonly platform?: SolidGamepadPlatform;
  readonly visible?: boolean;
  /** Renders with `position: relative` inside a preview container instead of full-viewport `position: fixed` */
  readonly contained?: boolean;
  readonly safeZoneStyle?: React.CSSProperties;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-input-legend` (`gameplay-solid.js`, Shadow CSS module `80420` + 24 dynamic glyph rules).
 * Multi-platform gamepad hint bar (`xbox`, `ps4`, `ps5`, `switch` x 24 glyphs from `BUTTON_ICON_SOLID_GAMEPAD_GLYPHS`).
 * Splits `ButtonB` into `.leftContainer` (`.sideBack`) and all action buttons into `.rightContainer` (`.sideAction`).
 */
export function McInputLegend({
  entries,
  platform = 'xbox',
  visible = true,
  contained = false,
  safeZoneStyle,
  className,
  style,
}: McInputLegendProps): React.ReactElement {
  const glyphVars = useMemo(() => {
    const glyphSet = BUTTON_ICON_SOLID_GAMEPAD_GLYPHS[platform];
    const vars: Record<string, string> = {};
    for (const [buttonName, meta] of Object.entries(glyphSet)) {
      vars[`--glyph-${buttonName}-image`] = `url(${meta.url})`;
      vars[`--glyph-${buttonName}-width`] = `${meta.width / 5}rem`;
      vars[`--glyph-${buttonName}-height`] = `${meta.height / 5}rem`;
    }
    return vars as React.CSSProperties;
  }, [platform]);

  const hostStyle: React.CSSProperties = contained
    ? {
        position: 'relative',
        inset: 'auto',
        zIndex: 'auto',
        width: '100%',
        minHeight: '4.8rem',
        ...style,
      }
    : { ...style };

  const renderEntry = (entry: SolidInputLegendEntry, idx: number, side: 'left' | 'right') => {
    const isBack = entry.button === 'ButtonB';
    const sideClass = isBack ? 'sideBack' : 'sideAction';
    return (
      <div key={`${side}-${idx}-${entry.button}`} className={`entry ${sideClass}`}>
        <div className={`glyph glyph${entry.button}`} />
        <div className="label">{entry.label}</div>
      </div>
    );
  };

  return (
    <SolidShadowHost
      tag="mc-input-legend"
      shadowCss={INPUT_LEGEND_SHADOW_CSS}
      className={['dark', className ?? ''].filter(Boolean).join(' ')}
      style={hostStyle}
      hostAttributes={{ 'data-color-mode': 'dark' }}
      shadowContent={
        <div
          className={['wrapper', !visible ? 'hidden' : ''].filter(Boolean).join(' ')}
          style={{
            ...glyphVars,
            ...(contained ? { position: 'relative' } : {}),
            ...safeZoneStyle,
          }}
        >
          <div className="innerWrapper">
            <div className="leftContainer">
              {entries.map((entry, idx) => renderEntry(entry, idx, 'left'))}
            </div>
            <div className="rightContainer">
              {entries.map((entry, idx) => renderEntry(entry, idx, 'right'))}
            </div>
          </div>
        </div>
      }
    />
  );
}

/* ==================== 11. mc-recipebook-craftable-toggle ==================== */

const CRAFTABLE_TOGGLE_SHADOW_CSS =
  SOLID_SHADOW_STYLES_BY_TAG['mc-recipebook-craftable-toggle'].css;

export interface McRecipeBookCraftableToggleProps {
  readonly checked?: boolean;
  readonly defaultChecked?: boolean;
  readonly focusOffsetX?: number | string;
  readonly focusOffsetY?: number | string;
  readonly focused?: boolean;
  readonly onChange?: (checked: boolean) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
  readonly hostRef?: React.Ref<HTMLElement>;
}

/**
 * Bedrock 1.26.71 `mc-recipebook-craftable-toggle` (`gameplay-solid.js`, Shadow CSS module `15429`).
 * Toggleable craftable-only filter latch (`default` vs `active` 9-slice frame + sliding icon offset).
 */
export function McRecipeBookCraftableToggle({
  checked: controlledChecked,
  defaultChecked = false,
  focusOffsetX = 0,
  focusOffsetY = 0,
  focused = false,
  onChange,
  className,
  style,
  hostRef,
}: McRecipeBookCraftableToggleProps): React.ReactElement {
  const [internalChecked, setInternalChecked] = useState(defaultChecked);
  const isChecked = controlledChecked !== undefined ? controlledChecked : internalChecked;

  const toggle = useCallback(() => {
    const next = !isChecked;
    if (controlledChecked === undefined) {
      setInternalChecked(next);
    }
    onChange?.(next);
  }, [isChecked, controlledChecked, onChange]);

  return (
    <SolidShadowHost
      tag="mc-recipebook-craftable-toggle"
      shadowCss={CRAFTABLE_TOGGLE_SHADOW_CSS}
      className={className}
      style={style}
      hostRef={hostRef}
      role="switch"
      tabIndex={0}
      aria-checked={isChecked}
      aria-label="Filter craftable recipes"
      onClick={toggle}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          toggle();
        }
      }}
      hostAttributes={{
        'focus-offset-x': focusOffsetX,
        'focus-offset-y': focusOffsetY,
        'data-focused': focused ? '' : undefined,
      }}
      shadowContent={
        <div className={['latch', isChecked ? 'checked' : ''].filter(Boolean).join(' ')}>
          <div className="frame default" />
          <div className="frame active" />
          <div className="icon" />
        </div>
      }
    />
  );
}

/* ==================== 12. mc-recipebook-search ==================== */

const RECIPEBOOK_SEARCH_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-recipebook-search'].css;

export interface McRecipeBookSearchProps {
  readonly value?: string;
  readonly defaultValue?: string;
  readonly placeholder?: string;
  readonly onInput?: (value: string) => void;
  readonly onChange?: (value: string) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-recipebook-search` (`gameplay-solid.js`, Shadow CSS module `25956`).
 * Wraps `mc-primitive-input-text` (`icon="search"`, `placeholder="Search..."`) + `mc-panel-spacing`.
 */
export function McRecipeBookSearch({
  value,
  defaultValue = '',
  placeholder = 'Search...',
  onInput,
  onChange,
  className,
  style,
}: McRecipeBookSearchProps): React.ReactElement {
  return (
    <SolidShadowHost
      tag="mc-recipebook-search"
      shadowCss={RECIPEBOOK_SEARCH_SHADOW_CSS}
      className={className}
      style={style}
      shadowContent={
        <>
          <McPrimitiveInputText
            value={value}
            defaultValue={defaultValue}
            placeholder={placeholder}
            icon="search"
            onInput={onInput}
            onChange={onChange}
          />
          <McPanelSpacing />
        </>
      }
    />
  );
}

/* ==================== 13. mc-recipebook-tabs ==================== */

const RECIPEBOOK_TABS_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-recipebook-tabs'].css;

export const DEFAULT_RECIPE_BOOK_TABS: readonly SolidRecipeBookTab[] = [
  { id: SolidRecipeBookTabId.RecipeSearch, index: 0, label: 'Search', icon: 'search' },
  { id: SolidRecipeBookTabId.RecipeConstruction, index: 1, label: 'Construction', icon: 'construction' },
  { id: SolidRecipeBookTabId.RecipeEquipment, index: 2, label: 'Equipment', icon: 'equipment' },
  { id: SolidRecipeBookTabId.RecipeItems, index: 3, label: 'Items', icon: 'items' },
  { id: SolidRecipeBookTabId.RecipeNature, index: 4, label: 'Nature', icon: 'nature' },
];

export interface McRecipeBookTabsProps {
  readonly tabs?: readonly SolidRecipeBookTab[];
  readonly selectedTab?: SolidRecipeBookTabId;
  readonly vertical?: boolean;
  /** When `true`, overrides absolute strip offset for standalone inline gallery preview */
  readonly standalone?: boolean;
  readonly onSelectTab?: (tab: SolidRecipeBookTab) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-recipebook-tabs` (`gameplay-solid.js`, Shadow CSS module `64992`).
 * Horizontal (wide) and `.vertical` (narrow) category tabs with 5 category icons & tucked inactive frames.
 */
export function McRecipeBookTabs({
  tabs = DEFAULT_RECIPE_BOOK_TABS,
  selectedTab = SolidRecipeBookTabId.RecipeSearch,
  vertical = false,
  standalone = false,
  onSelectTab,
  className,
  style,
}: McRecipeBookTabsProps): React.ReactElement {
  const [hoveredIdx, setHoveredIdx] = useState<number | null>(null);

  const hostStyle: React.CSSProperties | undefined = standalone
    ? { position: 'relative', top: 'auto', left: 'auto', ...style }
    : style;

  return (
    <SolidShadowHost
      tag="mc-recipebook-tabs"
      shadowCss={RECIPEBOOK_TABS_SHADOW_CSS}
      className={[vertical ? 'vertical' : '', className ?? ''].filter(Boolean).join(' ') || undefined}
      style={hostStyle}
      shadowContent={tabs.map((tab) => {
        const isSelected = tab.id === selectedTab;
        const isFocused = hoveredIdx === tab.index;
        return (
          <div
            key={tab.id}
            className="tabWrapper"
            data-focused={isFocused ? '' : undefined}
            title={tab.label}
            onMouseEnter={() => setHoveredIdx(tab.index)}
            onMouseLeave={() => setHoveredIdx((cur) => (cur === tab.index ? null : cur))}
            onClick={() => onSelectTab?.(tab)}
          >
            <div className={['tab', isSelected ? 'selected' : ''].filter(Boolean).join(' ')}>
              <div className={`icon ${tab.icon}`} />
            </div>
          </div>
        );
      })}
    />
  );
}

/* ==================== 14. mc-recipebook ==================== */

const RECIPEBOOK_SHADOW_CSS = SOLID_SHADOW_STYLES_BY_TAG['mc-recipebook'].css;

export interface McRecipeBookProps {
  readonly colorMode?: SolidPanelColorMode | string;
  readonly open?: boolean;
  readonly parked?: boolean;
  readonly isNarrowScreen?: boolean;
  readonly tabs?: readonly SolidRecipeBookTab[];
  readonly selectedTab?: SolidRecipeBookTabId;
  readonly filtering?: boolean;
  readonly searchString?: string;
  readonly items: readonly SolidSlotItem[];
  readonly columns?: number;
  readonly visibleHeight?: string;
  readonly scrollbarMode?: SolidScrollbarMode;
  readonly slot?: string;
  readonly onSelectTab?: (tab: SolidRecipeBookTab) => void;
  readonly onToggleFiltering?: (filtering: boolean) => void;
  readonly onSearchChange?: (query: string) => void;
  readonly onSlotClick?: (index: number, item: SolidSlotItem, el: HTMLElement) => void;
  readonly className?: string;
  readonly style?: React.CSSProperties;
}

/**
 * Bedrock 1.26.71 `mc-recipebook` (`gameplay-solid.js`, Shadow CSS module `25753`).
 * Complete Recipe Book panel composing `mc-panel`, `mc-recipebook-tabs`, `.tabLabel`,
 * `mc-recipebook-craftable-toggle`, `mc-recipebook-search`, `mc-scrollable`, and `mc-virtual-container`.
 */
export function McRecipeBook({
  colorMode = 'recipeBook',
  open = true,
  parked = false,
  isNarrowScreen = false,
  tabs = DEFAULT_RECIPE_BOOK_TABS,
  selectedTab: controlledTab,
  filtering: controlledFiltering,
  searchString: controlledSearch,
  items,
  columns = 5,
  visibleHeight = '19rem',
  scrollbarMode = 'auto',
  slot,
  onSelectTab,
  onToggleFiltering,
  onSearchChange,
  onSlotClick,
  className,
  style,
}: McRecipeBookProps): React.ReactElement {
  const [internalTab, setInternalTab] = useState<SolidRecipeBookTabId>(
    controlledTab ?? SolidRecipeBookTabId.RecipeSearch,
  );
  const [internalFiltering, setInternalFiltering] = useState<boolean>(
    controlledFiltering ?? false,
  );
  const [internalSearch, setInternalSearch] = useState<string>(controlledSearch ?? '');
  const [visibleArea, setVisibleArea] = useState<SolidVisibleArea>({ top: 0, height: 190 });

  const activeTabId = controlledTab !== undefined ? controlledTab : internalTab;
  const isFiltering = controlledFiltering !== undefined ? controlledFiltering : internalFiltering;
  const searchVal = controlledSearch !== undefined ? controlledSearch : internalSearch;

  const activeTab = useMemo(
    () => tabs.find((t) => t.id === activeTabId) ?? tabs[0],
    [tabs, activeTabId],
  );

  const isSearchTab =
    activeTabId === SolidRecipeBookTabId.RecipeSearch ||
    activeTabId === SolidRecipeBookTabId.ItemSearch;

  const filteredItems = useMemo(() => {
    return items.filter((item) => {
      if (isFiltering && item.isDisabled) return false;
      if (isSearchTab && searchVal.trim() !== '') {
        const hay = `${item.name ?? ''} ${item.tooltipText ?? ''}`.toLowerCase();
        return hay.includes(searchVal.trim().toLowerCase());
      }
      return true;
    });
  }, [items, isFiltering, isSearchTab, searchVal]);

  const handleSelectTab = useCallback(
    (tab: SolidRecipeBookTab) => {
      if (controlledTab === undefined) setInternalTab(tab.id);
      onSelectTab?.(tab);
    },
    [controlledTab, onSelectTab],
  );

  const handleToggleFilter = useCallback(
    (next: boolean) => {
      if (controlledFiltering === undefined) setInternalFiltering(next);
      onToggleFiltering?.(next);
    },
    [controlledFiltering, onToggleFiltering],
  );

  const handleSearchInput = useCallback(
    (next: string) => {
      if (controlledSearch === undefined) setInternalSearch(next);
      onSearchChange?.(next);
    },
    [controlledSearch, onSearchChange],
  );

  const hostStyle: React.CSSProperties = {
    ...(parked || !open ? { visibility: 'hidden', pointerEvents: 'none' } : {}),
    ...style,
  };

  return (
    <SolidShadowHost
      tag="mc-recipebook"
      shadowCss={RECIPEBOOK_SHADOW_CSS}
      className={[colorMode, className ?? ''].filter(Boolean).join(' ') || undefined}
      style={hostStyle}
      hostAttributes={{
        'data-color-mode': colorMode || undefined,
        'data-open': open ? '' : undefined,
        'data-parked': parked ? '' : undefined,
        slot,
      }}
      shadowContent={
        <McPanel>
          <McRecipeBookTabs
            tabs={tabs}
            selectedTab={activeTabId}
            vertical={isNarrowScreen}
            onSelectTab={handleSelectTab}
          />
          <div className="header">
            <div className="tabLabel">{activeTab?.label ?? 'Recipes'}</div>
            <McRecipeBookCraftableToggle
              focusOffsetX={Math.max(0, columns - 1)}
              checked={isFiltering}
              onChange={handleToggleFilter}
            />
          </div>
          <McPanelSpacing />
          <div className="recipes" style={{ height: visibleHeight }}>
            {isSearchTab ? (
              <McRecipeBookSearch
                value={searchVal}
                onInput={handleSearchInput}
              />
            ) : null}
            <McScrollable
              scrollbarMode={scrollbarMode}
              onVisibleAreaChange={setVisibleArea}
            >
              <McVirtualContainer
                container="recipeBookContainerItemsModel"
                items={filteredItems}
                columns={columns}
                slotCount={filteredItems.length}
                scrollViewTop={visibleArea.top}
                scrollViewHeight={visibleArea.height}
                focusOffsetY="0.58"
                onSlotClick={onSlotClick}
              />
            </McScrollable>
          </div>
        </McPanel>
      }
    />
  );
}
