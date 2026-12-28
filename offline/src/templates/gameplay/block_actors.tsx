import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  McAnvilNameInput,
  McContainer,
  McContainerFixedGrid,
  McContainerIcon,
  McContainerSlot,
  McContainerSlotIconDecoration,
  McContainerSlotProgressDecoration,
  McFocusGrid,
  McInputLegend,
  McInventory,
  McLabel,
  McLayout,
  McLoomPatterns,
  McPanel,
  McPanelCloseButton,
  McPanelDecoration,
  McPanelSpacing,
  McPanelText,
  McRecipeBook,
  McRecipeBookOpenCloseToggle,
  McScrollable,
  SolidBundleTooltip,
  SolidGameplayTooltip,
  SolidHotbar,
  SolidRecipeBookTabId,
  SolidThemeScope,
  type SolidSlotItem,
} from '../../components/solid';
import type { T2TemplateRenderContext } from '../types';
import {
  ANVIL_DAMAGE_MODES,
  COPPER_CHEST_OXIDATION_MODES,
  L,
  SHULKER_BOX_COLOR_MODES,
  buildSlotGrid,
  createBarrelItems,
  createChestItems,
  createContainerInputLegend,
  createDispenserItems,
  createDropperItems,
  createEnderChestItems,
  createHopperItems,
  createLoomPatterns,
  createPlayerHotbarItems,
  createPlayerInventoryItems,
  createRecipeBookTabs,
  createRecipeCatalog,
  createShulkerEndgameItems,
  createTrappedChestItems,
  emptySlot,
  makeItem,
  resolveResponsiveFlags,
  useGameplayTemplateSound,
  useSolidHoverTooltip,
  type RichSolidSlotItem,
} from './fixtures';
import './styles.css';

/* ==================== Shared SolidJS Container Screen Shell ==================== */

export interface SolidGameplayScreenShellProps {
  readonly ctx: T2TemplateRenderContext;
  readonly stageTheme?: 'default' | 'dark' | 'nether' | 'end';
  readonly toolbar?: React.ReactNode;
  readonly statusText?: string;
  readonly sidePanel?: boolean;
  readonly sidePanelSlot?: React.ReactNode;
  readonly withRecipeBook?: boolean;
  readonly recipeBookSlot?: React.ReactNode;
  readonly inventoryReplaced?: boolean;
  readonly detachedRecipeBookToggle?: React.ReactNode;
  readonly showInventory?: boolean;
  readonly inventoryItems: readonly RichSolidSlotItem[];
  readonly hotbarItems: readonly RichSolidSlotItem[];
  readonly hoveredItem: RichSolidSlotItem | null;
  readonly hoveredAnchor: HTMLElement | null;
  readonly onStageMouseMove?: React.MouseEventHandler<HTMLDivElement>;
  readonly onStageMouseLeave?: React.MouseEventHandler<HTMLDivElement>;
  readonly onInventorySlotClick?: (index: number, item: SolidSlotItem, el: HTMLElement) => void;
  readonly onHotbarSlotClick?: (index: number, item: SolidSlotItem, el: HTMLElement) => void;
  readonly children: React.ReactNode;
}

export function SolidGameplayScreenShell({
  ctx,
  stageTheme = 'default',
  toolbar: _toolbar,
  statusText: _statusText,
  sidePanel = false,
  sidePanelSlot,
  withRecipeBook = false,
  recipeBookSlot,
  inventoryReplaced = false,
  detachedRecipeBookToggle,
  showInventory = true,
  inventoryItems,
  hotbarItems,
  hoveredItem,
  hoveredAnchor,
  onStageMouseMove,
  onStageMouseLeave,
  onInventorySlotClick,
  onHotbarSlotClick,
  children,
}: SolidGameplayScreenShellProps): React.ReactElement {
  const { isTouch, isGamepad, isNarrow, isPocket, scrollbarMode } = resolveResponsiveFlags(ctx);
  const [bundlePreviewSlot, setBundlePreviewSlot] = useState(0);

  const stageClass = [
    'gp-stage',
    stageTheme !== 'default' ? `gp-stage--${stageTheme}` : '',
  ]
    .filter(Boolean)
    .join(' ');

  const viewportClass = [
    'gp-solid-viewport',
    withRecipeBook ? 'gp-solid-viewport--with-recipebook' : '',
    isNarrow ? 'gp-solid-viewport--narrow' : '',
  ]
    .filter(Boolean)
    .join(' ');

  const legendEntries = useMemo(() => createContainerInputLegend(ctx.locale), [ctx.locale]);

  return (
    <div
      className={stageClass}
      onMouseMove={onStageMouseMove}
      onMouseLeave={onStageMouseLeave}
    >
      <div className={viewportClass}>
        <SolidThemeScope
          pocket={isPocket}
          largerTouchAreas={isTouch}
          className="gp-solid-scope"
        >
          <McLayout
            contained
            sidePanel={sidePanel}
            withRecipeBook={withRecipeBook}
            isNarrowScreen={isNarrow}
            inventoryReplaced={inventoryReplaced}
            hasLargeSlots={isTouch}
            className={['gp-solid-layout', isNarrow ? 'gp-solid-layout--narrow' : '']
              .filter(Boolean)
              .join(' ')}
            sidePanelSlot={sidePanelSlot}
            recipeBookSlot={recipeBookSlot}
            detachedRecipeBookToggle={detachedRecipeBookToggle}
            detachedHotbar={
              showInventory ? (
                <SolidHotbar
                  detached
                  items={hotbarItems}
                  onSlotClick={onHotbarSlotClick}
                />
              ) : undefined
            }
            inventorySlot={
              showInventory ? (
                <McInventory
                  title={L(ctx.locale, '物品栏', 'Inventory')}
                  inventoryItems={inventoryItems}
                  hotbarItems={hotbarItems}
                  columns={9}
                  isNarrowScreen={isNarrow}
                  isInventoryReplacedByRecipeBook={inventoryReplaced}
                  isScrollable={isNarrow}
                  visibleHeight={
                    isNarrow ? 'calc(var(--containerItemHeight) * 3)' : undefined
                  }
                  scrollbarMode={scrollbarMode}
                  onInventorySlotClick={onInventorySlotClick}
                  onHotbarSlotClick={onHotbarSlotClick}
                />
              ) : undefined
            }
          >
            {children}
          </McLayout>

          {hoveredItem?.bundleInfo ? (
            <SolidBundleTooltip
              visible
              anchorElement={hoveredAnchor}
              colorMode={hoveredItem.bundleInfo.colorMode}
              name={hoveredItem.bundleInfo.name}
              items={hoveredItem.bundleInfo.items}
              hiddenAmount={hoveredItem.bundleInfo.hiddenAmount ?? 0}
              selectedSlot={bundlePreviewSlot}
              isEmpty={hoveredItem.bundleInfo.isEmpty ?? false}
              isFull={hoveredItem.bundleInfo.isFull ?? false}
              fillWidth={hoveredItem.bundleInfo.fillWidth}
              fillLabel={hoveredItem.bundleInfo.fillLabel}
              onSelectSlot={setBundlePreviewSlot}
            />
          ) : (
            <SolidGameplayTooltip
              visible={Boolean(hoveredItem?.tooltipText)}
              delayMs={120}
              anchorElement={hoveredAnchor}
              text={hoveredItem?.tooltipText ?? ''}
            />
          )}
        </SolidThemeScope>
      </div>

      {isGamepad && (
        <div className="gp-solid-legend-bar">
          <SolidThemeScope>
            <McInputLegend contained visible entries={legendEntries} />
          </SolidThemeScope>
        </div>
      )}
    </div>
  );
}

/* ==================== Shared Interactive Slot Selection Hook ==================== */

