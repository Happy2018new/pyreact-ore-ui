import React, { useCallback, useState } from 'react';
import { buildGeoItemUrl } from '../../core/assets';
import { useSound, type VerifiedOreSoundId } from '../../core/sound';
import {
  DEFAULT_RECIPE_BOOK_TABS,
  SolidRecipeBookTabId,
  type SolidBundleColorMode,
  type SolidBundleTooltipItem,
  type SolidInputLegendEntry,
  type SolidLoomPattern,
  type SolidPanelColorMode,
  type SolidRecipeBookTab,
  type SolidSlotItem,
} from '../../components/solid';
import {
  ContainerItemStatusType,
  type ContainerItemData,
  type GameplayInputMode,
  type TradeOfferData,
  type TradeTierData,
} from '../../components/gameplay_ddui';
import type { T2TemplateRenderContext } from '../types';

/* ==================== Locale & Sound Utilities ==================== */

export function isZhLocale(locale?: string): boolean {
  return Boolean(locale && locale.toLowerCase().startsWith('zh'));
}

export function L(locale: string | undefined, zh: string, en: string): string {
  return isZhLocale(locale) ? zh : en;
}

/**
 * Safe sound trigger calling Ore UI's `useSound()` hook when inside `<OreUIProvider>`,
 * falling back to a quiet no-op if rendered completely standalone.
 */
export function useGameplayTemplateSound(): (
  soundId: VerifiedOreSoundId | (string & {}),
) => void {
  let playFn: ((id: VerifiedOreSoundId | (string & {})) => void) | null = null;
  try {
    const { play } = useSound();
    playFn = (id) => {
      play(id);
    };
  } catch {
    playFn = null;
  }
  return useCallback(
    (soundId: VerifiedOreSoundId | (string & {})) => {
      playFn?.(soundId);
    },
    [playFn],
  );
}

export function resolveResponsiveFlags(ctx: T2TemplateRenderContext): {
  readonly isTouch: boolean;
  readonly isGamepad: boolean;
  readonly isNarrow: boolean;
  readonly isPocket: boolean;
  readonly scrollbarMode: 'mouse' | 'touch';
  readonly gameplayInputMode: GameplayInputMode;
} {
  const isTouch = ctx.inputMode === 'touch';
  const isGamepad = ctx.inputMode === 'gamepad';
  const isNarrow = ctx.narrow || ctx.mockPreset === 'narrow';
  const isPocket = isTouch || isNarrow;
  return {
    isTouch,
    isGamepad,
    isNarrow,
    isPocket,
    scrollbarMode: isTouch ? 'touch' : 'mouse',
    gameplayInputMode: ctx.inputMode,
  };
}

/* ==================== Verified Asset & Item Builders ==================== */

export const BUNDLE_ICON_URL = '/hbui/assets/bundle-cceb96d6b9961063251f.png';
export const NINE_SLICE_DEMO_SVG =
  '/hbui/assets/imageNineSliceDemo-280a7470e51e744ffe6f.svg';

export function geoIcon(itemName: string): string {
  return buildGeoItemUrl(itemName, { width: 64, height: 64 });
}

export interface RichSolidSlotItem extends SolidSlotItem {
  readonly itemId?: string;
  readonly bundleInfo?: {
    readonly colorMode: SolidBundleColorMode;
    readonly name: string;
    readonly fillWidth: string;
    readonly fillLabel: string;
    readonly isEmpty?: boolean;
    readonly isFull?: boolean;
    readonly hiddenAmount?: number;
    readonly items: readonly SolidBundleTooltipItem[];
  };
}

export function makeItem(
  id: string,
  name: string,
  opts?: {
    amount?: number;
    durability?: number;
    tooltipText?: string;
    isDisabled?: boolean;
    isGhost?: boolean;
    isSelectedRecipeSlot?: boolean;
    isTouchSelected?: boolean;
    iconOverride?: string;
    bundleInfo?: RichSolidSlotItem['bundleInfo'];
  },
): RichSolidSlotItem {
  const amount = opts?.amount ?? 1;
  const hasDur = typeof opts?.durability === 'number';
  const durPct = hasDur ? Math.max(0, Math.min(100, Math.round(opts.durability! * 100))) : 0;
  const durColor = durPct > 55 ? '#55ff55' : durPct > 28 ? '#ffff55' : '#ff5555';

  return {
    itemId: id,
    populated: true,
    iconUrl: opts?.iconOverride ?? geoIcon(id),
    shouldShowImage: true,
    amount: amount > 1 ? amount : undefined,
    shouldShowAmount: amount > 1,
    shouldShowStatusBar: hasDur,
    statusBarWidth: hasDur ? `${durPct}%` : undefined,
    statusBarColor: hasDur ? durColor : undefined,
    isDisabled: opts?.isDisabled,
    isGhost: opts?.isGhost,
    isSelectedRecipeSlot: opts?.isSelectedRecipeSlot,
    isTouchSelected: opts?.isTouchSelected,
    name,
    tooltipText: opts?.tooltipText ?? `§f${name}`,
    bundleInfo: opts?.bundleInfo,
  };
}

export function emptySlot(): RichSolidSlotItem {
  return {
    populated: false,
    shouldShowImage: false,
  };
}

export function buildSlotGrid(
  size: number,
  entries: Readonly<Record<number, RichSolidSlotItem>>,
): RichSolidSlotItem[] {
  return Array.from({ length: size }, (_, i) => entries[i] ?? emptySlot());
}

/* ==================== Sample Bundle Fixture ==================== */

export function createSampleBundleItem(
  locale: string | undefined,
  colorMode: SolidBundleColorMode = 'purple',
): RichSolidSlotItem {
  const bundleName = L(locale, '紫色收纳袋', 'Purple Bundle');
  return makeItem('purple_bundle', bundleName, {
    iconOverride: BUNDLE_ICON_URL,
    tooltipText: `§d${bundleName}\n§736 / 64`,
    bundleInfo: {
      colorMode,
      name: bundleName,
      fillWidth: '56%',
      fillLabel: '36 / 64',
      items: [
        { iconUrl: geoIcon('diamond'), amount: 8, name: L(locale, '钻石', 'Diamond') },
        { iconUrl: geoIcon('emerald'), amount: 6, name: L(locale, '绿宝石', 'Emerald') },
        { iconUrl: geoIcon('apple_golden'), amount: 4, name: L(locale, '金苹果', 'Golden Apple') },
        { iconUrl: geoIcon('ender_pearl'), amount: 4, name: L(locale, '末影珍珠', 'Ender Pearl') },
        { iconUrl: geoIcon('iron_ingot'), amount: 14, name: L(locale, '铁锭', 'Iron Ingot') },
      ],
    },
  });
}

