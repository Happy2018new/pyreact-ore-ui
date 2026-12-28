import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  McContainerFixedGrid,
  McInventoryCrafting,
  McInventoryEquipment,
  McInventoryOffhandSlot,
  McPanel,
  McPanelCloseButton,
  McPaperdoll,
  McRecipeBook,
  McRecipeBookOpenCloseToggle,
  SolidRecipeBookTabId,
  type SolidSlotItem,
} from '../../components/solid';
import type { T2TemplateRenderContext } from '../types';
import { SolidGameplayScreenShell } from './block_actors';
import {
  L,
  createPlayerHotbarItems,
  createPlayerInventoryItems,
  createRecipeBookTabs,
  createRecipeCatalog,
  emptySlot,
  makeItem,
  resolveResponsiveFlags,
  useGameplayTemplateSound,
  useSolidHoverTooltip,
  type RichSolidSlotItem,
} from './fixtures';
import './styles.css';

/* ==================== Player Inventory Screen (`gameplay_solid.inventory`) ==================== */

export function PlayerInventoryTemplate({
  ctx,
}: {
  readonly ctx: T2TemplateRenderContext;
}): React.ReactElement {
  const playSound = useGameplayTemplateSound();
  const { isNarrow, isTouch, scrollbarMode } = resolveResponsiveFlags(ctx);
  const isEmpty = ctx.mockPreset === 'empty';

  const catalog = useMemo(() => createRecipeCatalog(ctx.locale), [ctx.locale]);
  const tabs = useMemo(() => createRecipeBookTabs(ctx.locale, true), [ctx.locale]);

  const [recipeBookOpen, setRecipeBookOpen] = useState(
    ctx.variant === 'recipe_book_open' || ctx.mockPreset === 'populated',
  );
  const [selectedTab, setSelectedTab] = useState<SolidRecipeBookTabId>(() => {
    switch (ctx.activeTab) {
      case 'item_search':
        return SolidRecipeBookTabId.ItemSearch;
      case 'construction':
        return SolidRecipeBookTabId.RecipeConstruction;
      case 'equipment':
        return SolidRecipeBookTabId.RecipeEquipment;
      case 'items':
        return SolidRecipeBookTabId.RecipeItems;
      case 'nature':
        return SolidRecipeBookTabId.RecipeNature;
      default:
        return SolidRecipeBookTabId.RecipeSearch;
    }
  });
  const [armorEquipped, setArmorEquipped] = useState(!isEmpty);
  const [offhandEquipped, setOffhandEquipped] = useState(!isEmpty);
  const [status, setStatus] = useState('');

  const [inventoryItems, setInventoryItems] = useState<RichSolidSlotItem[]>(() =>
    createPlayerInventoryItems(ctx.locale, isEmpty),
  );
  const [hotbarItems, setHotbarItems] = useState<RichSolidSlotItem[]>(() =>
    createPlayerHotbarItems(ctx.locale, isEmpty),
  );
  const [selectedSlot, setSelectedSlot] = useState<{
    section: 'inv' | 'hotbar';
    index: number;
  } | null>(null);

  const [craftInputs, setCraftInputs] = useState<
    readonly [
      RichSolidSlotItem?,
      RichSolidSlotItem?,
      RichSolidSlotItem?,
      RichSolidSlotItem?,
    ]
  >(() =>
    isEmpty
      ? [undefined, undefined, undefined, undefined]
      : catalog[0]?.grid2x2 ?? [undefined, undefined, undefined, undefined],
  );
  const [craftOutput, setCraftOutput] = useState<RichSolidSlotItem | undefined>(() =>
    isEmpty ? undefined : catalog[0]?.item,
  );

  useEffect(() => {
    if (ctx.variant === 'recipe_book_open') setRecipeBookOpen(true);
    else if (ctx.variant === 'armor_empty') setArmorEquipped(false);
    else if (ctx.variant === 'survival') {
      setRecipeBookOpen(false);
      setArmorEquipped(true);
      setOffhandEquipped(true);
    }
  }, [ctx.variant]);

  useEffect(() => {
    const empty = ctx.mockPreset === 'empty';
    setInventoryItems(createPlayerInventoryItems(ctx.locale, empty));
    setHotbarItems(createPlayerHotbarItems(ctx.locale, empty));
    setArmorEquipped(!empty);
    setOffhandEquipped(!empty);
    setCraftInputs(
      empty
        ? [undefined, undefined, undefined, undefined]
        : catalog[0]?.grid2x2 ?? [undefined, undefined, undefined, undefined],
    );
    setCraftOutput(empty ? undefined : catalog[0]?.item);
    setSelectedSlot(null);
  }, [ctx.locale, ctx.mockPreset, catalog]);

  const armorItems = useMemo<
    readonly [
      RichSolidSlotItem | undefined,
      RichSolidSlotItem | undefined,
      RichSolidSlotItem | undefined,
      RichSolidSlotItem | undefined,
    ]
  >(() => {
    if (!armorEquipped) return [undefined, undefined, undefined, undefined];
    return [
      makeItem('diamond_helmet', L(ctx.locale, '钻石头盔', 'Diamond Helmet'), {
        durability: 0.9,
        tooltipText: `§b${L(ctx.locale, '钻石头盔', 'Diamond Helmet')}\n§7${L(ctx.locale, '保护 IV · 水下呼吸 III', 'Protection IV · Respiration III')}`,
      }),
      makeItem('diamond_chestplate', L(ctx.locale, '钻石胸甲', 'Diamond Chestplate'), {
        durability: 0.82,
        tooltipText: `§b${L(ctx.locale, '钻石胸甲', 'Diamond Chestplate')}\n§7${L(ctx.locale, '保护 IV · 耐久 III', 'Protection IV · Unbreaking III')}`,
      }),
      makeItem('diamond_leggings', L(ctx.locale, '钻石护腿', 'Diamond Leggings'), {
        durability: 0.78,
        tooltipText: `§b${L(ctx.locale, '钻石护腿', 'Diamond Leggings')}\n§7${L(ctx.locale, '迅捷潜行 III', 'Swift Sneak III')}`,
      }),
      makeItem('diamond_boots', L(ctx.locale, '钻石靴子', 'Diamond Boots'), {
        durability: 0.85,
        tooltipText: `§b${L(ctx.locale, '钻石靴子', 'Diamond Boots')}\n§7${L(ctx.locale, '摔落缓冲 IV · 深海探索者 III', 'Feather Falling IV · Depth Strider III')}`,
      }),
    ];
  }, [armorEquipped, ctx.locale]);

  const offhandItem = useMemo<RichSolidSlotItem | undefined>(() => {
    if (!offhandEquipped) return undefined;
    return makeItem('totem', L(ctx.locale, '不死图腾', 'Totem of Undying'), {
      tooltipText: `§e${L(ctx.locale, '不死图腾', 'Totem of Undying')}\n§7${L(ctx.locale, '副手装备中', 'Equipped in offhand')}`,
    });
  }, [offhandEquipped, ctx.locale]);

  const decoratedInv = useMemo(
    () =>
      inventoryItems.map((it, idx) =>
        selectedSlot?.section === 'inv' && selectedSlot.index === idx
          ? { ...it, isTouchSelected: isTouch, isSelectedRecipeSlot: !isTouch }
          : it,
      ),
    [inventoryItems, selectedSlot, isTouch],
  );

  const decoratedHotbar = useMemo(
    () =>
      hotbarItems.map((it, idx) =>
        selectedSlot?.section === 'hotbar' && selectedSlot.index === idx
          ? { ...it, isTouchSelected: isTouch, isSelectedRecipeSlot: !isTouch }
          : it,
      ),
    [hotbarItems, selectedSlot, isTouch],
  );

  const hover = useSolidHoverTooltip(decoratedInv, decoratedHotbar);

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
        isSelectedRecipeSlot: r.item.itemId === craftOutput?.itemId,
      })),
    [visibleRecipes, craftOutput?.itemId],
  );

  const handleToggleRecipeBook = useCallback(
    (open: boolean) => {
      playSound('random.click');
      setRecipeBookOpen(open);
    },
    [playSound],
  );

  const handleInventoryClick = useCallback(
    (index: number, item: SolidSlotItem) => {
      playSound('random.click');
      if (selectedSlot && selectedSlot.section === 'inv' && selectedSlot.index === index) {
        setSelectedSlot(null);
        return;
      }
      if (selectedSlot && selectedSlot.section === 'inv') {
        const fromIdx = selectedSlot.index;
        setInventoryItems((prev) => {
          const next = [...prev];
          const tmp = next[fromIdx];
          next[fromIdx] = next[index];
          next[index] = tmp;
          return next;
        });
        setSelectedSlot(null);
        setStatus(L(ctx.locale, `移动物品栏 #${fromIdx + 1} ↔ #${index + 1}`, `Moved inventory #${fromIdx + 1} ↔ #${index + 1}`));
        return;
      }
      if (selectedSlot && selectedSlot.section === 'hotbar') {
        const fromIdx = selectedSlot.index;
        const fromIt = hotbarItems[fromIdx];
        const toIt = inventoryItems[index];
        setHotbarItems((prev) => prev.map((it, i) => (i === fromIdx ? toIt : it)));
        setInventoryItems((prev) => prev.map((it, i) => (i === index ? fromIt : it)));
        setSelectedSlot(null);
        return;
      }
      if (item.populated) {
        setSelectedSlot({ section: 'inv', index });
        setStatus(`${L(ctx.locale, '选中', 'Selected')}: ${item.name ?? `#${index + 1}`}`);
      }
    },
    [playSound, selectedSlot, hotbarItems, inventoryItems, ctx.locale],
  );

  const handleHotbarClick = useCallback(
    (index: number, item: SolidSlotItem) => {
      playSound('random.click');
      if (selectedSlot && selectedSlot.section === 'hotbar' && selectedSlot.index === index) {
        setSelectedSlot(null);
        return;
      }
      if (selectedSlot && selectedSlot.section === 'hotbar') {
        const fromIdx = selectedSlot.index;
        setHotbarItems((prev) => {
          const next = [...prev];
          const tmp = next[fromIdx];
          next[fromIdx] = next[index];
          next[index] = tmp;
          return next;
        });
        setSelectedSlot(null);
        return;
      }
      if (selectedSlot && selectedSlot.section === 'inv') {
        const fromIdx = selectedSlot.index;
        const fromIt = inventoryItems[fromIdx];
        const toIt = hotbarItems[index];
        setInventoryItems((prev) => prev.map((it, i) => (i === fromIdx ? toIt : it)));
        setHotbarItems((prev) => prev.map((it, i) => (i === index ? fromIt : it)));
        setSelectedSlot(null);
        return;
      }
      if (item.populated) {
        setSelectedSlot({ section: 'hotbar', index });
        setStatus(`${L(ctx.locale, '快捷栏', 'Hotbar')} #${index + 1}: ${item.name ?? ''}`);
      }
    },
    [playSound, selectedSlot, inventoryItems, hotbarItems, ctx.locale],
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
          : L(ctx.locale, '打开配方书 (6页签)', 'Open Recipe Book (6 tabs)')}
      </button>
      <button
        type="button"
        className={['gp-toolbar-btn', !armorEquipped ? 'gp-toolbar-btn--active' : ''].join(' ')}
        onClick={() => {
          playSound('random.click');
          setArmorEquipped((v) => !v);
        }}
      >
        {armorEquipped
          ? L(ctx.locale, '卸下盔甲 (看剪影)', 'Unequip Armor')
          : L(ctx.locale, '穿戴钻石套', 'Equip Diamond Armor')}
      </button>
      <button
        type="button"
        className={['gp-toolbar-btn', !offhandEquipped ? 'gp-toolbar-btn--active' : ''].join(' ')}
        onClick={() => {
          playSound('random.click');
          setOffhandEquipped((v) => !v);
        }}
      >
        {offhandEquipped
          ? L(ctx.locale, '清空副手 (看盾牌剪影)', 'Clear Offhand')
          : L(ctx.locale, '装备副手图腾', 'Equip Offhand')}
      </button>
    </>
  );

  return (
    <SolidGameplayScreenShell
      ctx={ctx}
      toolbar={toolbar}
      statusText={status || L(ctx.locale, '生存物品栏 · 纸娃娃 · 2×2 合成 · 配方书', 'Survival Inventory · Paperdoll · 2×2 Crafting · Recipe Book')}
      withRecipeBook={recipeBookOpen}
      inventoryReplaced={isNarrow && recipeBookOpen}
      detachedRecipeBookToggle={
        <McRecipeBookOpenCloseToggle
          detached
          variant="inventory"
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
          visibleHeight={isNarrow ? '17rem' : '24rem'}
          scrollbarMode={scrollbarMode}
          onSelectTab={(tab) => {
            playSound('random.click');
            setSelectedTab(tab.id);
          }}
          onToggleFiltering={() => playSound('random.click')}
          onSlotClick={(idx) => {
            const rec = visibleRecipes[idx];
            if (!rec) return;
            playSound(rec.item.isDisabled ? 'ui.reject' : 'random.click');
            if (rec.grid2x2) {
              setCraftInputs(rec.grid2x2);
              setCraftOutput(rec.item);
              setStatus(
                L(ctx.locale, `2×2 合成填入: ${rec.item.name ?? ''}`, `2×2 Loaded: ${rec.item.name ?? ''}`),
              );
            } else {
              setCraftInputs([undefined, undefined, undefined, undefined]);
              setCraftOutput(emptySlot());
              setStatus(
                L(
                  ctx.locale,
                  `${rec.item.name ?? ''} 需要 3×3 工作台合成`,
                  `${rec.item.name ?? ''} requires a 3×3 Crafting Table`,
                ),
              );
            }
          }}
        />
      }
      inventoryItems={decoratedInv}
      hotbarItems={decoratedHotbar}
      hoveredItem={hover.hovered.item}
      hoveredAnchor={hover.hovered.anchorEl}
      onStageMouseMove={hover.handleStageMouseMove}
      onStageMouseLeave={hover.clearHover}
      onInventorySlotClick={handleInventoryClick}
      onHotbarSlotClick={handleHotbarClick}
    >
      <McPanel colorMode="dark">
        <McPanelCloseButton onClose={() => playSound('random.click')} />
        <McContainerFixedGrid rows={4} columns={9} focusOffsetY={0.42}>
          <McInventoryEquipment
            x={0}
            y={0}
            items={armorItems}
            onSlotClick={(slotIdx) => {
              playSound('random.click');
              const piece = armorItems[slotIdx];
              if (piece?.populated) {
                setStatus(`${L(ctx.locale, '装备槽', 'Armor')} #${slotIdx + 1}: ${piece.name ?? ''}`);
              } else {
                setArmorEquipped(true);
              }
            }}
          />
          <McPaperdoll x={1} y={0} skinKey="player" />
          <McInventoryOffhandSlot
            x={4}
            y={3}
            item={offhandItem}
            onClick={() => {
              playSound('random.click');
              setOffhandEquipped((v) => !v);
            }}
          />
          <McInventoryCrafting
            x={5}
            y={0}
            title={L(ctx.locale, '合成', 'Crafting')}
            inputItems={craftInputs}
            outputItem={craftOutput}
            recipeBookOpen={recipeBookOpen}
            onToggleRecipeBook={handleToggleRecipeBook}
            onInputSlotClick={(slotIdx) => {
              playSound('random.click');
              const it = craftInputs[slotIdx];
              setStatus(
                it?.name
                  ? `${L(ctx.locale, '2×2 合成格', '2×2 Grid')}: ${it.name}`
                  : L(ctx.locale, '2×2 空合成格', 'Empty 2×2 slot'),
              );
            }}
            onOutputSlotClick={() => {
              if (!craftOutput?.populated) {
                playSound('ui.reject');
                return;
              }
              playSound('random.click');
              setStatus(
                L(ctx.locale, `合成成功: ${craftOutput.name ?? ''}`, `Crafted: ${craftOutput.name ?? ''}`),
              );
            }}
          />
        </McContainerFixedGrid>
      </McPanel>
    </SolidGameplayScreenShell>
  );
}