function usePlayerInventorySelection(ctx: T2TemplateRenderContext) {
  const isEmpty = ctx.mockPreset === 'empty';
  const playSound = useGameplayTemplateSound();
  const [inventoryItems, setInventoryItems] = useState<RichSolidSlotItem[]>(() =>
    createPlayerInventoryItems(ctx.locale, isEmpty),
  );
  const [hotbarItems, setHotbarItems] = useState<RichSolidSlotItem[]>(() =>
    createPlayerHotbarItems(ctx.locale, isEmpty),
  );
  const [selectedRef, setSelectedRef] = useState<{
    section: 'inv' | 'hotbar';
    index: number;
  } | null>(null);
  const [status, setStatus] = useState<string>('');

  useEffect(() => {
    setInventoryItems(createPlayerInventoryItems(ctx.locale, ctx.mockPreset === 'empty'));
    setHotbarItems(createPlayerHotbarItems(ctx.locale, ctx.mockPreset === 'empty'));
    setSelectedRef(null);
  }, [ctx.locale, ctx.mockPreset]);

  const { isTouch } = resolveResponsiveFlags(ctx);

  const decorate = useCallback(
    (items: readonly RichSolidSlotItem[], section: 'inv' | 'hotbar'): RichSolidSlotItem[] =>
      items.map((item, idx) => {
        const active = selectedRef?.section === section && selectedRef.index === idx;
        if (!active) return item;
        return {
          ...item,
          isTouchSelected: isTouch,
          isSelectedRecipeSlot: !isTouch,
        };
      }),
    [selectedRef, isTouch],
  );

  const handleInventoryClick = useCallback(
    (index: number, item: SolidSlotItem) => {
      playSound('random.click');
      if (selectedRef && selectedRef.section === 'inv' && selectedRef.index === index) {
        setSelectedRef(null);
        return;
      }
      if (selectedRef && selectedRef.section === 'inv') {
        const fromIdx = selectedRef.index;
        setInventoryItems((prev) => {
          const next = [...prev];
          const tmp = next[fromIdx];
          next[fromIdx] = next[index];
          next[index] = tmp;
          return next;
        });
        setSelectedRef(null);
        setStatus(L(ctx.locale, `交换物品栏槽位 #${fromIdx + 1} ↔ #${index + 1}`, `Swapped inventory #${fromIdx + 1} ↔ #${index + 1}`));
        return;
      }
      if (selectedRef && selectedRef.section === 'hotbar') {
        const fromIdx = selectedRef.index;
        const fromItem = hotbarItems[fromIdx];
        const toItem = inventoryItems[index];
        setHotbarItems((prev) => prev.map((it, i) => (i === fromIdx ? toItem : it)));
        setInventoryItems((prev) => prev.map((it, i) => (i === index ? fromItem : it)));
        setSelectedRef(null);
        setStatus(L(ctx.locale, '已交换快捷栏与物品栏槽位', 'Swapped hotbar & inventory slot'));
        return;
      }
      if (item.populated) {
        setSelectedRef({ section: 'inv', index });
        setStatus(`${L(ctx.locale, '已选中', 'Selected')}: ${item.name ?? `#${index + 1}`}`);
      }
    },
    [playSound, selectedRef, hotbarItems, inventoryItems, ctx.locale],
  );

  const handleHotbarClick = useCallback(
    (index: number, item: SolidSlotItem) => {
      playSound('random.click');
      if (selectedRef && selectedRef.section === 'hotbar' && selectedRef.index === index) {
        setSelectedRef(null);
        return;
      }
      if (selectedRef && selectedRef.section === 'hotbar') {
        const fromIdx = selectedRef.index;
        setHotbarItems((prev) => {
          const next = [...prev];
          const tmp = next[fromIdx];
          next[fromIdx] = next[index];
          next[index] = tmp;
          return next;
        });
        setSelectedRef(null);
        setStatus(L(ctx.locale, `交换快捷栏槽位 #${fromIdx + 1} ↔ #${index + 1}`, `Swapped hotbar #${fromIdx + 1} ↔ #${index + 1}`));
        return;
      }
      if (selectedRef && selectedRef.section === 'inv') {
        const fromIdx = selectedRef.index;
        const fromItem = inventoryItems[fromIdx];
        const toItem = hotbarItems[index];
        setInventoryItems((prev) => prev.map((it, i) => (i === fromIdx ? toItem : it)));
        setHotbarItems((prev) => prev.map((it, i) => (i === index ? fromItem : it)));
        setSelectedRef(null);
        setStatus(L(ctx.locale, '已交换物品栏与快捷栏槽位', 'Swapped inventory & hotbar slot'));
        return;
      }
      if (item.populated) {
        setSelectedRef({ section: 'hotbar', index });
        setStatus(`${L(ctx.locale, '快捷栏', 'Hotbar')} #${index + 1}: ${item.name ?? ''}`);
      }
    },
    [playSound, selectedRef, inventoryItems, hotbarItems, ctx.locale],
  );

  return {
    inventoryItems: decorate(inventoryItems, 'inv'),
    hotbarItems: decorate(hotbarItems, 'hotbar'),
    handleInventoryClick,
    handleHotbarClick,
    status,
    setStatus,
  };
}

/* ==================== 1. Block Actor: Anvil ==================== */

export function BlockActorAnvilTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const initialDamage = ANVIL_DAMAGE_MODES.includes(
    (ctx.variant ?? '') as (typeof ANVIL_DAMAGE_MODES)[number],
  )
    ? (ctx.variant as (typeof ANVIL_DAMAGE_MODES)[number])
    : 'anvil';

  const [damageMode, setDamageMode] = useState<(typeof ANVIL_DAMAGE_MODES)[number]>(initialDamage);
  const [tooExpensive, setTooExpensive] = useState(ctx.mockPreset === 'error');
  const [hasInput, setHasInput] = useState(ctx.mockPreset !== 'empty');
  const [itemName, setItemName] = useState(() => L(ctx.locale, '王者之剑', 'Excalibur'));

  useEffect(() => {
    if (
      ctx.variant &&
      ANVIL_DAMAGE_MODES.includes(ctx.variant as (typeof ANVIL_DAMAGE_MODES)[number])
    ) {
      setDamageMode(ctx.variant as (typeof ANVIL_DAMAGE_MODES)[number]);
    }
  }, [ctx.variant]);

  useEffect(() => {
    setTooExpensive(ctx.mockPreset === 'error');
    setHasInput(ctx.mockPreset !== 'empty');
  }, [ctx.mockPreset]);

  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);

  const inputItem = useMemo(
    () =>
      hasInput
        ? makeItem('diamond_sword', L(ctx.locale, '钻石剑', 'Diamond Sword'), {
            durability: 0.65,
            tooltipText: `§b${L(ctx.locale, '钻石剑', 'Diamond Sword')}\n§7${L(ctx.locale, '锋利 IV', 'Sharpness IV')}`,
          })
        : emptySlot(),
    [hasInput, ctx.locale],
  );

  const materialItem = useMemo(
    () =>
      hasInput
        ? makeItem('book_enchanted', L(ctx.locale, '附魔书', 'Enchanted Book'), {
            tooltipText: `§e${L(ctx.locale, '附魔书', 'Enchanted Book')}\n§7${L(ctx.locale, '经验修补 I', 'Mending I')}\n§7${L(ctx.locale, '耐久 III', 'Unbreaking III')}`,
          })
        : emptySlot(),
    [hasInput, ctx.locale],
  );

  const outputItem = useMemo(
    () =>
      hasInput && !tooExpensive
        ? makeItem('diamond_sword', itemName || L(ctx.locale, '钻石剑', 'Diamond Sword'), {
            durability: 1,
            tooltipText: `§b§o${itemName || L(ctx.locale, '钻石剑', 'Diamond Sword')}\n§7${L(ctx.locale, '锋利 IV', 'Sharpness IV')}\n§7${L(ctx.locale, '经验修补 I', 'Mending I')}\n§7${L(ctx.locale, '耐久 III', 'Unbreaking III')}`,
          })
        : emptySlot(),
    [hasInput, tooExpensive, itemName, ctx.locale],
  );

  const costLabel = !hasInput
    ? ''
    : tooExpensive
      ? L(ctx.locale, '过于昂贵！', 'Too Expensive!')
      : L(ctx.locale, '附魔花费: 7', 'Enchantment Cost: 7');

  const toolbar = (
    <>
      <div className="gp-toolbar-group">
        <span className="gp-toolbar-label">{L(ctx.locale, '铁砧耐久态', 'Damage')}:</span>
        {ANVIL_DAMAGE_MODES.map((m) => (
          <button
            key={m}
            type="button"
            className={['gp-toolbar-btn', damageMode === m ? 'gp-toolbar-btn--active' : ''].join(' ')}
            onClick={() => {
              playSound('random.click');
              setDamageMode(m);
            }}
          >
            {m}
          </button>
        ))}
      </div>
      <div className="gp-toolbar-group">
        <button
          type="button"
          className={['gp-toolbar-btn', tooExpensive ? 'gp-toolbar-btn--active' : ''].join(' ')}
          onClick={() => {
            playSound(tooExpensive ? 'random.click' : 'ui.reject');
            setTooExpensive((v) => !v);
          }}
        >
          {L(ctx.locale, '过于昂贵 (红叉)', 'Too Expensive')}
        </button>
        <button
          type="button"
          className={['gp-toolbar-btn', !hasInput ? 'gp-toolbar-btn--active' : ''].join(' ')}
          onClick={() => {
            playSound('random.click');
            setHasInput((v) => !v);
          }}
        >
          {hasInput ? L(ctx.locale, '清空输入槽', 'Clear Input') : L(ctx.locale, '放入待修武器', 'Insert Item')}
        </button>
      </div>
    </>
  );

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      toolbar={toolbar}
      statusText={inv.status || `${damageMode} | ${itemName}`}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode={damageMode}>
        <McPanelText text={L(ctx.locale, '修复与命名', 'Repair & Name')} />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McAnvilNameInput
          value={itemName}
          hasInputItem={hasInput}
          placeholder={L(ctx.locale, '输入物品名称...', 'Item name')}
          onInput={(next) => {
            setItemName(next);
            inv.setStatus(`${L(ctx.locale, '重命名预览', 'Preview')}: ${next || '(empty)'}`);
          }}
        />
        <McPanelSpacing />
        <McContainerFixedGrid rows={1} columns={5} focusOffsetX={2}>
          <McContainerSlot
            container="anvilInputContainerItemsModel"
            index={0}
            x={0}
            y={0}
            item={inputItem}
            onMouseEnter={(e) => hover.setHoveredSlot(inputItem, e.currentTarget)}
            onMouseLeave={() => hover.setHoveredSlot(null, null)}
            onClick={() => {
              playSound('random.click');
              setHasInput((v) => !v);
            }}
          />
          <McContainerIcon type="plus" x={1} y={0} />
          <McContainerSlot
            container="anvilMaterialContainerItemsModel"
            index={0}
            x={2}
            y={0}
            item={materialItem}
            onMouseEnter={(e) => hover.setHoveredSlot(materialItem, e.currentTarget)}
            onMouseLeave={() => hover.setHoveredSlot(null, null)}
            onClick={() => playSound('random.click')}
          />
          <McContainerIcon type="arrow" x={3} y={0} visible={!tooExpensive} />
          <McContainerIcon type="disabled-cross" x={3} y={0} visible={tooExpensive} />
          <McContainerSlot
            container="anvilResultPreviewContainerItemsModel"
            index={0}
            x={4}
            y={0}
            item={outputItem}
            onMouseEnter={(e) => hover.setHoveredSlot(outputItem, e.currentTarget)}
            onMouseLeave={() => hover.setHoveredSlot(null, null)}
            onClick={() => {
              if (!outputItem.populated) {
                playSound('ui.reject');
                return;
              }
              playSound('random.click');
              inv.setStatus(L(ctx.locale, `锻造完成: ${itemName}`, `Forged: ${itemName}`));
            }}
          />
        </McContainerFixedGrid>
        <McPanelSpacing />
        {costLabel && (
          <McLabel
            text={costLabel}
            sentiment={tooExpensive ? 'negative' : 'positive'}
          />
        )}
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 2. Block Actor: Barrel ==================== */