/* ==================== Standard Player Inventory & Hotbar ==================== */

export function createPlayerInventoryItems(
  locale: string | undefined,
  empty = false,
): RichSolidSlotItem[] {
  if (empty) return buildSlotGrid(27, {});
  return buildSlotGrid(27, {
    0: makeItem('planks_oak', L(locale, '橡木木板', 'Oak Planks'), {
      amount: 64,
      tooltipText: `§f${L(locale, '橡木木板', 'Oak Planks')}\n§7minecraft:oak_planks`,
    }),
    1: makeItem('cobblestone', L(locale, '圆石', 'Cobblestone'), {
      amount: 64,
      tooltipText: `§f${L(locale, '圆石', 'Cobblestone')}\n§7minecraft:cobblestone`,
    }),
    2: makeItem('stick', L(locale, '木棍', 'Stick'), { amount: 32 }),
    3: makeItem('coal', L(locale, '煤炭', 'Coal'), { amount: 40 }),
    4: makeItem('iron_ingot', L(locale, '铁锭', 'Iron Ingot'), { amount: 28 }),
    5: makeItem('redstone_dust', L(locale, '红石粉', 'Redstone Dust'), { amount: 32 }),
    6: makeItem('gold_ingot', L(locale, '金锭', 'Gold Ingot'), { amount: 16 }),
    7: makeItem('diamond', L(locale, '钻石', 'Diamond'), {
      amount: 12,
      tooltipText: `§b${L(locale, '钻石', 'Diamond')}\n§7${L(locale, '稀有锻造矿物', 'Rare crafting gem')}`,
    }),
    8: createSampleBundleItem(locale, 'purple'),
    9: makeItem('arrow', L(locale, '箭', 'Arrow'), { amount: 48 }),
    10: makeItem('bucket_lava', L(locale, '熔岩桶', 'Lava Bucket')),
    12: makeItem('ender_pearl', L(locale, '末影珍珠', 'Ender Pearl'), { amount: 8 }),
    14: makeItem('book_enchanted', L(locale, '附魔书', 'Enchanted Book'), {
      tooltipText: `§e${L(locale, '附魔书', 'Enchanted Book')}\n§7${L(locale, '经验修补 I', 'Mending I')}\n§7${L(locale, '耐久 III', 'Unbreaking III')}`,
    }),
    18: makeItem('bread', L(locale, '面包', 'Bread'), { amount: 16 }),
    19: makeItem('apple_golden', L(locale, '金苹果', 'Golden Apple'), {
      amount: 6,
      tooltipText: `§b${L(locale, '金苹果', 'Golden Apple')}\n§9${L(locale, '生命恢复 II (0:05)', 'Regeneration II (0:05)')}\n§9${L(locale, '伤害吸收 (2:00)', 'Absorption (2:00)')}`,
    }),
    21: makeItem('emerald', L(locale, '绿宝石', 'Emerald'), { amount: 24 }),
    24: makeItem('lantern', L(locale, '灯笼', 'Lantern'), { amount: 12 }),
  });
}

export function createPlayerHotbarItems(
  locale: string | undefined,
  empty = false,
): RichSolidSlotItem[] {
  if (empty) return buildSlotGrid(9, {});
  return buildSlotGrid(9, {
    0: makeItem('diamond_sword', L(locale, '钻石剑', 'Diamond Sword'), {
      durability: 0.92,
      tooltipText: `§b${L(locale, '钻石剑', 'Diamond Sword')}\n§7${L(locale, '锋利 V', 'Sharpness V')}\n§7${L(locale, '耐久 III', 'Unbreaking III')}\n§9+10 ${L(locale, '攻击伤害', 'Attack Damage')}`,
    }),
    1: makeItem('diamond_pickaxe', L(locale, '钻石镐', 'Diamond Pickaxe'), {
      durability: 0.76,
      tooltipText: `§b${L(locale, '钻石镐', 'Diamond Pickaxe')}\n§7${L(locale, '效率 IV', 'Efficiency IV')}\n§7${L(locale, '时运 III', 'Fortune III')}`,
    }),
    2: makeItem('diamond_axe', L(locale, '钻石斧', 'Diamond Axe'), { durability: 0.85 }),
    3: makeItem('torch', L(locale, '火把', 'Torch'), { amount: 64 }),
    4: makeItem('cobblestone', L(locale, '圆石', 'Cobblestone'), { amount: 64 }),
    5: makeItem('beef_cooked', L(locale, '熟牛排', 'Steak'), { amount: 32 }),
    6: makeItem('bucket_water', L(locale, '水桶', 'Water Bucket')),
    7: makeItem('bow_standby', L(locale, '弓', 'Bow'), {
      durability: 0.52,
      tooltipText: `§b${L(locale, '弓', 'Bow')}\n§7${L(locale, '力量 IV', 'Power IV')}\n§7${L(locale, '无限 I', 'Infinity I')}`,
    }),
    8: makeItem('carrot_golden', L(locale, '金胡萝卜', 'Golden Carrot'), { amount: 16 }),
  });
}

/* ==================== Block Actor Container Fixtures ==================== */

