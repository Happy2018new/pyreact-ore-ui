import type React from 'react';
import type { GameplayThemeScopeClass } from '../../core/theme';
import type { SolidGamepadButtonName, SolidGamepadPlatform } from '../../generated/icons_menus';

export type T1GalleryLayer =
  | 'menus'
  | 'gameplay_react'
  | 'ddui'
  | 'gameplay_solid'
  | 'editor';

/**
 * Gallery specification entry for a verified T1 Ore UI element.
 * `id` MUST match the exact `id` in `docs/inventory/elements_t1.json`.
 */
export interface T1GallerySpec {
  readonly id: string;
  readonly name: string;
  readonly layer: T1GalleryLayer;
  readonly category: string;
  readonly description: string;
  readonly states: readonly string[];
  readonly variants: readonly string[];
  readonly render: () => React.ReactElement;
}

/**
 * Valid Bedrock 1.26.71 `.gameplay .<scope>` panel color modes.
 * Matches all verified block-actor, shulker, copper-chest, and UI panel theme scopes.
 */
export type SolidPanelColorMode = '' | Exclude<GameplayThemeScopeClass, 'gameplay'>;

/**
 * All 16 dye color modes plus uncolored default (`''`) supported by `SolidBundleTooltip`.
 */
export type SolidBundleColorMode =
  | ''
  | 'black'
  | 'blue'
  | 'brown'
  | 'cyan'
  | 'gray'
  | 'green'
  | 'lightBlue'
  | 'lightGray'
  | 'lime'
  | 'magenta'
  | 'orange'
  | 'pink'
  | 'purple'
  | 'red'
  | 'white'
  | 'yellow';

export const SOLID_BUNDLE_COLOR_MODES: readonly SolidBundleColorMode[] = [
  '',
  'white',
  'lightGray',
  'gray',
  'black',
  'brown',
  'red',
  'orange',
  'yellow',
  'lime',
  'green',
  'cyan',
  'lightBlue',
  'blue',
  'purple',
  'magenta',
  'pink',
] as const;

/**
 * Item payload rendered inside `mc-container-slot`, `mc-container-slots`,
 * `mc-container-cursor`, `mc-virtual-container`, and `SolidBundleTooltip`.
 * Field names match Bedrock 1.26.71 `gameplay-solid.js` `Fo` / `Po` bindings verbatim.
 */
export interface SolidSlotItem {
  readonly iconUrl?: string;
  readonly shouldShowImage?: boolean;
  readonly amount?: number | string;
  readonly shouldShowAmount?: boolean;
  readonly shouldShowStatusBar?: boolean;
  /** CSS percentage width string (e.g. `'72%'`) or normalized 0..100 number */
  readonly statusBarWidth?: string | number;
  readonly statusBarColor?: string;
  readonly isTouchSelected?: boolean;
  readonly isDisabled?: boolean;
  readonly isGhost?: boolean;
  readonly isSelectedRecipeSlot?: boolean;
  readonly populated?: boolean;
  /** Optional display metadata for interactive offline previews & tooltips */
  readonly name?: string;
  readonly tooltipText?: string;
}

export type SolidContainerIconType = 'arrow' | 'plus' | 'disabled-cross';

export type SolidSlotIconDecorationVariant =
  | 'helmet'
  | 'chestplate'
  | 'leggings'
  | 'boots'
  | 'shield'
  | 'banner'
  | 'dye'
  | 'pattern';

export type SolidSlotProgressVariant = 'radial' | 'linear-decay';

export type SolidLabelSentiment = '' | 'positive' | 'negative';

export type SolidRecipeBookToggleVariant = 'crafting-table' | 'inventory';

export type SolidRecipeBookTabIcon =
  | 'search'
  | 'construction'
  | 'equipment'
  | 'items'
  | 'nature';

/** Matches Bedrock 1.26.71 `Ne` enum in `gameplay-solid.js`. */
export enum SolidRecipeBookTabId {
  RecipeSearch = 0,
  ItemSearch = 1,
  RecipeConstruction = 2,
  RecipeNature = 3,
  RecipeEquipment = 4,
  RecipeItems = 5,
}

export interface SolidRecipeBookTab {
  readonly id: SolidRecipeBookTabId;
  readonly index: number;
  readonly label: string;
  readonly icon: SolidRecipeBookTabIcon;
}

export interface SolidInputLegendEntry {
  readonly button: SolidGamepadButtonName;
  readonly label: string;
}

export interface SolidLoomPattern {
  readonly id: string;
  readonly name: string;
  readonly iconUrl: string;
  readonly isSelected?: boolean;
}

export interface SolidVisibleArea {
  readonly top: number;
  readonly height: number;
}

export interface SolidVisibleRows {
  readonly columns: number;
  readonly firstRow: number;
  readonly rowCount: number;
}

export interface SolidBundleTooltipItem {
  readonly iconUrl?: string;
  readonly shouldShowImage?: boolean;
  readonly amount?: number | string;
  readonly shouldShowAmount?: boolean;
  readonly name?: string;
}

export type SolidScrollbarMode = 'auto' | 'mouse' | 'touch';

export type { SolidGamepadButtonName, SolidGamepadPlatform };