export function BlockActorBarrelTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const { isNarrow, scrollbarMode } = resolveResponsiveFlags(ctx);
  const [items, setItems] = useState<RichSolidSlotItem[]>(() =>
    createBarrelItems(ctx.locale, ctx.mockPreset === 'empty'),
  );
  const [selectedSlot, setSelectedSlot] = useState<number | null>(null);

  useEffect(() => {
    setItems(createBarrelItems(ctx.locale, ctx.mockPreset === 'empty'));
    setSelectedSlot(null);
  }, [ctx.locale, ctx.mockPreset]);

  const handleSlotClick = useCallback(
    (idx: number, item: SolidSlotItem) => {
      playSound('random.click');
      if (selectedSlot !== null && selectedSlot !== idx) {
        setItems((prev) => {
          const next = [...prev];
          const tmp = next[selectedSlot];
          next[selectedSlot] = next[idx];
          next[idx] = tmp;
          return next;
        });
        setSelectedSlot(null);
        inv.setStatus(L(ctx.locale, `木桶交换槽位 #${selectedSlot + 1} ↔ #${idx + 1}`, `Barrel swapped #${selectedSlot + 1} ↔ #${idx + 1}`));
        return;
      }
      setSelectedSlot(selectedSlot === idx ? null : idx);
      if (item.populated) {
        inv.setStatus(`${L(ctx.locale, '木桶', 'Barrel')} #${idx + 1}: ${item.name ?? ''}`);
      }
    },
    [playSound, selectedSlot, inv, ctx.locale],
  );

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      statusText={inv.status || L(ctx.locale, '木桶 (27格)', 'Barrel (27 slots)')}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode="barrel">
        <McPanelText text={L(ctx.locale, '木桶', 'Barrel')} />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainer
          container="barrelContainerItemsModel"
          items={items}
          columns={9}
          visibleWidth="calc(var(--containerItemWidth) * 9)"
          visibleHeight={isNarrow ? 'calc(var(--containerItemHeight) * 3)' : undefined}
          isScrollable={isNarrow}
          scrollbarMode={scrollbarMode}
          focusedIndex={selectedSlot}
          onSlotClick={handleSlotClick}
          onSlotFocus={(_, item, el) =>
            hover.setHoveredSlot((item as RichSolidSlotItem | null) ?? null, el)
          }
        />
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== Shared Furnace-Family Block Actor (Furnace / Blast Furnace / Smoker) ==================== */

interface FurnaceFamilyConfig {
  readonly colorMode: 'furnace' | 'blastFurnace' | 'smoker';
  readonly titleZh: string;
  readonly titleEn: string;
  readonly ingredientId: string;
  readonly ingredientZh: string;
  readonly ingredientEn: string;
  readonly fuelId: string;
  readonly fuelZh: string;
  readonly fuelEn: string;
  readonly resultId: string;
  readonly resultZh: string;
  readonly resultEn: string;
  readonly defaultBurn: number;
  readonly defaultLit: number;
}

function FurnaceFamilyTemplate({
  ctx,
  config,
}: {
  readonly ctx: T2TemplateRenderContext;
  readonly config: FurnaceFamilyConfig;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const isEmpty = ctx.mockPreset === 'empty';

  const [burnProgress, setBurnProgress] = useState(isEmpty ? 0 : config.defaultBurn);
  const [litProgress, setLitProgress] = useState(isEmpty ? 0 : config.defaultLit);
  const [animating] = useState(false);

  useEffect(() => {
    setBurnProgress(ctx.mockPreset === 'empty' ? 0 : config.defaultBurn);
    setLitProgress(ctx.mockPreset === 'empty' ? 0 : config.defaultLit);
  }, [ctx.mockPreset, config.defaultBurn, config.defaultLit]);

  useEffect(() => {
    if (!animating) return;
    const id = window.setInterval(() => {
      setBurnProgress((p) => (p >= 0.98 ? 0.05 : Number((p + 0.04).toFixed(2))));
      setLitProgress((l) => (l <= 0.08 ? 0.95 : Number((l - 0.02).toFixed(2))));
    }, 180);
    return () => window.clearInterval(id);
  }, [animating]);

  const ingredientItem = useMemo(
    () =>
      isEmpty
        ? emptySlot()
        : makeItem(config.ingredientId, L(ctx.locale, config.ingredientZh, config.ingredientEn), {
            amount: 16,
          }),
    [isEmpty, config, ctx.locale],
  );

  const fuelItem = useMemo(
    () =>
      isEmpty
        ? emptySlot()
        : makeItem(config.fuelId, L(ctx.locale, config.fuelZh, config.fuelEn), {
            amount: 32,
          }),
    [isEmpty, config, ctx.locale],
  );

  const resultItem = useMemo(
    () =>
      isEmpty
        ? emptySlot()
        : makeItem(config.resultId, L(ctx.locale, config.resultZh, config.resultEn), {
            amount: 12,
          }),
    [isEmpty, config, ctx.locale],
  );

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      stageTheme="nether"
      statusText={inv.status || `${L(ctx.locale, config.titleZh, config.titleEn)} (${config.colorMode})`}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode={config.colorMode}>
        <McPanelText text={L(ctx.locale, config.titleZh, config.titleEn)} />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainerFixedGrid rows={3} columns={3} focusOffsetX={3}>
          <McFocusGrid>
            <McContainerSlot
              container="furnaceIngredientContainerItemsModel"
              index={0}
              x={0}
              y={0}
              item={ingredientItem}
              onMouseEnter={(e) => hover.setHoveredSlot(ingredientItem, e.currentTarget)}
              onMouseLeave={() => hover.setHoveredSlot(null, null)}
              onClick={() => playSound('random.click')}
            >
              <McContainerSlotProgressDecoration
                variant="radial"
                progress={burnProgress}
                populated={Boolean(ingredientItem.populated)}
              />
            </McContainerSlot>
            <McContainerSlot
              container="furnaceFuelContainerItemsModel"
              index={0}
              x={0}
              y={2}
              item={fuelItem}
              onMouseEnter={(e) => hover.setHoveredSlot(fuelItem, e.currentTarget)}
              onMouseLeave={() => hover.setHoveredSlot(null, null)}
              onClick={() => playSound('random.click')}
            >
              <McContainerSlotProgressDecoration
                variant="linear-decay"
                progress={litProgress}
                populated={Boolean(fuelItem.populated)}
              />
            </McContainerSlot>
          </McFocusGrid>
          <McContainerIcon type="arrow" x={1} y={1} />
          <McFocusGrid focusOffsetX={1}>
            <McContainerSlot
              container="furnaceResultContainerItemsModel"
              index={0}
              x={2}
              y={1}
              item={resultItem}
              onMouseEnter={(e) => hover.setHoveredSlot(resultItem, e.currentTarget)}
              onMouseLeave={() => hover.setHoveredSlot(null, null)}
              onClick={() => {
                playSound('random.click');
                inv.setStatus(L(ctx.locale, `取出成品: ${config.resultZh}`, `Collected: ${config.resultEn}`));
              }}
            />
          </McFocusGrid>
        </McContainerFixedGrid>
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 3. Block Actor: Blast Furnace ==================== */

export function BlockActorBlastFurnaceTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <FurnaceFamilyTemplate
      ctx={ctx}
      config={{
        colorMode: 'blastFurnace',
        titleZh: '高炉',
        titleEn: 'Blast Furnace',
        ingredientId: 'raw_iron',
        ingredientZh: '粗铁',
        ingredientEn: 'Raw Iron',
        fuelId: 'coal',
        fuelZh: '煤炭',
        fuelEn: 'Coal',
        resultId: 'iron_ingot',
        resultZh: '铁锭',
        resultEn: 'Iron Ingot',
        defaultBurn: 0.72,
        defaultLit: 0.84,
      }}
    />
  );
}