export function createChestItems(
  locale: string | undefined,
  doubleChest: boolean,
  empty = false,
): RichSolidSlotItem[] {
  const size = doubleChest ? 54 : 27;
  if (empty) return buildSlotGrid(size, {});
  const entries: Record<number, RichSolidSlotItem> = {
    0: makeItem('diamond_sword', L(locale, '钻石剑', 'Diamond Sword'), {
      durability: 0.88,
      tooltipText: `§b${L(locale, '钻石剑', 'Diamond Sword')}\n§7${L(locale, '锋利 V', 'Sharpness V')}\n§7${L(locale, '抢夺 III', 'Looting III')}`,
    }),
    1: makeItem('diamond_pickaxe', L(locale, '钻石镐', 'Diamond Pickaxe'), { durability: 0.64 }),
    2: makeItem('apple_golden', L(locale, '金苹果', 'Golden Apple'), { amount: 16 }),
    3: makeItem('ender_pearl', L(locale, '末影珍珠', 'Ender Pearl'), { amount: 12 }),
    4: makeItem('diamond', L(locale, '钻石', 'Diamond'), { amount: 32 }),
    5: makeItem('iron_ingot', L(locale, '铁锭', 'Iron Ingot'), { amount: 64 }),
    6: makeItem('gold_ingot', L(locale, '金锭', 'Gold Ingot'), { amount: 48 }),
    7: makeItem('emerald', L(locale, '绿宝石', 'Emerald'), { amount: 24 }),
    8: makeItem('redstone_dust', L(locale, '红石粉', 'Redstone Dust'), { amount: 64 }),
    10: makeItem('book_enchanted', L(locale, '附魔书', 'Enchanted Book'), {
      tooltipText: `§e${L(locale, '附魔书', 'Enchanted Book')}\n§7${L(locale, '保护 IV', 'Protection IV')}`,
    }),
    11: makeItem('bow_standby', L(locale, '弓', 'Bow'), { durability: 0.45 }),
    12: makeItem('arrow', L(locale, '箭', 'Arrow'), { amount: 64 }),
    14: makeItem('coal', L(locale, '煤炭', 'Coal'), { amount: 64 }),
    15: makeItem('torch', L(locale, '火把', 'Torch'), { amount: 48 }),
    19: makeItem('bucket_water', L(locale, '水桶', 'Water Bucket')),
    20: makeItem('compass_item', L(locale, '指南针', 'Compass')),
    22: makeItem('netherite_ingot', L(locale, '下界合金锭', 'Netherite Ingot'), {
      amount: 4,
      tooltipText: `§d${L(locale, '下界合金锭', 'Netherite Ingot')}\n§7${L(locale, '远古残骸精炼而成', 'Forged from Ancient Debris')}`,
    }),
    25: createSampleBundleItem(locale, 'blue'),
  };
  if (doubleChest) {
    entries[27] = makeItem('planks_oak', L(locale, '橡木木板', 'Oak Planks'), { amount: 64 });
    entries[28] = makeItem('bookshelf', L(locale, '书架', 'Bookshelf'), { amount: 15 });
    entries[29] = makeItem('obsidian', L(locale, '黑曜石', 'Obsidian'), { amount: 32 });
    entries[31] = makeItem('blaze_rod', L(locale, '烈焰棒', 'Blaze Rod'), { amount: 18 });
    entries[33] = makeItem('lantern', L(locale, '灯笼', 'Lantern'), { amount: 24 });
    entries[36] = makeItem('experience_bottle', L(locale, '附魔之瓶', "Bottle o' Enchanting"), { amount: 32 });
    entries[38] = makeItem('elytra', L(locale, '鞘翅', 'Elytra'), { durability: 0.78 });
    entries[39] = makeItem('fireworks', L(locale, '烟花火箭', 'Firework Rocket'), { amount: 64 });
    entries[42] = makeItem('totem', L(locale, '不死图腾', 'Totem of Undying'));
    entries[47] = makeItem('clock_item', L(locale, '时钟', 'Clock'));
    entries[50] = makeItem('shulker_shell', L(locale, '潜影壳', 'Shulker Shell'), { amount: 8 });
  }
  return buildSlotGrid(size, entries);
}

export function createBarrelItems(locale: string | undefined, empty = false): RichSolidSlotItem[] {
  if (empty) return buildSlotGrid(27, {});
  return buildSlotGrid(27, {
    0: makeItem('bread', L(locale, '面包', 'Bread'), { amount: 32 }),
    1: makeItem('beef_cooked', L(locale, '熟牛排', 'Steak'), { amount: 24 }),
    2: makeItem('carrot_golden', L(locale, '金胡萝卜', 'Golden Carrot'), { amount: 16 }),
    3: makeItem('apple', L(locale, '苹果', 'Apple'), { amount: 18 }),
    5: makeItem('cod_cooked', L(locale, '熟鳕鱼', 'Cooked Cod'), { amount: 20 }),
    6: makeItem('salmon_cooked', L(locale, '熟鲑鱼', 'Cooked Salmon'), { amount: 14 }),
    9: makeItem('wheat', L(locale, '小麦', 'Wheat'), { amount: 64 }),
    10: makeItem('potato_baked', L(locale, '烤马铃薯', 'Baked Potato'), { amount: 28 }),
    13: makeItem('bucket_water', L(locale, '水桶', 'Water Bucket')),
    16: makeItem('fishing_rod_uncast', L(locale, '钓鱼竿', 'Fishing Rod'), { durability: 0.72 }),
  });
}

export function createShulkerEndgameItems(
  locale: string | undefined,
  empty = false,
): RichSolidSlotItem[] {
  if (empty) return buildSlotGrid(27, {});
  return buildSlotGrid(27, {
    0: makeItem('elytra', L(locale, '鞘翅', 'Elytra'), {
      durability: 0.74,
      tooltipText: `§d${L(locale, '鞘翅', 'Elytra')}\n§7${L(locale, '耐久 III', 'Unbreaking III')}\n§7${L(locale, '经验修补 I', 'Mending I')}`,
    }),
    1: makeItem('fireworks', L(locale, '烟花火箭', 'Firework Rocket'), {
      amount: 64,
      tooltipText: `§f${L(locale, '烟花火箭', 'Firework Rocket')}\n§7${L(locale, '飞行时间: 3', 'Flight Duration: 3')}`,
    }),
    2: makeItem('totem', L(locale, '不死图腾', 'Totem of Undying'), {
      tooltipText: `§e${L(locale, '不死图腾', 'Totem of Undying')}`,
    }),
    3: makeItem('apple_golden', L(locale, '金苹果', 'Golden Apple'), { amount: 32 }),
    4: makeItem('ender_pearl', L(locale, '末影珍珠', 'Ender Pearl'), { amount: 16 }),
    5: makeItem('shulker_shell', L(locale, '潜影壳', 'Shulker Shell'), { amount: 12 }),
    6: makeItem('experience_bottle', L(locale, '附魔之瓶', "Bottle o' Enchanting"), { amount: 64 }),
    7: makeItem('chorus_fruit', L(locale, '紫颂果', 'Chorus Fruit'), { amount: 32 }),
    8: makeItem('diamond_pickaxe', L(locale, '精准采集钻石镐', 'Silk Touch Pickaxe'), {
      durability: 0.94,
      tooltipText: `§b${L(locale, '精准采集钻石镐', 'Silk Touch Pickaxe')}\n§7${L(locale, '效率 V', 'Efficiency V')}\n§7${L(locale, '精准采集 I', 'Silk Touch I')}`,
    }),
    10: makeItem('obsidian', L(locale, '黑曜石', 'Obsidian'), { amount: 64 }),
    11: makeItem('beacon', L(locale, '信标', 'Beacon'), {
      tooltipText: `§b${L(locale, '信标', 'Beacon')}\n§7${L(locale, '末地探险储备', 'End expedition gear')}`,
    }),
    12: makeItem('netherite_ingot', L(locale, '下界合金锭', 'Netherite Ingot'), { amount: 8 }),
    14: makeItem('lantern', L(locale, '灯笼', 'Lantern'), { amount: 32 }),
    16: createSampleBundleItem(locale, 'magenta'),
    20: makeItem('blaze_rod', L(locale, '烈焰棒', 'Blaze Rod'), { amount: 24 }),
    22: makeItem('diamond', L(locale, '钻石', 'Diamond'), { amount: 42 }),
  });
}

