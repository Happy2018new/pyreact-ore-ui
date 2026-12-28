import type React from 'react';
import { useEffect, useState } from 'react';
import { isFacet, NO_VALUE, type Facet } from '../../core/facet';
import { InputMethod, useInput } from '../../core/input';
import { useSound, type VerifiedOreSoundId } from '../../core/sound';
import {
  GAMEPLAY_THEME_SCOPES,
  type GameplayThemeScopeClass,
} from '../../core/theme';

/* ==================== T1 Gallery Spec ==================== */

export type GameplayDduiLayer = 'gameplay_react' | 'ddui';
export type T1GalleryLayer =
  | 'menus'
  | 'gameplay_react'
  | 'ddui'
  | 'gameplay_solid'
  | 'editor';

export interface T1GallerySpec {
  readonly id: string;
  readonly name: string;
  readonly layer: T1GalleryLayer;
  readonly category: string;
  readonly variants: readonly string[];
  readonly states: readonly string[];
  readonly description: string;
  readonly render: () => React.ReactElement;
}

/* ==================== Input Mode & Mobile Touch Helpers ==================== */

export type GameplayInputMode = 'mouse' | 'keyboard' | 'gamepad' | 'touch';

export function inputMethodToGameplayMode(method: InputMethod): GameplayInputMode {
  switch (method) {
    case InputMethod.Touch:
      return 'touch';
    case InputMethod.Gamepad:
    case InputMethod.GamepadAndMouse:
      return 'gamepad';
    case InputMethod.Keyboard:
      return 'keyboard';
    case InputMethod.Mouse:
    default:
      return 'mouse';
  }
}

/**
 * Resolves the effective Gameplay input mode (PC mouse/keyboard/gamepad vs Mobile touch).
 * Safely handles standalone mounting outside `<InputProvider>` while staying live-synced
 * with `<OreUIProvider>` when mounted inside the Workbench.
 */
export function useGameplayInputMode(override?: GameplayInputMode): {
  readonly inputMode: GameplayInputMode;
  readonly isTouch: boolean;
  readonly isGamepad: boolean;
  readonly isKeyboard: boolean;
  readonly isMouse: boolean;
  readonly isFocusVisible: boolean;
} {
  let ctxMethod: InputMethod | null = null;
  try {
    ctxMethod = useInput().inputMethod;
  } catch {
    ctxMethod = null;
  }
  const inputMode: GameplayInputMode =
    override ?? (ctxMethod !== null ? inputMethodToGameplayMode(ctxMethod) : 'mouse');
  return {
    inputMode,
    isTouch: inputMode === 'touch',
    isGamepad: inputMode === 'gamepad',
    isKeyboard: inputMode === 'keyboard',
    isMouse: inputMode === 'mouse',
    isFocusVisible: inputMode === 'gamepad' || inputMode === 'keyboard',
  };
}

/**
 * Safe wrapper around `useSound()` that no-ops gracefully if rendered outside `<OreSoundProvider>`.
 */
export function useSafeGameplaySound(): (soundId: VerifiedOreSoundId | (string & {})) => void {
  let playFn: ((soundId: VerifiedOreSoundId | (string & {})) => void) | null = null;
  try {
    const { play } = useSound();
    playFn = (id) => {
      play(id);
    };
  } catch {
    playFn = null;
  }
  return (soundId: VerifiedOreSoundId | (string & {})) => {
    playFn?.(soundId);
  };
}

/**
 * Unwraps either a plain value `T` or a live Bedrock `Facet<T>` reactively.
 */
export function useMaybeFacet<T>(value: T | Facet<T> | undefined, fallback: T): T {
  const facet = isFacet<T>(value) ? value : null;
  const readCurrent = (): T => {
    if (facet) {
      const v = facet.get();
      return v === NO_VALUE || v === undefined ? fallback : v;
    }
    return value === undefined ? fallback : (value as T);
  };

  const [state, setState] = useState<T>(readCurrent);

  useEffect(() => {
    if (!facet) {
      setState(value === undefined ? fallback : (value as T));
      return;
    }
    const sync = (): void => {
      const next = facet.get();
      setState(next === NO_VALUE || next === undefined ? fallback : next);
    };
    sync();
    return facet.observe(sync);
  }, [facet, value, fallback]);

  return state;
}

/* ==================== Gameplay Theme Scopes (57 Scopes) ==================== */

export { GAMEPLAY_THEME_SCOPES };
export type { GameplayThemeScopeClass };

export const BUNDLE_DYE_COLORS = [
  'default',
  'black',
  'blue',
  'brown',
  'cyan',
  'gray',
  'green',
  'lightBlue',
  'lightGray',
  'lime',
  'magenta',
  'orange',
  'pink',
  'purple',
  'red',
  'white',
  'yellow',
] as const;