/* ==================== 4. Block Actor: Chest (Single 27 & Large/Double 54) ==================== */

export function BlockActorChestTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const { isNarrow, scrollbarMode } = resolveResponsiveFlags(ctx);
  const [isLarge, setIsLarge] = useState(
    ctx.variant === 'double' || ctx.variant === 'large' || ctx.mockPreset === 'populated',
  );
  const [items, setItems] = useState<RichSolidSlotItem[]>(() =>
    createChestItems(ctx.locale, isLarge, ctx.mockPreset === 'empty'),
  );
  const [selectedSlot, setSelectedSlot] = useState<number | null>(null);

  useEffect(() => {
    if (ctx.variant === 'single') setIsLarge(false);
    else if (ctx.variant === 'double' || ctx.variant === 'large') setIsLarge(true);
  }, [ctx.variant]);

  useEffect(() => {
    setItems(createChestItems(ctx.locale, isLarge, ctx.mockPreset === 'empty'));
    setSelectedSlot(null);
  }, [ctx.locale, ctx.mockPreset, isLarge]);

  const handleSlotClick = useCallback(
    (idx: number, item: SolidSlotItem) => {
      playSound('random.click');
      if (selectedSlot !== null && selectedSlot !== idx) {
        setItems((prev) => {
          const next = [...prev];
          const tmp = next[selectedSlot];
          next[selectedSlot] = next[idx];
          next[idx] = tmp;
          return next;
        });
        setSelectedSlot(null);
        return;
      }
      setSelectedSlot(selectedSlot === idx ? null : idx);
      if (item.populated) {
        inv.setStatus(`${L(ctx.locale, '箱子', 'Chest')} #${idx + 1}: ${item.name ?? ''}`);
      }
    },
    [playSound, selectedSlot, inv, ctx.locale],
  );

  const toolbar = (
    <div className="gp-toolbar-group">
      <span className="gp-toolbar-label">{L(ctx.locale, '箱子规格', 'Size')}:</span>
      <button
        type="button"
        className={['gp-toolbar-btn', !isLarge ? 'gp-toolbar-btn--active' : ''].join(' ')}
        onClick={() => {
          playSound('random.click');
          setIsLarge(false);
        }}
      >
        {L(ctx.locale, '单箱 (27格)', 'Single (27)')}
      </button>
      <button
        type="button"
        className={['gp-toolbar-btn', isLarge ? 'gp-toolbar-btn--active' : ''].join(' ')}
        onClick={() => {
          playSound('random.click');
          setIsLarge(true);
        }}
      >
        {L(ctx.locale, '大箱子 (54格)', 'Large / Double (54)')}
      </button>
    </div>
  );

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      toolbar={toolbar}
      statusText={inv.status || (isLarge ? L(ctx.locale, '大箱子 (54格)', 'Large Chest (54)') : L(ctx.locale, '箱子 (27格)', 'Chest (27)'))}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode="chest">
        <McPanelDecoration />
        <McPanelText
          text={isLarge ? L(ctx.locale, '大箱子', 'Large Chest') : L(ctx.locale, '箱子', 'Chest')}
        />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainer
          container="levelEntityContainerItemsModel"
          items={items}
          columns={9}
          visibleWidth="calc(var(--containerItemWidth) * 9)"
          visibleHeight={
            isLarge
              ? isNarrow
                ? 'calc(var(--containerItemHeight) * 3)'
                : 'calc(var(--containerItemHeight) * 5)'
              : isNarrow
                ? 'calc(var(--containerItemHeight) * 3)'
                : undefined
          }
          isScrollable={isLarge || isNarrow}
          scrollbarMode={scrollbarMode}
          focusedIndex={selectedSlot}
          onSlotClick={handleSlotClick}
          onSlotFocus={(_, item, el) =>
            hover.setHoveredSlot((item as RichSolidSlotItem | null) ?? null, el)
          }
        />
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 5. Block Actor: Copper Chest (4 Oxidation States) ==================== */

export function BlockActorCopperChestTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const { isNarrow, scrollbarMode } = resolveResponsiveFlags(ctx);

  const initialOxidation = COPPER_CHEST_OXIDATION_MODES.includes(
    (ctx.variant ?? '') as (typeof COPPER_CHEST_OXIDATION_MODES)[number],
  )
    ? (ctx.variant as (typeof COPPER_CHEST_OXIDATION_MODES)[number])
    : 'copperChest';

  const [oxidation, setOxidation] =
    useState<(typeof COPPER_CHEST_OXIDATION_MODES)[number]>(initialOxidation);
  const [isLarge, setIsLarge] = useState(ctx.mockPreset === 'populated');
  const [items, setItems] = useState<RichSolidSlotItem[]>(() =>
    createChestItems(ctx.locale, isLarge, ctx.mockPreset === 'empty'),
  );
  const [selectedSlot, setSelectedSlot] = useState<number | null>(null);

  useEffect(() => {
    if (
      ctx.variant &&
      COPPER_CHEST_OXIDATION_MODES.includes(
        ctx.variant as (typeof COPPER_CHEST_OXIDATION_MODES)[number],
      )
    ) {
      setOxidation(ctx.variant as (typeof COPPER_CHEST_OXIDATION_MODES)[number]);
    }
  }, [ctx.variant]);

  useEffect(() => {
    setItems(createChestItems(ctx.locale, isLarge, ctx.mockPreset === 'empty'));
    setSelectedSlot(null);
  }, [ctx.locale, ctx.mockPreset, isLarge]);

  const oxidationTitles: Readonly<Record<(typeof COPPER_CHEST_OXIDATION_MODES)[number], string>> = {
    copperChest: L(ctx.locale, '铜箱子', 'Copper Chest'),
    copperChestExposed: L(ctx.locale, '斑驳的铜箱子', 'Exposed Copper Chest'),
    copperChestWeathered: L(ctx.locale, '锈蚀的铜箱子', 'Weathered Copper Chest'),
    copperChestOxidized: L(ctx.locale, '氧化的铜箱子', 'Oxidized Copper Chest'),
  };

  const toolbar = (
    <>
      <div className="gp-toolbar-group">
        <span className="gp-toolbar-label">{L(ctx.locale, '氧化阶段', 'Oxidation')}:</span>
        {COPPER_CHEST_OXIDATION_MODES.map((m) => (
          <button
            key={m}
            type="button"
            className={['gp-toolbar-btn', oxidation === m ? 'gp-toolbar-btn--active' : ''].join(' ')}
            onClick={() => {
              playSound('random.click');
              setOxidation(m);
            }}
          >
            {m.replace('copperChest', '') || 'Fresh'}
          </button>
        ))}
      </div>
      <div className="gp-toolbar-group">
        <button
          type="button"
          className={['gp-toolbar-btn', !isLarge ? 'gp-toolbar-btn--active' : ''].join(' ')}
          onClick={() => {
            playSound('random.click');
            setIsLarge(false);
          }}
        >
          27
        </button>
        <button
          type="button"
          className={['gp-toolbar-btn', isLarge ? 'gp-toolbar-btn--active' : ''].join(' ')}
          onClick={() => {
            playSound('random.click');
            setIsLarge(true);
          }}
        >
          54
        </button>
      </div>
    </>
  );

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      toolbar={toolbar}
      statusText={inv.status || `${oxidation} (${isLarge ? 54 : 27})`}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode={oxidation}>
        <McPanelDecoration />
        <McPanelText text={oxidationTitles[oxidation]} />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainer
          container="levelEntityContainerItemsModel"
          items={items}
          columns={9}
          visibleWidth="calc(var(--containerItemWidth) * 9)"
          visibleHeight={
            isLarge
              ? isNarrow
                ? 'calc(var(--containerItemHeight) * 3)'
                : 'calc(var(--containerItemHeight) * 5)'
              : undefined
          }
          isScrollable={isLarge || isNarrow}
          scrollbarMode={scrollbarMode}
          focusedIndex={selectedSlot}
          onSlotClick={(idx) => {
            playSound('random.click');
            setSelectedSlot(selectedSlot === idx ? null : idx);
          }}
          onSlotFocus={(_, item, el) =>
            hover.setHoveredSlot((item as RichSolidSlotItem | null) ?? null, el)
          }
        />
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 6. Block Actor: Dispenser (3x3 Fixed Grid) ==================== */