export function createEnderChestItems(
  locale: string | undefined,
  empty = false,
): RichSolidSlotItem[] {
  if (empty) return buildSlotGrid(27, {});
  return buildSlotGrid(27, {
    0: makeItem('netherite_ingot', L(locale, '下界合金锭', 'Netherite Ingot'), { amount: 12 }),
    1: makeItem('diamond', L(locale, '钻石', 'Diamond'), { amount: 64 }),
    2: makeItem('emerald', L(locale, '绿宝石', 'Emerald'), { amount: 48 }),
    3: makeItem('totem', L(locale, '不死图腾', 'Totem of Undying')),
    4: makeItem('elytra', L(locale, '鞘翅', 'Elytra'), { durability: 0.91 }),
    5: makeItem('fireworks', L(locale, '烟花火箭', 'Firework Rocket'), { amount: 64 }),
    6: makeItem('ender_pearl', L(locale, '末影珍珠', 'Ender Pearl'), { amount: 16 }),
    8: createSampleBundleItem(locale, 'purple'),
    10: makeItem('beacon', L(locale, '信标', 'Beacon')),
    11: makeItem('apple_golden', L(locale, '金苹果', 'Golden Apple'), { amount: 20 }),
    14: makeItem('book_enchanted', L(locale, '附魔书', 'Enchanted Book'), {
      tooltipText: `§e${L(locale, '附魔书', 'Enchanted Book')}\n§7${L(locale, '经验修补 I', 'Mending I')}`,
    }),
    18: makeItem('obsidian', L(locale, '黑曜石', 'Obsidian'), { amount: 64 }),
    22: makeItem('experience_bottle', L(locale, '附魔之瓶', "Bottle o' Enchanting"), { amount: 64 }),
  });
}

export function createTrappedChestItems(
  locale: string | undefined,
  doubleChest: boolean,
  empty = false,
): RichSolidSlotItem[] {
  const size = doubleChest ? 54 : 27;
  if (empty) return buildSlotGrid(size, {});
  const entries: Record<number, RichSolidSlotItem> = {
    0: makeItem('redstone_dust', L(locale, '红石粉', 'Redstone Dust'), { amount: 64 }),
    1: makeItem('repeater', L(locale, '红石中继器', 'Redstone Repeater'), { amount: 16 }),
    2: makeItem('comparator', L(locale, '红石比较器', 'Redstone Comparator'), { amount: 8 }),
    4: makeItem('arrow', L(locale, '箭', 'Arrow'), { amount: 64 }),
    6: makeItem('gunpowder', L(locale, '火药', 'Gunpowder'), { amount: 32 }),
    8: makeItem('diamond', L(locale, '诱饵钻石', 'Bait Diamond'), {
      amount: 3,
      tooltipText: `§b${L(locale, '诱饵钻石', 'Bait Diamond')}\n§c${L(locale, '小心陷阱箱红石信号！', 'Watch out for redstone trigger!')}`,
    }),
    12: makeItem('torch', L(locale, '红石火把', 'Torch'), { amount: 16 }),
    14: makeItem('slimeball', L(locale, '黏液球', 'Slimeball'), { amount: 24 }),
  };
  if (doubleChest) {
    entries[28] = makeItem('cobblestone', L(locale, '圆石', 'Cobblestone'), { amount: 64 });
    entries[31] = makeItem('iron_ingot', L(locale, '铁锭', 'Iron Ingot'), { amount: 32 });
    entries[35] = makeItem('redstone_dust', L(locale, '红石粉', 'Redstone Dust'), { amount: 64 });
  }
  return buildSlotGrid(size, entries);
}

export function createDispenserItems(locale: string | undefined, empty = false): RichSolidSlotItem[] {
  if (empty) return buildSlotGrid(9, {});
  return buildSlotGrid(9, {
    0: makeItem('arrow', L(locale, '箭', 'Arrow'), { amount: 64 }),
    1: makeItem('fireball', L(locale, '火焰弹', 'Fire Charge'), { amount: 16 }),
    2: makeItem('arrow', L(locale, '箭', 'Arrow'), { amount: 64 }),
    3: makeItem('bucket_water', L(locale, '水桶', 'Water Bucket')),
    4: makeItem('fireworks', L(locale, '烟花火箭', 'Firework Rocket'), { amount: 32 }),
    5: makeItem('snowball', L(locale, '雪球', 'Snowball'), { amount: 16 }),
    6: makeItem('bone_meal', L(locale, '骨粉', 'Bone Meal'), { amount: 48 }),
    7: makeItem('experience_bottle', L(locale, '附魔之瓶', "Bottle o' Enchanting"), { amount: 12 }),
    8: makeItem('egg', L(locale, '鸡蛋', 'Egg'), { amount: 16 }),
  });
}

export function createDropperItems(locale: string | undefined, empty = false): RichSolidSlotItem[] {
  if (empty) return buildSlotGrid(9, {});
  return buildSlotGrid(9, {
    0: makeItem('iron_ingot', L(locale, '铁锭', 'Iron Ingot'), { amount: 32 }),
    1: makeItem('gold_ingot', L(locale, '金锭', 'Gold Ingot'), { amount: 16 }),
    2: makeItem('copper_ingot', L(locale, '铜锭', 'Copper Ingot'), { amount: 48 }),
    4: makeItem('coal', L(locale, '煤炭', 'Coal'), { amount: 64 }),
    6: makeItem('cobblestone', L(locale, '圆石', 'Cobblestone'), { amount: 64 }),
    8: makeItem('redstone_dust', L(locale, '红石粉', 'Redstone Dust'), { amount: 32 }),
  });
}

export function createHopperItems(locale: string | undefined, empty = false): RichSolidSlotItem[] {
  if (empty) return buildSlotGrid(5, {});
  return buildSlotGrid(5, {
    0: makeItem('iron_ingot', L(locale, '铁锭', 'Iron Ingot'), { amount: 42 }),
    1: makeItem('coal', L(locale, '煤炭', 'Coal'), { amount: 18 }),
    2: makeItem('raw_iron', L(locale, '粗铁', 'Raw Iron'), { amount: 24 }),
    3: makeItem('gold_ingot', L(locale, '金锭', 'Gold Ingot'), { amount: 9 }),
  });
}