export type BundleColor = (typeof BUNDLE_DYE_COLORS)[number];

export const SHULKER_BOX_SCOPES = [
  'shulkerBox',
  'shulkerBoxBlack',
  'shulkerBoxBlue',
  'shulkerBoxBrown',
  'shulkerBoxCyan',
  'shulkerBoxGray',
  'shulkerBoxGreen',
  'shulkerBoxLightBlue',
  'shulkerBoxLightGray',
  'shulkerBoxLime',
  'shulkerBoxMagenta',
  'shulkerBoxOrange',
  'shulkerBoxPink',
  'shulkerBoxPurple',
  'shulkerBoxRed',
  'shulkerBoxWhite',
  'shulkerBoxYellow',
] as const;

export const COPPER_CHEST_SCOPES = [
  'copperChest',
  'copperChestExposed',
  'copperChestWeathered',
  'copperChestOxidized',
] as const;

export const ANVIL_SCOPES = [
  'anvil',
  'anvilUndamaged',
  'anvilSlightlyDamaged',
  'anvilVeryDamaged',
] as const;

export const FURNACE_SCOPES = ['furnace', 'smoker', 'blastFurnace'] as const;

/* ==================== Slots, Items & Bundles ==================== */

export enum ContainerItemStatusType {
  None = 0,
  Damage = 1,
  Fullness = 2,
}

export type ItemSlotVariant = 'input' | 'output' | 'hotbar';

export interface ContainerItemData {
  readonly id: string;
  readonly name?: string;
  readonly amount?: number;
  readonly statusType?: ContainerItemStatusType;
  readonly statusValue?: number;
  readonly statusMax?: number;
  readonly bundleColor?: BundleColor;
  readonly isOpenBundle?: boolean;
  readonly isSelectedRecipeSlot?: boolean;
  readonly isGhostItem?: boolean;
  readonly tooltipText?: string;
}

export interface BundleTooltipItem {
  readonly id: string;
  readonly name?: string;
  readonly amount?: number;
}

export interface BundleTooltipData {
  readonly id?: string;
  readonly name: string;
  readonly weight: number;
  readonly capacity: number;
  readonly colorMode?: BundleColor;
  readonly items: readonly BundleTooltipItem[];
  readonly anchor?: { readonly x: number; readonly y: number };
}

/* ==================== Trade, Death, Bedtime, Drawer ==================== */

export interface TradeTierData {
  readonly tierName: string;
  readonly isTierVisible: boolean;
  readonly isTierUnlocked: boolean;
}

export interface TradeOfferData {
  readonly buyAItemId: string;
  readonly buyAItemName: string;
  readonly buyAItemAmount: number;
  readonly hasSecondaryBuyItem?: boolean;
  readonly buyBItemId?: string;
  readonly buyBItemName?: string;
  readonly buyBItemAmount?: number;
  readonly sellItemId: string;
  readonly sellItemName: string;
  readonly sellItemAmount: number;
  readonly isSelectedTrade?: boolean;
  readonly isOutOfUses?: boolean;
  readonly playerHasItemsForTrade?: boolean;
}

/**
 * Exact 12-stage DeathScreen state machine verified from Bedrock 1.26.71 `gameplay.js` (`nO`).
 */
export enum DeathScreenStage {
  Start = 0,
  ImmediateRespawnInitialWait = 1,
  OverlayStart = 2,
  ContentPrompt = 3,
  ContentButton = 4,
  ContentButtonInstant = 5,
  ContentEnd = 6,
  Respawning = 7,
  ExitingWorld = 8,
  End = 9,
  Hidden = 10,
  Background = 11,
}

export enum BedtimeChatAvailability {
  Normal = 0,
  ChattingDisabled = 1,
  ChatScreenDisabled = 2,
}

export enum DrawerAnchor {
  Top = 'Top',
  Right = 'Right',
  Bottom = 'Bottom',
  Left = 'Left',
}

/* ==================== DDUI JSON Tree & Binding Types ==================== */

export interface DDUIBindingRef {
  readonly $path?: string;
  readonly $relativePath?: string;
}

export type DDUIPropValue = unknown | DDUIBindingRef;

export interface DDUINode {
  readonly component?: string;
  readonly text?: string;
  readonly attribs?: Readonly<Record<string, DDUIPropValue>>;
  readonly dynamicAttribs?: string;
  readonly style_id?: string;
  readonly checked?: boolean;
  readonly value?: string | number | boolean;
  readonly label?: string;
  readonly max_length?: number;
  readonly children?: readonly DDUINode[];
}

export interface DDUIRootDocument {
  readonly format_version?: string;
  readonly 'minecraft:ui-root': {
    readonly description: {
      readonly identifier: string;
    };
    readonly attribs?: Readonly<Record<string, unknown>>;
    readonly layout: readonly DDUINode[];
  };
}