export function BlockActorDispenserTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const [items, setItems] = useState<RichSolidSlotItem[]>(() =>
    createDispenserItems(ctx.locale, ctx.mockPreset === 'empty'),
  );
  const [selectedIdx, setSelectedIdx] = useState<number | null>(null);

  useEffect(() => {
    setItems(createDispenserItems(ctx.locale, ctx.mockPreset === 'empty'));
    setSelectedIdx(null);
  }, [ctx.locale, ctx.mockPreset]);

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      stageTheme="dark"
      statusText={inv.status || L(ctx.locale, '发射器 (3×3 固定网格)', 'Dispenser (3×3 Grid)')}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode="dark">
        <McPanelText text={L(ctx.locale, '发射器', 'Dispenser')} />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainerFixedGrid rows={3} columns={3} focusOffsetX={3}>
          {items.map((item, idx) => (
            <McContainerSlot
              key={idx}
              container="levelEntityContainerItemsModel"
              index={idx}
              x={idx % 3}
              y={Math.floor(idx / 3)}
              item={item}
              selected={selectedIdx === idx}
              onMouseEnter={(e) => hover.setHoveredSlot(item, e.currentTarget)}
              onMouseLeave={() => hover.setHoveredSlot(null, null)}
              onClick={() => {
                playSound('random.click');
                if (selectedIdx !== null && selectedIdx !== idx) {
                  setItems((prev) => {
                    const next = [...prev];
                    const tmp = next[selectedIdx];
                    next[selectedIdx] = next[idx];
                    next[idx] = tmp;
                    return next;
                  });
                  setSelectedIdx(null);
                  return;
                }
                setSelectedIdx(selectedIdx === idx ? null : idx);
              }}
            />
          ))}
        </McContainerFixedGrid>
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 7. Block Actor: Dropper (3x3 Fixed Grid) ==================== */

export function BlockActorDropperTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const [items, setItems] = useState<RichSolidSlotItem[]>(() =>
    createDropperItems(ctx.locale, ctx.mockPreset === 'empty'),
  );
  const [selectedIdx, setSelectedIdx] = useState<number | null>(null);

  useEffect(() => {
    setItems(createDropperItems(ctx.locale, ctx.mockPreset === 'empty'));
    setSelectedIdx(null);
  }, [ctx.locale, ctx.mockPreset]);

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      stageTheme="dark"
      statusText={inv.status || L(ctx.locale, '投掷器 (3×3 固定网格)', 'Dropper (3×3 Grid)')}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode="dark">
        <McPanelText text={L(ctx.locale, '投掷器', 'Dropper')} />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainerFixedGrid rows={3} columns={3} focusOffsetX={3}>
          {items.map((item, idx) => (
            <McContainerSlot
              key={idx}
              container="levelEntityContainerItemsModel"
              index={idx}
              x={idx % 3}
              y={Math.floor(idx / 3)}
              item={item}
              selected={selectedIdx === idx}
              onMouseEnter={(e) => hover.setHoveredSlot(item, e.currentTarget)}
              onMouseLeave={() => hover.setHoveredSlot(null, null)}
              onClick={() => {
                playSound('random.click');
                if (selectedIdx !== null && selectedIdx !== idx) {
                  setItems((prev) => {
                    const next = [...prev];
                    const tmp = next[selectedIdx];
                    next[selectedIdx] = next[idx];
                    next[idx] = tmp;
                    return next;
                  });
                  setSelectedIdx(null);
                  return;
                }
                setSelectedIdx(selectedIdx === idx ? null : idx);
              }}
            />
          ))}
        </McContainerFixedGrid>
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 8. Block Actor: Ender Chest ==================== */

export function BlockActorEnderChestTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const { isNarrow, scrollbarMode } = resolveResponsiveFlags(ctx);
  const [items, setItems] = useState<RichSolidSlotItem[]>(() =>
    createEnderChestItems(ctx.locale, ctx.mockPreset === 'empty'),
  );
  const [selectedSlot, setSelectedSlot] = useState<number | null>(null);

  useEffect(() => {
    setItems(createEnderChestItems(ctx.locale, ctx.mockPreset === 'empty'));
    setSelectedSlot(null);
  }, [ctx.locale, ctx.mockPreset]);

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      stageTheme="end"
      statusText={inv.status || L(ctx.locale, '末影箱 (悬停收纳袋可预览内容)', 'Ender Chest (Hover Bundle for tooltip)')}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode="enderChest">
        <McPanelDecoration />
        <McPanelText text={L(ctx.locale, '末影箱', 'Ender Chest')} />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainer
          container="levelEntityContainerItemsModel"
          items={items}
          columns={9}
          visibleWidth="calc(var(--containerItemWidth) * 9)"
          visibleHeight={isNarrow ? 'calc(var(--containerItemHeight) * 3)' : undefined}
          isScrollable={isNarrow}
          scrollbarMode={scrollbarMode}
          focusedIndex={selectedSlot}
          onSlotClick={(idx) => {
            playSound('random.click');
            setSelectedSlot(selectedSlot === idx ? null : idx);
          }}
          onSlotFocus={(_, item, el) =>
            hover.setHoveredSlot((item as RichSolidSlotItem | null) ?? null, el)
          }
        />
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 9. Block Actor: Furnace ==================== */

export function BlockActorFurnaceTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <FurnaceFamilyTemplate
      ctx={ctx}
      config={{
        colorMode: 'furnace',
        titleZh: '熔炉',
        titleEn: 'Furnace',
        ingredientId: 'cobblestone',
        ingredientZh: '圆石',
        ingredientEn: 'Cobblestone',
        fuelId: 'coal',
        fuelZh: '煤炭',
        fuelEn: 'Coal',
        resultId: 'stone',
        resultZh: '石头',
        resultEn: 'Stone',
        defaultBurn: 0.58,
        defaultLit: 0.76,
      }}
    />
  );
}

/* ==================== 10. Block Actor: Grindstone ==================== */