/* ==================== Loom 12 Banner Pattern Fixtures ==================== */

function makeLoomPatternSvg(bg: string, fg: string, shapes: string): string {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="4" y="1" width="8" height="14" fill="${bg}"/>${shapes.replace(/FG/g, fg)}<rect x="4" y="1" width="8" height="14" fill="none" stroke="#1e1e1f" stroke-width="1"/></svg>`;
  return `data:image/svg+xml;utf8,${encodeURIComponent(svg)}`;
}

export function createLoomPatterns(locale: string | undefined): readonly SolidLoomPattern[] {
  return [
    {
      id: 'border',
      name: L(locale, '方框边', 'Bordure'),
      iconUrl: makeLoomPatternSvg(
        '#e6e8eb',
        '#2e6be5',
        '<rect x="5" y="2" width="6" height="1" fill="FG"/><rect x="5" y="13" width="6" height="1" fill="FG"/><rect x="5" y="2" width="1" height="12" fill="FG"/><rect x="10" y="2" width="1" height="12" fill="FG"/>',
      ),
    },
    {
      id: 'cross',
      name: L(locale, '正十字', 'Cross'),
      iconUrl: makeLoomPatternSvg(
        '#e6e8eb',
        '#ca3636',
        '<rect x="7" y="2" width="2" height="12" fill="FG"/><rect x="5" y="7" width="6" height="2" fill="FG"/>',
      ),
    },
    {
      id: 'stripe_v',
      name: L(locale, '中竖条', 'Pale'),
      iconUrl: makeLoomPatternSvg('#e6e8eb', '#2e6be5', '<rect x="7" y="2" width="2" height="12" fill="FG"/>'),
    },
    {
      id: 'stripe_h',
      name: L(locale, '中横条', 'Fess'),
      iconUrl: makeLoomPatternSvg('#e6e8eb', '#ffaa00', '<rect x="5" y="6" width="6" height="4" fill="FG"/>'),
    },
    {
      id: 'base',
      name: L(locale, '底横条', 'Base'),
      iconUrl: makeLoomPatternSvg('#e6e8eb', '#8932b8', '<rect x="5" y="10" width="6" height="4" fill="FG"/>'),
    },
    {
      id: 'chief',
      name: L(locale, '顶横条', 'Chief'),
      iconUrl: makeLoomPatternSvg('#e6e8eb', '#169c9c', '<rect x="5" y="2" width="6" height="4" fill="FG"/>'),
    },
    {
      id: 'diamond',
      name: L(locale, '菱形', 'Lozenge'),
      iconUrl: makeLoomPatternSvg('#e6e8eb', '#3c8527', '<polygon points="8,4 10,8 8,12 6,8" fill="FG"/>'),
    },
    {
      id: 'creeper',
      name: L(locale, '苦力怕盾徽', 'Creeper Charge'),
      iconUrl: makeLoomPatternSvg(
        '#6cc349',
        '#1e1e1f',
        '<rect x="6" y="4" width="1" height="2" fill="FG"/><rect x="9" y="4" width="1" height="2" fill="FG"/><rect x="7" y="6" width="2" height="3" fill="FG"/><rect x="6" y="8" width="1" height="3" fill="FG"/><rect x="9" y="8" width="1" height="3" fill="FG"/>',
      ),
    },
    {
      id: 'stripe_l',
      name: L(locale, '左竖条', 'Pale Dexter'),
      iconUrl: makeLoomPatternSvg('#e6e8eb', '#2e6be5', '<rect x="5" y="2" width="2" height="12" fill="FG"/>'),
    },
    {
      id: 'stripe_r',
      name: L(locale, '右竖条', 'Pale Sinister'),
      iconUrl: makeLoomPatternSvg('#e6e8eb', '#ca3636', '<rect x="9" y="2" width="2" height="12" fill="FG"/>'),
    },
    {
      id: 'chevron',
      name: L(locale, '底三角', 'Chevron'),
      iconUrl: makeLoomPatternSvg('#e6e8eb', '#ffaa00', '<polygon points="5,14 8,9 11,14" fill="FG"/>'),
    },
    {
      id: 'circle',
      name: L(locale, '圆形', 'Roundel'),
      iconUrl: makeLoomPatternSvg('#e6e8eb', '#ca3636', '<rect x="6" y="6" width="4" height="4" fill="FG"/>'),
    },
  ];
}

/* ==================== Recipe Book Fixtures ==================== */

export interface CraftableRecipeFixture {
  readonly item: RichSolidSlotItem;
  readonly category: SolidRecipeBookTabId;
  readonly grid3x3: Readonly<Record<number, RichSolidSlotItem>>;
  readonly grid2x2?: readonly [
    RichSolidSlotItem?,
    RichSolidSlotItem?,
    RichSolidSlotItem?,
    RichSolidSlotItem?,
  ];
}

export function createRecipeBookTabs(
  locale: string | undefined,
  includeItemSearch = false,
): readonly SolidRecipeBookTab[] {
  const base: SolidRecipeBookTab[] = [
    {
      id: SolidRecipeBookTabId.RecipeSearch,
      index: 0,
      label: L(locale, '搜索配方', 'Search'),
      icon: 'search',
    },
    ...(includeItemSearch
      ? [
          {
            id: SolidRecipeBookTabId.ItemSearch,
            index: 1,
            label: L(locale, '搜索物品', 'Item Search'),
            icon: 'search' as const,
          },
        ]
      : []),
    {
      id: SolidRecipeBookTabId.RecipeConstruction,
      index: includeItemSearch ? 2 : 1,
      label: L(locale, '建筑', 'Construction'),
      icon: 'construction',
    },
    {
      id: SolidRecipeBookTabId.RecipeEquipment,
      index: includeItemSearch ? 3 : 2,
      label: L(locale, '装备', 'Equipment'),
      icon: 'equipment',
    },
    {
      id: SolidRecipeBookTabId.RecipeItems,
      index: includeItemSearch ? 4 : 3,
      label: L(locale, '物品', 'Items'),
      icon: 'items',
    },
    {
      id: SolidRecipeBookTabId.RecipeNature,
      index: includeItemSearch ? 5 : 4,
      label: L(locale, '自然', 'Nature'),
      icon: 'nature',
    },
  ];
  return base.length > 0 ? base : DEFAULT_RECIPE_BOOK_TABS;
}

export function createRecipeCatalog(locale: string | undefined): readonly CraftableRecipeFixture[] {
  const planks = makeItem('planks_oak', L(locale, '橡木木板', 'Oak Planks'));
  const stick = makeItem('stick', L(locale, '木棍', 'Stick'));
  const coal = makeItem('coal', L(locale, '煤炭', 'Coal'));
  const diamond = makeItem('diamond', L(locale, '钻石', 'Diamond'));
  const iron = makeItem('iron_ingot', L(locale, '铁锭', 'Iron Ingot'));
  const cobble = makeItem('cobblestone', L(locale, '圆石', 'Cobblestone'));
  const wheat = makeItem('wheat', L(locale, '小麦', 'Wheat'));
  const redstone = makeItem('redstone_dust', L(locale, '红石粉', 'Redstone Dust'));

  return [
    {
      item: makeItem('torch', L(locale, '火把', 'Torch'), {
        amount: 4,
        tooltipText: `§f${L(locale, '火把', 'Torch')} ×4\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeItems,
      grid3x3: { 1: coal, 4: stick },
      grid2x2: [coal, undefined, stick, undefined],
    },
    {
      item: makeItem('stick', L(locale, '木棍', 'Stick'), {
        amount: 4,
        tooltipText: `§f${L(locale, '木棍', 'Stick')} ×4\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeItems,
      grid3x3: { 1: planks, 4: planks },
      grid2x2: [planks, undefined, planks, undefined],
    },
    {
      item: makeItem('crafting_table_top', L(locale, '工作台', 'Crafting Table'), {
        tooltipText: `§f${L(locale, '工作台', 'Crafting Table')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeConstruction,
      grid3x3: { 0: planks, 1: planks, 3: planks, 4: planks },
      grid2x2: [planks, planks, planks, planks],
    },
    {
      item: makeItem('diamond_pickaxe', L(locale, '钻石镐', 'Diamond Pickaxe'), {
        tooltipText: `§b${L(locale, '钻石镐', 'Diamond Pickaxe')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeEquipment,
      grid3x3: { 0: diamond, 1: diamond, 2: diamond, 4: stick, 7: stick },
    },
    {
      item: makeItem('diamond_sword', L(locale, '钻石剑', 'Diamond Sword'), {
        tooltipText: `§b${L(locale, '钻石剑', 'Diamond Sword')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeEquipment,
      grid3x3: { 1: diamond, 4: diamond, 7: stick },
    },
    {
      item: makeItem('diamond_axe', L(locale, '钻石斧', 'Diamond Axe'), {
        tooltipText: `§b${L(locale, '钻石斧', 'Diamond Axe')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeEquipment,
      grid3x3: { 0: diamond, 1: diamond, 3: diamond, 4: stick, 7: stick },
    },
    {
      item: makeItem('furnace_front_off', L(locale, '熔炉', 'Furnace'), {
        tooltipText: `§f${L(locale, '熔炉', 'Furnace')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeConstruction,
      grid3x3: { 0: cobble, 1: cobble, 2: cobble, 3: cobble, 5: cobble, 6: cobble, 7: cobble, 8: cobble },
    },
    {
      item: makeItem('chest_front', L(locale, '箱子', 'Chest'), {
        tooltipText: `§f${L(locale, '箱子', 'Chest')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeConstruction,
      grid3x3: { 0: planks, 1: planks, 2: planks, 3: planks, 5: planks, 6: planks, 7: planks, 8: planks },
    },
    {
      item: makeItem('compass_item', L(locale, '指南针', 'Compass'), {
        tooltipText: `§f${L(locale, '指南针', 'Compass')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeItems,
      grid3x3: { 1: iron, 3: iron, 4: redstone, 5: iron, 7: iron },
    },
    {
      item: makeItem('bread', L(locale, '面包', 'Bread'), {
        isDisabled: true,
        tooltipText: `§f${L(locale, '面包', 'Bread')}\n§c${L(locale, '缺少小麦', 'Missing Wheat')}`,
      }),
      category: SolidRecipeBookTabId.RecipeNature,
      grid3x3: { 3: wheat, 4: wheat, 5: wheat },
    },
    {
      item: makeItem('lantern', L(locale, '灯笼', 'Lantern'), {
        tooltipText: `§f${L(locale, '灯笼', 'Lantern')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeConstruction,
      grid3x3: { 0: iron, 1: iron, 2: iron, 3: iron, 4: coal, 5: iron, 6: iron, 7: iron, 8: iron },
    },
    {
      item: makeItem('bookshelf', L(locale, '书架', 'Bookshelf'), {
        isDisabled: true,
        tooltipText: `§f${L(locale, '书架', 'Bookshelf')}\n§c${L(locale, '缺少书本', 'Missing Books')}`,
      }),
      category: SolidRecipeBookTabId.RecipeConstruction,
      grid3x3: { 0: planks, 1: planks, 2: planks, 6: planks, 7: planks, 8: planks },
    },
    {
      item: makeItem('diamond_helmet', L(locale, '钻石头盔', 'Diamond Helmet'), {
        tooltipText: `§b${L(locale, '钻石头盔', 'Diamond Helmet')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeEquipment,
      grid3x3: { 0: diamond, 1: diamond, 2: diamond, 3: diamond, 5: diamond },
    },
    {
      item: makeItem('diamond_boots', L(locale, '钻石靴子', 'Diamond Boots'), {
        tooltipText: `§b${L(locale, '钻石靴子', 'Diamond Boots')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeEquipment,
      grid3x3: { 3: diamond, 5: diamond, 6: diamond, 8: diamond },
    },
    {
      item: makeItem('apple_golden', L(locale, '金苹果', 'Golden Apple'), {
        isDisabled: true,
        tooltipText: `§b${L(locale, '金苹果', 'Golden Apple')}\n§c${L(locale, '缺少苹果', 'Missing Apple')}`,
      }),
      category: SolidRecipeBookTabId.RecipeNature,
      grid3x3: { 0: iron, 1: iron, 2: iron },
    },
    {
      item: makeItem('bucket_empty', L(locale, '铁桶', 'Bucket'), {
        tooltipText: `§f${L(locale, '铁桶', 'Bucket')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeItems,
      grid3x3: { 3: iron, 5: iron, 7: iron },
    },
    {
      item: makeItem('clock_item', L(locale, '时钟', 'Clock'), {
        tooltipText: `§f${L(locale, '时钟', 'Clock')}\n§a${L(locale, '可合成', 'Craftable')}`,
      }),
      category: SolidRecipeBookTabId.RecipeItems,
      grid3x3: { 1: iron, 3: iron, 4: redstone, 5: iron, 7: iron },
    },
    {
      item: makeItem('arrow', L(locale, '箭', 'Arrow'), {
        amount: 4,
        isDisabled: true,
        tooltipText: `§f${L(locale, '箭', 'Arrow')} ×4\n§c${L(locale, '缺少羽毛', 'Missing Feather')}`,
      }),
      category: SolidRecipeBookTabId.RecipeEquipment,
      grid3x3: { 1: cobble, 4: stick, 7: coal },
    },
  ];
}

/* ==================== Shulker / Copper / Anvil Theme Lists ==================== */

export const ANVIL_DAMAGE_MODES = [
  'anvil',
  'anvilUndamaged',
  'anvilSlightlyDamaged',
  'anvilVeryDamaged',
] as const;

export const COPPER_CHEST_OXIDATION_MODES = [
  'copperChest',
  'copperChestExposed',
  'copperChestWeathered',
  'copperChestOxidized',
] as const;

export const SHULKER_BOX_COLOR_MODES = [
  'shulkerBox',
  'shulkerBoxWhite',
  'shulkerBoxLightGray',
  'shulkerBoxGray',
  'shulkerBoxBlack',
  'shulkerBoxBrown',
  'shulkerBoxRed',
  'shulkerBoxOrange',
  'shulkerBoxYellow',
  'shulkerBoxLime',
  'shulkerBoxGreen',
  'shulkerBoxCyan',
  'shulkerBoxLightBlue',
  'shulkerBoxBlue',
  'shulkerBoxPurple',
  'shulkerBoxMagenta',
  'shulkerBoxPink',
] as const satisfies readonly SolidPanelColorMode[];

/* ==================== Gamepad Input Legend Defaults ==================== */

export function createContainerInputLegend(
  locale: string | undefined,
): readonly SolidInputLegendEntry[] {
  return [
    { button: 'ButtonB', label: L(locale, '返回', 'Back') },
    { button: 'ButtonA', label: L(locale, '拿取 / 放置', 'Take / Place') },
    { button: 'ButtonX', label: L(locale, '拿取一半', 'Take Half') },
    { button: 'ButtonY', label: L(locale, '快速移动', 'Quick Move') },
  ];
}

/* ==================== Trade Screen Fixtures ==================== */

export interface TradeTierWithOffers {
  readonly tier: TradeTierData;
  readonly offers: readonly TradeOfferData[];
}

export function createVillagerTradeCatalog(
  locale: string | undefined,
  traderKind: 'villager' | 'wandering_trader',
): {
  readonly traderName: string;
  readonly isExperienceBarVisible: boolean;
  readonly experienceProgress: number;
  readonly experiencePossibleProgress: number;
  readonly tiers: readonly TradeTierWithOffers[];
} {
  if (traderKind === 'wandering_trader') {
    return {
      traderName: L(locale, '流浪商人', 'Wandering Trader'),
      isExperienceBarVisible: false,
      experienceProgress: 0,
      experiencePossibleProgress: 0,
      tiers: [
        {
          tier: {
            tierName: L(locale, '稀有旅途商品', 'Rare Offers'),
            isTierVisible: true,
            isTierUnlocked: true,
          },
          offers: [
            {
              buyAItemId: 'emerald',
              buyAItemName: L(locale, '绿宝石', 'Emerald'),
              buyAItemAmount: 5,
              sellItemId: 'slimeball',
              sellItemName: L(locale, '黏液球', 'Slimeball'),
              sellItemAmount: 1,
              playerHasItemsForTrade: true,
            },
            {
              buyAItemId: 'emerald',
              buyAItemName: L(locale, '绿宝石', 'Emerald'),
              buyAItemAmount: 3,
              sellItemId: 'nautilus_shell',
              sellItemName: L(locale, '鹦鹉螺壳', 'Nautilus Shell'),
              sellItemAmount: 1,
              playerHasItemsForTrade: true,
            },
            {
              buyAItemId: 'emerald',
              buyAItemName: L(locale, '绿宝石', 'Emerald'),
              buyAItemAmount: 5,
              sellItemId: 'bucket_water',
              sellItemName: L(locale, '热带鱼桶', 'Bucket of Tropical Fish'),
              sellItemAmount: 1,
              playerHasItemsForTrade: true,
            },
            {
              buyAItemId: 'emerald',
              buyAItemName: L(locale, '绿宝石', 'Emerald'),
              buyAItemAmount: 12,
              sellItemId: 'ender_pearl',
              sellItemName: L(locale, '末影珍珠', 'Ender Pearl'),
              sellItemAmount: 2,
              isOutOfUses: true,
              playerHasItemsForTrade: false,
            },
          ],
        },
      ],
    };
  }

  return {
    traderName: L(locale, '图书管理员 · 学徒', 'Librarian · Apprentice'),
    isExperienceBarVisible: true,
    experienceProgress: 0.62,
    experiencePossibleProgress: 0.84,
    tiers: [
      {
        tier: {
          tierName: L(locale, '新手', 'Novice'),
          isTierVisible: true,
          isTierUnlocked: true,
        },
        offers: [
          {
            buyAItemId: 'paper',
            buyAItemName: L(locale, '纸', 'Paper'),
            buyAItemAmount: 24,
            sellItemId: 'emerald',
            sellItemName: L(locale, '绿宝石', 'Emerald'),
            sellItemAmount: 1,
            playerHasItemsForTrade: true,
          },
          {
            buyAItemId: 'emerald',
            buyAItemName: L(locale, '绿宝石', 'Emerald'),
            buyAItemAmount: 14,
            hasSecondaryBuyItem: true,
            buyBItemId: 'book_normal',
            buyBItemName: L(locale, '书', 'Book'),
            buyBItemAmount: 1,
            sellItemId: 'book_enchanted',
            sellItemName: L(locale, '附魔书 (经验修补)', 'Enchanted Book (Mending)'),
            sellItemAmount: 1,
            playerHasItemsForTrade: true,
          },
        ],
      },
      {
        tier: {
          tierName: L(locale, '学徒', 'Apprentice'),
          isTierVisible: true,
          isTierUnlocked: true,
        },
        offers: [
          {
            buyAItemId: 'emerald',
            buyAItemName: L(locale, '绿宝石', 'Emerald'),
            buyAItemAmount: 9,
            sellItemId: 'bookshelf',
            sellItemName: L(locale, '书架', 'Bookshelf'),
            sellItemAmount: 1,
            playerHasItemsForTrade: true,
          },
          {
            buyAItemId: 'emerald',
            buyAItemName: L(locale, '绿宝石', 'Emerald'),
            buyAItemAmount: 1,
            sellItemId: 'lantern',
            sellItemName: L(locale, '灯笼', 'Lantern'),
            sellItemAmount: 1,
            playerHasItemsForTrade: false,
          },
        ],
      },
      {
        tier: {
          tierName: L(locale, '老手', 'Journeyman'),
          isTierVisible: true,
          isTierUnlocked: false,
        },
        offers: [
          {
            buyAItemId: 'emerald',
            buyAItemName: L(locale, '绿宝石', 'Emerald'),
            buyAItemAmount: 20,
            hasSecondaryBuyItem: true,
            buyBItemId: 'book_normal',
            buyBItemName: L(locale, '书', 'Book'),
            buyBItemAmount: 1,
            sellItemId: 'book_enchanted',
            sellItemName: L(locale, '附魔书 (效率 V)', 'Enchanted Book (Efficiency V)'),
            sellItemAmount: 1,
            playerHasItemsForTrade: false,
          },
        ],
      },
    ],
  };
}

export function createTradePlayerInventory(
  locale: string | undefined,
): {
  readonly inventory: readonly (ContainerItemData | undefined)[];
  readonly hotbar: readonly (ContainerItemData | undefined)[];
} {
  const inventory: (ContainerItemData | undefined)[] = Array(27).fill(undefined);
  inventory[0] = { id: 'emerald', name: L(locale, '绿宝石', 'Emerald'), amount: 32 };
  inventory[1] = { id: 'paper', name: L(locale, '纸', 'Paper'), amount: 64 };
  inventory[2] = { id: 'book_normal', name: L(locale, '书', 'Book'), amount: 12 };
  inventory[3] = { id: 'coal', name: L(locale, '煤炭', 'Coal'), amount: 32 };
  inventory[4] = { id: 'bread', name: L(locale, '面包', 'Bread'), amount: 16 };
  inventory[9] = { id: 'iron_ingot', name: L(locale, '铁锭', 'Iron Ingot'), amount: 24 };
  inventory[10] = { id: 'apple_golden', name: L(locale, '金苹果', 'Golden Apple'), amount: 4 };

  const hotbar: (ContainerItemData | undefined)[] = Array(9).fill(undefined);
  hotbar[0] = {
    id: 'diamond_sword',
    name: L(locale, '钻石剑', 'Diamond Sword'),
    amount: 1,
    statusType: ContainerItemStatusType.Damage,
    statusValue: 2,
    statusMax: 15,
  };
  hotbar[1] = {
    id: 'diamond_pickaxe',
    name: L(locale, '钻石镐', 'Diamond Pickaxe'),
    amount: 1,
    statusType: ContainerItemStatusType.Damage,
    statusValue: 4,
    statusMax: 15,
  };
  hotbar[2] = { id: 'torch', name: L(locale, '火把', 'Torch'), amount: 64 };
  hotbar[3] = { id: 'emerald', name: L(locale, '绿宝石', 'Emerald'), amount: 16 };
  hotbar[4] = { id: 'beef_cooked', name: L(locale, '熟牛排', 'Steak'), amount: 24 };

  return { inventory, hotbar };
}

/* ==================== Shared Interactive Hover Tooltip Hook ==================== */

export interface HoveredSlotTooltipState {
  readonly item: RichSolidSlotItem | null;
  readonly anchorEl: HTMLElement | null;
}

export function useSolidHoverTooltip(
  inventoryItems: readonly RichSolidSlotItem[],
  hotbarItems: readonly RichSolidSlotItem[],
): {
  readonly hovered: HoveredSlotTooltipState;
  readonly setHoveredSlot: (item: RichSolidSlotItem | null, el: HTMLElement | null) => void;
  readonly handleStageMouseMove: React.MouseEventHandler<HTMLDivElement>;
  readonly clearHover: () => void;
} {
  const [hovered, setHovered] = useState<HoveredSlotTooltipState>({
    item: null,
    anchorEl: null,
  });

  const setHoveredSlot = useCallback(
    (item: RichSolidSlotItem | null, anchorEl: HTMLElement | null) => {
      if (!item || !item.populated) {
        setHovered((prev) => (prev.item ? { item: null, anchorEl: null } : prev));
        return;
      }
      setHovered({ item, anchorEl });
    },
    [],
  );

  const clearHover = useCallback(() => {
    setHovered({ item: null, anchorEl: null });
  }, []);

  // Inspect open Shadow DOM composedPath so even McInventory / SolidHotbar slots show live tooltips!
  const handleStageMouseMove = useCallback<React.MouseEventHandler<HTMLDivElement>>(
    (e) => {
      const nativeEv = e.nativeEvent;
      const path = typeof nativeEv.composedPath === 'function' ? nativeEv.composedPath() : [];
      let slotEl: HTMLElement | null = null;
      let slotIndex = -1;
      let containerName = '';

      for (const node of path) {
        if (!(node instanceof HTMLElement)) continue;
        if (slotEl === null && node.hasAttribute('data-slot-index')) {
          const parsed = Number(node.getAttribute('data-slot-index'));
          if (Number.isInteger(parsed) && parsed >= 0) {
            slotEl = node;
            slotIndex = parsed;
          }
        }
        if (!containerName && node.hasAttribute('data-container')) {
          containerName = node.getAttribute('data-container') ?? '';
        }
        if (slotEl && containerName) break;
      }

      if (containerName === 'inventoryContainerItemsModel' && slotIndex >= 0) {
        const it = inventoryItems[slotIndex];
        if (it?.populated) {
          setHovered((prev) =>
            prev.anchorEl === slotEl && prev.item === it ? prev : { item: it, anchorEl: slotEl },
          );
          return;
        }
        setHovered((prev) => (prev.item ? { item: null, anchorEl: null } : prev));
        return;
      }

      if (containerName === 'hotbarContainerItemsModel' && slotIndex >= 0) {
        const it = hotbarItems[slotIndex];
        if (it?.populated) {
          setHovered((prev) =>
            prev.anchorEl === slotEl && prev.item === it ? prev : { item: it, anchorEl: slotEl },
          );
          return;
        }
        setHovered((prev) => (prev.item ? { item: null, anchorEl: null } : prev));
      }
    },
    [inventoryItems, hotbarItems],
  );

  return { hovered, setHoveredSlot, handleStageMouseMove, clearHover };
}