export function BlockActorGrindstoneTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const isEmpty = ctx.mockPreset === 'empty';

  const [repaired, setRepaired] = useState(false);

  const inputA = useMemo(
    () =>
      isEmpty || repaired
        ? emptySlot()
        : makeItem('diamond_sword', L(ctx.locale, '钻石剑 (已附魔)', 'Diamond Sword (Enchanted)'), {
            durability: 0.44,
            tooltipText: `§b${L(ctx.locale, '钻石剑', 'Diamond Sword')}\n§7${L(ctx.locale, '节肢杀手 III', 'Bane of Arthropods III')}`,
          }),
    [isEmpty, repaired, ctx.locale],
  );

  const inputB = useMemo(
    () =>
      isEmpty || repaired
        ? emptySlot()
        : makeItem('diamond_sword', L(ctx.locale, '钻石剑', 'Diamond Sword'), {
            durability: 0.36,
          }),
    [isEmpty, repaired, ctx.locale],
  );

  const resultItem = useMemo(
    () =>
      isEmpty || repaired
        ? emptySlot()
        : makeItem('diamond_sword', L(ctx.locale, '钻石剑 (修复并祛魔)', 'Diamond Sword (Disenchanted)'), {
            durability: 0.85,
            tooltipText: `§f${L(ctx.locale, '钻石剑', 'Diamond Sword')}\n§a${L(ctx.locale, '修复至 85% 并返还经验', 'Repaired to 85% + XP refunded')}`,
          }),
    [isEmpty, repaired, ctx.locale],
  );

  const toolbar = (
    <button
      type="button"
      className="gp-toolbar-btn"
      onClick={() => {
        playSound('random.click');
        setRepaired((r) => !r);
      }}
    >
      {repaired ? L(ctx.locale, '重置输入武器', 'Reset Inputs') : L(ctx.locale, '执行修复与祛魔', 'Execute Disenchant')}
    </button>
  );

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      stageTheme="dark"
      toolbar={toolbar}
      statusText={inv.status || L(ctx.locale, '砂轮 · 修复与祛魔', 'Grindstone · Repair & Disenchant')}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode="dark">
        <McPanelText text={L(ctx.locale, '修复与祛魔', 'Repair & Disenchant')} />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainerFixedGrid rows={3} columns={3} focusOffsetX={3}>
          <McFocusGrid>
            <McContainerSlot
              container="grindstoneInputContainerItemsModel"
              index={0}
              x={0}
              y={0}
              item={inputA}
              onMouseEnter={(e) => hover.setHoveredSlot(inputA, e.currentTarget)}
              onMouseLeave={() => hover.setHoveredSlot(null, null)}
              onClick={() => playSound('random.click')}
            />
            <McContainerSlot
              container="grindstoneAdditionalContainerItemsModel"
              index={0}
              x={0}
              y={2}
              item={inputB}
              onMouseEnter={(e) => hover.setHoveredSlot(inputB, e.currentTarget)}
              onMouseLeave={() => hover.setHoveredSlot(null, null)}
              onClick={() => playSound('random.click')}
            />
          </McFocusGrid>
          <McContainerIcon type="arrow" x={1} y={1} />
          <McFocusGrid focusOffsetX={1}>
            <McContainerSlot
              container="grindstoneResultPreviewContainerItemsModel"
              index={0}
              x={2}
              y={1}
              item={resultItem}
              onMouseEnter={(e) => hover.setHoveredSlot(resultItem, e.currentTarget)}
              onMouseLeave={() => hover.setHoveredSlot(null, null)}
              onClick={() => {
                if (!resultItem.populated) {
                  playSound('ui.reject');
                  return;
                }
                playSound('random.click');
                setRepaired(true);
                inv.setStatus(L(ctx.locale, '已祛魔并获得经验值！', 'Disenchanted & XP refunded!'));
              }}
            />
          </McFocusGrid>
        </McContainerFixedGrid>
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 11. Block Actor: Hopper (1x5 Horizontal) ==================== */

export function BlockActorHopperTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const [items, setItems] = useState<RichSolidSlotItem[]>(() =>
    createHopperItems(ctx.locale, ctx.mockPreset === 'empty'),
  );
  const [selectedIdx, setSelectedIdx] = useState<number | null>(null);

  useEffect(() => {
    setItems(createHopperItems(ctx.locale, ctx.mockPreset === 'empty'));
    setSelectedIdx(null);
  }, [ctx.locale, ctx.mockPreset]);

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      stageTheme="dark"
      statusText={inv.status || L(ctx.locale, '漏斗 (1×5 横排)', 'Hopper (1×5 Horizontal)')}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode="dark">
        <McPanelText text={L(ctx.locale, '漏斗', 'Hopper')} />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainerFixedGrid rows={1} columns={5} focusOffsetX={2}>
          {items.map((item, idx) => (
            <McContainerSlot
              key={idx}
              container="levelEntityContainerItemsModel"
              index={idx}
              x={idx}
              y={0}
              item={item}
              selected={selectedIdx === idx}
              onMouseEnter={(e) => hover.setHoveredSlot(item, e.currentTarget)}
              onMouseLeave={() => hover.setHoveredSlot(null, null)}
              onClick={() => {
                playSound('random.click');
                if (selectedIdx !== null && selectedIdx !== idx) {
                  setItems((prev) => {
                    const next = [...prev];
                    const tmp = next[selectedIdx];
                    next[selectedIdx] = next[idx];
                    next[idx] = tmp;
                    return next;
                  });
                  setSelectedIdx(null);
                  return;
                }
                setSelectedIdx(selectedIdx === idx ? null : idx);
              }}
            />
          ))}
        </McContainerFixedGrid>
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 12. Block Actor: Loom (Side Panel 6-col 12 Patterns + Silhouettes) ==================== */

export function BlockActorLoomTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const { scrollbarMode } = resolveResponsiveFlags(ctx);

  const patterns = useMemo(() => createLoomPatterns(ctx.locale), [ctx.locale]);
  const [selectedPatternIdx, setSelectedPatternIdx] = useState(1);
  const [showInputsPopulated, setShowInputsPopulated] = useState(ctx.mockPreset !== 'empty');

  useEffect(() => {
    setShowInputsPopulated(ctx.mockPreset !== 'empty');
  }, [ctx.mockPreset]);

  const activePattern = patterns[selectedPatternIdx] ?? patterns[0];

  const bannerItem = useMemo(
    () =>
      showInputsPopulated
        ? makeItem('banner_pattern', L(ctx.locale, '白色旗帜', 'White Banner'), {
            iconOverride: patterns[0]?.iconUrl,
          })
        : emptySlot(),
    [showInputsPopulated, ctx.locale, patterns],
  );

  const dyeItem = useMemo(
    () =>
      showInputsPopulated
        ? makeItem('dye_powder_blue', L(ctx.locale, '蓝色染料', 'Blue Dye'), { amount: 16 })
        : emptySlot(),
    [showInputsPopulated, ctx.locale],
  );

  const materialItem = useMemo(() => emptySlot(), []);

  const resultItem = useMemo(
    () =>
      showInputsPopulated && activePattern
        ? makeItem('banner_result', `${L(ctx.locale, '织纹旗帜', 'Patterned Banner')}: ${activePattern.name}`, {
            iconOverride: activePattern.iconUrl,
            tooltipText: `§f${L(ctx.locale, '白色旗帜', 'White Banner')}\n§7${activePattern.name}`,
          })
        : emptySlot(),
    [showInputsPopulated, activePattern, ctx.locale],
  );

  const toolbar = (
    <>
      <button
        type="button"
        className={['gp-toolbar-btn', !showInputsPopulated ? 'gp-toolbar-btn--active' : ''].join(' ')}
        onClick={() => {
          playSound('random.click');
          setShowInputsPopulated((v) => !v);
        }}
      >
        {showInputsPopulated
          ? L(ctx.locale, '显示空槽剪影 (旗帜/染料/图案)', 'Show Silhouette Slots')
          : L(ctx.locale, '放入旗帜与染料', 'Insert Banner & Dye')}
      </button>
      <span className="gp-toolbar-label">
        {L(ctx.locale, '当前图案', 'Pattern')}: {activePattern?.name}
      </span>
    </>
  );

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      stageTheme="dark"
      toolbar={toolbar}
      statusText={inv.status || `${L(ctx.locale, '织布机', 'Loom')} · ${activePattern?.name ?? ''}`}
      sidePanel
      sidePanelSlot={
        <McPanel colorMode="dark">
          <McPanelText text={L(ctx.locale, '图案', 'Patterns')} />
          <McPanelSpacing />
          <McScrollable scrollbarMode={scrollbarMode} className="gp-loom-side-scroll">
            <McLoomPatterns
              patterns={patterns}
              selectedIndex={selectedPatternIdx}
              columns={6}
              onSelectPattern={(idx, pat) => {
                playSound('random.click');
                setSelectedPatternIdx(idx);
                inv.setStatus(`${L(ctx.locale, '选择图案', 'Selected pattern')}: ${pat.name}`);
              }}
            />
          </McScrollable>
        </McPanel>
      }
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode="dark">
        <McPanelText text={L(ctx.locale, '织布机', 'Loom')} />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainerFixedGrid rows={1} columns={5}>
          <McContainerSlot
            container="loomInputContainerItemsModel"
            index={0}
            x={0}
            y={0}
            item={bannerItem}
            onMouseEnter={(e) => hover.setHoveredSlot(bannerItem, e.currentTarget)}
            onMouseLeave={() => hover.setHoveredSlot(null, null)}
            onClick={() => playSound('random.click')}
          >
            <McContainerSlotIconDecoration
              variant="banner"
              visible={!bannerItem.shouldShowImage}
            />
          </McContainerSlot>
          <McContainerSlot
            container="loomDyeContainerItemsModel"
            index={0}
            x={1}
            y={0}
            item={dyeItem}
            onMouseEnter={(e) => hover.setHoveredSlot(dyeItem, e.currentTarget)}
            onMouseLeave={() => hover.setHoveredSlot(null, null)}
            onClick={() => playSound('random.click')}
          >
            <McContainerSlotIconDecoration
              variant="dye"
              visible={!dyeItem.shouldShowImage}
            />
          </McContainerSlot>
          <McContainerSlot
            container="loomMaterialContainerItemsModel"
            index={0}
            x={2}
            y={0}
            item={materialItem}
            onClick={() => playSound('random.click')}
          >
            <McContainerSlotIconDecoration
              variant="pattern"
              visible={!materialItem.shouldShowImage}
            />
          </McContainerSlot>
          <McContainerIcon type="arrow" x={3} y={0} />
          <McContainerSlot
            container="loomResultPreviewContainerItemsModel"
            index={0}
            x={4}
            y={0}
            item={resultItem}
            onMouseEnter={(e) => hover.setHoveredSlot(resultItem, e.currentTarget)}
            onMouseLeave={() => hover.setHoveredSlot(null, null)}
            onClick={() => {
              playSound('random.click');
              inv.setStatus(L(ctx.locale, `制作完成: ${activePattern?.name}`, `Crafted: ${activePattern?.name}`));
            }}
          />
        </McContainerFixedGrid>
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 13. Block Actor: Shulker Box (17 Color Variants) ==================== */

export function BlockActorShulkerBoxTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const { isNarrow, scrollbarMode } = resolveResponsiveFlags(ctx);

  const initialColor = SHULKER_BOX_COLOR_MODES.includes(
    (ctx.variant ?? '') as (typeof SHULKER_BOX_COLOR_MODES)[number],
  )
    ? (ctx.variant as (typeof SHULKER_BOX_COLOR_MODES)[number])
    : 'shulkerBoxPurple';

  const [colorMode, setColorMode] =
    useState<(typeof SHULKER_BOX_COLOR_MODES)[number]>(initialColor);
  const [items, setItems] = useState<RichSolidSlotItem[]>(() =>
    createShulkerEndgameItems(ctx.locale, ctx.mockPreset === 'empty'),
  );
  const [selectedSlot, setSelectedSlot] = useState<number | null>(null);

  useEffect(() => {
    if (
      ctx.variant &&
      SHULKER_BOX_COLOR_MODES.includes(
        ctx.variant as (typeof SHULKER_BOX_COLOR_MODES)[number],
      )
    ) {
      setColorMode(ctx.variant as (typeof SHULKER_BOX_COLOR_MODES)[number]);
    }
  }, [ctx.variant]);

  useEffect(() => {
    setItems(createShulkerEndgameItems(ctx.locale, ctx.mockPreset === 'empty'));
    setSelectedSlot(null);
  }, [ctx.locale, ctx.mockPreset]);

  const prettyColor = colorMode === 'shulkerBox' ? 'Undyed' : colorMode.replace('shulkerBox', '');

  const toolbar = (
    <div className="gp-toolbar-group">
      <span className="gp-toolbar-label">
        {L(ctx.locale, '潜影盒颜色 (17种)', 'Shulker Dye (17)')}:
      </span>
      <select
        className="gp-toolbar-select"
        value={colorMode}
        onChange={(e) => {
          playSound('random.click');
          setColorMode(e.target.value as (typeof SHULKER_BOX_COLOR_MODES)[number]);
        }}
      >
        {SHULKER_BOX_COLOR_MODES.map((m) => (
          <option key={m} value={m}>
            {m}
          </option>
        ))}
      </select>
    </div>
  );

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      stageTheme="end"
      toolbar={toolbar}
      statusText={inv.status || `${L(ctx.locale, '潜影盒', 'Shulker Box')} · ${prettyColor}`}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode={colorMode}>
        <McPanelText
          text={
            colorMode === 'shulkerBox'
              ? L(ctx.locale, '潜影盒', 'Shulker Box')
              : `${prettyColor} ${L(ctx.locale, '潜影盒', 'Shulker Box')}`
          }
        />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainer
          container="shulkerBoxContainerItemsModel"
          items={items}
          columns={9}
          visibleWidth="calc(var(--containerItemWidth) * 9)"
          visibleHeight={isNarrow ? 'calc(var(--containerItemHeight) * 3)' : undefined}
          isScrollable={isNarrow}
          scrollbarMode={scrollbarMode}
          focusedIndex={selectedSlot}
          onSlotClick={(idx) => {
            playSound('random.click');
            setSelectedSlot(selectedSlot === idx ? null : idx);
          }}
          onSlotFocus={(_, item, el) =>
            hover.setHoveredSlot((item as RichSolidSlotItem | null) ?? null, el)
          }
        />
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 14. Block Actor: Smoker ==================== */

export function BlockActorSmokerTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  return (
    <FurnaceFamilyTemplate
      ctx={ctx}
      config={{
        colorMode: 'smoker',
        titleZh: '烟熏炉',
        titleEn: 'Smoker',
        ingredientId: 'beef_raw',
        ingredientZh: '生牛肉',
        ingredientEn: 'Raw Beef',
        fuelId: 'coal',
        fuelZh: '煤炭',
        fuelEn: 'Coal',
        resultId: 'beef_cooked',
        resultZh: '熟牛排',
        resultEn: 'Steak',
        defaultBurn: 0.66,
        defaultLit: 0.88,
      }}
    />
  );
}

/* ==================== 15. Block Actor: Trapped Chest ==================== */

export function BlockActorTrappedChestTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const { isNarrow, scrollbarMode } = resolveResponsiveFlags(ctx);
  const [isLarge, setIsLarge] = useState(
    ctx.variant === 'double' || ctx.variant === 'large' || ctx.mockPreset === 'populated',
  );
  const [items, setItems] = useState<RichSolidSlotItem[]>(() =>
    createTrappedChestItems(ctx.locale, isLarge, ctx.mockPreset === 'empty'),
  );
  const [selectedSlot, setSelectedSlot] = useState<number | null>(null);

  useEffect(() => {
    if (ctx.variant === 'single') setIsLarge(false);
    else if (ctx.variant === 'double' || ctx.variant === 'large') setIsLarge(true);
  }, [ctx.variant]);

  useEffect(() => {
    setItems(createTrappedChestItems(ctx.locale, isLarge, ctx.mockPreset === 'empty'));
    setSelectedSlot(null);
  }, [ctx.locale, ctx.mockPreset, isLarge]);

  const toolbar = (
    <div className="gp-toolbar-group">
      <span className="gp-toolbar-label">{L(ctx.locale, '陷阱箱规格', 'Size')}:</span>
      <button
        type="button"
        className={['gp-toolbar-btn', !isLarge ? 'gp-toolbar-btn--active' : ''].join(' ')}
        onClick={() => {
          playSound('random.click');
          setIsLarge(false);
        }}
      >
        {L(ctx.locale, '单箱 (27格)', 'Single (27)')}
      </button>
      <button
        type="button"
        className={['gp-toolbar-btn', isLarge ? 'gp-toolbar-btn--active' : ''].join(' ')}
        onClick={() => {
          playSound('random.click');
          setIsLarge(true);
        }}
      >
        {L(ctx.locale, '大陷阱箱 (54格)', 'Large (54)')}
      </button>
    </div>
  );

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      toolbar={toolbar}
      statusText={inv.status || L(ctx.locale, '陷阱箱 (开启时输出红石信号)', 'Trapped Chest (Emits redstone signal)')}
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode="trappedChest">
        <McPanelDecoration />
        <McPanelText
          text={isLarge ? L(ctx.locale, '大型陷阱箱', 'Large Trapped Chest') : L(ctx.locale, '陷阱箱', 'Trapped Chest')}
        />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainer
          container="levelEntityContainerItemsModel"
          items={items}
          columns={9}
          visibleWidth="calc(var(--containerItemWidth) * 9)"
          visibleHeight={
            isLarge
              ? isNarrow
                ? 'calc(var(--containerItemHeight) * 3)'
                : 'calc(var(--containerItemHeight) * 5)'
              : undefined
          }
          isScrollable={isLarge || isNarrow}
          scrollbarMode={scrollbarMode}
          focusedIndex={selectedSlot}
          onSlotClick={(idx) => {
            playSound('random.click');
            setSelectedSlot(selectedSlot === idx ? null : idx);
          }}
          onSlotFocus={(_, item, el) =>
            hover.setHoveredSlot((item as RichSolidSlotItem | null) ?? null, el)
          }
        />
      </McPanel>
    </SolidGameplayScreenShell>
  );
}

/* ==================== 16. Block Actor: Workbench (3x3 Crafting + Collapsible Recipe Book) ==================== */

export function BlockActorWorkbenchTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const inv = usePlayerInventorySelection(ctx);
  const hover = useSolidHoverTooltip(inv.inventoryItems, inv.hotbarItems);
  const { isNarrow, scrollbarMode } = resolveResponsiveFlags(ctx);

  const catalog = useMemo(() => createRecipeCatalog(ctx.locale), [ctx.locale]);
  const tabs = useMemo(() => createRecipeBookTabs(ctx.locale, false), [ctx.locale]);

  const [recipeBookOpen, setRecipeBookOpen] = useState(
    ctx.variant === 'recipe_book_open' || ctx.mockPreset === 'populated',
  );
  const [selectedTab, setSelectedTab] = useState<SolidRecipeBookTabId>(
    SolidRecipeBookTabId.RecipeSearch,
  );
  const [selectedRecipeIdx, setSelectedRecipeIdx] = useState<number>(3); // Diamond Pickaxe
  const [grid, setGrid] = useState<RichSolidSlotItem[]>(() =>
    ctx.mockPreset === 'empty'
      ? buildSlotGrid(9, {})
      : buildSlotGrid(9, catalog[3]?.grid3x3 ?? {}),
  );
  const [outputItem, setOutputItem] = useState<RichSolidSlotItem>(() =>
    ctx.mockPreset === 'empty' ? emptySlot() : catalog[3]?.item ?? emptySlot(),
  );

  useEffect(() => {
    if (ctx.variant === 'recipe_book_open') setRecipeBookOpen(true);
    else if (ctx.variant === 'compact') setRecipeBookOpen(false);
  }, [ctx.variant]);

  useEffect(() => {
    if (ctx.mockPreset === 'empty') {
      setGrid(buildSlotGrid(9, {}));
      setOutputItem(emptySlot());
    } else {
      const rec = catalog[selectedRecipeIdx] ?? catalog[0];
      setGrid(buildSlotGrid(9, rec.grid3x3));
      setOutputItem(rec.item);
    }
  }, [ctx.mockPreset, catalog, selectedRecipeIdx]);

  const visibleRecipes = useMemo(() => {
    if (
      selectedTab === SolidRecipeBookTabId.RecipeSearch ||
      selectedTab === SolidRecipeBookTabId.ItemSearch
    ) {
      return catalog;
    }
    return catalog.filter((r) => r.category === selectedTab);
  }, [catalog, selectedTab]);

  const recipeItems: SolidSlotItem[] = useMemo(
    () =>
      visibleRecipes.map((r) => ({
        ...r.item,
        isSelectedRecipeSlot: r.item.itemId === outputItem.itemId,
      })),
    [visibleRecipes, outputItem.itemId],
  );

  const handleToggleRecipeBook = useCallback(
    (open: boolean) => {
      playSound('random.click');
      setRecipeBookOpen(open);
    },
    [playSound],
  );

  const toolbar = (
    <>
      <button
        type="button"
        className={['gp-toolbar-btn', recipeBookOpen ? 'gp-toolbar-btn--active' : ''].join(' ')}
        onClick={() => handleToggleRecipeBook(!recipeBookOpen)}
      >
        {recipeBookOpen
          ? L(ctx.locale, '收起配方书', 'Close Recipe Book')
          : L(ctx.locale, '展开配方书', 'Open Recipe Book')}
      </button>
      <button
        type="button"
        className="gp-toolbar-btn"
        onClick={() => {
          playSound('random.click');
          setGrid(buildSlotGrid(9, {}));
          setOutputItem(emptySlot());
        }}
      >
        {L(ctx.locale, '清空合成格', 'Clear 3×3')}
      </button>
    </>
  );

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      toolbar={toolbar}
      statusText={
        inv.status ||
        `${L(ctx.locale, '工作台', 'Crafting Table')}${outputItem.name ? ` → ${outputItem.name}` : ''}`
      }
      withRecipeBook={recipeBookOpen}
      inventoryReplaced={isNarrow && recipeBookOpen}
      detachedRecipeBookToggle={
        <McRecipeBookOpenCloseToggle
          detached
          variant="crafting-table"
          checked={recipeBookOpen}
          onChange={handleToggleRecipeBook}
        />
      }
      recipeBookSlot={
        <McRecipeBook
          colorMode="recipeBook"
          open={recipeBookOpen}
          isNarrowScreen={isNarrow}
          tabs={tabs}
          selectedTab={selectedTab}
          items={recipeItems}
          columns={5}
          visibleHeight={isNarrow ? '17rem' : '22rem'}
          scrollbarMode={scrollbarMode}
          onSelectTab={(tab) => {
            playSound('random.click');
            setSelectedTab(tab.id);
          }}
          onToggleFiltering={() => playSound('random.click')}
          onSlotClick={(idx) => {
            const chosen = visibleRecipes[idx];
            if (!chosen) return;
            playSound(chosen.item.isDisabled ? 'ui.reject' : 'random.click');
            const origIdx = catalog.indexOf(chosen);
            if (origIdx >= 0) setSelectedRecipeIdx(origIdx);
            setGrid(buildSlotGrid(9, chosen.grid3x3));
            setOutputItem(chosen.item);
            inv.setStatus(`${L(ctx.locale, '已载入配方', 'Loaded recipe')}: ${chosen.item.name ?? ''}`);
          }}
        />
      }
      inventoryItems={inv.inventoryItems}
      hotbarItems={inv.hotbarItems}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={inv.handleInventoryClick}
      onHotbarSlotClick={inv.handleHotbarClick}
    >
      <McPanel colorMode="workbench">
        <McPanelText text={L(ctx.locale, '合成', 'Crafting')} />
        <McPanelSpacing />
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainerFixedGrid rows={3} columns={6} focusOffsetX={1.5} focusOffsetY={1.15}>
          <McFocusGrid columns={4}>
            <McFocusGrid rowSpan={3}>
              <McRecipeBookOpenCloseToggle
                x={0}
                y={1}
                variant="crafting-table"
                checked={recipeBookOpen}
                onChange={handleToggleRecipeBook}
              />
            </McFocusGrid>
            {grid.map((slotItem, idx) => (
              <McContainerSlot
                key={idx}
                container="craftingInputContainerItemsModel"
                index={idx}
                x={1 + (idx % 3)}
                y={Math.floor(idx / 3)}
                item={slotItem}
                onMouseEnter={(e) => hover.setHoveredSlot(slotItem, e.currentTarget)}
                onMouseLeave={() => hover.setHoveredSlot(null, null)}
                onClick={() => playSound('random.click')}
              />
            ))}
          </McFocusGrid>
          <McContainerIcon type="arrow" x={4} y={1} />
          <McFocusGrid focusOffsetX={1}>
            <McContainerSlot
              container="craftingOutputPreviewContainerItemsModel"
              index={0}
              x={5}
              y={1}
              item={outputItem}
              onMouseEnter={(e) => hover.setHoveredSlot(outputItem, e.currentTarget)}
              onMouseLeave={() => hover.setHoveredSlot(null, null)}
              onClick={() => {
                if (!outputItem.populated) {
                  playSound('ui.reject');
                  return;
                }
                playSound('random.click');
                inv.setStatus(L(ctx.locale, `合成成功: ${outputItem.name ?? ''}`, `Crafted: ${outputItem.name ?? ''}`));
              }}
            />
          </McFocusGrid>
        </McContainerFixedGrid>
        <McPanelSpacing />
      </McPanel>
    </SolidGameplayScreenShell>
  );
}
