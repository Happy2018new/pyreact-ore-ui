/*
 * Auto-generated from Bedrock 1.26.71 menus-theme-1cbf519b33a90decf96e.css,
 * gameplay-theme-73c7801c2b4664cb356a.css, direct CSS border-image rules,
 * and C++ DDUI 41 default CSS tokens (elements_t1.json).
 *
 * - Unique 9-slice textures: 336 (332 *BorderImageSource + direct CSS + DDUI, plus mcPrimitiveButton*Image 9-slices)
 * - menus-theme 9-slice token declarations: 99
 * - gameplay-theme 9-slice token declarations: 267
 * - Direct CSS border-image-source url() rules: 12
 * - DDUI C++ default CSS tokens: 41
 */

export type NineSliceLayer = 'menus-theme' | 'gameplay-theme' | 'direct-css' | 'ddui-cpp-default';

export interface NineSliceStyleSpec {
  readonly borderImageSource: string;
  readonly borderImageSlice?: string;
  readonly borderImageWidth?: string;
  readonly borderImageOutset?: string;
  readonly borderImageRepeat?: string;
  readonly borderTopWidth?: string;
  readonly borderRightWidth?: string;
  readonly borderBottomWidth?: string;
  readonly borderLeftWidth?: string;
}

export interface NineSliceThemeTokenEntry extends NineSliceStyleSpec {
  readonly layer: NineSliceLayer;
  readonly selector: string;
  readonly tokenPrefix: string;
  readonly textureUrl: string;
}

export interface NineSliceDirectCssRule extends NineSliceStyleSpec {
  readonly cssFile: string;
  readonly selector: string;
  readonly textureUrl: string;
}

export interface NineSliceCatalogEntry {
  readonly textureUrl: string;
  readonly filename: string;
  readonly layers: readonly NineSliceLayer[];
  readonly defaultSpec: NineSliceStyleSpec;
  readonly usages: readonly NineSliceThemeTokenEntry[];
}

export const NINE_SLICE_MENUS_THEME_TOKENS: readonly NineSliceThemeTokenEntry[] = [
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--baseTextFieldDefault",
    "textureUrl": "/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png",
    "borderImageSource": "url(/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png)",
    "borderImageSlice": "3 1 1 1 fill",
    "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--baseTextFieldDisabled",
    "textureUrl": "/hbui/assets/baseTextField_disabled-86df31e712ae0ecee323.png",
    "borderImageSource": "url(/hbui/assets/baseTextField_disabled-86df31e712ae0ecee323.png)",
    "borderImageSlice": "3 1 1 1 fill",
    "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--baseTextFieldFocused",
    "textureUrl": "/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png",
    "borderImageSource": "url(/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png)",
    "borderImageSlice": "3 1 1 1 fill",
    "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--baseTextFieldHovered",
    "textureUrl": "/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png",
    "borderImageSource": "url(/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png)",
    "borderImageSlice": "3 1 1 1 fill",
    "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--baseTextFieldSelected",
    "textureUrl": "/hbui/assets/baseTextField_focused-ded2646cb69de9874f0d.png",
    "borderImageSource": "url(/hbui/assets/baseTextField_focused-ded2646cb69de9874f0d.png)",
    "borderImageSlice": "4 2 2 2 fill",
    "borderImageWidth": "0.8rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--bubbleActionDefault",
    "textureUrl": "/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png",
    "borderImageSource": "url(/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--bubbleBaseDefault",
    "textureUrl": "/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png",
    "borderImageSource": "url(/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--buttonIconKeyboard",
    "textureUrl": "/hbui/assets/keyboard_button_fill_default-0ae720e12e917707309f.png",
    "borderImageSource": "url(/hbui/assets/keyboard_button_fill_default-0ae720e12e917707309f.png)",
    "borderImageSlice": "3 4 5 4 fill",
    "borderImageWidth": "0.6rem 0.8rem 1rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "1rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--calloutBannerContainer",
    "textureUrl": "/hbui/assets/calloutBanner_default-d47c1536b27a56dc8182.png",
    "borderImageSource": "url(/hbui/assets/calloutBanner_default-d47c1536b27a56dc8182.png)",
    "borderImageSlice": "1 2 2 1 fill",
    "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCard",
    "textureUrl": "/hbui/assets/detailed-card-7c80abcb49930a828a00.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-7c80abcb49930a828a00.png)",
    "borderImageSlice": "0 1 2 1 fill",
    "borderImageWidth": "0 0.2rem 0.4rem 0.2rem",
    "borderImageOutset": "0 0.2rem 0.2rem 0",
    "borderTopWidth": "0",
    "borderRightWidth": "0",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardActionDefault",
    "textureUrl": "/hbui/assets/detailed-card-action_default-1eacdbf7075ae21526da.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-action_default-1eacdbf7075ae21526da.png)",
    "borderImageSlice": "1 2 2 1 fill",
    "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
    "borderImageOutset": "0 0.2rem 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardActionDisabled",
    "textureUrl": "/hbui/assets/detailed-card-action_disabled-8dd883d650cd0ad144b2.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-action_disabled-8dd883d650cd0ad144b2.png)",
    "borderImageSlice": "1 2 0 1 fill",
    "borderImageWidth": "0.2rem 0.4rem 0 0.2rem",
    "borderImageOutset": "0 0.2rem 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardActionDisabledFocused",
    "textureUrl": "/hbui/assets/detailed-card-action_disabled_focused-b335a2c0b3fbda554a86.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-action_disabled_focused-b335a2c0b3fbda554a86.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0.2rem 0.2rem 0.4rem 0.2rem",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardActionFocused",
    "textureUrl": "/hbui/assets/detailed-card-action_focused-6b947cba4cdee937c3d4.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-action_focused-6b947cba4cdee937c3d4.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0.2rem 0.2rem 0.4rem 0.2rem",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardActionHovered",
    "textureUrl": "/hbui/assets/detailed-card-action_hovered-987e725848caeabcf02e.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-action_hovered-987e725848caeabcf02e.png)",
    "borderImageSlice": "1 2 2 1 fill",
    "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
    "borderImageOutset": "0 0.2rem 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardActionPressed",
    "textureUrl": "/hbui/assets/detailed-card-action_pressed-375eebb4a4eea54b415f.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-action_pressed-375eebb4a4eea54b415f.png)",
    "borderImageSlice": "3 2 0 1 fill",
    "borderImageWidth": "0.6rem 0.4rem 0 0.2rem",
    "borderImageOutset": "0 0.2rem 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardActionPressedFocused",
    "textureUrl": "/hbui/assets/detailed-card-action_pressed_focused-a905f0b3cc3538b55f2d.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-action_pressed_focused-a905f0b3cc3538b55f2d.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0.2rem 0.4rem 0.2rem",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardAdditionalActionDefault",
    "textureUrl": "/hbui/assets/detailed-card-additional-action_default-bb25448c4bff7d9e0fd5.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_default-bb25448c4bff7d9e0fd5.png)",
    "borderImageSlice": "1 2 2 1 fill",
    "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
    "borderImageOutset": "0 0.2rem 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardAdditionalActionFocused",
    "textureUrl": "/hbui/assets/detailed-card-additional-action_focused-b079a1825eb256e61c44.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_focused-b079a1825eb256e61c44.png)",
    "borderImageSlice": "3 2 4 2 fill",
    "borderImageWidth": "0.6rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0.4rem 0.2rem 0.4rem 0.2rem",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardAdditionalActionHovered",
    "textureUrl": "/hbui/assets/detailed-card-additional-action_hovered-c2eacb29e052db2f0cc0.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_hovered-c2eacb29e052db2f0cc0.png)",
    "borderImageSlice": "1 2 2 1 fill",
    "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
    "borderImageOutset": "0 0.2rem 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardAdditionalActionPressed",
    "textureUrl": "/hbui/assets/detailed-card-additional-action_pressed-cc4a706dcab1406fe9dc.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_pressed-cc4a706dcab1406fe9dc.png)",
    "borderImageSlice": "3 2 0 1 fill",
    "borderImageWidth": "0.6rem 0.4rem 0 0.2rem",
    "borderImageOutset": "0 0.2rem 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--detailedCardAdditionalActionPressedFocused",
    "textureUrl": "/hbui/assets/detailed-card-additional-action_pressed_focused-df9f9b879e5ce495073d.png",
    "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_pressed_focused-df9f9b879e5ce495073d.png)",
    "borderImageSlice": "3 2 2 2 fill",
    "borderImageWidth": "0.6rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0.2rem 0.2rem 0.4rem 0.2rem",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--filterBarActionDefault",
    "textureUrl": "/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png",
    "borderImageSource": "url(/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png)",
    "borderImageSlice": "1 2 1 2 fill",
    "borderImageWidth": "0.2rem 0.4rem 0.2rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--filterBarBaseDefault",
    "textureUrl": "/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png",
    "borderImageSource": "url(/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png)",
    "borderImageSlice": "1 2 2 1 fill",
    "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--floatingFocusIndicator",
    "textureUrl": "/hbui/assets/cursor_gamepad_brackets-b7955982c177fc5cd30e.png",
    "borderImageSource": "url(/hbui/assets/cursor_gamepad_brackets-b7955982c177fc5cd30e.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--floatingFocusIndicatorInverted",
    "textureUrl": "/hbui/assets/cursor_gamepad_brackets_inverted-f685f29f5b559541fdd6.png",
    "borderImageSource": "url(/hbui/assets/cursor_gamepad_brackets_inverted-f685f29f5b559541fdd6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemActionDefault",
    "textureUrl": "/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemActionDisabled",
    "textureUrl": "/hbui/assets/listItem_action_disabled-e34c7d807fefee0b1152.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_disabled-e34c7d807fefee0b1152.png)",
    "borderImageSlice": "0 0 0 0 fill",
    "borderImageWidth": "0 0 0 0",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemActionDisabledFocused",
    "textureUrl": "/hbui/assets/listItem_action_disabled_focused-866c570916913c3f41de.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_disabled_focused-866c570916913c3f41de.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderTopWidth": "0",
    "borderRightWidth": "0",
    "borderBottomWidth": "0",
    "borderLeftWidth": "0"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemActionFocused",
    "textureUrl": "/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemActionHovered",
    "textureUrl": "/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemActionPressed",
    "textureUrl": "/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemActionPressedFocused",
    "textureUrl": "/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemAdditionalActionDefault",
    "textureUrl": "/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemAdditionalActionFocused",
    "textureUrl": "/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemAdditionalActionHovered",
    "textureUrl": "/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemAdditionalActionPressed",
    "textureUrl": "/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemAdditionalActionPressedFocused",
    "textureUrl": "/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png",
    "borderImageSource": "url(/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemBaseDefault",
    "textureUrl": "/hbui/assets/listItem_disabled_default-3c13faa164820f219a4a.png",
    "borderImageSource": "url(/hbui/assets/listItem_disabled_default-3c13faa164820f219a4a.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--listItemBaseFocused",
    "textureUrl": "/hbui/assets/listItem_disabled_focused-58778a0e0bbcd1814386.png",
    "borderImageSource": "url(/hbui/assets/listItem_disabled_focused-58778a0e0bbcd1814386.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableDestructiveDefault",
    "textureUrl": "/hbui/assets/pressable_destructive_default-afc23b5e2d0cd6814724.png",
    "borderImageSource": "url(/hbui/assets/pressable_destructive_default-afc23b5e2d0cd6814724.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableDestructiveDisabled",
    "textureUrl": "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
    "borderImageSource": "url(/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableDestructiveFocused",
    "textureUrl": "/hbui/assets/pressable_destructive_focused-3f550a8290ff176b432c.png",
    "borderImageSource": "url(/hbui/assets/pressable_destructive_focused-3f550a8290ff176b432c.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableDestructiveHovered",
    "textureUrl": "/hbui/assets/pressable_destructive_hovered-13953e14ee36befae1c1.png",
    "borderImageSource": "url(/hbui/assets/pressable_destructive_hovered-13953e14ee36befae1c1.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableDestructivePressed",
    "textureUrl": "/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png",
    "borderImageSource": "url(/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedDestructiveDefault",
    "textureUrl": "/hbui/assets/pressable_elevated_destructive_default-a5fb3f173720065fcc13.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_destructive_default-a5fb3f173720065fcc13.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedDestructiveDisabled",
    "textureUrl": "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png)",
    "borderImageSlice": "1 1 3 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.6rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedDestructiveFocused",
    "textureUrl": "/hbui/assets/pressable_elevated_destructive_focused-cfa496a1b2e3a06a9db4.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_destructive_focused-cfa496a1b2e3a06a9db4.png)",
    "borderImageSlice": "3 3 5 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedDestructiveHovered",
    "textureUrl": "/hbui/assets/pressable_elevated_destructive_hovered-63736c555d7fc6479755.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_destructive_hovered-63736c555d7fc6479755.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedDestructivePressed",
    "textureUrl": "/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png",
    "borderImageSource": "url(/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedNeutralDefault",
    "textureUrl": "/hbui/assets/pressable_elevated_neutral_default-48cdf8535bfd48b47c2a.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_neutral_default-48cdf8535bfd48b47c2a.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedNeutralDisabled",
    "textureUrl": "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png)",
    "borderImageSlice": "1 1 3 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.6rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedNeutralFocused",
    "textureUrl": "/hbui/assets/pressable_elevated_neutral_focused-b28fc482cadde858740c.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_neutral_focused-b28fc482cadde858740c.png)",
    "borderImageSlice": "3 3 5 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedNeutralHovered",
    "textureUrl": "/hbui/assets/pressable_elevated_neutral_hovered-dcbd873ad9e83d24dc7a.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_neutral_hovered-dcbd873ad9e83d24dc7a.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedNeutralPressed",
    "textureUrl": "/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png",
    "borderImageSource": "url(/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedPrimaryDefault",
    "textureUrl": "/hbui/assets/pressable_elevated_primary_default-7a6e2edf98a626b182c2.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_primary_default-7a6e2edf98a626b182c2.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedPrimaryDisabled",
    "textureUrl": "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png)",
    "borderImageSlice": "1 1 3 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.6rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedPrimaryFocused",
    "textureUrl": "/hbui/assets/pressable_elevated_primary_focused-cc7df0bf833f92bb08dd.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_primary_focused-cc7df0bf833f92bb08dd.png)",
    "borderImageSlice": "3 3 5 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedPrimaryHovered",
    "textureUrl": "/hbui/assets/pressable_elevated_primary_hovered-bcb21ab092446cbcecb6.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_primary_hovered-bcb21ab092446cbcecb6.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedPrimaryPressed",
    "textureUrl": "/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png",
    "borderImageSource": "url(/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedSecondaryDefault",
    "textureUrl": "/hbui/assets/pressable_elevated_secondary_default-0aacffbfa726a8184fc5.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_secondary_default-0aacffbfa726a8184fc5.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedSecondaryDisabled",
    "textureUrl": "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png)",
    "borderImageSlice": "1 1 3 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.6rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedSecondaryFocused",
    "textureUrl": "/hbui/assets/pressable_elevated_secondary_focused-05d59cd4654230c9b01d.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_secondary_focused-05d59cd4654230c9b01d.png)",
    "borderImageSlice": "3 3 5 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedSecondaryHovered",
    "textureUrl": "/hbui/assets/pressable_elevated_secondary_hovered-758970b376da9eb299da.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_secondary_hovered-758970b376da9eb299da.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableElevatedSecondaryPressed",
    "textureUrl": "/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png",
    "borderImageSource": "url(/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableNeutralDefault",
    "textureUrl": "/hbui/assets/pressable_neutral_default-e45d49d1a163c007150f.png",
    "borderImageSource": "url(/hbui/assets/pressable_neutral_default-e45d49d1a163c007150f.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableNeutralDisabled",
    "textureUrl": "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
    "borderImageSource": "url(/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableNeutralFocused",
    "textureUrl": "/hbui/assets/pressable_neutral_focused-c5a2eaeda7402012316c.png",
    "borderImageSource": "url(/hbui/assets/pressable_neutral_focused-c5a2eaeda7402012316c.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableNeutralHovered",
    "textureUrl": "/hbui/assets/pressable_neutral_hovered-230f9ad5ccca66468c38.png",
    "borderImageSource": "url(/hbui/assets/pressable_neutral_hovered-230f9ad5ccca66468c38.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableNeutralPressed",
    "textureUrl": "/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png",
    "borderImageSource": "url(/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressablePrimaryDefault",
    "textureUrl": "/hbui/assets/pressable_primary_default-c4a5a4c1b74b2ff70122.png",
    "borderImageSource": "url(/hbui/assets/pressable_primary_default-c4a5a4c1b74b2ff70122.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressablePrimaryDisabled",
    "textureUrl": "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
    "borderImageSource": "url(/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressablePrimaryFocused",
    "textureUrl": "/hbui/assets/pressable_primary_focused-84b112b857049e079b29.png",
    "borderImageSource": "url(/hbui/assets/pressable_primary_focused-84b112b857049e079b29.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressablePrimaryHovered",
    "textureUrl": "/hbui/assets/pressable_primary_hovered-1c8d9125d478e583f435.png",
    "borderImageSource": "url(/hbui/assets/pressable_primary_hovered-1c8d9125d478e583f435.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressablePrimaryPressed",
    "textureUrl": "/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png",
    "borderImageSource": "url(/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableSecondaryDefault",
    "textureUrl": "/hbui/assets/pressable_secondary_default-cc6424da5b7759ebfbf5.png",
    "borderImageSource": "url(/hbui/assets/pressable_secondary_default-cc6424da5b7759ebfbf5.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableSecondaryDisabled",
    "textureUrl": "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
    "borderImageSource": "url(/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableSecondaryFocused",
    "textureUrl": "/hbui/assets/pressable_secondary_focused-932363b4cf5981b70bc2.png",
    "borderImageSource": "url(/hbui/assets/pressable_secondary_focused-932363b4cf5981b70bc2.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableSecondaryHovered",
    "textureUrl": "/hbui/assets/pressable_secondary_hovered-a18c14fc21f49a22efbf.png",
    "borderImageSource": "url(/hbui/assets/pressable_secondary_hovered-a18c14fc21f49a22efbf.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--pressableSecondaryPressed",
    "textureUrl": "/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png",
    "borderImageSource": "url(/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--tabBarNeutralDefault",
    "textureUrl": "/hbui/assets/tabBar_neutral_default-40e26ac9318c12909f42.png",
    "borderImageSource": "url(/hbui/assets/tabBar_neutral_default-40e26ac9318c12909f42.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--tabBarNeutralFocused",
    "textureUrl": "/hbui/assets/tabBar_neutral_default_focused-812a9fcda5a4e49d93d5.png",
    "borderImageSource": "url(/hbui/assets/tabBar_neutral_default_focused-812a9fcda5a4e49d93d5.png)",
    "borderImageSlice": "3 3 5 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "1rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--tabBarNeutralHovered",
    "textureUrl": "/hbui/assets/tabBar_neutral_hovered-b73d7029874500714b0f.png",
    "borderImageSource": "url(/hbui/assets/tabBar_neutral_hovered-b73d7029874500714b0f.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--tabBarNeutralPressed",
    "textureUrl": "/hbui/assets/tabBar_neutral_pressed-9d14d8d1343a1fc3836d.png",
    "borderImageSource": "url(/hbui/assets/tabBar_neutral_pressed-9d14d8d1343a1fc3836d.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus",
    "tokenPrefix": "--tabBarNeutralPressedFocused",
    "textureUrl": "/hbui/assets/tabBar_neutral_pressed_focused-c05012af3863c527b0a2.png",
    "borderImageSource": "url(/hbui/assets/tabBar_neutral_pressed_focused-c05012af3863c527b0a2.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .realms",
    "tokenPrefix": "--pressableElevatedPrimaryDefault",
    "textureUrl": "/hbui/assets/realms_pressable_elevated_default-a49f3c5058e3c40f508e.png",
    "borderImageSource": "url(/hbui/assets/realms_pressable_elevated_default-a49f3c5058e3c40f508e.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .realms",
    "tokenPrefix": "--pressableElevatedPrimaryDisabled",
    "textureUrl": "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
    "borderImageSource": "url(/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png)",
    "borderImageSlice": "1 1 3 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.6rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .realms",
    "tokenPrefix": "--pressableElevatedPrimaryFocused",
    "textureUrl": "/hbui/assets/realms_pressable_elevated_focused-07d5d2be79a46b337929.png",
    "borderImageSource": "url(/hbui/assets/realms_pressable_elevated_focused-07d5d2be79a46b337929.png)",
    "borderImageSlice": "3 3 5 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .realms",
    "tokenPrefix": "--pressableElevatedPrimaryHovered",
    "textureUrl": "/hbui/assets/realms_pressable_elevated_hovered-03f68e141be114d2ecf0.png",
    "borderImageSource": "url(/hbui/assets/realms_pressable_elevated_hovered-03f68e141be114d2ecf0.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .realms",
    "tokenPrefix": "--pressableElevatedPrimaryPressed",
    "textureUrl": "/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png",
    "borderImageSource": "url(/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .realms",
    "tokenPrefix": "--pressablePrimaryDefault",
    "textureUrl": "/hbui/assets/realms_pressable_default-583a8fc492b39f4205d6.png",
    "borderImageSource": "url(/hbui/assets/realms_pressable_default-583a8fc492b39f4205d6.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .realms",
    "tokenPrefix": "--pressablePrimaryDisabled",
    "textureUrl": "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
    "borderImageSource": "url(/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .realms",
    "tokenPrefix": "--pressablePrimaryFocused",
    "textureUrl": "/hbui/assets/realms_pressable_focused-33636b9842a7b9c74f5e.png",
    "borderImageSource": "url(/hbui/assets/realms_pressable_focused-33636b9842a7b9c74f5e.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .realms",
    "tokenPrefix": "--pressablePrimaryHovered",
    "textureUrl": "/hbui/assets/realms_pressable_hovered-e43632be3d18caafe836.png",
    "borderImageSource": "url(/hbui/assets/realms_pressable_hovered-e43632be3d18caafe836.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .realms",
    "tokenPrefix": "--pressablePrimaryPressed",
    "textureUrl": "/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png",
    "borderImageSource": "url(/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .neutral90",
    "tokenPrefix": "--baseTextFieldDefault",
    "textureUrl": "/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png",
    "borderImageSource": "url(/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png)",
    "borderImageSlice": "3 1 1 1 fill",
    "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .neutral90",
    "tokenPrefix": "--baseTextFieldFocused",
    "textureUrl": "/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png",
    "borderImageSource": "url(/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png)",
    "borderImageSlice": "3 1 1 1 fill",
    "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .neutral90",
    "tokenPrefix": "--baseTextFieldHovered",
    "textureUrl": "/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png",
    "borderImageSource": "url(/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png)",
    "borderImageSlice": "3 1 1 1 fill",
    "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "menus-theme",
    "selector": ".menus .neutral90",
    "tokenPrefix": "--baseTextFieldSelected",
    "textureUrl": "/hbui/assets/baseTextField_recessed_focused-3cceab2cbc0e404f8144.png",
    "borderImageSource": "url(/hbui/assets/baseTextField_recessed_focused-3cceab2cbc0e404f8144.png)",
    "borderImageSlice": "4 2 2 2 fill",
    "borderImageWidth": "0.8rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  }
] as const;

export const NINE_SLICE_GAMEPLAY_THEME_TOKENS: readonly NineSliceThemeTokenEntry[] = [
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--baseTextFieldDefault",
    "textureUrl": "/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png",
    "borderImageSource": "url(/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--baseTextFieldDisabled",
    "textureUrl": "/hbui/assets/text_field_anvil_disabled-5558e1a04e4462abd06d.png",
    "borderImageSource": "url(/hbui/assets/text_field_anvil_disabled-5558e1a04e4462abd06d.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--baseTextFieldFilled",
    "textureUrl": "/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png",
    "borderImageSource": "url(/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--baseTextFieldFocused",
    "textureUrl": "/hbui/assets/text_field_anvil_focus-7a3e319cf9e480962828.png",
    "borderImageSource": "url(/hbui/assets/text_field_anvil_focus-7a3e319cf9e480962828.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--baseTextFieldHovered",
    "textureUrl": "/hbui/assets/text_field_anvil_hover-7999b5a894b9bf785d15.png",
    "borderImageSource": "url(/hbui/assets/text_field_anvil_hover-7999b5a894b9bf785d15.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--baseTextFieldSelected",
    "textureUrl": "/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png",
    "borderImageSource": "url(/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_default-563017fcc434a02db028.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_default-563017fcc434a02db028.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_default_hover-f568515d07c0d0040cc4.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_default_hover-f568515d07c0d0040cc4.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_default-116cd44e3a3e0320efc4.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_default-116cd44e3a3e0320efc4.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerDetachedHotbar",
    "textureUrl": "/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png",
    "borderImageSource": "url(/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_default-c1ef92b1c6cb1747d3ef.png",
    "borderImageSource": "url(/hbui/assets/item_slot_default-c1ef92b1c6cb1747d3ef.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemDisabledDefault",
    "textureUrl": "/hbui/assets/item_slot_default_disabled-87997ea64bb332390bed.png",
    "borderImageSource": "url(/hbui/assets/item_slot_default_disabled-87997ea64bb332390bed.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemDisabledHighlight",
    "textureUrl": "/hbui/assets/item_slot_default_disabled_hover-e5be50ea8dd3345ffbce.png",
    "borderImageSource": "url(/hbui/assets/item_slot_default_disabled_hover-e5be50ea8dd3345ffbce.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_default_hover-4af3ad4746cae5e1da9a.png",
    "borderImageSource": "url(/hbui/assets/item_slot_default_hover-4af3ad4746cae5e1da9a.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemHotbar",
    "textureUrl": "/hbui/assets/item_slot_hotbar_default-3f90d01cd31b9f06a5c5.png",
    "borderImageSource": "url(/hbui/assets/item_slot_hotbar_default-3f90d01cd31b9f06a5c5.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemHotbarActive",
    "textureUrl": "/hbui/assets/item_slot_hotbar_active-77c7fcc1362a9c853aef.png",
    "borderImageSource": "url(/hbui/assets/item_slot_hotbar_active-77c7fcc1362a9c853aef.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemHotbarOutline",
    "textureUrl": "/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png",
    "borderImageSource": "url(/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemOutputDefault",
    "textureUrl": "/hbui/assets/output_slot_default-f000bfc480a3f815d592.png",
    "borderImageSource": "url(/hbui/assets/output_slot_default-f000bfc480a3f815d592.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemOutputHighlight",
    "textureUrl": "/hbui/assets/output_slot_default_hover-ede231cadb780fc994d3.png",
    "borderImageSource": "url(/hbui/assets/output_slot_default_hover-ede231cadb780fc994d3.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemSelectedDefault",
    "textureUrl": "/hbui/assets/recipe_slot_selected-e5b6520fa017a1c24075.png",
    "borderImageSource": "url(/hbui/assets/recipe_slot_selected-e5b6520fa017a1c24075.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemSelectedHighlight",
    "textureUrl": "/hbui/assets/recipe_slot_selected_hover-6b531c4d547475fc2d65.png",
    "borderImageSource": "url(/hbui/assets/recipe_slot_selected_hover-6b531c4d547475fc2d65.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerItemTouchSelection",
    "textureUrl": "/hbui/assets/touch_selection-dce3bdba6c6eed1ada2c.png",
    "borderImageSource": "url(/hbui/assets/touch_selection-dce3bdba6c6eed1ada2c.png)",
    "borderImageSlice": "6 6 6 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.2rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.2rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--containerPaperdoll",
    "textureUrl": "/hbui/assets/viewport_bg_dark-0231e6aa48b98bc0f5fe.png",
    "borderImageSource": "url(/hbui/assets/viewport_bg_dark-0231e6aa48b98bc0f5fe.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--floatingFocusIndicator",
    "textureUrl": "/hbui/assets/cursor_gamepad_brackets-dce3bdba6c6eed1ada2c.png",
    "borderImageSource": "url(/hbui/assets/cursor_gamepad_brackets-dce3bdba6c6eed1ada2c.png)",
    "borderImageSlice": "6 6 6 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.2rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.2rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--label",
    "textureUrl": "/hbui/assets/label_bg-a5c66d5c7ad929edf5f1.png",
    "borderImageSource": "url(/hbui/assets/label_bg-a5c66d5c7ad929edf5f1.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--mcPrimitiveButtonDefaultImage",
    "textureUrl": "/hbui/assets/buttonDefault-7a6e2edf98a626b182c2.png",
    "borderImageSource": "url(/hbui/assets/buttonDefault-7a6e2edf98a626b182c2.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageRepeat": "stretch"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--mcPrimitiveButtonDisabledImage",
    "textureUrl": "/hbui/assets/buttonDisabled-7f8ff81ef127119ae6bb.png",
    "borderImageSource": "url(/hbui/assets/buttonDisabled-7f8ff81ef127119ae6bb.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageRepeat": "stretch"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--mcPrimitiveButtonHoveredImage",
    "textureUrl": "/hbui/assets/buttonHovered-f1d140342ce6f9a97116.png",
    "borderImageSource": "url(/hbui/assets/buttonHovered-f1d140342ce6f9a97116.png)",
    "borderImageSlice": "2 2 4 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
    "borderImageRepeat": "stretch"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--mcPrimitiveButtonPressedImage",
    "textureUrl": "/hbui/assets/buttonPressed-d6896b0acebaf542c5df.png",
    "borderImageSource": "url(/hbui/assets/buttonPressed-d6896b0acebaf542c5df.png)",
    "borderImageSlice": "3 2 3 2 fill",
    "borderImageWidth": "0.6rem 0.4rem 0.6rem 0.4rem",
    "borderImageRepeat": "stretch"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_default-975442d3d34584ba02bf.png",
    "borderImageSource": "url(/hbui/assets/container_default-975442d3d34584ba02bf.png)",
    "borderImageSlice": "4 4 5 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 1rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderImageRepeat": "repeat",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "1rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--progressBarSliderActiveFill",
    "textureUrl": "/hbui/assets/progress_bar_active_fill-daa2d77af68350f9d8fd.png",
    "borderImageSource": "url(/hbui/assets/progress_bar_active_fill-daa2d77af68350f9d8fd.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--progressBarSliderBackground",
    "textureUrl": "/hbui/assets/progress_bar_bg-cd68b47968cd219523a9.png",
    "borderImageSource": "url(/hbui/assets/progress_bar_bg-cd68b47968cd219523a9.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--progressBarSliderFill",
    "textureUrl": "/hbui/assets/progress_bar_default_fill-46871baaf0cd32fd5321.png",
    "borderImageSource": "url(/hbui/assets/progress_bar_default_fill-46871baaf0cd32fd5321.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--progressBarSliderNegativeActiveFill",
    "textureUrl": "/hbui/assets/progress_bar_negative_active_fill-62767725b02910fbeaf9.png",
    "borderImageSource": "url(/hbui/assets/progress_bar_negative_active_fill-62767725b02910fbeaf9.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--progressBarSliderNegativeBackground",
    "textureUrl": "/hbui/assets/progress_bar_negative_bg-0039252960de632a6ee2.png",
    "borderImageSource": "url(/hbui/assets/progress_bar_negative_bg-0039252960de632a6ee2.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--progressBarSliderNegativeFill",
    "textureUrl": "/hbui/assets/progress_bar_negative_fill-55d0a63285d40cc37732.png",
    "borderImageSource": "url(/hbui/assets/progress_bar_negative_fill-55d0a63285d40cc37732.png)",
    "borderImageSlice": "3 3 3 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--recipeBookCraftableToggleActive",
    "textureUrl": "/hbui/assets/recipe_book_button_latch_active-015927dfcc612ff58c07.png",
    "borderImageSource": "url(/hbui/assets/recipe_book_button_latch_active-015927dfcc612ff58c07.png)",
    "borderImageSlice": "5 3 3 3 fill",
    "borderImageWidth": "1rem 0.6rem 0.6rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.6rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--recipeBookCraftableToggleDefault",
    "textureUrl": "/hbui/assets/recipe_book_button_latch_default-ddca3280872e1a5f9743.png",
    "borderImageSource": "url(/hbui/assets/recipe_book_button_latch_default-ddca3280872e1a5f9743.png)",
    "borderImageSlice": "3 3 5 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "1rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--recipeBookGrid",
    "textureUrl": "/hbui/assets/scrollview_border_recipe_book-599c778f85de47123384.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_recipe_book-599c778f85de47123384.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--recipeBookTabDefault",
    "textureUrl": "/hbui/assets/recipe_book_tab_up_default-4d133bc2041b0070c9a7.png",
    "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_default-4d133bc2041b0070c9a7.png)",
    "borderImageSlice": "3 3 2 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--recipeBookTabHover",
    "textureUrl": "/hbui/assets/recipe_book_tab_up_hover-8ab5c174e043ad04e376.png",
    "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_hover-8ab5c174e043ad04e376.png)",
    "borderImageSlice": "3 3 2 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--recipeBookTabSelected",
    "textureUrl": "/hbui/assets/recipe_book_tab_up_selected-aaf18d3a58e75c2c55d9.png",
    "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_selected-aaf18d3a58e75c2c55d9.png)",
    "borderImageSlice": "3 3 2 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--recipeBookTabSelectedHover",
    "textureUrl": "/hbui/assets/recipe_book_tab_up_selected_hover-627d635a4324c95ca89d.png",
    "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_selected_hover-627d635a4324c95ca89d.png)",
    "borderImageSlice": "3 3 2 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--recipeBookTabVerticalDefault",
    "textureUrl": "/hbui/assets/recipe_book_tab_left_default-2a01df774c82153b396c.png",
    "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_default-2a01df774c82153b396c.png)",
    "borderImageSlice": "3 3 4 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
    "borderImageOutset": "0 0 0.2rem 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--recipeBookTabVerticalHover",
    "textureUrl": "/hbui/assets/recipe_book_tab_left_hover-f62701657209d9ec38c0.png",
    "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_hover-f62701657209d9ec38c0.png)",
    "borderImageSlice": "3 3 4 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
    "borderImageOutset": "0 0 0.2rem 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--recipeBookTabVerticalSelected",
    "textureUrl": "/hbui/assets/recipe_book_tab_left_selected-943b28022165e69429c6.png",
    "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_selected-943b28022165e69429c6.png)",
    "borderImageSlice": "3 3 4 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
    "borderImageOutset": "0 0 0.2rem 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--recipeBookTabVerticalSelectedHover",
    "textureUrl": "/hbui/assets/recipe_book_tab_left_selected_hover-bef9958a0689151b5094.png",
    "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_selected_hover-bef9958a0689151b5094.png)",
    "borderImageSlice": "3 3 4 3 fill",
    "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
    "borderImageOutset": "0 0 0.2rem 0",
    "borderTopWidth": "0.6rem",
    "borderRightWidth": "0.6rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_default-db7d2df1067c12b2b2b5.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_default-db7d2df1067c12b2b2b5.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--scrollviewThumb",
    "textureUrl": "/hbui/assets/scrollbar_thumb-3a10dd65c89766af7a29.png",
    "borderImageSource": "url(/hbui/assets/scrollbar_thumb-3a10dd65c89766af7a29.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--scrollviewTrack",
    "textureUrl": "/hbui/assets/scrollbar_track-d01ba4a67a6762b1ff7b.png",
    "borderImageSource": "url(/hbui/assets/scrollbar_track-d01ba4a67a6762b1ff7b.png)",
    "borderImageSlice": "2 4 2 4 fill",
    "borderImageWidth": "0.2rem 0.4rem 0.2rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--textBox",
    "textureUrl": "/hbui/assets/text_box_white-0accda1a65f29e021c29.png",
    "borderImageSource": "url(/hbui/assets/text_box_white-0accda1a65f29e021c29.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay",
    "tokenPrefix": "--tooltip",
    "textureUrl": "/hbui/assets/tooltip-08949a8857b12050427b.png",
    "borderImageSource": "url(/hbui/assets/tooltip-08949a8857b12050427b.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .recipeBook",
    "tokenPrefix": "--baseTextFieldDefault",
    "textureUrl": "/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png",
    "borderImageSource": "url(/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .recipeBook",
    "tokenPrefix": "--baseTextFieldDisabled",
    "textureUrl": "/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png",
    "borderImageSource": "url(/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .recipeBook",
    "tokenPrefix": "--baseTextFieldFilled",
    "textureUrl": "/hbui/assets/text_field_recipe_book_default-03662e4f13cb972d1cc2.png",
    "borderImageSource": "url(/hbui/assets/text_field_recipe_book_default-03662e4f13cb972d1cc2.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .recipeBook",
    "tokenPrefix": "--baseTextFieldFocused",
    "textureUrl": "/hbui/assets/text_field_recipe_book_focus-3e8969273f6668b478c5.png",
    "borderImageSource": "url(/hbui/assets/text_field_recipe_book_focus-3e8969273f6668b478c5.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .recipeBook",
    "tokenPrefix": "--baseTextFieldHovered",
    "textureUrl": "/hbui/assets/text_field_recipe_book_hover-0c8633bccf8b89505af2.png",
    "borderImageSource": "url(/hbui/assets/text_field_recipe_book_hover-0c8633bccf8b89505af2.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .recipeBook",
    "tokenPrefix": "--baseTextFieldSelected",
    "textureUrl": "/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png",
    "borderImageSource": "url(/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .recipeBook",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/recipe_slot_default-746609469c3250827a81.png",
    "borderImageSource": "url(/hbui/assets/recipe_slot_default-746609469c3250827a81.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .recipeBook",
    "tokenPrefix": "--containerItemDisabledDefault",
    "textureUrl": "/hbui/assets/recipe_slot_disabled-740fe137a6f3b9cf8a7b.png",
    "borderImageSource": "url(/hbui/assets/recipe_slot_disabled-740fe137a6f3b9cf8a7b.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .recipeBook",
    "tokenPrefix": "--containerItemDisabledHighlight",
    "textureUrl": "/hbui/assets/recipe_slot_disabled_hover-045290ce93c930019ba6.png",
    "borderImageSource": "url(/hbui/assets/recipe_slot_disabled_hover-045290ce93c930019ba6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .recipeBook",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/recipe_slot_default_hover-49ff582df50f6f10d56e.png",
    "borderImageSource": "url(/hbui/assets/recipe_slot_default_hover-49ff582df50f6f10d56e.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .recipeBook",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_recipe_book-4adf95d528c65b561298.png",
    "borderImageSource": "url(/hbui/assets/container_recipe_book-4adf95d528c65b561298.png)",
    "borderImageSlice": "8 8 10 8 fill",
    "borderImageWidth": "1.6rem 1.6rem 2rem 1.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.6rem",
    "borderRightWidth": "1.6rem",
    "borderBottomWidth": "2rem",
    "borderLeftWidth": "1.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .menus",
    "tokenPrefix": "--baseTextFieldDefault",
    "textureUrl": "/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png",
    "borderImageSource": "url(/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png)"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .menus",
    "tokenPrefix": "--baseTextFieldDisabled",
    "textureUrl": "/hbui/assets/text_field_menus_disabled-86df31e712ae0ecee323.png",
    "borderImageSource": "url(/hbui/assets/text_field_menus_disabled-86df31e712ae0ecee323.png)"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .menus",
    "tokenPrefix": "--baseTextFieldFocused",
    "textureUrl": "/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png",
    "borderImageSource": "url(/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png)"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .menus",
    "tokenPrefix": "--baseTextFieldHovered",
    "textureUrl": "/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png",
    "borderImageSource": "url(/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png)"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .menus",
    "tokenPrefix": "--baseTextFieldSelected",
    "textureUrl": "/hbui/assets/text_field_menus_focus-ded2646cb69de9874f0d.png",
    "borderImageSource": "url(/hbui/assets/text_field_menus_focus-ded2646cb69de9874f0d.png)"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .dark",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_dark-15c3d8e4fec0bbeb2da3.png",
    "borderImageSource": "url(/hbui/assets/item_slot_dark-15c3d8e4fec0bbeb2da3.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .dark",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_dark_hover-96eba204fac22cd3db7e.png",
    "borderImageSource": "url(/hbui/assets/item_slot_dark_hover-96eba204fac22cd3db7e.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .dark",
    "tokenPrefix": "--containerItemOutputDefault",
    "textureUrl": "/hbui/assets/output_slot_dark-5590a49485772202e94c.png",
    "borderImageSource": "url(/hbui/assets/output_slot_dark-5590a49485772202e94c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .dark",
    "tokenPrefix": "--containerItemOutputHighlight",
    "textureUrl": "/hbui/assets/output_slot_dark_hover-d0231b6d5eb5b6d18c2c.png",
    "borderImageSource": "url(/hbui/assets/output_slot_dark_hover-d0231b6d5eb5b6d18c2c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .dark",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_dark-658979009a6b615d86f9.png",
    "borderImageSource": "url(/hbui/assets/container_dark-658979009a6b615d86f9.png)",
    "borderImageSlice": "4 4 6 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "1.2rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .dark",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_dark-4eabcd9562ef6d37950f.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_dark-4eabcd9562ef6d37950f.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .anvil,.gameplay .anvilUndamaged",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png",
    "borderImageSource": "url(/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .anvil,.gameplay .anvilUndamaged",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png",
    "borderImageSource": "url(/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .anvil,.gameplay .anvilUndamaged",
    "tokenPrefix": "--containerItemOutputDefault",
    "textureUrl": "/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png",
    "borderImageSource": "url(/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .anvil,.gameplay .anvilUndamaged",
    "tokenPrefix": "--containerItemOutputHighlight",
    "textureUrl": "/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png",
    "borderImageSource": "url(/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .anvilUndamaged",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_anvil_undamaged-42e24f765910b55d4464.png",
    "borderImageSource": "url(/hbui/assets/container_anvil_undamaged-42e24f765910b55d4464.png)",
    "borderImageSlice": "4 4 6 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "1.2rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .anvilSlightlyDamaged",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png",
    "borderImageSource": "url(/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .anvilSlightlyDamaged",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png",
    "borderImageSource": "url(/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .anvilSlightlyDamaged",
    "tokenPrefix": "--containerItemOutputDefault",
    "textureUrl": "/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png",
    "borderImageSource": "url(/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .anvilSlightlyDamaged",
    "tokenPrefix": "--containerItemOutputHighlight",
    "textureUrl": "/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png",
    "borderImageSource": "url(/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .anvilSlightlyDamaged",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_anvil_slightly_damaged-42e24f765910b55d4464.png",
    "borderImageSource": "url(/hbui/assets/container_anvil_slightly_damaged-42e24f765910b55d4464.png)",
    "borderImageSlice": "4 4 6 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "1.2rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .furnace",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_furnace-f209fa5a1ed948749170.png",
    "borderImageSource": "url(/hbui/assets/item_slot_furnace-f209fa5a1ed948749170.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .furnace",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_furnace_hover-9b1610a0c9dd96300088.png",
    "borderImageSource": "url(/hbui/assets/item_slot_furnace_hover-9b1610a0c9dd96300088.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .furnace",
    "tokenPrefix": "--containerItemOutputDefault",
    "textureUrl": "/hbui/assets/output_slot_furnace-5695a279c920f3548cb4.png",
    "borderImageSource": "url(/hbui/assets/output_slot_furnace-5695a279c920f3548cb4.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .furnace",
    "tokenPrefix": "--containerItemOutputHighlight",
    "textureUrl": "/hbui/assets/output_slot_furnace_hover-a4260504cbfba8ae66ea.png",
    "borderImageSource": "url(/hbui/assets/output_slot_furnace_hover-a4260504cbfba8ae66ea.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .furnace",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_furnace_input-ddcdacda8e17517488f9.png",
    "borderImageSource": "url(/hbui/assets/container_furnace_input-ddcdacda8e17517488f9.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .furnace",
    "tokenPrefix": "--progressLinearBackground",
    "textureUrl": "/hbui/assets/fuel_slot_flame_bg_furnace-ec1792022067c1ab7e0c.png",
    "borderImageSource": "url(/hbui/assets/fuel_slot_flame_bg_furnace-ec1792022067c1ab7e0c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .furnace",
    "tokenPrefix": "--progressLinearFill",
    "textureUrl": "/hbui/assets/fuel_slot_flame_fill_furnace-74da4661ec5665539dbf.png",
    "borderImageSource": "url(/hbui/assets/fuel_slot_flame_fill_furnace-74da4661ec5665539dbf.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .furnace",
    "tokenPrefix": "--progressRadialBackground",
    "textureUrl": "/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png",
    "borderImageSource": "url(/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .furnace",
    "tokenPrefix": "--progressRadialFill",
    "textureUrl": "/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png",
    "borderImageSource": "url(/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .furnace",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_furnace-adb3cfd44198c71890d0.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_furnace-adb3cfd44198c71890d0.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .smoker",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_smoker-f209fa5a1ed948749170.png",
    "borderImageSource": "url(/hbui/assets/item_slot_smoker-f209fa5a1ed948749170.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .smoker",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_smoker_hover-9b1610a0c9dd96300088.png",
    "borderImageSource": "url(/hbui/assets/item_slot_smoker_hover-9b1610a0c9dd96300088.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .smoker",
    "tokenPrefix": "--containerItemOutputDefault",
    "textureUrl": "/hbui/assets/output_slot_smoker-5695a279c920f3548cb4.png",
    "borderImageSource": "url(/hbui/assets/output_slot_smoker-5695a279c920f3548cb4.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .smoker",
    "tokenPrefix": "--containerItemOutputHighlight",
    "textureUrl": "/hbui/assets/output_slot_smoker_hover-a4260504cbfba8ae66ea.png",
    "borderImageSource": "url(/hbui/assets/output_slot_smoker_hover-a4260504cbfba8ae66ea.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .smoker",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_smoker-45b68fb0cb0fbc0fbe4b.png",
    "borderImageSource": "url(/hbui/assets/container_smoker-45b68fb0cb0fbc0fbe4b.png)",
    "borderImageSlice": "8 8 10 8 fill",
    "borderImageWidth": "1.6rem 1.6rem 2rem 1.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.6rem",
    "borderRightWidth": "1.6rem",
    "borderBottomWidth": "2rem",
    "borderLeftWidth": "1.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .smoker",
    "tokenPrefix": "--progressLinearBackground",
    "textureUrl": "/hbui/assets/fuel_slot_flame_bg_smoker-ec1792022067c1ab7e0c.png",
    "borderImageSource": "url(/hbui/assets/fuel_slot_flame_bg_smoker-ec1792022067c1ab7e0c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .smoker",
    "tokenPrefix": "--progressLinearFill",
    "textureUrl": "/hbui/assets/fuel_slot_flame_fill_smoker-74da4661ec5665539dbf.png",
    "borderImageSource": "url(/hbui/assets/fuel_slot_flame_fill_smoker-74da4661ec5665539dbf.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .smoker",
    "tokenPrefix": "--progressRadialBackground",
    "textureUrl": "/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png",
    "borderImageSource": "url(/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .smoker",
    "tokenPrefix": "--progressRadialFill",
    "textureUrl": "/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png",
    "borderImageSource": "url(/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .smoker",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_smoker-adb3cfd44198c71890d0.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_smoker-adb3cfd44198c71890d0.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blastFurnace",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_blast_furnace-f017fd21e71d05195046.png",
    "borderImageSource": "url(/hbui/assets/item_slot_blast_furnace-f017fd21e71d05195046.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blastFurnace",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_blast_furnace_hover-18d1a2c9f7142ba04f6c.png",
    "borderImageSource": "url(/hbui/assets/item_slot_blast_furnace_hover-18d1a2c9f7142ba04f6c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blastFurnace",
    "tokenPrefix": "--containerItemOutputDefault",
    "textureUrl": "/hbui/assets/output_slot_blast_furnace-fb1fe61eb2761fe80ae7.png",
    "borderImageSource": "url(/hbui/assets/output_slot_blast_furnace-fb1fe61eb2761fe80ae7.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blastFurnace",
    "tokenPrefix": "--containerItemOutputHighlight",
    "textureUrl": "/hbui/assets/output_slot_blast_furnace_hover-9871334bb7e467ac69c6.png",
    "borderImageSource": "url(/hbui/assets/output_slot_blast_furnace_hover-9871334bb7e467ac69c6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blastFurnace",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_blast_furnace-cc2c8fca75b4123ffe4f.png",
    "borderImageSource": "url(/hbui/assets/container_blast_furnace-cc2c8fca75b4123ffe4f.png)",
    "borderImageSlice": "7 7 9 7 fill",
    "borderImageWidth": "1.4rem 1.4rem 1.8rem 1.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.4rem",
    "borderRightWidth": "1.4rem",
    "borderBottomWidth": "1.8rem",
    "borderLeftWidth": "1.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blastFurnace",
    "tokenPrefix": "--progressLinearBackground",
    "textureUrl": "/hbui/assets/fuel_slot_flame_bg_blast_furnace-e5e0e22aeb0822d143b8.png",
    "borderImageSource": "url(/hbui/assets/fuel_slot_flame_bg_blast_furnace-e5e0e22aeb0822d143b8.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blastFurnace",
    "tokenPrefix": "--progressLinearFill",
    "textureUrl": "/hbui/assets/fuel_slot_flame_fill_blast_furnace-74da4661ec5665539dbf.png",
    "borderImageSource": "url(/hbui/assets/fuel_slot_flame_fill_blast_furnace-74da4661ec5665539dbf.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blastFurnace",
    "tokenPrefix": "--progressRadialBackground",
    "textureUrl": "/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png",
    "borderImageSource": "url(/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blastFurnace",
    "tokenPrefix": "--progressRadialFill",
    "textureUrl": "/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png",
    "borderImageSource": "url(/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.4rem",
    "borderRightWidth": "0.4rem",
    "borderBottomWidth": "0.4rem",
    "borderLeftWidth": "0.4rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blastFurnace",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_blast_furnace-37e5bb17b70287a78df6.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_blast_furnace-37e5bb17b70287a78df6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .workbench",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_workbench-5395b05d84a411f98864.png",
    "borderImageSource": "url(/hbui/assets/item_slot_workbench-5395b05d84a411f98864.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .workbench",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_workbench_hover-9600118c7ea56bde40b9.png",
    "borderImageSource": "url(/hbui/assets/item_slot_workbench_hover-9600118c7ea56bde40b9.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .workbench",
    "tokenPrefix": "--containerItemOutputDefault",
    "textureUrl": "/hbui/assets/output_slot_workbench-b49770e2557bffab65af.png",
    "borderImageSource": "url(/hbui/assets/output_slot_workbench-b49770e2557bffab65af.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .workbench",
    "tokenPrefix": "--containerItemOutputHighlight",
    "textureUrl": "/hbui/assets/output_slot_workbench_hover-2eb565a06c277e316d43.png",
    "borderImageSource": "url(/hbui/assets/output_slot_workbench_hover-2eb565a06c277e316d43.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .workbench",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_workbench-c9bcbeb7c773a28071b5.png",
    "borderImageSource": "url(/hbui/assets/container_workbench-c9bcbeb7c773a28071b5.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .chest,.gameplay .trappedChest",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_chest-9941a01875b258f54b14.png",
    "borderImageSource": "url(/hbui/assets/item_slot_chest-9941a01875b258f54b14.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .chest,.gameplay .trappedChest",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_chest_hover-33b79eb11b32fe6ba122.png",
    "borderImageSource": "url(/hbui/assets/item_slot_chest_hover-33b79eb11b32fe6ba122.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .chest,.gameplay .trappedChest",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_chest-26cecb12be89abe0737f.png",
    "borderImageSource": "url(/hbui/assets/container_chest-26cecb12be89abe0737f.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .chest,.gameplay .trappedChest",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_chest-a6e95f9e8120c3999845.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_chest-a6e95f9e8120c3999845.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .enderChest",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_ender_chest-62caea0d873f88f1e9ba.png",
    "borderImageSource": "url(/hbui/assets/item_slot_ender_chest-62caea0d873f88f1e9ba.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .enderChest",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_ender_chest_hover-206db71c1c9cb4b0fa07.png",
    "borderImageSource": "url(/hbui/assets/item_slot_ender_chest_hover-206db71c1c9cb4b0fa07.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .enderChest",
    "tokenPrefix": "--containerItemOutputDefault",
    "textureUrl": "/hbui/assets/output_slot_ender_chest-598a86d1e8de20c7bdff.png",
    "borderImageSource": "url(/hbui/assets/output_slot_ender_chest-598a86d1e8de20c7bdff.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .enderChest",
    "tokenPrefix": "--containerItemOutputHighlight",
    "textureUrl": "/hbui/assets/output_slot_ender_chest_hover-91f12b2e83c49efc5734.png",
    "borderImageSource": "url(/hbui/assets/output_slot_ender_chest_hover-91f12b2e83c49efc5734.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .enderChest",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_ender_chest-5b4b7fe354feae17e34b.png",
    "borderImageSource": "url(/hbui/assets/container_ender_chest-5b4b7fe354feae17e34b.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .enderChest",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_ender_chest-11b481b3c5705c45a6e7.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_ender_chest-11b481b3c5705c45a6e7.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBox",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_default-a881f88d8a93bc1e3254.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_default-a881f88d8a93bc1e3254.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBox",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_default_hover-f7f3bb89c17d2f52cc9c.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_default_hover-f7f3bb89c17d2f52cc9c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBox",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_default-ff9cf7c4ce9b77aae03e.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_default-ff9cf7c4ce9b77aae03e.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBox",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_default-94f7f0ea91c6ec7b9a5a.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_default-94f7f0ea91c6ec7b9a5a.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBlack",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_black-554c06a5009bf5ceaa5e.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_black-554c06a5009bf5ceaa5e.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBlack",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_black_hover-3abaf88950a6bed0dfc3.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_black_hover-3abaf88950a6bed0dfc3.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBlack",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_black-c9571768f69a1b776e8b.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_black-c9571768f69a1b776e8b.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBlack",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_black-048c2792db3676f2a997.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_black-048c2792db3676f2a997.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBlue",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_blue-ba1fc72ade0b49d0aa42.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_blue-ba1fc72ade0b49d0aa42.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBlue",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_blue_hover-dd2950ebf6715556fe9b.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_blue_hover-dd2950ebf6715556fe9b.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBlue",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_blue-27b2f140129ba31147d3.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_blue-27b2f140129ba31147d3.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBlue",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_blue-871809eb13b1c97dbcc8.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_blue-871809eb13b1c97dbcc8.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBrown",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_brown-eb7b919b1fe28a583f35.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_brown-eb7b919b1fe28a583f35.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBrown",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_brown_hover-8e6e5f431a034047c328.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_brown_hover-8e6e5f431a034047c328.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBrown",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_brown-1eae496a27743382c73d.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_brown-1eae496a27743382c73d.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxBrown",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_brown-1efbd04dfd4c423a8dfb.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_brown-1efbd04dfd4c423a8dfb.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxCyan",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_cyan-f16db967db17f7ffac04.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_cyan-f16db967db17f7ffac04.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxCyan",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_cyan_hover-f88b461bdd594a303616.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_cyan_hover-f88b461bdd594a303616.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxCyan",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_cyan-fa605fdb271458c4c060.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_cyan-fa605fdb271458c4c060.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxCyan",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_cyan-a6caed2944adbf3eb373.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_cyan-a6caed2944adbf3eb373.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxGray",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_gray-da0d7996ae57fd8a3cd6.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_gray-da0d7996ae57fd8a3cd6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxGray",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_gray_hover-cd26729dc05399029086.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_gray_hover-cd26729dc05399029086.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxGray",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_gray-78d3e291133c25afbb27.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_gray-78d3e291133c25afbb27.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxGray",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_gray-5e674c1cfb59ef31a2b0.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_gray-5e674c1cfb59ef31a2b0.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxGreen",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_green-5967226f955ebc8c8df3.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_green-5967226f955ebc8c8df3.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxGreen",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_green_hover-6ecdaa4827fa0b9e903f.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_green_hover-6ecdaa4827fa0b9e903f.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxGreen",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_green-9943651803f4e54d7c5c.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_green-9943651803f4e54d7c5c.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxGreen",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_green-0fc6aa6c957c42537ae1.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_green-0fc6aa6c957c42537ae1.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLightBlue",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_light_blue-cd954d3b913a12be170f.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_blue-cd954d3b913a12be170f.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLightBlue",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_light_blue_hover-15b7e563551265d5f8e9.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_blue_hover-15b7e563551265d5f8e9.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLightBlue",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_light_blue-55e0c85f0ec0235e1aa3.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_light_blue-55e0c85f0ec0235e1aa3.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLightBlue",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_light_blue-c55350695cca354816cb.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_light_blue-c55350695cca354816cb.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLightGray",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_light_gray-d9ff5cc8335c492b068b.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_gray-d9ff5cc8335c492b068b.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLightGray",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_light_gray_hover-c01d795a69691c580c46.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_gray_hover-c01d795a69691c580c46.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLightGray",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_light_gray-f95cfcecb5141696d3ac.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_light_gray-f95cfcecb5141696d3ac.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLightGray",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_light_gray-f18987f87b6753d70c36.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_light_gray-f18987f87b6753d70c36.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLime",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_lime-b7603a78151cb71e0154.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_lime-b7603a78151cb71e0154.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLime",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_lime_hover-2544c52fe7b126bfe8aa.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_lime_hover-2544c52fe7b126bfe8aa.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLime",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_lime-7d7cb096dfad091f9618.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_lime-7d7cb096dfad091f9618.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxLime",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_lime-8026381b94fcc56d2d59.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_lime-8026381b94fcc56d2d59.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxMagenta",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_magenta-844ee40fc92222565900.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_magenta-844ee40fc92222565900.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxMagenta",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_magenta_hover-c9aeac7790e68e8c23a2.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_magenta_hover-c9aeac7790e68e8c23a2.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxMagenta",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_magenta-f2f19a23416f97dc83f0.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_magenta-f2f19a23416f97dc83f0.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxMagenta",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_magenta-e9a7e37d9a53d6f7201c.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_magenta-e9a7e37d9a53d6f7201c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxOrange",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_orange-a386a9ee3a14425b184c.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_orange-a386a9ee3a14425b184c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxOrange",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_orange_hover-23fb1458d7b0f83da9c7.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_orange_hover-23fb1458d7b0f83da9c7.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxOrange",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_orange-90c4871390392869ddc3.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_orange-90c4871390392869ddc3.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxOrange",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_orange-984c622173dee9c09f5d.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_orange-984c622173dee9c09f5d.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxPink",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_pink-2bf968a7c932b32ce3c2.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_pink-2bf968a7c932b32ce3c2.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxPink",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_pink_hover-d588f66c982910652666.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_pink_hover-d588f66c982910652666.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxPink",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_pink-dcc0ce9a7146777248db.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_pink-dcc0ce9a7146777248db.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxPink",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_pink-898c26196c6fd794fc39.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_pink-898c26196c6fd794fc39.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxPurple",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_purple-c805376913258adb3f14.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_purple-c805376913258adb3f14.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxPurple",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_purple_hover-60075f114d4f400e3b4c.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_purple_hover-60075f114d4f400e3b4c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxPurple",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_purple-cac5bfbdfbc6eed8f39a.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_purple-cac5bfbdfbc6eed8f39a.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxPurple",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_purple-74896e72e16080213803.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_purple-74896e72e16080213803.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxRed",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_red-b14094d33f2c892ad2ce.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_red-b14094d33f2c892ad2ce.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxRed",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_red_hover-7f4a7a311918564c3d17.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_red_hover-7f4a7a311918564c3d17.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxRed",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_red-28070bf4e90b365833b4.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_red-28070bf4e90b365833b4.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxRed",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_red-84959f7393b3967b4db1.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_red-84959f7393b3967b4db1.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxWhite",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_white-424da68e6586bfb035be.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_white-424da68e6586bfb035be.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxWhite",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_white_hover-a507ef1c8498f652b327.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_white_hover-a507ef1c8498f652b327.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxWhite",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_white-51aa425eacd86224255f.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_white-51aa425eacd86224255f.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxWhite",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_white-e4816bc4681e62ae71b4.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_white-e4816bc4681e62ae71b4.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxYellow",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_yellow-5ea5921f17163880dd23.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_yellow-5ea5921f17163880dd23.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxYellow",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_shulker_box_yellow_hover-62f74a71b4151a7a1b9e.png",
    "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_yellow_hover-62f74a71b4151a7a1b9e.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxYellow",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_shulker_box_yellow-4128a0ddb26013de565f.png",
    "borderImageSource": "url(/hbui/assets/container_shulker_box_yellow-4128a0ddb26013de565f.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .shulkerBoxYellow",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_yellow-4f2867f52158ca3271b9.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_yellow-4f2867f52158ca3271b9.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .barrel",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_barrel-d81eda0bb1f7bd558824.png",
    "borderImageSource": "url(/hbui/assets/item_slot_barrel-d81eda0bb1f7bd558824.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .barrel",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_barrel_hover-ed9ddb918510b2ae4d90.png",
    "borderImageSource": "url(/hbui/assets/item_slot_barrel_hover-ed9ddb918510b2ae4d90.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .barrel",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_barrel-5623230e52833ecc0491.png",
    "borderImageSource": "url(/hbui/assets/container_barrel-5623230e52833ecc0491.png)",
    "borderImageSlice": "8 8 10 8 fill",
    "borderImageWidth": "1.6rem 1.6rem 2rem 1.6rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.6rem",
    "borderRightWidth": "1.6rem",
    "borderBottomWidth": "2rem",
    "borderLeftWidth": "1.6rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .barrel",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_barrel-24d9ceb44f4794a5ec18.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_barrel-24d9ceb44f4794a5ec18.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChest",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_copper_chest_normal-81358b722779770a5292.png",
    "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_normal-81358b722779770a5292.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChest",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_copper_chest_normal_hover-2ffdf898d7b8c8bb26e2.png",
    "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_normal_hover-2ffdf898d7b8c8bb26e2.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChest",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_copper_chest_normal-1561f0e7d5e93039bd21.png",
    "borderImageSource": "url(/hbui/assets/container_copper_chest_normal-1561f0e7d5e93039bd21.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChest",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_copper_chest_normal-fd595f28cb1e4b719adc.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_normal-fd595f28cb1e4b719adc.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestExposed",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_copper_chest_exposed-cd993d88b22ddc2a64e7.png",
    "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_exposed-cd993d88b22ddc2a64e7.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestExposed",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_copper_chest_exposed_hover-b1faf48dfa0888770410.png",
    "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_exposed_hover-b1faf48dfa0888770410.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestExposed",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_copper_chest_exposed-a6fdbc138b3ff8ec428f.png",
    "borderImageSource": "url(/hbui/assets/container_copper_chest_exposed-a6fdbc138b3ff8ec428f.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestExposed",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_copper_chest_exposed-a6271df65e506f63f1a4.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_exposed-a6271df65e506f63f1a4.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestOxidized",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_copper_chest_oxidized-29dd081b0bbbcc70f96f.png",
    "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_oxidized-29dd081b0bbbcc70f96f.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestOxidized",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_copper_chest_oxidized_hover-87b8b11c65d6b68efdeb.png",
    "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_oxidized_hover-87b8b11c65d6b68efdeb.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestOxidized",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_copper_chest_oxidized-3b60bf6e4e8e375c35f9.png",
    "borderImageSource": "url(/hbui/assets/container_copper_chest_oxidized-3b60bf6e4e8e375c35f9.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestOxidized",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_copper_chest_oxidized-4e68d22d479b3253fa33.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_oxidized-4e68d22d479b3253fa33.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestWeathered",
    "tokenPrefix": "--containerItemDefault",
    "textureUrl": "/hbui/assets/item_slot_copper_chest_weathered-b98c1e313d1e1fd0110a.png",
    "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_weathered-b98c1e313d1e1fd0110a.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestWeathered",
    "tokenPrefix": "--containerItemHighlight",
    "textureUrl": "/hbui/assets/item_slot_copper_chest_weathered_hover-a766c0373595dc96990d.png",
    "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_weathered_hover-a766c0373595dc96990d.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestWeathered",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_copper_chest_weathered-49240ade1750ec4f19c3.png",
    "borderImageSource": "url(/hbui/assets/container_copper_chest_weathered-49240ade1750ec4f19c3.png)",
    "borderImageSlice": "6 6 8 6 fill",
    "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "1.2rem",
    "borderRightWidth": "1.2rem",
    "borderBottomWidth": "1.6rem",
    "borderLeftWidth": "1.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .copperChestWeathered",
    "tokenPrefix": "--scrollview",
    "textureUrl": "/hbui/assets/scrollview_border_copper_chest_weathered-1268e01cd8d10b592c36.png",
    "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_weathered-1268e01cd8d10b592c36.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .anvilVeryDamaged",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/container_anvil_very_damaged-42e24f765910b55d4464.png",
    "borderImageSource": "url(/hbui/assets/container_anvil_very_damaged-42e24f765910b55d4464.png)",
    "borderImageSlice": "4 4 6 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "1.2rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .modalForm",
    "tokenPrefix": "--panel",
    "textureUrl": "/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png",
    "borderImageSource": "url(/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png)",
    "borderImageSlice": "4 4 6 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "1.2rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .black",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_black-6c9d8705fae4bedf2260.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_black-6c9d8705fae4bedf2260.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .black",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_black_hover-7993a150616ae5723760.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_black_hover-7993a150616ae5723760.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .black",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_black-9340164c65c7d3441fc9.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_black-9340164c65c7d3441fc9.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blue",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_blue-fcf5c706b789923127a9.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_blue-fcf5c706b789923127a9.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blue",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_blue_hover-5466289251758c89f6ca.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_blue_hover-5466289251758c89f6ca.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .blue",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_blue-cdcf75dd551469ad43a1.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_blue-cdcf75dd551469ad43a1.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .brown",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_brown-240d26f52a6732fbe28d.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_brown-240d26f52a6732fbe28d.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .brown",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_brown_hover-1c3c66d1e82835d8e86a.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_brown_hover-1c3c66d1e82835d8e86a.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .brown",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_brown-b09abbf919090660ce12.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_brown-b09abbf919090660ce12.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .cyan",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_cyan-dd38a8ff35c58b8b45a1.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_cyan-dd38a8ff35c58b8b45a1.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .cyan",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_cyan_hover-b248ade5137c7671cbd0.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_cyan_hover-b248ade5137c7671cbd0.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .cyan",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_cyan-f6739a4ee4d4fd47da38.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_cyan-f6739a4ee4d4fd47da38.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .gray",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_gray-152b818b2bc473864acd.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_gray-152b818b2bc473864acd.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .gray",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_gray_hover-7975e39b5add9528377f.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_gray_hover-7975e39b5add9528377f.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .gray",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_gray-e5950ca642768288a958.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_gray-e5950ca642768288a958.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .green",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_green-e764a2c636d05f3c56e4.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_green-e764a2c636d05f3c56e4.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .green",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_green_hover-db7c48ec9f115bb3f006.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_green_hover-db7c48ec9f115bb3f006.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .green",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_green-880bd5f5280d4634b572.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_green-880bd5f5280d4634b572.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .lightBlue",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_light_blue-014ac97c70922465ef8b.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_blue-014ac97c70922465ef8b.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .lightBlue",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_light_blue_hover-438413a8de93f12fb5a2.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_blue_hover-438413a8de93f12fb5a2.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .lightBlue",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_light_blue-ca16e58f49c6eabd428f.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_light_blue-ca16e58f49c6eabd428f.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .lightGray",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_light_gray-9985948d8d134f79a4f6.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_gray-9985948d8d134f79a4f6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .lightGray",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_light_gray_hover-7c5d48f4b3249263e292.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_gray_hover-7c5d48f4b3249263e292.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .lightGray",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_light_gray-25adf873e2d0cbe6d66f.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_light_gray-25adf873e2d0cbe6d66f.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .lime",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_lime-490536de198aaa4ba4be.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_lime-490536de198aaa4ba4be.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .lime",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_lime_hover-7baf703fd441fd573d35.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_lime_hover-7baf703fd441fd573d35.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .lime",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_lime-fe38001ada08e47a0ed0.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_lime-fe38001ada08e47a0ed0.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .magenta",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_magenta-76288e006a511949709d.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_magenta-76288e006a511949709d.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .magenta",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_magenta_hover-d156decb83110ca6aff6.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_magenta_hover-d156decb83110ca6aff6.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .magenta",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_magenta-71ac322f76a7321d0c1b.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_magenta-71ac322f76a7321d0c1b.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .orange",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_orange-1f3f59524781583f5853.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_orange-1f3f59524781583f5853.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .orange",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_orange_hover-5e9d92225c9272907636.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_orange_hover-5e9d92225c9272907636.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .orange",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_orange-dfca9fa6c2ee858a4a0b.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_orange-dfca9fa6c2ee858a4a0b.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .pink",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_pink-a4547082a7ddf0e5ca46.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_pink-a4547082a7ddf0e5ca46.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .pink",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_pink_hover-bc4c47a31083181ec89e.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_pink_hover-bc4c47a31083181ec89e.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .pink",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_pink-a42d82c394e3504dbb31.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_pink-a42d82c394e3504dbb31.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .purple",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_purple-b54f9c802b204294f899.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_purple-b54f9c802b204294f899.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .purple",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_purple_hover-10953fedd84856e438c2.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_purple_hover-10953fedd84856e438c2.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .purple",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_purple-52044d4a32d41c17f086.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_purple-52044d4a32d41c17f086.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .red",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_red-5c2fd600c13d79dc1f1b.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_red-5c2fd600c13d79dc1f1b.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .red",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_red_hover-792479629765bfd4aa54.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_red_hover-792479629765bfd4aa54.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .red",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_red-d46e02beaf59213a2558.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_red-d46e02beaf59213a2558.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .white",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_white-3f995aa77f292e71d7a3.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_white-3f995aa77f292e71d7a3.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .white",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_white_hover-7b46d5d97cd1c6cf217c.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_white_hover-7b46d5d97cd1c6cf217c.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .white",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_white-afd90cf2da18c09f0ee1.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_white-afd90cf2da18c09f0ee1.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .yellow",
    "tokenPrefix": "--bundleItemSlotDefault",
    "textureUrl": "/hbui/assets/bundle_item_slot_yellow-4a1a72d4d5cbe35b6819.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_yellow-4a1a72d4d5cbe35b6819.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .yellow",
    "tokenPrefix": "--bundleItemSlotHighlight",
    "textureUrl": "/hbui/assets/bundle_item_slot_yellow_hover-fc1e4021938ad68ecc25.png",
    "borderImageSource": "url(/hbui/assets/bundle_item_slot_yellow_hover-fc1e4021938ad68ecc25.png)",
    "borderImageSlice": "1 1 1 1 fill",
    "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.2rem",
    "borderRightWidth": "0.2rem",
    "borderBottomWidth": "0.2rem",
    "borderLeftWidth": "0.2rem"
  },
  {
    "layer": "gameplay-theme",
    "selector": ".gameplay .yellow",
    "tokenPrefix": "--bundlePanel",
    "textureUrl": "/hbui/assets/bundle_panel_yellow-80f0c4f5dd63904201b3.png",
    "borderImageSource": "url(/hbui/assets/bundle_panel_yellow-80f0c4f5dd63904201b3.png)",
    "borderImageSlice": "4 4 4 4 fill",
    "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
    "borderImageOutset": "0 0 0 0",
    "borderTopWidth": "0.8rem",
    "borderRightWidth": "0.8rem",
    "borderBottomWidth": "0.8rem",
    "borderLeftWidth": "0.8rem"
  }
] as const;

export const NINE_SLICE_DIRECT_CSS_RULES: readonly NineSliceDirectCssRule[] = [
  {
    "cssFile": "editor-menu-f4756edf749f353376ea.css",
    "selector": ".b3f9bdd72a8542a94141",
    "textureUrl": "/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png",
    "borderImageSource": "url(/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png)",
    "borderImageSlice": "3 6 3 6",
    "borderImageWidth": "0.6rem 1.2rem 0.6rem 1.2rem"
  },
  {
    "cssFile": "editor-menu-f4756edf749f353376ea.css",
    "selector": ".a7dcd02180d031bd69af",
    "textureUrl": "/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png",
    "borderImageSource": "url(/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png)"
  },
  {
    "cssFile": "editor-project-c952e4286c5f9be2cb20.css",
    "selector": ".d5c208b146a7110cbb65",
    "textureUrl": "/hbui/assets/keyboard-key-bc363bfe5c88f60a9453.png",
    "borderImageSource": "url(/hbui/assets/keyboard-key-bc363bfe5c88f60a9453.png)"
  },
  {
    "cssFile": "editor-project-c952e4286c5f9be2cb20.css",
    "selector": ".db1cf3eb0626cff61a70",
    "textureUrl": "/hbui/assets/keyboard-key-2448512503e959573a67.png",
    "borderImageSource": "url(/hbui/assets/keyboard-key-2448512503e959573a67.png)"
  },
  {
    "cssFile": "index-9694a7298a901e20d2f8.css",
    "selector": ".b3f9bdd72a8542a94141",
    "textureUrl": "/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png",
    "borderImageSource": "url(/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png)",
    "borderImageSlice": "3 6 3 6",
    "borderImageWidth": "0.6rem 1.2rem 0.6rem 1.2rem"
  },
  {
    "cssFile": "index-9694a7298a901e20d2f8.css",
    "selector": ".a7dcd02180d031bd69af",
    "textureUrl": "/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png",
    "borderImageSource": "url(/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png)"
  },
  {
    "cssFile": "index-9694a7298a901e20d2f8.css",
    "selector": ".e5bdfad0316ac6b2fba2",
    "textureUrl": "/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png",
    "borderImageSource": "url(/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png)",
    "borderImageSlice": "30"
  },
  {
    "cssFile": "index-9694a7298a901e20d2f8.css",
    "selector": ".dd2f6008f7b8e38801ce",
    "textureUrl": "/hbui/assets/realms_milestone_frame_bottomless-7d731c4d38cc2d929182.png",
    "borderImageSource": "url(/hbui/assets/realms_milestone_frame_bottomless-7d731c4d38cc2d929182.png)",
    "borderImageSlice": "30 30 20 30"
  },
  {
    "cssFile": "index-9694a7298a901e20d2f8.css",
    "selector": ".ded5da8f9876ee13404d",
    "textureUrl": "/hbui/assets/image-tab-pane-border-inactive-c915165513535c92a784.png",
    "borderImageSource": "url(/hbui/assets/image-tab-pane-border-inactive-c915165513535c92a784.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "1 1 1 1",
    "borderImageOutset": "0"
  },
  {
    "cssFile": "index-9694a7298a901e20d2f8.css",
    "selector": ".e71d22be19128614ec65",
    "textureUrl": "/hbui/assets/image-tab-pane-card-content-border-2dfe6d3a5c871a55f30b.png",
    "borderImageSource": "url(/hbui/assets/image-tab-pane-card-content-border-2dfe6d3a5c871a55f30b.png)",
    "borderImageSlice": "2 2 2 2 fill",
    "borderImageWidth": "0 1 1 1",
    "borderImageOutset": "0"
  },
  {
    "cssFile": "index-9694a7298a901e20d2f8.css",
    "selector": ".a520f66ebe23ed8a212a",
    "textureUrl": "/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png",
    "borderImageSource": "url(/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png)",
    "borderImageSlice": "30"
  },
  {
    "cssFile": "index-9694a7298a901e20d2f8.css",
    "selector": ".f6e6ef84926466fc1188",
    "textureUrl": "/hbui/assets/screen-safe-area-border-a17c15d1d3ebc9875307.png",
    "borderImageSource": "url(/hbui/assets/screen-safe-area-border-a17c15d1d3ebc9875307.png)",
    "borderImageSlice": "28 28 28 28 fill",
    "borderImageWidth": "2.8rem"
  }
] as const;

export const DDUI_DEFAULT_CSS_TOKENS = {
  "panelPaddingLeft": "0.4rem",
  "panelPaddingRight": "0.4rem",
  "panelBorderImageSource": "url(\"/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png\")",
  "panelBorderImageSlice": "4 4 6 4 fill",
  "panelBorderTopWidth": "0.8rem",
  "panelBorderRightWidth": "0.8rem",
  "panelBorderBottomWidth": "1.2rem",
  "panelBorderLeftWidth": "0.8rem",
  "panelBorderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
  "panelBorderImageOutset": "0 0 0 0",
  "panelTextPaddingLeft": "1.2rem",
  "panelTextPaddingRight": "1.2rem",
  "panelTextMarginTop": "0",
  "panelClosePaddingTop": "1.8rem",
  "panelClosePaddingLeft": "0.8rem",
  "panelClosePaddingRight": "1.4rem",
  "panelCloseMarginTop": "0",
  "panelCloseMarginBottom": "0",
  "typographyParagraphOverflowWrap": "break-word",
  "typographyColor": "#ffffff",
  "typographyHoverableColor": "#EBEBEB",
  "typographyShadow": "0.2rem 0.2rem rgba(0, 0, 0, 0.4)",
  "typographyOverflowWrap": "break-word",
  "flexPaddingLeft": "2.4rem",
  "flexPaddingRight": "2.4rem",
  "formButtonPaddingLeft": "2.4rem",
  "formButtonPaddingRight": "2.4rem",
  "formButtonPaddingTop": "0.1rem",
  "formButtonPaddingBottom": "0.1rem",
  "formButtonHorizontalPaddingBetweenLeft": "0.1rem",
  "formButtonHorizontalPaddingBetweenRight": "0.1rem",
  "formDividerBorderBottomWidth": "0.2rem",
  "formDividerBorderBottomColor": "rgba(255, 255, 255, 0.1)",
  "formDividerBorderTopWidth": "0.2rem",
  "formDividerBorderTopColor": "rgba(0, 0, 0, 0.3)",
  "formDividerMarginTop": "1.2rem",
  "formDividerMarginBottom": "1.2rem",
  "formImagePaddingLeft": "2.4rem",
  "formImagePaddingRight": "2.4rem",
  "formImagePaddingTop": "0.1rem",
  "formImagePaddingBottom": "0.1rem"
} as const;

export type DduiDefaultCssTokenKey = keyof typeof DDUI_DEFAULT_CSS_TOKENS;

export const NINE_SLICE_CATALOG_BY_TEXTURE: Readonly<Record<string, NineSliceCatalogEntry>> = {
  "/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png": {
    "textureUrl": "/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png",
    "filename": "baseTextField_default-33dae40b27666a85cc6e.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png)",
      "borderImageSlice": "3 1 1 1 fill",
      "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--baseTextFieldDefault",
        "textureUrl": "/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png",
        "borderImageSource": "url(/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png)",
        "borderImageSlice": "3 1 1 1 fill",
        "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--baseTextFieldFocused",
        "textureUrl": "/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png",
        "borderImageSource": "url(/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png)",
        "borderImageSlice": "3 1 1 1 fill",
        "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--baseTextFieldHovered",
        "textureUrl": "/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png",
        "borderImageSource": "url(/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png)",
        "borderImageSlice": "3 1 1 1 fill",
        "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/baseTextField_disabled-86df31e712ae0ecee323.png": {
    "textureUrl": "/hbui/assets/baseTextField_disabled-86df31e712ae0ecee323.png",
    "filename": "baseTextField_disabled-86df31e712ae0ecee323.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/baseTextField_disabled-86df31e712ae0ecee323.png)",
      "borderImageSlice": "3 1 1 1 fill",
      "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--baseTextFieldDisabled",
        "textureUrl": "/hbui/assets/baseTextField_disabled-86df31e712ae0ecee323.png",
        "borderImageSource": "url(/hbui/assets/baseTextField_disabled-86df31e712ae0ecee323.png)",
        "borderImageSlice": "3 1 1 1 fill",
        "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/baseTextField_focused-ded2646cb69de9874f0d.png": {
    "textureUrl": "/hbui/assets/baseTextField_focused-ded2646cb69de9874f0d.png",
    "filename": "baseTextField_focused-ded2646cb69de9874f0d.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/baseTextField_focused-ded2646cb69de9874f0d.png)",
      "borderImageSlice": "4 2 2 2 fill",
      "borderImageWidth": "0.8rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--baseTextFieldSelected",
        "textureUrl": "/hbui/assets/baseTextField_focused-ded2646cb69de9874f0d.png",
        "borderImageSource": "url(/hbui/assets/baseTextField_focused-ded2646cb69de9874f0d.png)",
        "borderImageSlice": "4 2 2 2 fill",
        "borderImageWidth": "0.8rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png": {
    "textureUrl": "/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png",
    "filename": "baseTextField_recessed_default-48a9c2e4290685976110.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png)",
      "borderImageSlice": "3 1 1 1 fill",
      "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus .neutral90",
        "tokenPrefix": "--baseTextFieldDefault",
        "textureUrl": "/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png",
        "borderImageSource": "url(/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png)",
        "borderImageSlice": "3 1 1 1 fill",
        "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus .neutral90",
        "tokenPrefix": "--baseTextFieldFocused",
        "textureUrl": "/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png",
        "borderImageSource": "url(/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png)",
        "borderImageSlice": "3 1 1 1 fill",
        "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus .neutral90",
        "tokenPrefix": "--baseTextFieldHovered",
        "textureUrl": "/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png",
        "borderImageSource": "url(/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png)",
        "borderImageSlice": "3 1 1 1 fill",
        "borderImageWidth": "0.6rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/baseTextField_recessed_focused-3cceab2cbc0e404f8144.png": {
    "textureUrl": "/hbui/assets/baseTextField_recessed_focused-3cceab2cbc0e404f8144.png",
    "filename": "baseTextField_recessed_focused-3cceab2cbc0e404f8144.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/baseTextField_recessed_focused-3cceab2cbc0e404f8144.png)",
      "borderImageSlice": "4 2 2 2 fill",
      "borderImageWidth": "0.8rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus .neutral90",
        "tokenPrefix": "--baseTextFieldSelected",
        "textureUrl": "/hbui/assets/baseTextField_recessed_focused-3cceab2cbc0e404f8144.png",
        "borderImageSource": "url(/hbui/assets/baseTextField_recessed_focused-3cceab2cbc0e404f8144.png)",
        "borderImageSlice": "4 2 2 2 fill",
        "borderImageWidth": "0.8rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png": {
    "textureUrl": "/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png",
    "filename": "bubble_action_default-bbef25eabe79ed131a72.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--bubbleActionDefault",
        "textureUrl": "/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png",
        "borderImageSource": "url(/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--bubbleBaseDefault",
        "textureUrl": "/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png",
        "borderImageSource": "url(/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_black-6c9d8705fae4bedf2260.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_black-6c9d8705fae4bedf2260.png",
    "filename": "bundle_item_slot_black-6c9d8705fae4bedf2260.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_black-6c9d8705fae4bedf2260.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .black",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_black-6c9d8705fae4bedf2260.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_black-6c9d8705fae4bedf2260.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_black_hover-7993a150616ae5723760.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_black_hover-7993a150616ae5723760.png",
    "filename": "bundle_item_slot_black_hover-7993a150616ae5723760.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_black_hover-7993a150616ae5723760.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .black",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_black_hover-7993a150616ae5723760.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_black_hover-7993a150616ae5723760.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_blue-fcf5c706b789923127a9.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_blue-fcf5c706b789923127a9.png",
    "filename": "bundle_item_slot_blue-fcf5c706b789923127a9.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_blue-fcf5c706b789923127a9.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blue",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_blue-fcf5c706b789923127a9.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_blue-fcf5c706b789923127a9.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_blue_hover-5466289251758c89f6ca.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_blue_hover-5466289251758c89f6ca.png",
    "filename": "bundle_item_slot_blue_hover-5466289251758c89f6ca.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_blue_hover-5466289251758c89f6ca.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blue",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_blue_hover-5466289251758c89f6ca.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_blue_hover-5466289251758c89f6ca.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_brown-240d26f52a6732fbe28d.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_brown-240d26f52a6732fbe28d.png",
    "filename": "bundle_item_slot_brown-240d26f52a6732fbe28d.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_brown-240d26f52a6732fbe28d.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .brown",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_brown-240d26f52a6732fbe28d.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_brown-240d26f52a6732fbe28d.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_brown_hover-1c3c66d1e82835d8e86a.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_brown_hover-1c3c66d1e82835d8e86a.png",
    "filename": "bundle_item_slot_brown_hover-1c3c66d1e82835d8e86a.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_brown_hover-1c3c66d1e82835d8e86a.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .brown",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_brown_hover-1c3c66d1e82835d8e86a.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_brown_hover-1c3c66d1e82835d8e86a.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_cyan-dd38a8ff35c58b8b45a1.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_cyan-dd38a8ff35c58b8b45a1.png",
    "filename": "bundle_item_slot_cyan-dd38a8ff35c58b8b45a1.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_cyan-dd38a8ff35c58b8b45a1.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .cyan",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_cyan-dd38a8ff35c58b8b45a1.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_cyan-dd38a8ff35c58b8b45a1.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_cyan_hover-b248ade5137c7671cbd0.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_cyan_hover-b248ade5137c7671cbd0.png",
    "filename": "bundle_item_slot_cyan_hover-b248ade5137c7671cbd0.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_cyan_hover-b248ade5137c7671cbd0.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .cyan",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_cyan_hover-b248ade5137c7671cbd0.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_cyan_hover-b248ade5137c7671cbd0.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_default-563017fcc434a02db028.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_default-563017fcc434a02db028.png",
    "filename": "bundle_item_slot_default-563017fcc434a02db028.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_default-563017fcc434a02db028.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_default-563017fcc434a02db028.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_default-563017fcc434a02db028.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_default_hover-f568515d07c0d0040cc4.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_default_hover-f568515d07c0d0040cc4.png",
    "filename": "bundle_item_slot_default_hover-f568515d07c0d0040cc4.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_default_hover-f568515d07c0d0040cc4.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_default_hover-f568515d07c0d0040cc4.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_default_hover-f568515d07c0d0040cc4.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_gray-152b818b2bc473864acd.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_gray-152b818b2bc473864acd.png",
    "filename": "bundle_item_slot_gray-152b818b2bc473864acd.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_gray-152b818b2bc473864acd.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .gray",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_gray-152b818b2bc473864acd.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_gray-152b818b2bc473864acd.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_gray_hover-7975e39b5add9528377f.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_gray_hover-7975e39b5add9528377f.png",
    "filename": "bundle_item_slot_gray_hover-7975e39b5add9528377f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_gray_hover-7975e39b5add9528377f.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .gray",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_gray_hover-7975e39b5add9528377f.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_gray_hover-7975e39b5add9528377f.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_green-e764a2c636d05f3c56e4.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_green-e764a2c636d05f3c56e4.png",
    "filename": "bundle_item_slot_green-e764a2c636d05f3c56e4.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_green-e764a2c636d05f3c56e4.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .green",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_green-e764a2c636d05f3c56e4.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_green-e764a2c636d05f3c56e4.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_green_hover-db7c48ec9f115bb3f006.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_green_hover-db7c48ec9f115bb3f006.png",
    "filename": "bundle_item_slot_green_hover-db7c48ec9f115bb3f006.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_green_hover-db7c48ec9f115bb3f006.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .green",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_green_hover-db7c48ec9f115bb3f006.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_green_hover-db7c48ec9f115bb3f006.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_light_blue-014ac97c70922465ef8b.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_light_blue-014ac97c70922465ef8b.png",
    "filename": "bundle_item_slot_light_blue-014ac97c70922465ef8b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_blue-014ac97c70922465ef8b.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .lightBlue",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_light_blue-014ac97c70922465ef8b.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_blue-014ac97c70922465ef8b.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_light_blue_hover-438413a8de93f12fb5a2.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_light_blue_hover-438413a8de93f12fb5a2.png",
    "filename": "bundle_item_slot_light_blue_hover-438413a8de93f12fb5a2.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_blue_hover-438413a8de93f12fb5a2.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .lightBlue",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_light_blue_hover-438413a8de93f12fb5a2.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_blue_hover-438413a8de93f12fb5a2.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_light_gray-9985948d8d134f79a4f6.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_light_gray-9985948d8d134f79a4f6.png",
    "filename": "bundle_item_slot_light_gray-9985948d8d134f79a4f6.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_gray-9985948d8d134f79a4f6.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .lightGray",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_light_gray-9985948d8d134f79a4f6.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_gray-9985948d8d134f79a4f6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_light_gray_hover-7c5d48f4b3249263e292.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_light_gray_hover-7c5d48f4b3249263e292.png",
    "filename": "bundle_item_slot_light_gray_hover-7c5d48f4b3249263e292.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_gray_hover-7c5d48f4b3249263e292.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .lightGray",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_light_gray_hover-7c5d48f4b3249263e292.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_light_gray_hover-7c5d48f4b3249263e292.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_lime-490536de198aaa4ba4be.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_lime-490536de198aaa4ba4be.png",
    "filename": "bundle_item_slot_lime-490536de198aaa4ba4be.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_lime-490536de198aaa4ba4be.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .lime",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_lime-490536de198aaa4ba4be.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_lime-490536de198aaa4ba4be.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_lime_hover-7baf703fd441fd573d35.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_lime_hover-7baf703fd441fd573d35.png",
    "filename": "bundle_item_slot_lime_hover-7baf703fd441fd573d35.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_lime_hover-7baf703fd441fd573d35.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .lime",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_lime_hover-7baf703fd441fd573d35.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_lime_hover-7baf703fd441fd573d35.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_magenta-76288e006a511949709d.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_magenta-76288e006a511949709d.png",
    "filename": "bundle_item_slot_magenta-76288e006a511949709d.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_magenta-76288e006a511949709d.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .magenta",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_magenta-76288e006a511949709d.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_magenta-76288e006a511949709d.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_magenta_hover-d156decb83110ca6aff6.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_magenta_hover-d156decb83110ca6aff6.png",
    "filename": "bundle_item_slot_magenta_hover-d156decb83110ca6aff6.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_magenta_hover-d156decb83110ca6aff6.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .magenta",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_magenta_hover-d156decb83110ca6aff6.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_magenta_hover-d156decb83110ca6aff6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_orange-1f3f59524781583f5853.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_orange-1f3f59524781583f5853.png",
    "filename": "bundle_item_slot_orange-1f3f59524781583f5853.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_orange-1f3f59524781583f5853.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .orange",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_orange-1f3f59524781583f5853.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_orange-1f3f59524781583f5853.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_orange_hover-5e9d92225c9272907636.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_orange_hover-5e9d92225c9272907636.png",
    "filename": "bundle_item_slot_orange_hover-5e9d92225c9272907636.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_orange_hover-5e9d92225c9272907636.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .orange",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_orange_hover-5e9d92225c9272907636.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_orange_hover-5e9d92225c9272907636.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_pink-a4547082a7ddf0e5ca46.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_pink-a4547082a7ddf0e5ca46.png",
    "filename": "bundle_item_slot_pink-a4547082a7ddf0e5ca46.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_pink-a4547082a7ddf0e5ca46.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .pink",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_pink-a4547082a7ddf0e5ca46.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_pink-a4547082a7ddf0e5ca46.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_pink_hover-bc4c47a31083181ec89e.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_pink_hover-bc4c47a31083181ec89e.png",
    "filename": "bundle_item_slot_pink_hover-bc4c47a31083181ec89e.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_pink_hover-bc4c47a31083181ec89e.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .pink",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_pink_hover-bc4c47a31083181ec89e.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_pink_hover-bc4c47a31083181ec89e.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_purple-b54f9c802b204294f899.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_purple-b54f9c802b204294f899.png",
    "filename": "bundle_item_slot_purple-b54f9c802b204294f899.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_purple-b54f9c802b204294f899.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .purple",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_purple-b54f9c802b204294f899.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_purple-b54f9c802b204294f899.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_purple_hover-10953fedd84856e438c2.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_purple_hover-10953fedd84856e438c2.png",
    "filename": "bundle_item_slot_purple_hover-10953fedd84856e438c2.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_purple_hover-10953fedd84856e438c2.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .purple",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_purple_hover-10953fedd84856e438c2.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_purple_hover-10953fedd84856e438c2.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_red-5c2fd600c13d79dc1f1b.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_red-5c2fd600c13d79dc1f1b.png",
    "filename": "bundle_item_slot_red-5c2fd600c13d79dc1f1b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_red-5c2fd600c13d79dc1f1b.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .red",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_red-5c2fd600c13d79dc1f1b.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_red-5c2fd600c13d79dc1f1b.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_red_hover-792479629765bfd4aa54.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_red_hover-792479629765bfd4aa54.png",
    "filename": "bundle_item_slot_red_hover-792479629765bfd4aa54.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_red_hover-792479629765bfd4aa54.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .red",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_red_hover-792479629765bfd4aa54.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_red_hover-792479629765bfd4aa54.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_white-3f995aa77f292e71d7a3.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_white-3f995aa77f292e71d7a3.png",
    "filename": "bundle_item_slot_white-3f995aa77f292e71d7a3.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_white-3f995aa77f292e71d7a3.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .white",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_white-3f995aa77f292e71d7a3.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_white-3f995aa77f292e71d7a3.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_white_hover-7b46d5d97cd1c6cf217c.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_white_hover-7b46d5d97cd1c6cf217c.png",
    "filename": "bundle_item_slot_white_hover-7b46d5d97cd1c6cf217c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_white_hover-7b46d5d97cd1c6cf217c.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .white",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_white_hover-7b46d5d97cd1c6cf217c.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_white_hover-7b46d5d97cd1c6cf217c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_yellow-4a1a72d4d5cbe35b6819.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_yellow-4a1a72d4d5cbe35b6819.png",
    "filename": "bundle_item_slot_yellow-4a1a72d4d5cbe35b6819.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_yellow-4a1a72d4d5cbe35b6819.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .yellow",
        "tokenPrefix": "--bundleItemSlotDefault",
        "textureUrl": "/hbui/assets/bundle_item_slot_yellow-4a1a72d4d5cbe35b6819.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_yellow-4a1a72d4d5cbe35b6819.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_item_slot_yellow_hover-fc1e4021938ad68ecc25.png": {
    "textureUrl": "/hbui/assets/bundle_item_slot_yellow_hover-fc1e4021938ad68ecc25.png",
    "filename": "bundle_item_slot_yellow_hover-fc1e4021938ad68ecc25.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_item_slot_yellow_hover-fc1e4021938ad68ecc25.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .yellow",
        "tokenPrefix": "--bundleItemSlotHighlight",
        "textureUrl": "/hbui/assets/bundle_item_slot_yellow_hover-fc1e4021938ad68ecc25.png",
        "borderImageSource": "url(/hbui/assets/bundle_item_slot_yellow_hover-fc1e4021938ad68ecc25.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_black-9340164c65c7d3441fc9.png": {
    "textureUrl": "/hbui/assets/bundle_panel_black-9340164c65c7d3441fc9.png",
    "filename": "bundle_panel_black-9340164c65c7d3441fc9.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_black-9340164c65c7d3441fc9.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .black",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_black-9340164c65c7d3441fc9.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_black-9340164c65c7d3441fc9.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_blue-cdcf75dd551469ad43a1.png": {
    "textureUrl": "/hbui/assets/bundle_panel_blue-cdcf75dd551469ad43a1.png",
    "filename": "bundle_panel_blue-cdcf75dd551469ad43a1.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_blue-cdcf75dd551469ad43a1.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blue",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_blue-cdcf75dd551469ad43a1.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_blue-cdcf75dd551469ad43a1.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_brown-b09abbf919090660ce12.png": {
    "textureUrl": "/hbui/assets/bundle_panel_brown-b09abbf919090660ce12.png",
    "filename": "bundle_panel_brown-b09abbf919090660ce12.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_brown-b09abbf919090660ce12.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .brown",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_brown-b09abbf919090660ce12.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_brown-b09abbf919090660ce12.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_cyan-f6739a4ee4d4fd47da38.png": {
    "textureUrl": "/hbui/assets/bundle_panel_cyan-f6739a4ee4d4fd47da38.png",
    "filename": "bundle_panel_cyan-f6739a4ee4d4fd47da38.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_cyan-f6739a4ee4d4fd47da38.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .cyan",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_cyan-f6739a4ee4d4fd47da38.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_cyan-f6739a4ee4d4fd47da38.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_default-116cd44e3a3e0320efc4.png": {
    "textureUrl": "/hbui/assets/bundle_panel_default-116cd44e3a3e0320efc4.png",
    "filename": "bundle_panel_default-116cd44e3a3e0320efc4.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_default-116cd44e3a3e0320efc4.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_default-116cd44e3a3e0320efc4.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_default-116cd44e3a3e0320efc4.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_gray-e5950ca642768288a958.png": {
    "textureUrl": "/hbui/assets/bundle_panel_gray-e5950ca642768288a958.png",
    "filename": "bundle_panel_gray-e5950ca642768288a958.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_gray-e5950ca642768288a958.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .gray",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_gray-e5950ca642768288a958.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_gray-e5950ca642768288a958.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_green-880bd5f5280d4634b572.png": {
    "textureUrl": "/hbui/assets/bundle_panel_green-880bd5f5280d4634b572.png",
    "filename": "bundle_panel_green-880bd5f5280d4634b572.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_green-880bd5f5280d4634b572.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .green",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_green-880bd5f5280d4634b572.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_green-880bd5f5280d4634b572.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_light_blue-ca16e58f49c6eabd428f.png": {
    "textureUrl": "/hbui/assets/bundle_panel_light_blue-ca16e58f49c6eabd428f.png",
    "filename": "bundle_panel_light_blue-ca16e58f49c6eabd428f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_light_blue-ca16e58f49c6eabd428f.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .lightBlue",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_light_blue-ca16e58f49c6eabd428f.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_light_blue-ca16e58f49c6eabd428f.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_light_gray-25adf873e2d0cbe6d66f.png": {
    "textureUrl": "/hbui/assets/bundle_panel_light_gray-25adf873e2d0cbe6d66f.png",
    "filename": "bundle_panel_light_gray-25adf873e2d0cbe6d66f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_light_gray-25adf873e2d0cbe6d66f.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .lightGray",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_light_gray-25adf873e2d0cbe6d66f.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_light_gray-25adf873e2d0cbe6d66f.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_lime-fe38001ada08e47a0ed0.png": {
    "textureUrl": "/hbui/assets/bundle_panel_lime-fe38001ada08e47a0ed0.png",
    "filename": "bundle_panel_lime-fe38001ada08e47a0ed0.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_lime-fe38001ada08e47a0ed0.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .lime",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_lime-fe38001ada08e47a0ed0.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_lime-fe38001ada08e47a0ed0.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_magenta-71ac322f76a7321d0c1b.png": {
    "textureUrl": "/hbui/assets/bundle_panel_magenta-71ac322f76a7321d0c1b.png",
    "filename": "bundle_panel_magenta-71ac322f76a7321d0c1b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_magenta-71ac322f76a7321d0c1b.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .magenta",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_magenta-71ac322f76a7321d0c1b.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_magenta-71ac322f76a7321d0c1b.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_orange-dfca9fa6c2ee858a4a0b.png": {
    "textureUrl": "/hbui/assets/bundle_panel_orange-dfca9fa6c2ee858a4a0b.png",
    "filename": "bundle_panel_orange-dfca9fa6c2ee858a4a0b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_orange-dfca9fa6c2ee858a4a0b.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .orange",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_orange-dfca9fa6c2ee858a4a0b.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_orange-dfca9fa6c2ee858a4a0b.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_pink-a42d82c394e3504dbb31.png": {
    "textureUrl": "/hbui/assets/bundle_panel_pink-a42d82c394e3504dbb31.png",
    "filename": "bundle_panel_pink-a42d82c394e3504dbb31.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_pink-a42d82c394e3504dbb31.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .pink",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_pink-a42d82c394e3504dbb31.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_pink-a42d82c394e3504dbb31.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_purple-52044d4a32d41c17f086.png": {
    "textureUrl": "/hbui/assets/bundle_panel_purple-52044d4a32d41c17f086.png",
    "filename": "bundle_panel_purple-52044d4a32d41c17f086.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_purple-52044d4a32d41c17f086.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .purple",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_purple-52044d4a32d41c17f086.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_purple-52044d4a32d41c17f086.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_red-d46e02beaf59213a2558.png": {
    "textureUrl": "/hbui/assets/bundle_panel_red-d46e02beaf59213a2558.png",
    "filename": "bundle_panel_red-d46e02beaf59213a2558.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_red-d46e02beaf59213a2558.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .red",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_red-d46e02beaf59213a2558.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_red-d46e02beaf59213a2558.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_white-afd90cf2da18c09f0ee1.png": {
    "textureUrl": "/hbui/assets/bundle_panel_white-afd90cf2da18c09f0ee1.png",
    "filename": "bundle_panel_white-afd90cf2da18c09f0ee1.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_white-afd90cf2da18c09f0ee1.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .white",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_white-afd90cf2da18c09f0ee1.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_white-afd90cf2da18c09f0ee1.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/bundle_panel_yellow-80f0c4f5dd63904201b3.png": {
    "textureUrl": "/hbui/assets/bundle_panel_yellow-80f0c4f5dd63904201b3.png",
    "filename": "bundle_panel_yellow-80f0c4f5dd63904201b3.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/bundle_panel_yellow-80f0c4f5dd63904201b3.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .yellow",
        "tokenPrefix": "--bundlePanel",
        "textureUrl": "/hbui/assets/bundle_panel_yellow-80f0c4f5dd63904201b3.png",
        "borderImageSource": "url(/hbui/assets/bundle_panel_yellow-80f0c4f5dd63904201b3.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 0.8rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/buttonDefault-7a6e2edf98a626b182c2.png": {
    "textureUrl": "/hbui/assets/buttonDefault-7a6e2edf98a626b182c2.png",
    "filename": "buttonDefault-7a6e2edf98a626b182c2.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/buttonDefault-7a6e2edf98a626b182c2.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageRepeat": "stretch"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--mcPrimitiveButtonDefaultImage",
        "textureUrl": "/hbui/assets/buttonDefault-7a6e2edf98a626b182c2.png",
        "borderImageSource": "url(/hbui/assets/buttonDefault-7a6e2edf98a626b182c2.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageRepeat": "stretch"
      }
    ]
  },
  "/hbui/assets/buttonDisabled-7f8ff81ef127119ae6bb.png": {
    "textureUrl": "/hbui/assets/buttonDisabled-7f8ff81ef127119ae6bb.png",
    "filename": "buttonDisabled-7f8ff81ef127119ae6bb.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/buttonDisabled-7f8ff81ef127119ae6bb.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageRepeat": "stretch"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--mcPrimitiveButtonDisabledImage",
        "textureUrl": "/hbui/assets/buttonDisabled-7f8ff81ef127119ae6bb.png",
        "borderImageSource": "url(/hbui/assets/buttonDisabled-7f8ff81ef127119ae6bb.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageRepeat": "stretch"
      }
    ]
  },
  "/hbui/assets/buttonHovered-f1d140342ce6f9a97116.png": {
    "textureUrl": "/hbui/assets/buttonHovered-f1d140342ce6f9a97116.png",
    "filename": "buttonHovered-f1d140342ce6f9a97116.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/buttonHovered-f1d140342ce6f9a97116.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageRepeat": "stretch"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--mcPrimitiveButtonHoveredImage",
        "textureUrl": "/hbui/assets/buttonHovered-f1d140342ce6f9a97116.png",
        "borderImageSource": "url(/hbui/assets/buttonHovered-f1d140342ce6f9a97116.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageRepeat": "stretch"
      }
    ]
  },
  "/hbui/assets/buttonPressed-d6896b0acebaf542c5df.png": {
    "textureUrl": "/hbui/assets/buttonPressed-d6896b0acebaf542c5df.png",
    "filename": "buttonPressed-d6896b0acebaf542c5df.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/buttonPressed-d6896b0acebaf542c5df.png)",
      "borderImageSlice": "3 2 3 2 fill",
      "borderImageWidth": "0.6rem 0.4rem 0.6rem 0.4rem",
      "borderImageRepeat": "stretch"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--mcPrimitiveButtonPressedImage",
        "textureUrl": "/hbui/assets/buttonPressed-d6896b0acebaf542c5df.png",
        "borderImageSource": "url(/hbui/assets/buttonPressed-d6896b0acebaf542c5df.png)",
        "borderImageSlice": "3 2 3 2 fill",
        "borderImageWidth": "0.6rem 0.4rem 0.6rem 0.4rem",
        "borderImageRepeat": "stretch"
      }
    ]
  },
  "/hbui/assets/calloutBanner_default-d47c1536b27a56dc8182.png": {
    "textureUrl": "/hbui/assets/calloutBanner_default-d47c1536b27a56dc8182.png",
    "filename": "calloutBanner_default-d47c1536b27a56dc8182.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/calloutBanner_default-d47c1536b27a56dc8182.png)",
      "borderImageSlice": "1 2 2 1 fill",
      "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--calloutBannerContainer",
        "textureUrl": "/hbui/assets/calloutBanner_default-d47c1536b27a56dc8182.png",
        "borderImageSource": "url(/hbui/assets/calloutBanner_default-d47c1536b27a56dc8182.png)",
        "borderImageSlice": "1 2 2 1 fill",
        "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/container_anvil_slightly_damaged-42e24f765910b55d4464.png": {
    "textureUrl": "/hbui/assets/container_anvil_slightly_damaged-42e24f765910b55d4464.png",
    "filename": "container_anvil_slightly_damaged-42e24f765910b55d4464.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_anvil_slightly_damaged-42e24f765910b55d4464.png)",
      "borderImageSlice": "4 4 6 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .anvilSlightlyDamaged",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_anvil_slightly_damaged-42e24f765910b55d4464.png",
        "borderImageSource": "url(/hbui/assets/container_anvil_slightly_damaged-42e24f765910b55d4464.png)",
        "borderImageSlice": "4 4 6 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "1.2rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/container_anvil_undamaged-42e24f765910b55d4464.png": {
    "textureUrl": "/hbui/assets/container_anvil_undamaged-42e24f765910b55d4464.png",
    "filename": "container_anvil_undamaged-42e24f765910b55d4464.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_anvil_undamaged-42e24f765910b55d4464.png)",
      "borderImageSlice": "4 4 6 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .anvilUndamaged",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_anvil_undamaged-42e24f765910b55d4464.png",
        "borderImageSource": "url(/hbui/assets/container_anvil_undamaged-42e24f765910b55d4464.png)",
        "borderImageSlice": "4 4 6 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "1.2rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/container_anvil_very_damaged-42e24f765910b55d4464.png": {
    "textureUrl": "/hbui/assets/container_anvil_very_damaged-42e24f765910b55d4464.png",
    "filename": "container_anvil_very_damaged-42e24f765910b55d4464.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_anvil_very_damaged-42e24f765910b55d4464.png)",
      "borderImageSlice": "4 4 6 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .anvilVeryDamaged",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_anvil_very_damaged-42e24f765910b55d4464.png",
        "borderImageSource": "url(/hbui/assets/container_anvil_very_damaged-42e24f765910b55d4464.png)",
        "borderImageSlice": "4 4 6 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "1.2rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/container_barrel-5623230e52833ecc0491.png": {
    "textureUrl": "/hbui/assets/container_barrel-5623230e52833ecc0491.png",
    "filename": "container_barrel-5623230e52833ecc0491.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_barrel-5623230e52833ecc0491.png)",
      "borderImageSlice": "8 8 10 8 fill",
      "borderImageWidth": "1.6rem 1.6rem 2rem 1.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .barrel",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_barrel-5623230e52833ecc0491.png",
        "borderImageSource": "url(/hbui/assets/container_barrel-5623230e52833ecc0491.png)",
        "borderImageSlice": "8 8 10 8 fill",
        "borderImageWidth": "1.6rem 1.6rem 2rem 1.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.6rem",
        "borderRightWidth": "1.6rem",
        "borderBottomWidth": "2rem",
        "borderLeftWidth": "1.6rem"
      }
    ]
  },
  "/hbui/assets/container_blast_furnace-cc2c8fca75b4123ffe4f.png": {
    "textureUrl": "/hbui/assets/container_blast_furnace-cc2c8fca75b4123ffe4f.png",
    "filename": "container_blast_furnace-cc2c8fca75b4123ffe4f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_blast_furnace-cc2c8fca75b4123ffe4f.png)",
      "borderImageSlice": "7 7 9 7 fill",
      "borderImageWidth": "1.4rem 1.4rem 1.8rem 1.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blastFurnace",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_blast_furnace-cc2c8fca75b4123ffe4f.png",
        "borderImageSource": "url(/hbui/assets/container_blast_furnace-cc2c8fca75b4123ffe4f.png)",
        "borderImageSlice": "7 7 9 7 fill",
        "borderImageWidth": "1.4rem 1.4rem 1.8rem 1.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.4rem",
        "borderRightWidth": "1.4rem",
        "borderBottomWidth": "1.8rem",
        "borderLeftWidth": "1.4rem"
      }
    ]
  },
  "/hbui/assets/container_chest-26cecb12be89abe0737f.png": {
    "textureUrl": "/hbui/assets/container_chest-26cecb12be89abe0737f.png",
    "filename": "container_chest-26cecb12be89abe0737f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_chest-26cecb12be89abe0737f.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .chest,.gameplay .trappedChest",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_chest-26cecb12be89abe0737f.png",
        "borderImageSource": "url(/hbui/assets/container_chest-26cecb12be89abe0737f.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_copper_chest_exposed-a6fdbc138b3ff8ec428f.png": {
    "textureUrl": "/hbui/assets/container_copper_chest_exposed-a6fdbc138b3ff8ec428f.png",
    "filename": "container_copper_chest_exposed-a6fdbc138b3ff8ec428f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_copper_chest_exposed-a6fdbc138b3ff8ec428f.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestExposed",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_copper_chest_exposed-a6fdbc138b3ff8ec428f.png",
        "borderImageSource": "url(/hbui/assets/container_copper_chest_exposed-a6fdbc138b3ff8ec428f.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_copper_chest_normal-1561f0e7d5e93039bd21.png": {
    "textureUrl": "/hbui/assets/container_copper_chest_normal-1561f0e7d5e93039bd21.png",
    "filename": "container_copper_chest_normal-1561f0e7d5e93039bd21.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_copper_chest_normal-1561f0e7d5e93039bd21.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChest",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_copper_chest_normal-1561f0e7d5e93039bd21.png",
        "borderImageSource": "url(/hbui/assets/container_copper_chest_normal-1561f0e7d5e93039bd21.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_copper_chest_oxidized-3b60bf6e4e8e375c35f9.png": {
    "textureUrl": "/hbui/assets/container_copper_chest_oxidized-3b60bf6e4e8e375c35f9.png",
    "filename": "container_copper_chest_oxidized-3b60bf6e4e8e375c35f9.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_copper_chest_oxidized-3b60bf6e4e8e375c35f9.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestOxidized",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_copper_chest_oxidized-3b60bf6e4e8e375c35f9.png",
        "borderImageSource": "url(/hbui/assets/container_copper_chest_oxidized-3b60bf6e4e8e375c35f9.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_copper_chest_weathered-49240ade1750ec4f19c3.png": {
    "textureUrl": "/hbui/assets/container_copper_chest_weathered-49240ade1750ec4f19c3.png",
    "filename": "container_copper_chest_weathered-49240ade1750ec4f19c3.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_copper_chest_weathered-49240ade1750ec4f19c3.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestWeathered",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_copper_chest_weathered-49240ade1750ec4f19c3.png",
        "borderImageSource": "url(/hbui/assets/container_copper_chest_weathered-49240ade1750ec4f19c3.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_dark-658979009a6b615d86f9.png": {
    "textureUrl": "/hbui/assets/container_dark-658979009a6b615d86f9.png",
    "filename": "container_dark-658979009a6b615d86f9.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_dark-658979009a6b615d86f9.png)",
      "borderImageSlice": "4 4 6 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .dark",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_dark-658979009a6b615d86f9.png",
        "borderImageSource": "url(/hbui/assets/container_dark-658979009a6b615d86f9.png)",
        "borderImageSlice": "4 4 6 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "1.2rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/container_default-975442d3d34584ba02bf.png": {
    "textureUrl": "/hbui/assets/container_default-975442d3d34584ba02bf.png",
    "filename": "container_default-975442d3d34584ba02bf.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_default-975442d3d34584ba02bf.png)",
      "borderImageSlice": "4 4 5 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 1rem 0.8rem",
      "borderImageOutset": "0 0 0 0",
      "borderImageRepeat": "repeat"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_default-975442d3d34584ba02bf.png",
        "borderImageSource": "url(/hbui/assets/container_default-975442d3d34584ba02bf.png)",
        "borderImageSlice": "4 4 5 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 1rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderImageRepeat": "repeat",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "1rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/container_ender_chest-5b4b7fe354feae17e34b.png": {
    "textureUrl": "/hbui/assets/container_ender_chest-5b4b7fe354feae17e34b.png",
    "filename": "container_ender_chest-5b4b7fe354feae17e34b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_ender_chest-5b4b7fe354feae17e34b.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .enderChest",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_ender_chest-5b4b7fe354feae17e34b.png",
        "borderImageSource": "url(/hbui/assets/container_ender_chest-5b4b7fe354feae17e34b.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_furnace_input-ddcdacda8e17517488f9.png": {
    "textureUrl": "/hbui/assets/container_furnace_input-ddcdacda8e17517488f9.png",
    "filename": "container_furnace_input-ddcdacda8e17517488f9.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_furnace_input-ddcdacda8e17517488f9.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .furnace",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_furnace_input-ddcdacda8e17517488f9.png",
        "borderImageSource": "url(/hbui/assets/container_furnace_input-ddcdacda8e17517488f9.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_recipe_book-4adf95d528c65b561298.png": {
    "textureUrl": "/hbui/assets/container_recipe_book-4adf95d528c65b561298.png",
    "filename": "container_recipe_book-4adf95d528c65b561298.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_recipe_book-4adf95d528c65b561298.png)",
      "borderImageSlice": "8 8 10 8 fill",
      "borderImageWidth": "1.6rem 1.6rem 2rem 1.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .recipeBook",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_recipe_book-4adf95d528c65b561298.png",
        "borderImageSource": "url(/hbui/assets/container_recipe_book-4adf95d528c65b561298.png)",
        "borderImageSlice": "8 8 10 8 fill",
        "borderImageWidth": "1.6rem 1.6rem 2rem 1.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.6rem",
        "borderRightWidth": "1.6rem",
        "borderBottomWidth": "2rem",
        "borderLeftWidth": "1.6rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_black-c9571768f69a1b776e8b.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_black-c9571768f69a1b776e8b.png",
    "filename": "container_shulker_box_black-c9571768f69a1b776e8b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_black-c9571768f69a1b776e8b.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBlack",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_black-c9571768f69a1b776e8b.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_black-c9571768f69a1b776e8b.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_blue-27b2f140129ba31147d3.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_blue-27b2f140129ba31147d3.png",
    "filename": "container_shulker_box_blue-27b2f140129ba31147d3.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_blue-27b2f140129ba31147d3.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBlue",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_blue-27b2f140129ba31147d3.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_blue-27b2f140129ba31147d3.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_brown-1eae496a27743382c73d.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_brown-1eae496a27743382c73d.png",
    "filename": "container_shulker_box_brown-1eae496a27743382c73d.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_brown-1eae496a27743382c73d.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBrown",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_brown-1eae496a27743382c73d.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_brown-1eae496a27743382c73d.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_cyan-fa605fdb271458c4c060.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_cyan-fa605fdb271458c4c060.png",
    "filename": "container_shulker_box_cyan-fa605fdb271458c4c060.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_cyan-fa605fdb271458c4c060.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxCyan",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_cyan-fa605fdb271458c4c060.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_cyan-fa605fdb271458c4c060.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_default-ff9cf7c4ce9b77aae03e.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_default-ff9cf7c4ce9b77aae03e.png",
    "filename": "container_shulker_box_default-ff9cf7c4ce9b77aae03e.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_default-ff9cf7c4ce9b77aae03e.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBox",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_default-ff9cf7c4ce9b77aae03e.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_default-ff9cf7c4ce9b77aae03e.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_gray-78d3e291133c25afbb27.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_gray-78d3e291133c25afbb27.png",
    "filename": "container_shulker_box_gray-78d3e291133c25afbb27.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_gray-78d3e291133c25afbb27.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxGray",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_gray-78d3e291133c25afbb27.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_gray-78d3e291133c25afbb27.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_green-9943651803f4e54d7c5c.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_green-9943651803f4e54d7c5c.png",
    "filename": "container_shulker_box_green-9943651803f4e54d7c5c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_green-9943651803f4e54d7c5c.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxGreen",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_green-9943651803f4e54d7c5c.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_green-9943651803f4e54d7c5c.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_light_blue-55e0c85f0ec0235e1aa3.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_light_blue-55e0c85f0ec0235e1aa3.png",
    "filename": "container_shulker_box_light_blue-55e0c85f0ec0235e1aa3.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_light_blue-55e0c85f0ec0235e1aa3.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLightBlue",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_light_blue-55e0c85f0ec0235e1aa3.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_light_blue-55e0c85f0ec0235e1aa3.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_light_gray-f95cfcecb5141696d3ac.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_light_gray-f95cfcecb5141696d3ac.png",
    "filename": "container_shulker_box_light_gray-f95cfcecb5141696d3ac.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_light_gray-f95cfcecb5141696d3ac.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLightGray",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_light_gray-f95cfcecb5141696d3ac.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_light_gray-f95cfcecb5141696d3ac.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_lime-7d7cb096dfad091f9618.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_lime-7d7cb096dfad091f9618.png",
    "filename": "container_shulker_box_lime-7d7cb096dfad091f9618.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_lime-7d7cb096dfad091f9618.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLime",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_lime-7d7cb096dfad091f9618.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_lime-7d7cb096dfad091f9618.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_magenta-f2f19a23416f97dc83f0.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_magenta-f2f19a23416f97dc83f0.png",
    "filename": "container_shulker_box_magenta-f2f19a23416f97dc83f0.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_magenta-f2f19a23416f97dc83f0.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxMagenta",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_magenta-f2f19a23416f97dc83f0.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_magenta-f2f19a23416f97dc83f0.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_orange-90c4871390392869ddc3.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_orange-90c4871390392869ddc3.png",
    "filename": "container_shulker_box_orange-90c4871390392869ddc3.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_orange-90c4871390392869ddc3.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxOrange",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_orange-90c4871390392869ddc3.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_orange-90c4871390392869ddc3.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_pink-dcc0ce9a7146777248db.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_pink-dcc0ce9a7146777248db.png",
    "filename": "container_shulker_box_pink-dcc0ce9a7146777248db.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_pink-dcc0ce9a7146777248db.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxPink",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_pink-dcc0ce9a7146777248db.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_pink-dcc0ce9a7146777248db.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_purple-cac5bfbdfbc6eed8f39a.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_purple-cac5bfbdfbc6eed8f39a.png",
    "filename": "container_shulker_box_purple-cac5bfbdfbc6eed8f39a.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_purple-cac5bfbdfbc6eed8f39a.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxPurple",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_purple-cac5bfbdfbc6eed8f39a.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_purple-cac5bfbdfbc6eed8f39a.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_red-28070bf4e90b365833b4.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_red-28070bf4e90b365833b4.png",
    "filename": "container_shulker_box_red-28070bf4e90b365833b4.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_red-28070bf4e90b365833b4.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxRed",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_red-28070bf4e90b365833b4.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_red-28070bf4e90b365833b4.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_white-51aa425eacd86224255f.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_white-51aa425eacd86224255f.png",
    "filename": "container_shulker_box_white-51aa425eacd86224255f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_white-51aa425eacd86224255f.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxWhite",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_white-51aa425eacd86224255f.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_white-51aa425eacd86224255f.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_shulker_box_yellow-4128a0ddb26013de565f.png": {
    "textureUrl": "/hbui/assets/container_shulker_box_yellow-4128a0ddb26013de565f.png",
    "filename": "container_shulker_box_yellow-4128a0ddb26013de565f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_shulker_box_yellow-4128a0ddb26013de565f.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxYellow",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_shulker_box_yellow-4128a0ddb26013de565f.png",
        "borderImageSource": "url(/hbui/assets/container_shulker_box_yellow-4128a0ddb26013de565f.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/container_smoker-45b68fb0cb0fbc0fbe4b.png": {
    "textureUrl": "/hbui/assets/container_smoker-45b68fb0cb0fbc0fbe4b.png",
    "filename": "container_smoker-45b68fb0cb0fbc0fbe4b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_smoker-45b68fb0cb0fbc0fbe4b.png)",
      "borderImageSlice": "8 8 10 8 fill",
      "borderImageWidth": "1.6rem 1.6rem 2rem 1.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .smoker",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_smoker-45b68fb0cb0fbc0fbe4b.png",
        "borderImageSource": "url(/hbui/assets/container_smoker-45b68fb0cb0fbc0fbe4b.png)",
        "borderImageSlice": "8 8 10 8 fill",
        "borderImageWidth": "1.6rem 1.6rem 2rem 1.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.6rem",
        "borderRightWidth": "1.6rem",
        "borderBottomWidth": "2rem",
        "borderLeftWidth": "1.6rem"
      }
    ]
  },
  "/hbui/assets/container_workbench-c9bcbeb7c773a28071b5.png": {
    "textureUrl": "/hbui/assets/container_workbench-c9bcbeb7c773a28071b5.png",
    "filename": "container_workbench-c9bcbeb7c773a28071b5.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/container_workbench-c9bcbeb7c773a28071b5.png)",
      "borderImageSlice": "6 6 8 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .workbench",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/container_workbench-c9bcbeb7c773a28071b5.png",
        "borderImageSource": "url(/hbui/assets/container_workbench-c9bcbeb7c773a28071b5.png)",
        "borderImageSlice": "6 6 8 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.6rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.6rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/cursor_gamepad_brackets-b7955982c177fc5cd30e.png": {
    "textureUrl": "/hbui/assets/cursor_gamepad_brackets-b7955982c177fc5cd30e.png",
    "filename": "cursor_gamepad_brackets-b7955982c177fc5cd30e.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/cursor_gamepad_brackets-b7955982c177fc5cd30e.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--floatingFocusIndicator",
        "textureUrl": "/hbui/assets/cursor_gamepad_brackets-b7955982c177fc5cd30e.png",
        "borderImageSource": "url(/hbui/assets/cursor_gamepad_brackets-b7955982c177fc5cd30e.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/cursor_gamepad_brackets-dce3bdba6c6eed1ada2c.png": {
    "textureUrl": "/hbui/assets/cursor_gamepad_brackets-dce3bdba6c6eed1ada2c.png",
    "filename": "cursor_gamepad_brackets-dce3bdba6c6eed1ada2c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/cursor_gamepad_brackets-dce3bdba6c6eed1ada2c.png)",
      "borderImageSlice": "6 6 6 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.2rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--floatingFocusIndicator",
        "textureUrl": "/hbui/assets/cursor_gamepad_brackets-dce3bdba6c6eed1ada2c.png",
        "borderImageSource": "url(/hbui/assets/cursor_gamepad_brackets-dce3bdba6c6eed1ada2c.png)",
        "borderImageSlice": "6 6 6 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.2rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.2rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/cursor_gamepad_brackets_inverted-f685f29f5b559541fdd6.png": {
    "textureUrl": "/hbui/assets/cursor_gamepad_brackets_inverted-f685f29f5b559541fdd6.png",
    "filename": "cursor_gamepad_brackets_inverted-f685f29f5b559541fdd6.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/cursor_gamepad_brackets_inverted-f685f29f5b559541fdd6.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--floatingFocusIndicatorInverted",
        "textureUrl": "/hbui/assets/cursor_gamepad_brackets_inverted-f685f29f5b559541fdd6.png",
        "borderImageSource": "url(/hbui/assets/cursor_gamepad_brackets_inverted-f685f29f5b559541fdd6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-7c80abcb49930a828a00.png": {
    "textureUrl": "/hbui/assets/detailed-card-7c80abcb49930a828a00.png",
    "filename": "detailed-card-7c80abcb49930a828a00.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-7c80abcb49930a828a00.png)",
      "borderImageSlice": "0 1 2 1 fill",
      "borderImageWidth": "0 0.2rem 0.4rem 0.2rem",
      "borderImageOutset": "0 0.2rem 0.2rem 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCard",
        "textureUrl": "/hbui/assets/detailed-card-7c80abcb49930a828a00.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-7c80abcb49930a828a00.png)",
        "borderImageSlice": "0 1 2 1 fill",
        "borderImageWidth": "0 0.2rem 0.4rem 0.2rem",
        "borderImageOutset": "0 0.2rem 0.2rem 0",
        "borderTopWidth": "0",
        "borderRightWidth": "0",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0"
      }
    ]
  },
  "/hbui/assets/detailed-card-action_default-1eacdbf7075ae21526da.png": {
    "textureUrl": "/hbui/assets/detailed-card-action_default-1eacdbf7075ae21526da.png",
    "filename": "detailed-card-action_default-1eacdbf7075ae21526da.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-action_default-1eacdbf7075ae21526da.png)",
      "borderImageSlice": "1 2 2 1 fill",
      "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
      "borderImageOutset": "0 0.2rem 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardActionDefault",
        "textureUrl": "/hbui/assets/detailed-card-action_default-1eacdbf7075ae21526da.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-action_default-1eacdbf7075ae21526da.png)",
        "borderImageSlice": "1 2 2 1 fill",
        "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
        "borderImageOutset": "0 0.2rem 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-action_disabled-8dd883d650cd0ad144b2.png": {
    "textureUrl": "/hbui/assets/detailed-card-action_disabled-8dd883d650cd0ad144b2.png",
    "filename": "detailed-card-action_disabled-8dd883d650cd0ad144b2.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-action_disabled-8dd883d650cd0ad144b2.png)",
      "borderImageSlice": "1 2 0 1 fill",
      "borderImageWidth": "0.2rem 0.4rem 0 0.2rem",
      "borderImageOutset": "0 0.2rem 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardActionDisabled",
        "textureUrl": "/hbui/assets/detailed-card-action_disabled-8dd883d650cd0ad144b2.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-action_disabled-8dd883d650cd0ad144b2.png)",
        "borderImageSlice": "1 2 0 1 fill",
        "borderImageWidth": "0.2rem 0.4rem 0 0.2rem",
        "borderImageOutset": "0 0.2rem 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-action_disabled_focused-b335a2c0b3fbda554a86.png": {
    "textureUrl": "/hbui/assets/detailed-card-action_disabled_focused-b335a2c0b3fbda554a86.png",
    "filename": "detailed-card-action_disabled_focused-b335a2c0b3fbda554a86.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-action_disabled_focused-b335a2c0b3fbda554a86.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0.2rem 0.2rem 0.4rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardActionDisabledFocused",
        "textureUrl": "/hbui/assets/detailed-card-action_disabled_focused-b335a2c0b3fbda554a86.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-action_disabled_focused-b335a2c0b3fbda554a86.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0.2rem 0.2rem 0.4rem 0.2rem",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-action_focused-6b947cba4cdee937c3d4.png": {
    "textureUrl": "/hbui/assets/detailed-card-action_focused-6b947cba4cdee937c3d4.png",
    "filename": "detailed-card-action_focused-6b947cba4cdee937c3d4.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-action_focused-6b947cba4cdee937c3d4.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0.2rem 0.2rem 0.4rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardActionFocused",
        "textureUrl": "/hbui/assets/detailed-card-action_focused-6b947cba4cdee937c3d4.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-action_focused-6b947cba4cdee937c3d4.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0.2rem 0.2rem 0.4rem 0.2rem",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-action_hovered-987e725848caeabcf02e.png": {
    "textureUrl": "/hbui/assets/detailed-card-action_hovered-987e725848caeabcf02e.png",
    "filename": "detailed-card-action_hovered-987e725848caeabcf02e.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-action_hovered-987e725848caeabcf02e.png)",
      "borderImageSlice": "1 2 2 1 fill",
      "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
      "borderImageOutset": "0 0.2rem 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardActionHovered",
        "textureUrl": "/hbui/assets/detailed-card-action_hovered-987e725848caeabcf02e.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-action_hovered-987e725848caeabcf02e.png)",
        "borderImageSlice": "1 2 2 1 fill",
        "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
        "borderImageOutset": "0 0.2rem 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-action_pressed-375eebb4a4eea54b415f.png": {
    "textureUrl": "/hbui/assets/detailed-card-action_pressed-375eebb4a4eea54b415f.png",
    "filename": "detailed-card-action_pressed-375eebb4a4eea54b415f.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-action_pressed-375eebb4a4eea54b415f.png)",
      "borderImageSlice": "3 2 0 1 fill",
      "borderImageWidth": "0.6rem 0.4rem 0 0.2rem",
      "borderImageOutset": "0 0.2rem 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardActionPressed",
        "textureUrl": "/hbui/assets/detailed-card-action_pressed-375eebb4a4eea54b415f.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-action_pressed-375eebb4a4eea54b415f.png)",
        "borderImageSlice": "3 2 0 1 fill",
        "borderImageWidth": "0.6rem 0.4rem 0 0.2rem",
        "borderImageOutset": "0 0.2rem 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-action_pressed_focused-a905f0b3cc3538b55f2d.png": {
    "textureUrl": "/hbui/assets/detailed-card-action_pressed_focused-a905f0b3cc3538b55f2d.png",
    "filename": "detailed-card-action_pressed_focused-a905f0b3cc3538b55f2d.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-action_pressed_focused-a905f0b3cc3538b55f2d.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0.2rem 0.4rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardActionPressedFocused",
        "textureUrl": "/hbui/assets/detailed-card-action_pressed_focused-a905f0b3cc3538b55f2d.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-action_pressed_focused-a905f0b3cc3538b55f2d.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0.2rem 0.4rem 0.2rem",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-additional-action_default-bb25448c4bff7d9e0fd5.png": {
    "textureUrl": "/hbui/assets/detailed-card-additional-action_default-bb25448c4bff7d9e0fd5.png",
    "filename": "detailed-card-additional-action_default-bb25448c4bff7d9e0fd5.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_default-bb25448c4bff7d9e0fd5.png)",
      "borderImageSlice": "1 2 2 1 fill",
      "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
      "borderImageOutset": "0 0.2rem 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardAdditionalActionDefault",
        "textureUrl": "/hbui/assets/detailed-card-additional-action_default-bb25448c4bff7d9e0fd5.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_default-bb25448c4bff7d9e0fd5.png)",
        "borderImageSlice": "1 2 2 1 fill",
        "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
        "borderImageOutset": "0 0.2rem 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-additional-action_focused-b079a1825eb256e61c44.png": {
    "textureUrl": "/hbui/assets/detailed-card-additional-action_focused-b079a1825eb256e61c44.png",
    "filename": "detailed-card-additional-action_focused-b079a1825eb256e61c44.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_focused-b079a1825eb256e61c44.png)",
      "borderImageSlice": "3 2 4 2 fill",
      "borderImageWidth": "0.6rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0.4rem 0.2rem 0.4rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardAdditionalActionFocused",
        "textureUrl": "/hbui/assets/detailed-card-additional-action_focused-b079a1825eb256e61c44.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_focused-b079a1825eb256e61c44.png)",
        "borderImageSlice": "3 2 4 2 fill",
        "borderImageWidth": "0.6rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0.4rem 0.2rem 0.4rem 0.2rem",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-additional-action_hovered-c2eacb29e052db2f0cc0.png": {
    "textureUrl": "/hbui/assets/detailed-card-additional-action_hovered-c2eacb29e052db2f0cc0.png",
    "filename": "detailed-card-additional-action_hovered-c2eacb29e052db2f0cc0.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_hovered-c2eacb29e052db2f0cc0.png)",
      "borderImageSlice": "1 2 2 1 fill",
      "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
      "borderImageOutset": "0 0.2rem 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardAdditionalActionHovered",
        "textureUrl": "/hbui/assets/detailed-card-additional-action_hovered-c2eacb29e052db2f0cc0.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_hovered-c2eacb29e052db2f0cc0.png)",
        "borderImageSlice": "1 2 2 1 fill",
        "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
        "borderImageOutset": "0 0.2rem 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-additional-action_pressed-cc4a706dcab1406fe9dc.png": {
    "textureUrl": "/hbui/assets/detailed-card-additional-action_pressed-cc4a706dcab1406fe9dc.png",
    "filename": "detailed-card-additional-action_pressed-cc4a706dcab1406fe9dc.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_pressed-cc4a706dcab1406fe9dc.png)",
      "borderImageSlice": "3 2 0 1 fill",
      "borderImageWidth": "0.6rem 0.4rem 0 0.2rem",
      "borderImageOutset": "0 0.2rem 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardAdditionalActionPressed",
        "textureUrl": "/hbui/assets/detailed-card-additional-action_pressed-cc4a706dcab1406fe9dc.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_pressed-cc4a706dcab1406fe9dc.png)",
        "borderImageSlice": "3 2 0 1 fill",
        "borderImageWidth": "0.6rem 0.4rem 0 0.2rem",
        "borderImageOutset": "0 0.2rem 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/detailed-card-additional-action_pressed_focused-df9f9b879e5ce495073d.png": {
    "textureUrl": "/hbui/assets/detailed-card-additional-action_pressed_focused-df9f9b879e5ce495073d.png",
    "filename": "detailed-card-additional-action_pressed_focused-df9f9b879e5ce495073d.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_pressed_focused-df9f9b879e5ce495073d.png)",
      "borderImageSlice": "3 2 2 2 fill",
      "borderImageWidth": "0.6rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0.2rem 0.2rem 0.4rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--detailedCardAdditionalActionPressedFocused",
        "textureUrl": "/hbui/assets/detailed-card-additional-action_pressed_focused-df9f9b879e5ce495073d.png",
        "borderImageSource": "url(/hbui/assets/detailed-card-additional-action_pressed_focused-df9f9b879e5ce495073d.png)",
        "borderImageSlice": "3 2 2 2 fill",
        "borderImageWidth": "0.6rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0.2rem 0.2rem 0.4rem 0.2rem",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png": {
    "textureUrl": "/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png",
    "filename": "filterBar_action_default-d47c1536b27a56dc8182.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png)",
      "borderImageSlice": "1 2 1 2 fill",
      "borderImageWidth": "0.2rem 0.4rem 0.2rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--filterBarActionDefault",
        "textureUrl": "/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png",
        "borderImageSource": "url(/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png)",
        "borderImageSlice": "1 2 1 2 fill",
        "borderImageWidth": "0.2rem 0.4rem 0.2rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.4rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--filterBarBaseDefault",
        "textureUrl": "/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png",
        "borderImageSource": "url(/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png)",
        "borderImageSlice": "1 2 2 1 fill",
        "borderImageWidth": "0.2rem 0.4rem 0.4rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/fuel_slot_flame_bg_blast_furnace-e5e0e22aeb0822d143b8.png": {
    "textureUrl": "/hbui/assets/fuel_slot_flame_bg_blast_furnace-e5e0e22aeb0822d143b8.png",
    "filename": "fuel_slot_flame_bg_blast_furnace-e5e0e22aeb0822d143b8.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/fuel_slot_flame_bg_blast_furnace-e5e0e22aeb0822d143b8.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blastFurnace",
        "tokenPrefix": "--progressLinearBackground",
        "textureUrl": "/hbui/assets/fuel_slot_flame_bg_blast_furnace-e5e0e22aeb0822d143b8.png",
        "borderImageSource": "url(/hbui/assets/fuel_slot_flame_bg_blast_furnace-e5e0e22aeb0822d143b8.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/fuel_slot_flame_bg_furnace-ec1792022067c1ab7e0c.png": {
    "textureUrl": "/hbui/assets/fuel_slot_flame_bg_furnace-ec1792022067c1ab7e0c.png",
    "filename": "fuel_slot_flame_bg_furnace-ec1792022067c1ab7e0c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/fuel_slot_flame_bg_furnace-ec1792022067c1ab7e0c.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .furnace",
        "tokenPrefix": "--progressLinearBackground",
        "textureUrl": "/hbui/assets/fuel_slot_flame_bg_furnace-ec1792022067c1ab7e0c.png",
        "borderImageSource": "url(/hbui/assets/fuel_slot_flame_bg_furnace-ec1792022067c1ab7e0c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/fuel_slot_flame_bg_smoker-ec1792022067c1ab7e0c.png": {
    "textureUrl": "/hbui/assets/fuel_slot_flame_bg_smoker-ec1792022067c1ab7e0c.png",
    "filename": "fuel_slot_flame_bg_smoker-ec1792022067c1ab7e0c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/fuel_slot_flame_bg_smoker-ec1792022067c1ab7e0c.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .smoker",
        "tokenPrefix": "--progressLinearBackground",
        "textureUrl": "/hbui/assets/fuel_slot_flame_bg_smoker-ec1792022067c1ab7e0c.png",
        "borderImageSource": "url(/hbui/assets/fuel_slot_flame_bg_smoker-ec1792022067c1ab7e0c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/fuel_slot_flame_fill_blast_furnace-74da4661ec5665539dbf.png": {
    "textureUrl": "/hbui/assets/fuel_slot_flame_fill_blast_furnace-74da4661ec5665539dbf.png",
    "filename": "fuel_slot_flame_fill_blast_furnace-74da4661ec5665539dbf.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/fuel_slot_flame_fill_blast_furnace-74da4661ec5665539dbf.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blastFurnace",
        "tokenPrefix": "--progressLinearFill",
        "textureUrl": "/hbui/assets/fuel_slot_flame_fill_blast_furnace-74da4661ec5665539dbf.png",
        "borderImageSource": "url(/hbui/assets/fuel_slot_flame_fill_blast_furnace-74da4661ec5665539dbf.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/fuel_slot_flame_fill_furnace-74da4661ec5665539dbf.png": {
    "textureUrl": "/hbui/assets/fuel_slot_flame_fill_furnace-74da4661ec5665539dbf.png",
    "filename": "fuel_slot_flame_fill_furnace-74da4661ec5665539dbf.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/fuel_slot_flame_fill_furnace-74da4661ec5665539dbf.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .furnace",
        "tokenPrefix": "--progressLinearFill",
        "textureUrl": "/hbui/assets/fuel_slot_flame_fill_furnace-74da4661ec5665539dbf.png",
        "borderImageSource": "url(/hbui/assets/fuel_slot_flame_fill_furnace-74da4661ec5665539dbf.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/fuel_slot_flame_fill_smoker-74da4661ec5665539dbf.png": {
    "textureUrl": "/hbui/assets/fuel_slot_flame_fill_smoker-74da4661ec5665539dbf.png",
    "filename": "fuel_slot_flame_fill_smoker-74da4661ec5665539dbf.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/fuel_slot_flame_fill_smoker-74da4661ec5665539dbf.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .smoker",
        "tokenPrefix": "--progressLinearFill",
        "textureUrl": "/hbui/assets/fuel_slot_flame_fill_smoker-74da4661ec5665539dbf.png",
        "borderImageSource": "url(/hbui/assets/fuel_slot_flame_fill_smoker-74da4661ec5665539dbf.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png": {
    "textureUrl": "/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png",
    "filename": "hardcore-mode-border-21960a28069b65307dcd.png",
    "layers": [
      "direct-css"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png)",
      "borderImageSlice": "3 6 3 6",
      "borderImageWidth": "0.6rem 1.2rem 0.6rem 1.2rem"
    },
    "usages": [
      {
        "layer": "direct-css",
        "selector": ".b3f9bdd72a8542a94141",
        "tokenPrefix": "editor-menu-f4756edf749f353376ea.css",
        "textureUrl": "/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png",
        "borderImageSource": "url(/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png)",
        "borderImageSlice": "3 6 3 6",
        "borderImageWidth": "0.6rem 1.2rem 0.6rem 1.2rem"
      },
      {
        "layer": "direct-css",
        "selector": ".b3f9bdd72a8542a94141",
        "tokenPrefix": "index-9694a7298a901e20d2f8.css",
        "textureUrl": "/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png",
        "borderImageSource": "url(/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png)",
        "borderImageSlice": "3 6 3 6",
        "borderImageWidth": "0.6rem 1.2rem 0.6rem 1.2rem"
      }
    ]
  },
  "/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png": {
    "textureUrl": "/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png",
    "filename": "hardcore-mode-border-dead-841b901517f46b8adae8.png",
    "layers": [
      "direct-css"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png)"
    },
    "usages": [
      {
        "layer": "direct-css",
        "selector": ".a7dcd02180d031bd69af",
        "tokenPrefix": "editor-menu-f4756edf749f353376ea.css",
        "textureUrl": "/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png",
        "borderImageSource": "url(/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png)"
      },
      {
        "layer": "direct-css",
        "selector": ".a7dcd02180d031bd69af",
        "tokenPrefix": "index-9694a7298a901e20d2f8.css",
        "textureUrl": "/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png",
        "borderImageSource": "url(/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png)"
      }
    ]
  },
  "/hbui/assets/image-tab-pane-border-inactive-c915165513535c92a784.png": {
    "textureUrl": "/hbui/assets/image-tab-pane-border-inactive-c915165513535c92a784.png",
    "filename": "image-tab-pane-border-inactive-c915165513535c92a784.png",
    "layers": [
      "direct-css"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/image-tab-pane-border-inactive-c915165513535c92a784.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "1 1 1 1",
      "borderImageOutset": "0"
    },
    "usages": [
      {
        "layer": "direct-css",
        "selector": ".ded5da8f9876ee13404d",
        "tokenPrefix": "index-9694a7298a901e20d2f8.css",
        "textureUrl": "/hbui/assets/image-tab-pane-border-inactive-c915165513535c92a784.png",
        "borderImageSource": "url(/hbui/assets/image-tab-pane-border-inactive-c915165513535c92a784.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "1 1 1 1",
        "borderImageOutset": "0"
      }
    ]
  },
  "/hbui/assets/image-tab-pane-card-content-border-2dfe6d3a5c871a55f30b.png": {
    "textureUrl": "/hbui/assets/image-tab-pane-card-content-border-2dfe6d3a5c871a55f30b.png",
    "filename": "image-tab-pane-card-content-border-2dfe6d3a5c871a55f30b.png",
    "layers": [
      "direct-css"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/image-tab-pane-card-content-border-2dfe6d3a5c871a55f30b.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0 1 1 1",
      "borderImageOutset": "0"
    },
    "usages": [
      {
        "layer": "direct-css",
        "selector": ".e71d22be19128614ec65",
        "tokenPrefix": "index-9694a7298a901e20d2f8.css",
        "textureUrl": "/hbui/assets/image-tab-pane-card-content-border-2dfe6d3a5c871a55f30b.png",
        "borderImageSource": "url(/hbui/assets/image-tab-pane-card-content-border-2dfe6d3a5c871a55f30b.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0 1 1 1",
        "borderImageOutset": "0"
      }
    ]
  },
  "/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png": {
    "textureUrl": "/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png",
    "filename": "item_slot_anvil-90af7f6c368b15135c5e.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .anvil,.gameplay .anvilUndamaged",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png",
        "borderImageSource": "url(/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .anvilSlightlyDamaged",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png",
        "borderImageSource": "url(/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png": {
    "textureUrl": "/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png",
    "filename": "item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .anvil,.gameplay .anvilUndamaged",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png",
        "borderImageSource": "url(/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .anvilSlightlyDamaged",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png",
        "borderImageSource": "url(/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_barrel-d81eda0bb1f7bd558824.png": {
    "textureUrl": "/hbui/assets/item_slot_barrel-d81eda0bb1f7bd558824.png",
    "filename": "item_slot_barrel-d81eda0bb1f7bd558824.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_barrel-d81eda0bb1f7bd558824.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .barrel",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_barrel-d81eda0bb1f7bd558824.png",
        "borderImageSource": "url(/hbui/assets/item_slot_barrel-d81eda0bb1f7bd558824.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_barrel_hover-ed9ddb918510b2ae4d90.png": {
    "textureUrl": "/hbui/assets/item_slot_barrel_hover-ed9ddb918510b2ae4d90.png",
    "filename": "item_slot_barrel_hover-ed9ddb918510b2ae4d90.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_barrel_hover-ed9ddb918510b2ae4d90.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .barrel",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_barrel_hover-ed9ddb918510b2ae4d90.png",
        "borderImageSource": "url(/hbui/assets/item_slot_barrel_hover-ed9ddb918510b2ae4d90.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_blast_furnace-f017fd21e71d05195046.png": {
    "textureUrl": "/hbui/assets/item_slot_blast_furnace-f017fd21e71d05195046.png",
    "filename": "item_slot_blast_furnace-f017fd21e71d05195046.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_blast_furnace-f017fd21e71d05195046.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blastFurnace",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_blast_furnace-f017fd21e71d05195046.png",
        "borderImageSource": "url(/hbui/assets/item_slot_blast_furnace-f017fd21e71d05195046.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_blast_furnace_hover-18d1a2c9f7142ba04f6c.png": {
    "textureUrl": "/hbui/assets/item_slot_blast_furnace_hover-18d1a2c9f7142ba04f6c.png",
    "filename": "item_slot_blast_furnace_hover-18d1a2c9f7142ba04f6c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_blast_furnace_hover-18d1a2c9f7142ba04f6c.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blastFurnace",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_blast_furnace_hover-18d1a2c9f7142ba04f6c.png",
        "borderImageSource": "url(/hbui/assets/item_slot_blast_furnace_hover-18d1a2c9f7142ba04f6c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_chest-9941a01875b258f54b14.png": {
    "textureUrl": "/hbui/assets/item_slot_chest-9941a01875b258f54b14.png",
    "filename": "item_slot_chest-9941a01875b258f54b14.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_chest-9941a01875b258f54b14.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .chest,.gameplay .trappedChest",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_chest-9941a01875b258f54b14.png",
        "borderImageSource": "url(/hbui/assets/item_slot_chest-9941a01875b258f54b14.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_chest_hover-33b79eb11b32fe6ba122.png": {
    "textureUrl": "/hbui/assets/item_slot_chest_hover-33b79eb11b32fe6ba122.png",
    "filename": "item_slot_chest_hover-33b79eb11b32fe6ba122.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_chest_hover-33b79eb11b32fe6ba122.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .chest,.gameplay .trappedChest",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_chest_hover-33b79eb11b32fe6ba122.png",
        "borderImageSource": "url(/hbui/assets/item_slot_chest_hover-33b79eb11b32fe6ba122.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_copper_chest_exposed-cd993d88b22ddc2a64e7.png": {
    "textureUrl": "/hbui/assets/item_slot_copper_chest_exposed-cd993d88b22ddc2a64e7.png",
    "filename": "item_slot_copper_chest_exposed-cd993d88b22ddc2a64e7.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_exposed-cd993d88b22ddc2a64e7.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestExposed",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_copper_chest_exposed-cd993d88b22ddc2a64e7.png",
        "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_exposed-cd993d88b22ddc2a64e7.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_copper_chest_exposed_hover-b1faf48dfa0888770410.png": {
    "textureUrl": "/hbui/assets/item_slot_copper_chest_exposed_hover-b1faf48dfa0888770410.png",
    "filename": "item_slot_copper_chest_exposed_hover-b1faf48dfa0888770410.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_exposed_hover-b1faf48dfa0888770410.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestExposed",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_copper_chest_exposed_hover-b1faf48dfa0888770410.png",
        "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_exposed_hover-b1faf48dfa0888770410.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_copper_chest_normal-81358b722779770a5292.png": {
    "textureUrl": "/hbui/assets/item_slot_copper_chest_normal-81358b722779770a5292.png",
    "filename": "item_slot_copper_chest_normal-81358b722779770a5292.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_normal-81358b722779770a5292.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChest",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_copper_chest_normal-81358b722779770a5292.png",
        "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_normal-81358b722779770a5292.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_copper_chest_normal_hover-2ffdf898d7b8c8bb26e2.png": {
    "textureUrl": "/hbui/assets/item_slot_copper_chest_normal_hover-2ffdf898d7b8c8bb26e2.png",
    "filename": "item_slot_copper_chest_normal_hover-2ffdf898d7b8c8bb26e2.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_normal_hover-2ffdf898d7b8c8bb26e2.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChest",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_copper_chest_normal_hover-2ffdf898d7b8c8bb26e2.png",
        "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_normal_hover-2ffdf898d7b8c8bb26e2.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_copper_chest_oxidized-29dd081b0bbbcc70f96f.png": {
    "textureUrl": "/hbui/assets/item_slot_copper_chest_oxidized-29dd081b0bbbcc70f96f.png",
    "filename": "item_slot_copper_chest_oxidized-29dd081b0bbbcc70f96f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_oxidized-29dd081b0bbbcc70f96f.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestOxidized",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_copper_chest_oxidized-29dd081b0bbbcc70f96f.png",
        "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_oxidized-29dd081b0bbbcc70f96f.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_copper_chest_oxidized_hover-87b8b11c65d6b68efdeb.png": {
    "textureUrl": "/hbui/assets/item_slot_copper_chest_oxidized_hover-87b8b11c65d6b68efdeb.png",
    "filename": "item_slot_copper_chest_oxidized_hover-87b8b11c65d6b68efdeb.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_oxidized_hover-87b8b11c65d6b68efdeb.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestOxidized",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_copper_chest_oxidized_hover-87b8b11c65d6b68efdeb.png",
        "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_oxidized_hover-87b8b11c65d6b68efdeb.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_copper_chest_weathered-b98c1e313d1e1fd0110a.png": {
    "textureUrl": "/hbui/assets/item_slot_copper_chest_weathered-b98c1e313d1e1fd0110a.png",
    "filename": "item_slot_copper_chest_weathered-b98c1e313d1e1fd0110a.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_weathered-b98c1e313d1e1fd0110a.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestWeathered",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_copper_chest_weathered-b98c1e313d1e1fd0110a.png",
        "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_weathered-b98c1e313d1e1fd0110a.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_copper_chest_weathered_hover-a766c0373595dc96990d.png": {
    "textureUrl": "/hbui/assets/item_slot_copper_chest_weathered_hover-a766c0373595dc96990d.png",
    "filename": "item_slot_copper_chest_weathered_hover-a766c0373595dc96990d.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_weathered_hover-a766c0373595dc96990d.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestWeathered",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_copper_chest_weathered_hover-a766c0373595dc96990d.png",
        "borderImageSource": "url(/hbui/assets/item_slot_copper_chest_weathered_hover-a766c0373595dc96990d.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_dark-15c3d8e4fec0bbeb2da3.png": {
    "textureUrl": "/hbui/assets/item_slot_dark-15c3d8e4fec0bbeb2da3.png",
    "filename": "item_slot_dark-15c3d8e4fec0bbeb2da3.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_dark-15c3d8e4fec0bbeb2da3.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .dark",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_dark-15c3d8e4fec0bbeb2da3.png",
        "borderImageSource": "url(/hbui/assets/item_slot_dark-15c3d8e4fec0bbeb2da3.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_dark_hover-96eba204fac22cd3db7e.png": {
    "textureUrl": "/hbui/assets/item_slot_dark_hover-96eba204fac22cd3db7e.png",
    "filename": "item_slot_dark_hover-96eba204fac22cd3db7e.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_dark_hover-96eba204fac22cd3db7e.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .dark",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_dark_hover-96eba204fac22cd3db7e.png",
        "borderImageSource": "url(/hbui/assets/item_slot_dark_hover-96eba204fac22cd3db7e.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_default-c1ef92b1c6cb1747d3ef.png": {
    "textureUrl": "/hbui/assets/item_slot_default-c1ef92b1c6cb1747d3ef.png",
    "filename": "item_slot_default-c1ef92b1c6cb1747d3ef.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_default-c1ef92b1c6cb1747d3ef.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_default-c1ef92b1c6cb1747d3ef.png",
        "borderImageSource": "url(/hbui/assets/item_slot_default-c1ef92b1c6cb1747d3ef.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_default_disabled-87997ea64bb332390bed.png": {
    "textureUrl": "/hbui/assets/item_slot_default_disabled-87997ea64bb332390bed.png",
    "filename": "item_slot_default_disabled-87997ea64bb332390bed.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_default_disabled-87997ea64bb332390bed.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemDisabledDefault",
        "textureUrl": "/hbui/assets/item_slot_default_disabled-87997ea64bb332390bed.png",
        "borderImageSource": "url(/hbui/assets/item_slot_default_disabled-87997ea64bb332390bed.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_default_disabled_hover-e5be50ea8dd3345ffbce.png": {
    "textureUrl": "/hbui/assets/item_slot_default_disabled_hover-e5be50ea8dd3345ffbce.png",
    "filename": "item_slot_default_disabled_hover-e5be50ea8dd3345ffbce.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_default_disabled_hover-e5be50ea8dd3345ffbce.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemDisabledHighlight",
        "textureUrl": "/hbui/assets/item_slot_default_disabled_hover-e5be50ea8dd3345ffbce.png",
        "borderImageSource": "url(/hbui/assets/item_slot_default_disabled_hover-e5be50ea8dd3345ffbce.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_default_hover-4af3ad4746cae5e1da9a.png": {
    "textureUrl": "/hbui/assets/item_slot_default_hover-4af3ad4746cae5e1da9a.png",
    "filename": "item_slot_default_hover-4af3ad4746cae5e1da9a.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_default_hover-4af3ad4746cae5e1da9a.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_default_hover-4af3ad4746cae5e1da9a.png",
        "borderImageSource": "url(/hbui/assets/item_slot_default_hover-4af3ad4746cae5e1da9a.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_ender_chest-62caea0d873f88f1e9ba.png": {
    "textureUrl": "/hbui/assets/item_slot_ender_chest-62caea0d873f88f1e9ba.png",
    "filename": "item_slot_ender_chest-62caea0d873f88f1e9ba.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_ender_chest-62caea0d873f88f1e9ba.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .enderChest",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_ender_chest-62caea0d873f88f1e9ba.png",
        "borderImageSource": "url(/hbui/assets/item_slot_ender_chest-62caea0d873f88f1e9ba.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_ender_chest_hover-206db71c1c9cb4b0fa07.png": {
    "textureUrl": "/hbui/assets/item_slot_ender_chest_hover-206db71c1c9cb4b0fa07.png",
    "filename": "item_slot_ender_chest_hover-206db71c1c9cb4b0fa07.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_ender_chest_hover-206db71c1c9cb4b0fa07.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .enderChest",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_ender_chest_hover-206db71c1c9cb4b0fa07.png",
        "borderImageSource": "url(/hbui/assets/item_slot_ender_chest_hover-206db71c1c9cb4b0fa07.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_furnace-f209fa5a1ed948749170.png": {
    "textureUrl": "/hbui/assets/item_slot_furnace-f209fa5a1ed948749170.png",
    "filename": "item_slot_furnace-f209fa5a1ed948749170.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_furnace-f209fa5a1ed948749170.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .furnace",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_furnace-f209fa5a1ed948749170.png",
        "borderImageSource": "url(/hbui/assets/item_slot_furnace-f209fa5a1ed948749170.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_furnace_hover-9b1610a0c9dd96300088.png": {
    "textureUrl": "/hbui/assets/item_slot_furnace_hover-9b1610a0c9dd96300088.png",
    "filename": "item_slot_furnace_hover-9b1610a0c9dd96300088.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_furnace_hover-9b1610a0c9dd96300088.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .furnace",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_furnace_hover-9b1610a0c9dd96300088.png",
        "borderImageSource": "url(/hbui/assets/item_slot_furnace_hover-9b1610a0c9dd96300088.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_hotbar_active-77c7fcc1362a9c853aef.png": {
    "textureUrl": "/hbui/assets/item_slot_hotbar_active-77c7fcc1362a9c853aef.png",
    "filename": "item_slot_hotbar_active-77c7fcc1362a9c853aef.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_hotbar_active-77c7fcc1362a9c853aef.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemHotbarActive",
        "textureUrl": "/hbui/assets/item_slot_hotbar_active-77c7fcc1362a9c853aef.png",
        "borderImageSource": "url(/hbui/assets/item_slot_hotbar_active-77c7fcc1362a9c853aef.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/item_slot_hotbar_default-3f90d01cd31b9f06a5c5.png": {
    "textureUrl": "/hbui/assets/item_slot_hotbar_default-3f90d01cd31b9f06a5c5.png",
    "filename": "item_slot_hotbar_default-3f90d01cd31b9f06a5c5.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_hotbar_default-3f90d01cd31b9f06a5c5.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemHotbar",
        "textureUrl": "/hbui/assets/item_slot_hotbar_default-3f90d01cd31b9f06a5c5.png",
        "borderImageSource": "url(/hbui/assets/item_slot_hotbar_default-3f90d01cd31b9f06a5c5.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_black-554c06a5009bf5ceaa5e.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_black-554c06a5009bf5ceaa5e.png",
    "filename": "item_slot_shulker_box_black-554c06a5009bf5ceaa5e.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_black-554c06a5009bf5ceaa5e.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBlack",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_black-554c06a5009bf5ceaa5e.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_black-554c06a5009bf5ceaa5e.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_black_hover-3abaf88950a6bed0dfc3.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_black_hover-3abaf88950a6bed0dfc3.png",
    "filename": "item_slot_shulker_box_black_hover-3abaf88950a6bed0dfc3.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_black_hover-3abaf88950a6bed0dfc3.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBlack",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_black_hover-3abaf88950a6bed0dfc3.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_black_hover-3abaf88950a6bed0dfc3.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_blue-ba1fc72ade0b49d0aa42.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_blue-ba1fc72ade0b49d0aa42.png",
    "filename": "item_slot_shulker_box_blue-ba1fc72ade0b49d0aa42.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_blue-ba1fc72ade0b49d0aa42.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBlue",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_blue-ba1fc72ade0b49d0aa42.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_blue-ba1fc72ade0b49d0aa42.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_blue_hover-dd2950ebf6715556fe9b.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_blue_hover-dd2950ebf6715556fe9b.png",
    "filename": "item_slot_shulker_box_blue_hover-dd2950ebf6715556fe9b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_blue_hover-dd2950ebf6715556fe9b.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBlue",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_blue_hover-dd2950ebf6715556fe9b.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_blue_hover-dd2950ebf6715556fe9b.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_brown-eb7b919b1fe28a583f35.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_brown-eb7b919b1fe28a583f35.png",
    "filename": "item_slot_shulker_box_brown-eb7b919b1fe28a583f35.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_brown-eb7b919b1fe28a583f35.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBrown",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_brown-eb7b919b1fe28a583f35.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_brown-eb7b919b1fe28a583f35.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_brown_hover-8e6e5f431a034047c328.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_brown_hover-8e6e5f431a034047c328.png",
    "filename": "item_slot_shulker_box_brown_hover-8e6e5f431a034047c328.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_brown_hover-8e6e5f431a034047c328.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBrown",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_brown_hover-8e6e5f431a034047c328.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_brown_hover-8e6e5f431a034047c328.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_cyan-f16db967db17f7ffac04.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_cyan-f16db967db17f7ffac04.png",
    "filename": "item_slot_shulker_box_cyan-f16db967db17f7ffac04.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_cyan-f16db967db17f7ffac04.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxCyan",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_cyan-f16db967db17f7ffac04.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_cyan-f16db967db17f7ffac04.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_cyan_hover-f88b461bdd594a303616.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_cyan_hover-f88b461bdd594a303616.png",
    "filename": "item_slot_shulker_box_cyan_hover-f88b461bdd594a303616.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_cyan_hover-f88b461bdd594a303616.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxCyan",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_cyan_hover-f88b461bdd594a303616.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_cyan_hover-f88b461bdd594a303616.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_default-a881f88d8a93bc1e3254.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_default-a881f88d8a93bc1e3254.png",
    "filename": "item_slot_shulker_box_default-a881f88d8a93bc1e3254.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_default-a881f88d8a93bc1e3254.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBox",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_default-a881f88d8a93bc1e3254.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_default-a881f88d8a93bc1e3254.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_default_hover-f7f3bb89c17d2f52cc9c.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_default_hover-f7f3bb89c17d2f52cc9c.png",
    "filename": "item_slot_shulker_box_default_hover-f7f3bb89c17d2f52cc9c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_default_hover-f7f3bb89c17d2f52cc9c.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBox",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_default_hover-f7f3bb89c17d2f52cc9c.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_default_hover-f7f3bb89c17d2f52cc9c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_gray-da0d7996ae57fd8a3cd6.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_gray-da0d7996ae57fd8a3cd6.png",
    "filename": "item_slot_shulker_box_gray-da0d7996ae57fd8a3cd6.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_gray-da0d7996ae57fd8a3cd6.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxGray",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_gray-da0d7996ae57fd8a3cd6.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_gray-da0d7996ae57fd8a3cd6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_gray_hover-cd26729dc05399029086.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_gray_hover-cd26729dc05399029086.png",
    "filename": "item_slot_shulker_box_gray_hover-cd26729dc05399029086.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_gray_hover-cd26729dc05399029086.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxGray",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_gray_hover-cd26729dc05399029086.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_gray_hover-cd26729dc05399029086.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_green-5967226f955ebc8c8df3.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_green-5967226f955ebc8c8df3.png",
    "filename": "item_slot_shulker_box_green-5967226f955ebc8c8df3.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_green-5967226f955ebc8c8df3.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxGreen",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_green-5967226f955ebc8c8df3.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_green-5967226f955ebc8c8df3.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_green_hover-6ecdaa4827fa0b9e903f.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_green_hover-6ecdaa4827fa0b9e903f.png",
    "filename": "item_slot_shulker_box_green_hover-6ecdaa4827fa0b9e903f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_green_hover-6ecdaa4827fa0b9e903f.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxGreen",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_green_hover-6ecdaa4827fa0b9e903f.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_green_hover-6ecdaa4827fa0b9e903f.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_light_blue-cd954d3b913a12be170f.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_light_blue-cd954d3b913a12be170f.png",
    "filename": "item_slot_shulker_box_light_blue-cd954d3b913a12be170f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_blue-cd954d3b913a12be170f.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLightBlue",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_light_blue-cd954d3b913a12be170f.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_blue-cd954d3b913a12be170f.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_light_blue_hover-15b7e563551265d5f8e9.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_light_blue_hover-15b7e563551265d5f8e9.png",
    "filename": "item_slot_shulker_box_light_blue_hover-15b7e563551265d5f8e9.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_blue_hover-15b7e563551265d5f8e9.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLightBlue",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_light_blue_hover-15b7e563551265d5f8e9.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_blue_hover-15b7e563551265d5f8e9.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_light_gray-d9ff5cc8335c492b068b.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_light_gray-d9ff5cc8335c492b068b.png",
    "filename": "item_slot_shulker_box_light_gray-d9ff5cc8335c492b068b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_gray-d9ff5cc8335c492b068b.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLightGray",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_light_gray-d9ff5cc8335c492b068b.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_gray-d9ff5cc8335c492b068b.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_light_gray_hover-c01d795a69691c580c46.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_light_gray_hover-c01d795a69691c580c46.png",
    "filename": "item_slot_shulker_box_light_gray_hover-c01d795a69691c580c46.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_gray_hover-c01d795a69691c580c46.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLightGray",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_light_gray_hover-c01d795a69691c580c46.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_light_gray_hover-c01d795a69691c580c46.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_lime-b7603a78151cb71e0154.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_lime-b7603a78151cb71e0154.png",
    "filename": "item_slot_shulker_box_lime-b7603a78151cb71e0154.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_lime-b7603a78151cb71e0154.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLime",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_lime-b7603a78151cb71e0154.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_lime-b7603a78151cb71e0154.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_lime_hover-2544c52fe7b126bfe8aa.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_lime_hover-2544c52fe7b126bfe8aa.png",
    "filename": "item_slot_shulker_box_lime_hover-2544c52fe7b126bfe8aa.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_lime_hover-2544c52fe7b126bfe8aa.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLime",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_lime_hover-2544c52fe7b126bfe8aa.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_lime_hover-2544c52fe7b126bfe8aa.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_magenta-844ee40fc92222565900.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_magenta-844ee40fc92222565900.png",
    "filename": "item_slot_shulker_box_magenta-844ee40fc92222565900.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_magenta-844ee40fc92222565900.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxMagenta",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_magenta-844ee40fc92222565900.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_magenta-844ee40fc92222565900.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_magenta_hover-c9aeac7790e68e8c23a2.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_magenta_hover-c9aeac7790e68e8c23a2.png",
    "filename": "item_slot_shulker_box_magenta_hover-c9aeac7790e68e8c23a2.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_magenta_hover-c9aeac7790e68e8c23a2.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxMagenta",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_magenta_hover-c9aeac7790e68e8c23a2.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_magenta_hover-c9aeac7790e68e8c23a2.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_orange-a386a9ee3a14425b184c.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_orange-a386a9ee3a14425b184c.png",
    "filename": "item_slot_shulker_box_orange-a386a9ee3a14425b184c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_orange-a386a9ee3a14425b184c.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxOrange",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_orange-a386a9ee3a14425b184c.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_orange-a386a9ee3a14425b184c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_orange_hover-23fb1458d7b0f83da9c7.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_orange_hover-23fb1458d7b0f83da9c7.png",
    "filename": "item_slot_shulker_box_orange_hover-23fb1458d7b0f83da9c7.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_orange_hover-23fb1458d7b0f83da9c7.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxOrange",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_orange_hover-23fb1458d7b0f83da9c7.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_orange_hover-23fb1458d7b0f83da9c7.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_pink-2bf968a7c932b32ce3c2.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_pink-2bf968a7c932b32ce3c2.png",
    "filename": "item_slot_shulker_box_pink-2bf968a7c932b32ce3c2.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_pink-2bf968a7c932b32ce3c2.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxPink",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_pink-2bf968a7c932b32ce3c2.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_pink-2bf968a7c932b32ce3c2.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_pink_hover-d588f66c982910652666.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_pink_hover-d588f66c982910652666.png",
    "filename": "item_slot_shulker_box_pink_hover-d588f66c982910652666.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_pink_hover-d588f66c982910652666.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxPink",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_pink_hover-d588f66c982910652666.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_pink_hover-d588f66c982910652666.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_purple-c805376913258adb3f14.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_purple-c805376913258adb3f14.png",
    "filename": "item_slot_shulker_box_purple-c805376913258adb3f14.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_purple-c805376913258adb3f14.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxPurple",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_purple-c805376913258adb3f14.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_purple-c805376913258adb3f14.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_purple_hover-60075f114d4f400e3b4c.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_purple_hover-60075f114d4f400e3b4c.png",
    "filename": "item_slot_shulker_box_purple_hover-60075f114d4f400e3b4c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_purple_hover-60075f114d4f400e3b4c.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxPurple",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_purple_hover-60075f114d4f400e3b4c.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_purple_hover-60075f114d4f400e3b4c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_red-b14094d33f2c892ad2ce.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_red-b14094d33f2c892ad2ce.png",
    "filename": "item_slot_shulker_box_red-b14094d33f2c892ad2ce.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_red-b14094d33f2c892ad2ce.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxRed",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_red-b14094d33f2c892ad2ce.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_red-b14094d33f2c892ad2ce.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_red_hover-7f4a7a311918564c3d17.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_red_hover-7f4a7a311918564c3d17.png",
    "filename": "item_slot_shulker_box_red_hover-7f4a7a311918564c3d17.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_red_hover-7f4a7a311918564c3d17.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxRed",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_red_hover-7f4a7a311918564c3d17.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_red_hover-7f4a7a311918564c3d17.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_white-424da68e6586bfb035be.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_white-424da68e6586bfb035be.png",
    "filename": "item_slot_shulker_box_white-424da68e6586bfb035be.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_white-424da68e6586bfb035be.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxWhite",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_white-424da68e6586bfb035be.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_white-424da68e6586bfb035be.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_white_hover-a507ef1c8498f652b327.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_white_hover-a507ef1c8498f652b327.png",
    "filename": "item_slot_shulker_box_white_hover-a507ef1c8498f652b327.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_white_hover-a507ef1c8498f652b327.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxWhite",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_white_hover-a507ef1c8498f652b327.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_white_hover-a507ef1c8498f652b327.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_yellow-5ea5921f17163880dd23.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_yellow-5ea5921f17163880dd23.png",
    "filename": "item_slot_shulker_box_yellow-5ea5921f17163880dd23.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_yellow-5ea5921f17163880dd23.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxYellow",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_yellow-5ea5921f17163880dd23.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_yellow-5ea5921f17163880dd23.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_shulker_box_yellow_hover-62f74a71b4151a7a1b9e.png": {
    "textureUrl": "/hbui/assets/item_slot_shulker_box_yellow_hover-62f74a71b4151a7a1b9e.png",
    "filename": "item_slot_shulker_box_yellow_hover-62f74a71b4151a7a1b9e.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_yellow_hover-62f74a71b4151a7a1b9e.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxYellow",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_shulker_box_yellow_hover-62f74a71b4151a7a1b9e.png",
        "borderImageSource": "url(/hbui/assets/item_slot_shulker_box_yellow_hover-62f74a71b4151a7a1b9e.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_smoker-f209fa5a1ed948749170.png": {
    "textureUrl": "/hbui/assets/item_slot_smoker-f209fa5a1ed948749170.png",
    "filename": "item_slot_smoker-f209fa5a1ed948749170.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_smoker-f209fa5a1ed948749170.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .smoker",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_smoker-f209fa5a1ed948749170.png",
        "borderImageSource": "url(/hbui/assets/item_slot_smoker-f209fa5a1ed948749170.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_smoker_hover-9b1610a0c9dd96300088.png": {
    "textureUrl": "/hbui/assets/item_slot_smoker_hover-9b1610a0c9dd96300088.png",
    "filename": "item_slot_smoker_hover-9b1610a0c9dd96300088.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_smoker_hover-9b1610a0c9dd96300088.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .smoker",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_smoker_hover-9b1610a0c9dd96300088.png",
        "borderImageSource": "url(/hbui/assets/item_slot_smoker_hover-9b1610a0c9dd96300088.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_workbench-5395b05d84a411f98864.png": {
    "textureUrl": "/hbui/assets/item_slot_workbench-5395b05d84a411f98864.png",
    "filename": "item_slot_workbench-5395b05d84a411f98864.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_workbench-5395b05d84a411f98864.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .workbench",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/item_slot_workbench-5395b05d84a411f98864.png",
        "borderImageSource": "url(/hbui/assets/item_slot_workbench-5395b05d84a411f98864.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/item_slot_workbench_hover-9600118c7ea56bde40b9.png": {
    "textureUrl": "/hbui/assets/item_slot_workbench_hover-9600118c7ea56bde40b9.png",
    "filename": "item_slot_workbench_hover-9600118c7ea56bde40b9.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/item_slot_workbench_hover-9600118c7ea56bde40b9.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .workbench",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/item_slot_workbench_hover-9600118c7ea56bde40b9.png",
        "borderImageSource": "url(/hbui/assets/item_slot_workbench_hover-9600118c7ea56bde40b9.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/keyboard-key-2448512503e959573a67.png": {
    "textureUrl": "/hbui/assets/keyboard-key-2448512503e959573a67.png",
    "filename": "keyboard-key-2448512503e959573a67.png",
    "layers": [
      "direct-css"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/keyboard-key-2448512503e959573a67.png)"
    },
    "usages": [
      {
        "layer": "direct-css",
        "selector": ".db1cf3eb0626cff61a70",
        "tokenPrefix": "editor-project-c952e4286c5f9be2cb20.css",
        "textureUrl": "/hbui/assets/keyboard-key-2448512503e959573a67.png",
        "borderImageSource": "url(/hbui/assets/keyboard-key-2448512503e959573a67.png)"
      }
    ]
  },
  "/hbui/assets/keyboard-key-bc363bfe5c88f60a9453.png": {
    "textureUrl": "/hbui/assets/keyboard-key-bc363bfe5c88f60a9453.png",
    "filename": "keyboard-key-bc363bfe5c88f60a9453.png",
    "layers": [
      "direct-css"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/keyboard-key-bc363bfe5c88f60a9453.png)"
    },
    "usages": [
      {
        "layer": "direct-css",
        "selector": ".d5c208b146a7110cbb65",
        "tokenPrefix": "editor-project-c952e4286c5f9be2cb20.css",
        "textureUrl": "/hbui/assets/keyboard-key-bc363bfe5c88f60a9453.png",
        "borderImageSource": "url(/hbui/assets/keyboard-key-bc363bfe5c88f60a9453.png)"
      }
    ]
  },
  "/hbui/assets/keyboard_button_fill_default-0ae720e12e917707309f.png": {
    "textureUrl": "/hbui/assets/keyboard_button_fill_default-0ae720e12e917707309f.png",
    "filename": "keyboard_button_fill_default-0ae720e12e917707309f.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/keyboard_button_fill_default-0ae720e12e917707309f.png)",
      "borderImageSlice": "3 4 5 4 fill",
      "borderImageWidth": "0.6rem 0.8rem 1rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--buttonIconKeyboard",
        "textureUrl": "/hbui/assets/keyboard_button_fill_default-0ae720e12e917707309f.png",
        "borderImageSource": "url(/hbui/assets/keyboard_button_fill_default-0ae720e12e917707309f.png)",
        "borderImageSlice": "3 4 5 4 fill",
        "borderImageWidth": "0.6rem 0.8rem 1rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "1rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/label_bg-a5c66d5c7ad929edf5f1.png": {
    "textureUrl": "/hbui/assets/label_bg-a5c66d5c7ad929edf5f1.png",
    "filename": "label_bg-a5c66d5c7ad929edf5f1.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/label_bg-a5c66d5c7ad929edf5f1.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--label",
        "textureUrl": "/hbui/assets/label_bg-a5c66d5c7ad929edf5f1.png",
        "borderImageSource": "url(/hbui/assets/label_bg-a5c66d5c7ad929edf5f1.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png": {
    "textureUrl": "/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png",
    "filename": "listItem_action_default-98ec95bb538d5afbcf21.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemActionDefault",
        "textureUrl": "/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemAdditionalActionDefault",
        "textureUrl": "/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/listItem_action_disabled-e34c7d807fefee0b1152.png": {
    "textureUrl": "/hbui/assets/listItem_action_disabled-e34c7d807fefee0b1152.png",
    "filename": "listItem_action_disabled-e34c7d807fefee0b1152.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/listItem_action_disabled-e34c7d807fefee0b1152.png)",
      "borderImageSlice": "0 0 0 0 fill",
      "borderImageWidth": "0 0 0 0",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemActionDisabled",
        "textureUrl": "/hbui/assets/listItem_action_disabled-e34c7d807fefee0b1152.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_disabled-e34c7d807fefee0b1152.png)",
        "borderImageSlice": "0 0 0 0 fill",
        "borderImageWidth": "0 0 0 0",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/listItem_action_disabled_focused-866c570916913c3f41de.png": {
    "textureUrl": "/hbui/assets/listItem_action_disabled_focused-866c570916913c3f41de.png",
    "filename": "listItem_action_disabled_focused-866c570916913c3f41de.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/listItem_action_disabled_focused-866c570916913c3f41de.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemActionDisabledFocused",
        "textureUrl": "/hbui/assets/listItem_action_disabled_focused-866c570916913c3f41de.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_disabled_focused-866c570916913c3f41de.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderTopWidth": "0",
        "borderRightWidth": "0",
        "borderBottomWidth": "0",
        "borderLeftWidth": "0"
      }
    ]
  },
  "/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png": {
    "textureUrl": "/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png",
    "filename": "listItem_action_focused-cbd1f45efe632665d4f2.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemActionFocused",
        "textureUrl": "/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemAdditionalActionFocused",
        "textureUrl": "/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png": {
    "textureUrl": "/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png",
    "filename": "listItem_action_hovered-25f289553ec4efa5ec61.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemActionHovered",
        "textureUrl": "/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemAdditionalActionHovered",
        "textureUrl": "/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png": {
    "textureUrl": "/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png",
    "filename": "listItem_action_pressed-e222de76778d18c90218.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemActionPressed",
        "textureUrl": "/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemAdditionalActionPressed",
        "textureUrl": "/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png": {
    "textureUrl": "/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png",
    "filename": "listItem_action_pressed_focused-37eefa99d65e1495bef9.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemActionPressedFocused",
        "textureUrl": "/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemAdditionalActionPressedFocused",
        "textureUrl": "/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png",
        "borderImageSource": "url(/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/listItem_disabled_default-3c13faa164820f219a4a.png": {
    "textureUrl": "/hbui/assets/listItem_disabled_default-3c13faa164820f219a4a.png",
    "filename": "listItem_disabled_default-3c13faa164820f219a4a.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/listItem_disabled_default-3c13faa164820f219a4a.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemBaseDefault",
        "textureUrl": "/hbui/assets/listItem_disabled_default-3c13faa164820f219a4a.png",
        "borderImageSource": "url(/hbui/assets/listItem_disabled_default-3c13faa164820f219a4a.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/listItem_disabled_focused-58778a0e0bbcd1814386.png": {
    "textureUrl": "/hbui/assets/listItem_disabled_focused-58778a0e0bbcd1814386.png",
    "filename": "listItem_disabled_focused-58778a0e0bbcd1814386.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/listItem_disabled_focused-58778a0e0bbcd1814386.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--listItemBaseFocused",
        "textureUrl": "/hbui/assets/listItem_disabled_focused-58778a0e0bbcd1814386.png",
        "borderImageSource": "url(/hbui/assets/listItem_disabled_focused-58778a0e0bbcd1814386.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png": {
    "textureUrl": "/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png",
    "filename": "neutral-elevated-control-panel-959f59be1463847c54aa.png",
    "layers": [
      "gameplay-theme",
      "ddui-cpp-default"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png)",
      "borderImageSlice": "4 4 6 4 fill",
      "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .modalForm",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png",
        "borderImageSource": "url(/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png)",
        "borderImageSlice": "4 4 6 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "1.2rem",
        "borderLeftWidth": "0.8rem"
      },
      {
        "layer": "ddui-cpp-default",
        "selector": ":root (DDUI C++ default)",
        "tokenPrefix": "--panel",
        "textureUrl": "/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png",
        "borderImageSource": "url(/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png)",
        "borderImageSlice": "4 4 6 4 fill",
        "borderImageWidth": "0.8rem 0.8rem 1.2rem 0.8rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.8rem",
        "borderRightWidth": "0.8rem",
        "borderBottomWidth": "1.2rem",
        "borderLeftWidth": "0.8rem"
      }
    ]
  },
  "/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png": {
    "textureUrl": "/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png",
    "filename": "outline_sharp-f4d1d15c3f01b310bb10.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerDetachedHotbar",
        "textureUrl": "/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png",
        "borderImageSource": "url(/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemHotbarOutline",
        "textureUrl": "/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png",
        "borderImageSource": "url(/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png": {
    "textureUrl": "/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png",
    "filename": "output_slot_anvil-c27d2e5583f20de74a0c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .anvil,.gameplay .anvilUndamaged",
        "tokenPrefix": "--containerItemOutputDefault",
        "textureUrl": "/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png",
        "borderImageSource": "url(/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .anvilSlightlyDamaged",
        "tokenPrefix": "--containerItemOutputDefault",
        "textureUrl": "/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png",
        "borderImageSource": "url(/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png": {
    "textureUrl": "/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png",
    "filename": "output_slot_anvil_hover-b0d422003179e9764c36.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .anvil,.gameplay .anvilUndamaged",
        "tokenPrefix": "--containerItemOutputHighlight",
        "textureUrl": "/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png",
        "borderImageSource": "url(/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .anvilSlightlyDamaged",
        "tokenPrefix": "--containerItemOutputHighlight",
        "textureUrl": "/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png",
        "borderImageSource": "url(/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_blast_furnace-fb1fe61eb2761fe80ae7.png": {
    "textureUrl": "/hbui/assets/output_slot_blast_furnace-fb1fe61eb2761fe80ae7.png",
    "filename": "output_slot_blast_furnace-fb1fe61eb2761fe80ae7.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_blast_furnace-fb1fe61eb2761fe80ae7.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blastFurnace",
        "tokenPrefix": "--containerItemOutputDefault",
        "textureUrl": "/hbui/assets/output_slot_blast_furnace-fb1fe61eb2761fe80ae7.png",
        "borderImageSource": "url(/hbui/assets/output_slot_blast_furnace-fb1fe61eb2761fe80ae7.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_blast_furnace_hover-9871334bb7e467ac69c6.png": {
    "textureUrl": "/hbui/assets/output_slot_blast_furnace_hover-9871334bb7e467ac69c6.png",
    "filename": "output_slot_blast_furnace_hover-9871334bb7e467ac69c6.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_blast_furnace_hover-9871334bb7e467ac69c6.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blastFurnace",
        "tokenPrefix": "--containerItemOutputHighlight",
        "textureUrl": "/hbui/assets/output_slot_blast_furnace_hover-9871334bb7e467ac69c6.png",
        "borderImageSource": "url(/hbui/assets/output_slot_blast_furnace_hover-9871334bb7e467ac69c6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_dark-5590a49485772202e94c.png": {
    "textureUrl": "/hbui/assets/output_slot_dark-5590a49485772202e94c.png",
    "filename": "output_slot_dark-5590a49485772202e94c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_dark-5590a49485772202e94c.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .dark",
        "tokenPrefix": "--containerItemOutputDefault",
        "textureUrl": "/hbui/assets/output_slot_dark-5590a49485772202e94c.png",
        "borderImageSource": "url(/hbui/assets/output_slot_dark-5590a49485772202e94c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_dark_hover-d0231b6d5eb5b6d18c2c.png": {
    "textureUrl": "/hbui/assets/output_slot_dark_hover-d0231b6d5eb5b6d18c2c.png",
    "filename": "output_slot_dark_hover-d0231b6d5eb5b6d18c2c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_dark_hover-d0231b6d5eb5b6d18c2c.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .dark",
        "tokenPrefix": "--containerItemOutputHighlight",
        "textureUrl": "/hbui/assets/output_slot_dark_hover-d0231b6d5eb5b6d18c2c.png",
        "borderImageSource": "url(/hbui/assets/output_slot_dark_hover-d0231b6d5eb5b6d18c2c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_default-f000bfc480a3f815d592.png": {
    "textureUrl": "/hbui/assets/output_slot_default-f000bfc480a3f815d592.png",
    "filename": "output_slot_default-f000bfc480a3f815d592.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_default-f000bfc480a3f815d592.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemOutputDefault",
        "textureUrl": "/hbui/assets/output_slot_default-f000bfc480a3f815d592.png",
        "borderImageSource": "url(/hbui/assets/output_slot_default-f000bfc480a3f815d592.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_default_hover-ede231cadb780fc994d3.png": {
    "textureUrl": "/hbui/assets/output_slot_default_hover-ede231cadb780fc994d3.png",
    "filename": "output_slot_default_hover-ede231cadb780fc994d3.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_default_hover-ede231cadb780fc994d3.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemOutputHighlight",
        "textureUrl": "/hbui/assets/output_slot_default_hover-ede231cadb780fc994d3.png",
        "borderImageSource": "url(/hbui/assets/output_slot_default_hover-ede231cadb780fc994d3.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_ender_chest-598a86d1e8de20c7bdff.png": {
    "textureUrl": "/hbui/assets/output_slot_ender_chest-598a86d1e8de20c7bdff.png",
    "filename": "output_slot_ender_chest-598a86d1e8de20c7bdff.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_ender_chest-598a86d1e8de20c7bdff.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .enderChest",
        "tokenPrefix": "--containerItemOutputDefault",
        "textureUrl": "/hbui/assets/output_slot_ender_chest-598a86d1e8de20c7bdff.png",
        "borderImageSource": "url(/hbui/assets/output_slot_ender_chest-598a86d1e8de20c7bdff.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_ender_chest_hover-91f12b2e83c49efc5734.png": {
    "textureUrl": "/hbui/assets/output_slot_ender_chest_hover-91f12b2e83c49efc5734.png",
    "filename": "output_slot_ender_chest_hover-91f12b2e83c49efc5734.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_ender_chest_hover-91f12b2e83c49efc5734.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .enderChest",
        "tokenPrefix": "--containerItemOutputHighlight",
        "textureUrl": "/hbui/assets/output_slot_ender_chest_hover-91f12b2e83c49efc5734.png",
        "borderImageSource": "url(/hbui/assets/output_slot_ender_chest_hover-91f12b2e83c49efc5734.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_furnace-5695a279c920f3548cb4.png": {
    "textureUrl": "/hbui/assets/output_slot_furnace-5695a279c920f3548cb4.png",
    "filename": "output_slot_furnace-5695a279c920f3548cb4.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_furnace-5695a279c920f3548cb4.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .furnace",
        "tokenPrefix": "--containerItemOutputDefault",
        "textureUrl": "/hbui/assets/output_slot_furnace-5695a279c920f3548cb4.png",
        "borderImageSource": "url(/hbui/assets/output_slot_furnace-5695a279c920f3548cb4.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_furnace_hover-a4260504cbfba8ae66ea.png": {
    "textureUrl": "/hbui/assets/output_slot_furnace_hover-a4260504cbfba8ae66ea.png",
    "filename": "output_slot_furnace_hover-a4260504cbfba8ae66ea.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_furnace_hover-a4260504cbfba8ae66ea.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .furnace",
        "tokenPrefix": "--containerItemOutputHighlight",
        "textureUrl": "/hbui/assets/output_slot_furnace_hover-a4260504cbfba8ae66ea.png",
        "borderImageSource": "url(/hbui/assets/output_slot_furnace_hover-a4260504cbfba8ae66ea.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_smoker-5695a279c920f3548cb4.png": {
    "textureUrl": "/hbui/assets/output_slot_smoker-5695a279c920f3548cb4.png",
    "filename": "output_slot_smoker-5695a279c920f3548cb4.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_smoker-5695a279c920f3548cb4.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .smoker",
        "tokenPrefix": "--containerItemOutputDefault",
        "textureUrl": "/hbui/assets/output_slot_smoker-5695a279c920f3548cb4.png",
        "borderImageSource": "url(/hbui/assets/output_slot_smoker-5695a279c920f3548cb4.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_smoker_hover-a4260504cbfba8ae66ea.png": {
    "textureUrl": "/hbui/assets/output_slot_smoker_hover-a4260504cbfba8ae66ea.png",
    "filename": "output_slot_smoker_hover-a4260504cbfba8ae66ea.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_smoker_hover-a4260504cbfba8ae66ea.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .smoker",
        "tokenPrefix": "--containerItemOutputHighlight",
        "textureUrl": "/hbui/assets/output_slot_smoker_hover-a4260504cbfba8ae66ea.png",
        "borderImageSource": "url(/hbui/assets/output_slot_smoker_hover-a4260504cbfba8ae66ea.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_workbench-b49770e2557bffab65af.png": {
    "textureUrl": "/hbui/assets/output_slot_workbench-b49770e2557bffab65af.png",
    "filename": "output_slot_workbench-b49770e2557bffab65af.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_workbench-b49770e2557bffab65af.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .workbench",
        "tokenPrefix": "--containerItemOutputDefault",
        "textureUrl": "/hbui/assets/output_slot_workbench-b49770e2557bffab65af.png",
        "borderImageSource": "url(/hbui/assets/output_slot_workbench-b49770e2557bffab65af.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/output_slot_workbench_hover-2eb565a06c277e316d43.png": {
    "textureUrl": "/hbui/assets/output_slot_workbench_hover-2eb565a06c277e316d43.png",
    "filename": "output_slot_workbench_hover-2eb565a06c277e316d43.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/output_slot_workbench_hover-2eb565a06c277e316d43.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .workbench",
        "tokenPrefix": "--containerItemOutputHighlight",
        "textureUrl": "/hbui/assets/output_slot_workbench_hover-2eb565a06c277e316d43.png",
        "borderImageSource": "url(/hbui/assets/output_slot_workbench_hover-2eb565a06c277e316d43.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/pressable_destructive_default-afc23b5e2d0cd6814724.png": {
    "textureUrl": "/hbui/assets/pressable_destructive_default-afc23b5e2d0cd6814724.png",
    "filename": "pressable_destructive_default-afc23b5e2d0cd6814724.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_destructive_default-afc23b5e2d0cd6814724.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableDestructiveDefault",
        "textureUrl": "/hbui/assets/pressable_destructive_default-afc23b5e2d0cd6814724.png",
        "borderImageSource": "url(/hbui/assets/pressable_destructive_default-afc23b5e2d0cd6814724.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_destructive_focused-3f550a8290ff176b432c.png": {
    "textureUrl": "/hbui/assets/pressable_destructive_focused-3f550a8290ff176b432c.png",
    "filename": "pressable_destructive_focused-3f550a8290ff176b432c.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_destructive_focused-3f550a8290ff176b432c.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableDestructiveFocused",
        "textureUrl": "/hbui/assets/pressable_destructive_focused-3f550a8290ff176b432c.png",
        "borderImageSource": "url(/hbui/assets/pressable_destructive_focused-3f550a8290ff176b432c.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_destructive_hovered-13953e14ee36befae1c1.png": {
    "textureUrl": "/hbui/assets/pressable_destructive_hovered-13953e14ee36befae1c1.png",
    "filename": "pressable_destructive_hovered-13953e14ee36befae1c1.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_destructive_hovered-13953e14ee36befae1c1.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableDestructiveHovered",
        "textureUrl": "/hbui/assets/pressable_destructive_hovered-13953e14ee36befae1c1.png",
        "borderImageSource": "url(/hbui/assets/pressable_destructive_hovered-13953e14ee36befae1c1.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png": {
    "textureUrl": "/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png",
    "filename": "pressable_destructive_pressed-d5d4943d1b774ef42f85.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableDestructivePressed",
        "textureUrl": "/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png",
        "borderImageSource": "url(/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedDestructivePressed",
        "textureUrl": "/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png",
        "borderImageSource": "url(/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png": {
    "textureUrl": "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
    "filename": "pressable_disabled-a357e9f76d6cd047e3a6.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableDestructiveDisabled",
        "textureUrl": "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
        "borderImageSource": "url(/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableNeutralDisabled",
        "textureUrl": "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
        "borderImageSource": "url(/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressablePrimaryDisabled",
        "textureUrl": "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
        "borderImageSource": "url(/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableSecondaryDisabled",
        "textureUrl": "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
        "borderImageSource": "url(/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus .realms",
        "tokenPrefix": "--pressablePrimaryDisabled",
        "textureUrl": "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
        "borderImageSource": "url(/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_destructive_default-a5fb3f173720065fcc13.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_destructive_default-a5fb3f173720065fcc13.png",
    "filename": "pressable_elevated_destructive_default-a5fb3f173720065fcc13.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_destructive_default-a5fb3f173720065fcc13.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedDestructiveDefault",
        "textureUrl": "/hbui/assets/pressable_elevated_destructive_default-a5fb3f173720065fcc13.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_destructive_default-a5fb3f173720065fcc13.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_destructive_focused-cfa496a1b2e3a06a9db4.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_destructive_focused-cfa496a1b2e3a06a9db4.png",
    "filename": "pressable_elevated_destructive_focused-cfa496a1b2e3a06a9db4.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_destructive_focused-cfa496a1b2e3a06a9db4.png)",
      "borderImageSlice": "3 3 5 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedDestructiveFocused",
        "textureUrl": "/hbui/assets/pressable_elevated_destructive_focused-cfa496a1b2e3a06a9db4.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_destructive_focused-cfa496a1b2e3a06a9db4.png)",
        "borderImageSlice": "3 3 5 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_destructive_hovered-63736c555d7fc6479755.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_destructive_hovered-63736c555d7fc6479755.png",
    "filename": "pressable_elevated_destructive_hovered-63736c555d7fc6479755.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_destructive_hovered-63736c555d7fc6479755.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedDestructiveHovered",
        "textureUrl": "/hbui/assets/pressable_elevated_destructive_hovered-63736c555d7fc6479755.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_destructive_hovered-63736c555d7fc6479755.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
    "filename": "pressable_elevated_disabled-d849d4185836b2229b5a.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png)",
      "borderImageSlice": "1 1 3 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.6rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedDestructiveDisabled",
        "textureUrl": "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png)",
        "borderImageSlice": "1 1 3 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.6rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedNeutralDisabled",
        "textureUrl": "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png)",
        "borderImageSlice": "1 1 3 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.6rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedPrimaryDisabled",
        "textureUrl": "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png)",
        "borderImageSlice": "1 1 3 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.6rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedSecondaryDisabled",
        "textureUrl": "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png)",
        "borderImageSlice": "1 1 3 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.6rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus .realms",
        "tokenPrefix": "--pressableElevatedPrimaryDisabled",
        "textureUrl": "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png)",
        "borderImageSlice": "1 1 3 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.6rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_neutral_default-48cdf8535bfd48b47c2a.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_neutral_default-48cdf8535bfd48b47c2a.png",
    "filename": "pressable_elevated_neutral_default-48cdf8535bfd48b47c2a.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_neutral_default-48cdf8535bfd48b47c2a.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedNeutralDefault",
        "textureUrl": "/hbui/assets/pressable_elevated_neutral_default-48cdf8535bfd48b47c2a.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_neutral_default-48cdf8535bfd48b47c2a.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_neutral_focused-b28fc482cadde858740c.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_neutral_focused-b28fc482cadde858740c.png",
    "filename": "pressable_elevated_neutral_focused-b28fc482cadde858740c.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_neutral_focused-b28fc482cadde858740c.png)",
      "borderImageSlice": "3 3 5 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedNeutralFocused",
        "textureUrl": "/hbui/assets/pressable_elevated_neutral_focused-b28fc482cadde858740c.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_neutral_focused-b28fc482cadde858740c.png)",
        "borderImageSlice": "3 3 5 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_neutral_hovered-dcbd873ad9e83d24dc7a.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_neutral_hovered-dcbd873ad9e83d24dc7a.png",
    "filename": "pressable_elevated_neutral_hovered-dcbd873ad9e83d24dc7a.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_neutral_hovered-dcbd873ad9e83d24dc7a.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedNeutralHovered",
        "textureUrl": "/hbui/assets/pressable_elevated_neutral_hovered-dcbd873ad9e83d24dc7a.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_neutral_hovered-dcbd873ad9e83d24dc7a.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_primary_default-7a6e2edf98a626b182c2.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_primary_default-7a6e2edf98a626b182c2.png",
    "filename": "pressable_elevated_primary_default-7a6e2edf98a626b182c2.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_primary_default-7a6e2edf98a626b182c2.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedPrimaryDefault",
        "textureUrl": "/hbui/assets/pressable_elevated_primary_default-7a6e2edf98a626b182c2.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_primary_default-7a6e2edf98a626b182c2.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_primary_focused-cc7df0bf833f92bb08dd.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_primary_focused-cc7df0bf833f92bb08dd.png",
    "filename": "pressable_elevated_primary_focused-cc7df0bf833f92bb08dd.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_primary_focused-cc7df0bf833f92bb08dd.png)",
      "borderImageSlice": "3 3 5 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedPrimaryFocused",
        "textureUrl": "/hbui/assets/pressable_elevated_primary_focused-cc7df0bf833f92bb08dd.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_primary_focused-cc7df0bf833f92bb08dd.png)",
        "borderImageSlice": "3 3 5 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_primary_hovered-bcb21ab092446cbcecb6.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_primary_hovered-bcb21ab092446cbcecb6.png",
    "filename": "pressable_elevated_primary_hovered-bcb21ab092446cbcecb6.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_primary_hovered-bcb21ab092446cbcecb6.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedPrimaryHovered",
        "textureUrl": "/hbui/assets/pressable_elevated_primary_hovered-bcb21ab092446cbcecb6.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_primary_hovered-bcb21ab092446cbcecb6.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_secondary_default-0aacffbfa726a8184fc5.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_secondary_default-0aacffbfa726a8184fc5.png",
    "filename": "pressable_elevated_secondary_default-0aacffbfa726a8184fc5.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_secondary_default-0aacffbfa726a8184fc5.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedSecondaryDefault",
        "textureUrl": "/hbui/assets/pressable_elevated_secondary_default-0aacffbfa726a8184fc5.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_secondary_default-0aacffbfa726a8184fc5.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_secondary_focused-05d59cd4654230c9b01d.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_secondary_focused-05d59cd4654230c9b01d.png",
    "filename": "pressable_elevated_secondary_focused-05d59cd4654230c9b01d.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_secondary_focused-05d59cd4654230c9b01d.png)",
      "borderImageSlice": "3 3 5 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedSecondaryFocused",
        "textureUrl": "/hbui/assets/pressable_elevated_secondary_focused-05d59cd4654230c9b01d.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_secondary_focused-05d59cd4654230c9b01d.png)",
        "borderImageSlice": "3 3 5 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_elevated_secondary_hovered-758970b376da9eb299da.png": {
    "textureUrl": "/hbui/assets/pressable_elevated_secondary_hovered-758970b376da9eb299da.png",
    "filename": "pressable_elevated_secondary_hovered-758970b376da9eb299da.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_elevated_secondary_hovered-758970b376da9eb299da.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedSecondaryHovered",
        "textureUrl": "/hbui/assets/pressable_elevated_secondary_hovered-758970b376da9eb299da.png",
        "borderImageSource": "url(/hbui/assets/pressable_elevated_secondary_hovered-758970b376da9eb299da.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_neutral_default-e45d49d1a163c007150f.png": {
    "textureUrl": "/hbui/assets/pressable_neutral_default-e45d49d1a163c007150f.png",
    "filename": "pressable_neutral_default-e45d49d1a163c007150f.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_neutral_default-e45d49d1a163c007150f.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableNeutralDefault",
        "textureUrl": "/hbui/assets/pressable_neutral_default-e45d49d1a163c007150f.png",
        "borderImageSource": "url(/hbui/assets/pressable_neutral_default-e45d49d1a163c007150f.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_neutral_focused-c5a2eaeda7402012316c.png": {
    "textureUrl": "/hbui/assets/pressable_neutral_focused-c5a2eaeda7402012316c.png",
    "filename": "pressable_neutral_focused-c5a2eaeda7402012316c.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_neutral_focused-c5a2eaeda7402012316c.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableNeutralFocused",
        "textureUrl": "/hbui/assets/pressable_neutral_focused-c5a2eaeda7402012316c.png",
        "borderImageSource": "url(/hbui/assets/pressable_neutral_focused-c5a2eaeda7402012316c.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_neutral_hovered-230f9ad5ccca66468c38.png": {
    "textureUrl": "/hbui/assets/pressable_neutral_hovered-230f9ad5ccca66468c38.png",
    "filename": "pressable_neutral_hovered-230f9ad5ccca66468c38.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_neutral_hovered-230f9ad5ccca66468c38.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableNeutralHovered",
        "textureUrl": "/hbui/assets/pressable_neutral_hovered-230f9ad5ccca66468c38.png",
        "borderImageSource": "url(/hbui/assets/pressable_neutral_hovered-230f9ad5ccca66468c38.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png": {
    "textureUrl": "/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png",
    "filename": "pressable_neutral_pressed-aad8b64fc0f155676218.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedNeutralPressed",
        "textureUrl": "/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png",
        "borderImageSource": "url(/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableNeutralPressed",
        "textureUrl": "/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png",
        "borderImageSource": "url(/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_primary_default-c4a5a4c1b74b2ff70122.png": {
    "textureUrl": "/hbui/assets/pressable_primary_default-c4a5a4c1b74b2ff70122.png",
    "filename": "pressable_primary_default-c4a5a4c1b74b2ff70122.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_primary_default-c4a5a4c1b74b2ff70122.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressablePrimaryDefault",
        "textureUrl": "/hbui/assets/pressable_primary_default-c4a5a4c1b74b2ff70122.png",
        "borderImageSource": "url(/hbui/assets/pressable_primary_default-c4a5a4c1b74b2ff70122.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_primary_focused-84b112b857049e079b29.png": {
    "textureUrl": "/hbui/assets/pressable_primary_focused-84b112b857049e079b29.png",
    "filename": "pressable_primary_focused-84b112b857049e079b29.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_primary_focused-84b112b857049e079b29.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressablePrimaryFocused",
        "textureUrl": "/hbui/assets/pressable_primary_focused-84b112b857049e079b29.png",
        "borderImageSource": "url(/hbui/assets/pressable_primary_focused-84b112b857049e079b29.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_primary_hovered-1c8d9125d478e583f435.png": {
    "textureUrl": "/hbui/assets/pressable_primary_hovered-1c8d9125d478e583f435.png",
    "filename": "pressable_primary_hovered-1c8d9125d478e583f435.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_primary_hovered-1c8d9125d478e583f435.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressablePrimaryHovered",
        "textureUrl": "/hbui/assets/pressable_primary_hovered-1c8d9125d478e583f435.png",
        "borderImageSource": "url(/hbui/assets/pressable_primary_hovered-1c8d9125d478e583f435.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png": {
    "textureUrl": "/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png",
    "filename": "pressable_primary_pressed-13b0f01c6c00e07322ca.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedPrimaryPressed",
        "textureUrl": "/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png",
        "borderImageSource": "url(/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressablePrimaryPressed",
        "textureUrl": "/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png",
        "borderImageSource": "url(/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_secondary_default-cc6424da5b7759ebfbf5.png": {
    "textureUrl": "/hbui/assets/pressable_secondary_default-cc6424da5b7759ebfbf5.png",
    "filename": "pressable_secondary_default-cc6424da5b7759ebfbf5.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_secondary_default-cc6424da5b7759ebfbf5.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableSecondaryDefault",
        "textureUrl": "/hbui/assets/pressable_secondary_default-cc6424da5b7759ebfbf5.png",
        "borderImageSource": "url(/hbui/assets/pressable_secondary_default-cc6424da5b7759ebfbf5.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_secondary_focused-932363b4cf5981b70bc2.png": {
    "textureUrl": "/hbui/assets/pressable_secondary_focused-932363b4cf5981b70bc2.png",
    "filename": "pressable_secondary_focused-932363b4cf5981b70bc2.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_secondary_focused-932363b4cf5981b70bc2.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableSecondaryFocused",
        "textureUrl": "/hbui/assets/pressable_secondary_focused-932363b4cf5981b70bc2.png",
        "borderImageSource": "url(/hbui/assets/pressable_secondary_focused-932363b4cf5981b70bc2.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_secondary_hovered-a18c14fc21f49a22efbf.png": {
    "textureUrl": "/hbui/assets/pressable_secondary_hovered-a18c14fc21f49a22efbf.png",
    "filename": "pressable_secondary_hovered-a18c14fc21f49a22efbf.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_secondary_hovered-a18c14fc21f49a22efbf.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableSecondaryHovered",
        "textureUrl": "/hbui/assets/pressable_secondary_hovered-a18c14fc21f49a22efbf.png",
        "borderImageSource": "url(/hbui/assets/pressable_secondary_hovered-a18c14fc21f49a22efbf.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png": {
    "textureUrl": "/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png",
    "filename": "pressable_secondary_pressed-87bba1faba891ebfa7fc.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableElevatedSecondaryPressed",
        "textureUrl": "/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png",
        "borderImageSource": "url(/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--pressableSecondaryPressed",
        "textureUrl": "/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png",
        "borderImageSource": "url(/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/progress_bar_active_fill-daa2d77af68350f9d8fd.png": {
    "textureUrl": "/hbui/assets/progress_bar_active_fill-daa2d77af68350f9d8fd.png",
    "filename": "progress_bar_active_fill-daa2d77af68350f9d8fd.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/progress_bar_active_fill-daa2d77af68350f9d8fd.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--progressBarSliderActiveFill",
        "textureUrl": "/hbui/assets/progress_bar_active_fill-daa2d77af68350f9d8fd.png",
        "borderImageSource": "url(/hbui/assets/progress_bar_active_fill-daa2d77af68350f9d8fd.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/progress_bar_bg-cd68b47968cd219523a9.png": {
    "textureUrl": "/hbui/assets/progress_bar_bg-cd68b47968cd219523a9.png",
    "filename": "progress_bar_bg-cd68b47968cd219523a9.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/progress_bar_bg-cd68b47968cd219523a9.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--progressBarSliderBackground",
        "textureUrl": "/hbui/assets/progress_bar_bg-cd68b47968cd219523a9.png",
        "borderImageSource": "url(/hbui/assets/progress_bar_bg-cd68b47968cd219523a9.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/progress_bar_default_fill-46871baaf0cd32fd5321.png": {
    "textureUrl": "/hbui/assets/progress_bar_default_fill-46871baaf0cd32fd5321.png",
    "filename": "progress_bar_default_fill-46871baaf0cd32fd5321.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/progress_bar_default_fill-46871baaf0cd32fd5321.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--progressBarSliderFill",
        "textureUrl": "/hbui/assets/progress_bar_default_fill-46871baaf0cd32fd5321.png",
        "borderImageSource": "url(/hbui/assets/progress_bar_default_fill-46871baaf0cd32fd5321.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/progress_bar_negative_active_fill-62767725b02910fbeaf9.png": {
    "textureUrl": "/hbui/assets/progress_bar_negative_active_fill-62767725b02910fbeaf9.png",
    "filename": "progress_bar_negative_active_fill-62767725b02910fbeaf9.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/progress_bar_negative_active_fill-62767725b02910fbeaf9.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--progressBarSliderNegativeActiveFill",
        "textureUrl": "/hbui/assets/progress_bar_negative_active_fill-62767725b02910fbeaf9.png",
        "borderImageSource": "url(/hbui/assets/progress_bar_negative_active_fill-62767725b02910fbeaf9.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/progress_bar_negative_bg-0039252960de632a6ee2.png": {
    "textureUrl": "/hbui/assets/progress_bar_negative_bg-0039252960de632a6ee2.png",
    "filename": "progress_bar_negative_bg-0039252960de632a6ee2.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/progress_bar_negative_bg-0039252960de632a6ee2.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--progressBarSliderNegativeBackground",
        "textureUrl": "/hbui/assets/progress_bar_negative_bg-0039252960de632a6ee2.png",
        "borderImageSource": "url(/hbui/assets/progress_bar_negative_bg-0039252960de632a6ee2.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/progress_bar_negative_fill-55d0a63285d40cc37732.png": {
    "textureUrl": "/hbui/assets/progress_bar_negative_fill-55d0a63285d40cc37732.png",
    "filename": "progress_bar_negative_fill-55d0a63285d40cc37732.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/progress_bar_negative_fill-55d0a63285d40cc37732.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--progressBarSliderNegativeFill",
        "textureUrl": "/hbui/assets/progress_bar_negative_fill-55d0a63285d40cc37732.png",
        "borderImageSource": "url(/hbui/assets/progress_bar_negative_fill-55d0a63285d40cc37732.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png": {
    "textureUrl": "/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png",
    "filename": "radial_progress_bg_furnace-f9fe20e604d7c1215e77.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .furnace",
        "tokenPrefix": "--progressRadialBackground",
        "textureUrl": "/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png",
        "borderImageSource": "url(/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .smoker",
        "tokenPrefix": "--progressRadialBackground",
        "textureUrl": "/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png",
        "borderImageSource": "url(/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blastFurnace",
        "tokenPrefix": "--progressRadialBackground",
        "textureUrl": "/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png",
        "borderImageSource": "url(/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png": {
    "textureUrl": "/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png",
    "filename": "radial_progress_fill_furnace-6ccd48bb535318bf0db2.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .furnace",
        "tokenPrefix": "--progressRadialFill",
        "textureUrl": "/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png",
        "borderImageSource": "url(/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .smoker",
        "tokenPrefix": "--progressRadialFill",
        "textureUrl": "/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png",
        "borderImageSource": "url(/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blastFurnace",
        "tokenPrefix": "--progressRadialFill",
        "textureUrl": "/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png",
        "borderImageSource": "url(/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png": {
    "textureUrl": "/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png",
    "filename": "realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png",
    "layers": [
      "direct-css"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png)",
      "borderImageSlice": "30"
    },
    "usages": [
      {
        "layer": "direct-css",
        "selector": ".e5bdfad0316ac6b2fba2",
        "tokenPrefix": "index-9694a7298a901e20d2f8.css",
        "textureUrl": "/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png",
        "borderImageSource": "url(/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png)",
        "borderImageSlice": "30"
      },
      {
        "layer": "direct-css",
        "selector": ".a520f66ebe23ed8a212a",
        "tokenPrefix": "index-9694a7298a901e20d2f8.css",
        "textureUrl": "/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png",
        "borderImageSource": "url(/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png)",
        "borderImageSlice": "30"
      }
    ]
  },
  "/hbui/assets/realms_milestone_frame_bottomless-7d731c4d38cc2d929182.png": {
    "textureUrl": "/hbui/assets/realms_milestone_frame_bottomless-7d731c4d38cc2d929182.png",
    "filename": "realms_milestone_frame_bottomless-7d731c4d38cc2d929182.png",
    "layers": [
      "direct-css"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/realms_milestone_frame_bottomless-7d731c4d38cc2d929182.png)",
      "borderImageSlice": "30 30 20 30"
    },
    "usages": [
      {
        "layer": "direct-css",
        "selector": ".dd2f6008f7b8e38801ce",
        "tokenPrefix": "index-9694a7298a901e20d2f8.css",
        "textureUrl": "/hbui/assets/realms_milestone_frame_bottomless-7d731c4d38cc2d929182.png",
        "borderImageSource": "url(/hbui/assets/realms_milestone_frame_bottomless-7d731c4d38cc2d929182.png)",
        "borderImageSlice": "30 30 20 30"
      }
    ]
  },
  "/hbui/assets/realms_pressable_default-583a8fc492b39f4205d6.png": {
    "textureUrl": "/hbui/assets/realms_pressable_default-583a8fc492b39f4205d6.png",
    "filename": "realms_pressable_default-583a8fc492b39f4205d6.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/realms_pressable_default-583a8fc492b39f4205d6.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus .realms",
        "tokenPrefix": "--pressablePrimaryDefault",
        "textureUrl": "/hbui/assets/realms_pressable_default-583a8fc492b39f4205d6.png",
        "borderImageSource": "url(/hbui/assets/realms_pressable_default-583a8fc492b39f4205d6.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/realms_pressable_elevated_default-a49f3c5058e3c40f508e.png": {
    "textureUrl": "/hbui/assets/realms_pressable_elevated_default-a49f3c5058e3c40f508e.png",
    "filename": "realms_pressable_elevated_default-a49f3c5058e3c40f508e.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/realms_pressable_elevated_default-a49f3c5058e3c40f508e.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus .realms",
        "tokenPrefix": "--pressableElevatedPrimaryDefault",
        "textureUrl": "/hbui/assets/realms_pressable_elevated_default-a49f3c5058e3c40f508e.png",
        "borderImageSource": "url(/hbui/assets/realms_pressable_elevated_default-a49f3c5058e3c40f508e.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/realms_pressable_elevated_focused-07d5d2be79a46b337929.png": {
    "textureUrl": "/hbui/assets/realms_pressable_elevated_focused-07d5d2be79a46b337929.png",
    "filename": "realms_pressable_elevated_focused-07d5d2be79a46b337929.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/realms_pressable_elevated_focused-07d5d2be79a46b337929.png)",
      "borderImageSlice": "3 3 5 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus .realms",
        "tokenPrefix": "--pressableElevatedPrimaryFocused",
        "textureUrl": "/hbui/assets/realms_pressable_elevated_focused-07d5d2be79a46b337929.png",
        "borderImageSource": "url(/hbui/assets/realms_pressable_elevated_focused-07d5d2be79a46b337929.png)",
        "borderImageSlice": "3 3 5 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/realms_pressable_elevated_hovered-03f68e141be114d2ecf0.png": {
    "textureUrl": "/hbui/assets/realms_pressable_elevated_hovered-03f68e141be114d2ecf0.png",
    "filename": "realms_pressable_elevated_hovered-03f68e141be114d2ecf0.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/realms_pressable_elevated_hovered-03f68e141be114d2ecf0.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus .realms",
        "tokenPrefix": "--pressableElevatedPrimaryHovered",
        "textureUrl": "/hbui/assets/realms_pressable_elevated_hovered-03f68e141be114d2ecf0.png",
        "borderImageSource": "url(/hbui/assets/realms_pressable_elevated_hovered-03f68e141be114d2ecf0.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/realms_pressable_focused-33636b9842a7b9c74f5e.png": {
    "textureUrl": "/hbui/assets/realms_pressable_focused-33636b9842a7b9c74f5e.png",
    "filename": "realms_pressable_focused-33636b9842a7b9c74f5e.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/realms_pressable_focused-33636b9842a7b9c74f5e.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus .realms",
        "tokenPrefix": "--pressablePrimaryFocused",
        "textureUrl": "/hbui/assets/realms_pressable_focused-33636b9842a7b9c74f5e.png",
        "borderImageSource": "url(/hbui/assets/realms_pressable_focused-33636b9842a7b9c74f5e.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/realms_pressable_hovered-e43632be3d18caafe836.png": {
    "textureUrl": "/hbui/assets/realms_pressable_hovered-e43632be3d18caafe836.png",
    "filename": "realms_pressable_hovered-e43632be3d18caafe836.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/realms_pressable_hovered-e43632be3d18caafe836.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus .realms",
        "tokenPrefix": "--pressablePrimaryHovered",
        "textureUrl": "/hbui/assets/realms_pressable_hovered-e43632be3d18caafe836.png",
        "borderImageSource": "url(/hbui/assets/realms_pressable_hovered-e43632be3d18caafe836.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png": {
    "textureUrl": "/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png",
    "filename": "realms_pressable_pressed-9c1937ca5814fd7a5f15.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus .realms",
        "tokenPrefix": "--pressableElevatedPrimaryPressed",
        "textureUrl": "/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png",
        "borderImageSource": "url(/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      },
      {
        "layer": "menus-theme",
        "selector": ".menus .realms",
        "tokenPrefix": "--pressablePrimaryPressed",
        "textureUrl": "/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png",
        "borderImageSource": "url(/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/recipe_book_button_latch_active-015927dfcc612ff58c07.png": {
    "textureUrl": "/hbui/assets/recipe_book_button_latch_active-015927dfcc612ff58c07.png",
    "filename": "recipe_book_button_latch_active-015927dfcc612ff58c07.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_book_button_latch_active-015927dfcc612ff58c07.png)",
      "borderImageSlice": "5 3 3 3 fill",
      "borderImageWidth": "1rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--recipeBookCraftableToggleActive",
        "textureUrl": "/hbui/assets/recipe_book_button_latch_active-015927dfcc612ff58c07.png",
        "borderImageSource": "url(/hbui/assets/recipe_book_button_latch_active-015927dfcc612ff58c07.png)",
        "borderImageSlice": "5 3 3 3 fill",
        "borderImageWidth": "1rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/recipe_book_button_latch_default-ddca3280872e1a5f9743.png": {
    "textureUrl": "/hbui/assets/recipe_book_button_latch_default-ddca3280872e1a5f9743.png",
    "filename": "recipe_book_button_latch_default-ddca3280872e1a5f9743.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_book_button_latch_default-ddca3280872e1a5f9743.png)",
      "borderImageSlice": "3 3 5 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--recipeBookCraftableToggleDefault",
        "textureUrl": "/hbui/assets/recipe_book_button_latch_default-ddca3280872e1a5f9743.png",
        "borderImageSource": "url(/hbui/assets/recipe_book_button_latch_default-ddca3280872e1a5f9743.png)",
        "borderImageSlice": "3 3 5 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "1rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/recipe_book_tab_left_default-2a01df774c82153b396c.png": {
    "textureUrl": "/hbui/assets/recipe_book_tab_left_default-2a01df774c82153b396c.png",
    "filename": "recipe_book_tab_left_default-2a01df774c82153b396c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_default-2a01df774c82153b396c.png)",
      "borderImageSlice": "3 3 4 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
      "borderImageOutset": "0 0 0.2rem 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--recipeBookTabVerticalDefault",
        "textureUrl": "/hbui/assets/recipe_book_tab_left_default-2a01df774c82153b396c.png",
        "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_default-2a01df774c82153b396c.png)",
        "borderImageSlice": "3 3 4 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
        "borderImageOutset": "0 0 0.2rem 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/recipe_book_tab_left_hover-f62701657209d9ec38c0.png": {
    "textureUrl": "/hbui/assets/recipe_book_tab_left_hover-f62701657209d9ec38c0.png",
    "filename": "recipe_book_tab_left_hover-f62701657209d9ec38c0.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_hover-f62701657209d9ec38c0.png)",
      "borderImageSlice": "3 3 4 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
      "borderImageOutset": "0 0 0.2rem 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--recipeBookTabVerticalHover",
        "textureUrl": "/hbui/assets/recipe_book_tab_left_hover-f62701657209d9ec38c0.png",
        "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_hover-f62701657209d9ec38c0.png)",
        "borderImageSlice": "3 3 4 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
        "borderImageOutset": "0 0 0.2rem 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/recipe_book_tab_left_selected-943b28022165e69429c6.png": {
    "textureUrl": "/hbui/assets/recipe_book_tab_left_selected-943b28022165e69429c6.png",
    "filename": "recipe_book_tab_left_selected-943b28022165e69429c6.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_selected-943b28022165e69429c6.png)",
      "borderImageSlice": "3 3 4 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
      "borderImageOutset": "0 0 0.2rem 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--recipeBookTabVerticalSelected",
        "textureUrl": "/hbui/assets/recipe_book_tab_left_selected-943b28022165e69429c6.png",
        "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_selected-943b28022165e69429c6.png)",
        "borderImageSlice": "3 3 4 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
        "borderImageOutset": "0 0 0.2rem 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/recipe_book_tab_left_selected_hover-bef9958a0689151b5094.png": {
    "textureUrl": "/hbui/assets/recipe_book_tab_left_selected_hover-bef9958a0689151b5094.png",
    "filename": "recipe_book_tab_left_selected_hover-bef9958a0689151b5094.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_selected_hover-bef9958a0689151b5094.png)",
      "borderImageSlice": "3 3 4 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
      "borderImageOutset": "0 0 0.2rem 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--recipeBookTabVerticalSelectedHover",
        "textureUrl": "/hbui/assets/recipe_book_tab_left_selected_hover-bef9958a0689151b5094.png",
        "borderImageSource": "url(/hbui/assets/recipe_book_tab_left_selected_hover-bef9958a0689151b5094.png)",
        "borderImageSlice": "3 3 4 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.8rem 0.6rem",
        "borderImageOutset": "0 0 0.2rem 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/recipe_book_tab_up_default-4d133bc2041b0070c9a7.png": {
    "textureUrl": "/hbui/assets/recipe_book_tab_up_default-4d133bc2041b0070c9a7.png",
    "filename": "recipe_book_tab_up_default-4d133bc2041b0070c9a7.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_default-4d133bc2041b0070c9a7.png)",
      "borderImageSlice": "3 3 2 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--recipeBookTabDefault",
        "textureUrl": "/hbui/assets/recipe_book_tab_up_default-4d133bc2041b0070c9a7.png",
        "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_default-4d133bc2041b0070c9a7.png)",
        "borderImageSlice": "3 3 2 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/recipe_book_tab_up_hover-8ab5c174e043ad04e376.png": {
    "textureUrl": "/hbui/assets/recipe_book_tab_up_hover-8ab5c174e043ad04e376.png",
    "filename": "recipe_book_tab_up_hover-8ab5c174e043ad04e376.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_hover-8ab5c174e043ad04e376.png)",
      "borderImageSlice": "3 3 2 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--recipeBookTabHover",
        "textureUrl": "/hbui/assets/recipe_book_tab_up_hover-8ab5c174e043ad04e376.png",
        "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_hover-8ab5c174e043ad04e376.png)",
        "borderImageSlice": "3 3 2 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/recipe_book_tab_up_selected-aaf18d3a58e75c2c55d9.png": {
    "textureUrl": "/hbui/assets/recipe_book_tab_up_selected-aaf18d3a58e75c2c55d9.png",
    "filename": "recipe_book_tab_up_selected-aaf18d3a58e75c2c55d9.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_selected-aaf18d3a58e75c2c55d9.png)",
      "borderImageSlice": "3 3 2 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--recipeBookTabSelected",
        "textureUrl": "/hbui/assets/recipe_book_tab_up_selected-aaf18d3a58e75c2c55d9.png",
        "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_selected-aaf18d3a58e75c2c55d9.png)",
        "borderImageSlice": "3 3 2 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/recipe_book_tab_up_selected_hover-627d635a4324c95ca89d.png": {
    "textureUrl": "/hbui/assets/recipe_book_tab_up_selected_hover-627d635a4324c95ca89d.png",
    "filename": "recipe_book_tab_up_selected_hover-627d635a4324c95ca89d.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_selected_hover-627d635a4324c95ca89d.png)",
      "borderImageSlice": "3 3 2 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--recipeBookTabSelectedHover",
        "textureUrl": "/hbui/assets/recipe_book_tab_up_selected_hover-627d635a4324c95ca89d.png",
        "borderImageSource": "url(/hbui/assets/recipe_book_tab_up_selected_hover-627d635a4324c95ca89d.png)",
        "borderImageSlice": "3 3 2 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.4rem 0.6rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.6rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.6rem"
      }
    ]
  },
  "/hbui/assets/recipe_slot_default-746609469c3250827a81.png": {
    "textureUrl": "/hbui/assets/recipe_slot_default-746609469c3250827a81.png",
    "filename": "recipe_slot_default-746609469c3250827a81.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_slot_default-746609469c3250827a81.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .recipeBook",
        "tokenPrefix": "--containerItemDefault",
        "textureUrl": "/hbui/assets/recipe_slot_default-746609469c3250827a81.png",
        "borderImageSource": "url(/hbui/assets/recipe_slot_default-746609469c3250827a81.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/recipe_slot_default_hover-49ff582df50f6f10d56e.png": {
    "textureUrl": "/hbui/assets/recipe_slot_default_hover-49ff582df50f6f10d56e.png",
    "filename": "recipe_slot_default_hover-49ff582df50f6f10d56e.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_slot_default_hover-49ff582df50f6f10d56e.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .recipeBook",
        "tokenPrefix": "--containerItemHighlight",
        "textureUrl": "/hbui/assets/recipe_slot_default_hover-49ff582df50f6f10d56e.png",
        "borderImageSource": "url(/hbui/assets/recipe_slot_default_hover-49ff582df50f6f10d56e.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/recipe_slot_disabled-740fe137a6f3b9cf8a7b.png": {
    "textureUrl": "/hbui/assets/recipe_slot_disabled-740fe137a6f3b9cf8a7b.png",
    "filename": "recipe_slot_disabled-740fe137a6f3b9cf8a7b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_slot_disabled-740fe137a6f3b9cf8a7b.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .recipeBook",
        "tokenPrefix": "--containerItemDisabledDefault",
        "textureUrl": "/hbui/assets/recipe_slot_disabled-740fe137a6f3b9cf8a7b.png",
        "borderImageSource": "url(/hbui/assets/recipe_slot_disabled-740fe137a6f3b9cf8a7b.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/recipe_slot_disabled_hover-045290ce93c930019ba6.png": {
    "textureUrl": "/hbui/assets/recipe_slot_disabled_hover-045290ce93c930019ba6.png",
    "filename": "recipe_slot_disabled_hover-045290ce93c930019ba6.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_slot_disabled_hover-045290ce93c930019ba6.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .recipeBook",
        "tokenPrefix": "--containerItemDisabledHighlight",
        "textureUrl": "/hbui/assets/recipe_slot_disabled_hover-045290ce93c930019ba6.png",
        "borderImageSource": "url(/hbui/assets/recipe_slot_disabled_hover-045290ce93c930019ba6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/recipe_slot_selected-e5b6520fa017a1c24075.png": {
    "textureUrl": "/hbui/assets/recipe_slot_selected-e5b6520fa017a1c24075.png",
    "filename": "recipe_slot_selected-e5b6520fa017a1c24075.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_slot_selected-e5b6520fa017a1c24075.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemSelectedDefault",
        "textureUrl": "/hbui/assets/recipe_slot_selected-e5b6520fa017a1c24075.png",
        "borderImageSource": "url(/hbui/assets/recipe_slot_selected-e5b6520fa017a1c24075.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/recipe_slot_selected_hover-6b531c4d547475fc2d65.png": {
    "textureUrl": "/hbui/assets/recipe_slot_selected_hover-6b531c4d547475fc2d65.png",
    "filename": "recipe_slot_selected_hover-6b531c4d547475fc2d65.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/recipe_slot_selected_hover-6b531c4d547475fc2d65.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemSelectedHighlight",
        "textureUrl": "/hbui/assets/recipe_slot_selected_hover-6b531c4d547475fc2d65.png",
        "borderImageSource": "url(/hbui/assets/recipe_slot_selected_hover-6b531c4d547475fc2d65.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/screen-safe-area-border-a17c15d1d3ebc9875307.png": {
    "textureUrl": "/hbui/assets/screen-safe-area-border-a17c15d1d3ebc9875307.png",
    "filename": "screen-safe-area-border-a17c15d1d3ebc9875307.png",
    "layers": [
      "direct-css"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/screen-safe-area-border-a17c15d1d3ebc9875307.png)",
      "borderImageSlice": "28 28 28 28 fill",
      "borderImageWidth": "2.8rem"
    },
    "usages": [
      {
        "layer": "direct-css",
        "selector": ".f6e6ef84926466fc1188",
        "tokenPrefix": "index-9694a7298a901e20d2f8.css",
        "textureUrl": "/hbui/assets/screen-safe-area-border-a17c15d1d3ebc9875307.png",
        "borderImageSource": "url(/hbui/assets/screen-safe-area-border-a17c15d1d3ebc9875307.png)",
        "borderImageSlice": "28 28 28 28 fill",
        "borderImageWidth": "2.8rem"
      }
    ]
  },
  "/hbui/assets/scrollbar_thumb-3a10dd65c89766af7a29.png": {
    "textureUrl": "/hbui/assets/scrollbar_thumb-3a10dd65c89766af7a29.png",
    "filename": "scrollbar_thumb-3a10dd65c89766af7a29.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollbar_thumb-3a10dd65c89766af7a29.png)",
      "borderImageSlice": "4 4 4 4 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--scrollviewThumb",
        "textureUrl": "/hbui/assets/scrollbar_thumb-3a10dd65c89766af7a29.png",
        "borderImageSource": "url(/hbui/assets/scrollbar_thumb-3a10dd65c89766af7a29.png)",
        "borderImageSlice": "4 4 4 4 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/scrollbar_track-d01ba4a67a6762b1ff7b.png": {
    "textureUrl": "/hbui/assets/scrollbar_track-d01ba4a67a6762b1ff7b.png",
    "filename": "scrollbar_track-d01ba4a67a6762b1ff7b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollbar_track-d01ba4a67a6762b1ff7b.png)",
      "borderImageSlice": "2 4 2 4 fill",
      "borderImageWidth": "0.2rem 0.4rem 0.2rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--scrollviewTrack",
        "textureUrl": "/hbui/assets/scrollbar_track-d01ba4a67a6762b1ff7b.png",
        "borderImageSource": "url(/hbui/assets/scrollbar_track-d01ba4a67a6762b1ff7b.png)",
        "borderImageSlice": "2 4 2 4 fill",
        "borderImageWidth": "0.2rem 0.4rem 0.2rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_barrel-24d9ceb44f4794a5ec18.png": {
    "textureUrl": "/hbui/assets/scrollview_border_barrel-24d9ceb44f4794a5ec18.png",
    "filename": "scrollview_border_barrel-24d9ceb44f4794a5ec18.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_barrel-24d9ceb44f4794a5ec18.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .barrel",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_barrel-24d9ceb44f4794a5ec18.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_barrel-24d9ceb44f4794a5ec18.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_blast_furnace-37e5bb17b70287a78df6.png": {
    "textureUrl": "/hbui/assets/scrollview_border_blast_furnace-37e5bb17b70287a78df6.png",
    "filename": "scrollview_border_blast_furnace-37e5bb17b70287a78df6.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_blast_furnace-37e5bb17b70287a78df6.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .blastFurnace",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_blast_furnace-37e5bb17b70287a78df6.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_blast_furnace-37e5bb17b70287a78df6.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_chest-a6e95f9e8120c3999845.png": {
    "textureUrl": "/hbui/assets/scrollview_border_chest-a6e95f9e8120c3999845.png",
    "filename": "scrollview_border_chest-a6e95f9e8120c3999845.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_chest-a6e95f9e8120c3999845.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .chest,.gameplay .trappedChest",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_chest-a6e95f9e8120c3999845.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_chest-a6e95f9e8120c3999845.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_copper_chest_exposed-a6271df65e506f63f1a4.png": {
    "textureUrl": "/hbui/assets/scrollview_border_copper_chest_exposed-a6271df65e506f63f1a4.png",
    "filename": "scrollview_border_copper_chest_exposed-a6271df65e506f63f1a4.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_exposed-a6271df65e506f63f1a4.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestExposed",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_copper_chest_exposed-a6271df65e506f63f1a4.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_exposed-a6271df65e506f63f1a4.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_copper_chest_normal-fd595f28cb1e4b719adc.png": {
    "textureUrl": "/hbui/assets/scrollview_border_copper_chest_normal-fd595f28cb1e4b719adc.png",
    "filename": "scrollview_border_copper_chest_normal-fd595f28cb1e4b719adc.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_normal-fd595f28cb1e4b719adc.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChest",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_copper_chest_normal-fd595f28cb1e4b719adc.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_normal-fd595f28cb1e4b719adc.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_copper_chest_oxidized-4e68d22d479b3253fa33.png": {
    "textureUrl": "/hbui/assets/scrollview_border_copper_chest_oxidized-4e68d22d479b3253fa33.png",
    "filename": "scrollview_border_copper_chest_oxidized-4e68d22d479b3253fa33.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_oxidized-4e68d22d479b3253fa33.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestOxidized",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_copper_chest_oxidized-4e68d22d479b3253fa33.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_oxidized-4e68d22d479b3253fa33.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_copper_chest_weathered-1268e01cd8d10b592c36.png": {
    "textureUrl": "/hbui/assets/scrollview_border_copper_chest_weathered-1268e01cd8d10b592c36.png",
    "filename": "scrollview_border_copper_chest_weathered-1268e01cd8d10b592c36.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_weathered-1268e01cd8d10b592c36.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .copperChestWeathered",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_copper_chest_weathered-1268e01cd8d10b592c36.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_copper_chest_weathered-1268e01cd8d10b592c36.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_dark-4eabcd9562ef6d37950f.png": {
    "textureUrl": "/hbui/assets/scrollview_border_dark-4eabcd9562ef6d37950f.png",
    "filename": "scrollview_border_dark-4eabcd9562ef6d37950f.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_dark-4eabcd9562ef6d37950f.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .dark",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_dark-4eabcd9562ef6d37950f.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_dark-4eabcd9562ef6d37950f.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_default-db7d2df1067c12b2b2b5.png": {
    "textureUrl": "/hbui/assets/scrollview_border_default-db7d2df1067c12b2b2b5.png",
    "filename": "scrollview_border_default-db7d2df1067c12b2b2b5.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_default-db7d2df1067c12b2b2b5.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_default-db7d2df1067c12b2b2b5.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_default-db7d2df1067c12b2b2b5.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_ender_chest-11b481b3c5705c45a6e7.png": {
    "textureUrl": "/hbui/assets/scrollview_border_ender_chest-11b481b3c5705c45a6e7.png",
    "filename": "scrollview_border_ender_chest-11b481b3c5705c45a6e7.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_ender_chest-11b481b3c5705c45a6e7.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .enderChest",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_ender_chest-11b481b3c5705c45a6e7.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_ender_chest-11b481b3c5705c45a6e7.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_furnace-adb3cfd44198c71890d0.png": {
    "textureUrl": "/hbui/assets/scrollview_border_furnace-adb3cfd44198c71890d0.png",
    "filename": "scrollview_border_furnace-adb3cfd44198c71890d0.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_furnace-adb3cfd44198c71890d0.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .furnace",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_furnace-adb3cfd44198c71890d0.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_furnace-adb3cfd44198c71890d0.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_recipe_book-599c778f85de47123384.png": {
    "textureUrl": "/hbui/assets/scrollview_border_recipe_book-599c778f85de47123384.png",
    "filename": "scrollview_border_recipe_book-599c778f85de47123384.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_recipe_book-599c778f85de47123384.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--recipeBookGrid",
        "textureUrl": "/hbui/assets/scrollview_border_recipe_book-599c778f85de47123384.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_recipe_book-599c778f85de47123384.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_black-048c2792db3676f2a997.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_black-048c2792db3676f2a997.png",
    "filename": "scrollview_border_shulker_box_black-048c2792db3676f2a997.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_black-048c2792db3676f2a997.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBlack",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_black-048c2792db3676f2a997.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_black-048c2792db3676f2a997.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_blue-871809eb13b1c97dbcc8.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_blue-871809eb13b1c97dbcc8.png",
    "filename": "scrollview_border_shulker_box_blue-871809eb13b1c97dbcc8.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_blue-871809eb13b1c97dbcc8.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBlue",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_blue-871809eb13b1c97dbcc8.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_blue-871809eb13b1c97dbcc8.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_brown-1efbd04dfd4c423a8dfb.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_brown-1efbd04dfd4c423a8dfb.png",
    "filename": "scrollview_border_shulker_box_brown-1efbd04dfd4c423a8dfb.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_brown-1efbd04dfd4c423a8dfb.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxBrown",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_brown-1efbd04dfd4c423a8dfb.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_brown-1efbd04dfd4c423a8dfb.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_cyan-a6caed2944adbf3eb373.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_cyan-a6caed2944adbf3eb373.png",
    "filename": "scrollview_border_shulker_box_cyan-a6caed2944adbf3eb373.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_cyan-a6caed2944adbf3eb373.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxCyan",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_cyan-a6caed2944adbf3eb373.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_cyan-a6caed2944adbf3eb373.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_default-94f7f0ea91c6ec7b9a5a.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_default-94f7f0ea91c6ec7b9a5a.png",
    "filename": "scrollview_border_shulker_box_default-94f7f0ea91c6ec7b9a5a.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_default-94f7f0ea91c6ec7b9a5a.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBox",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_default-94f7f0ea91c6ec7b9a5a.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_default-94f7f0ea91c6ec7b9a5a.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_gray-5e674c1cfb59ef31a2b0.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_gray-5e674c1cfb59ef31a2b0.png",
    "filename": "scrollview_border_shulker_box_gray-5e674c1cfb59ef31a2b0.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_gray-5e674c1cfb59ef31a2b0.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxGray",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_gray-5e674c1cfb59ef31a2b0.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_gray-5e674c1cfb59ef31a2b0.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_green-0fc6aa6c957c42537ae1.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_green-0fc6aa6c957c42537ae1.png",
    "filename": "scrollview_border_shulker_box_green-0fc6aa6c957c42537ae1.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_green-0fc6aa6c957c42537ae1.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxGreen",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_green-0fc6aa6c957c42537ae1.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_green-0fc6aa6c957c42537ae1.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_light_blue-c55350695cca354816cb.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_light_blue-c55350695cca354816cb.png",
    "filename": "scrollview_border_shulker_box_light_blue-c55350695cca354816cb.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_light_blue-c55350695cca354816cb.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLightBlue",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_light_blue-c55350695cca354816cb.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_light_blue-c55350695cca354816cb.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_light_gray-f18987f87b6753d70c36.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_light_gray-f18987f87b6753d70c36.png",
    "filename": "scrollview_border_shulker_box_light_gray-f18987f87b6753d70c36.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_light_gray-f18987f87b6753d70c36.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLightGray",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_light_gray-f18987f87b6753d70c36.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_light_gray-f18987f87b6753d70c36.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_lime-8026381b94fcc56d2d59.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_lime-8026381b94fcc56d2d59.png",
    "filename": "scrollview_border_shulker_box_lime-8026381b94fcc56d2d59.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_lime-8026381b94fcc56d2d59.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxLime",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_lime-8026381b94fcc56d2d59.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_lime-8026381b94fcc56d2d59.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_magenta-e9a7e37d9a53d6f7201c.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_magenta-e9a7e37d9a53d6f7201c.png",
    "filename": "scrollview_border_shulker_box_magenta-e9a7e37d9a53d6f7201c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_magenta-e9a7e37d9a53d6f7201c.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxMagenta",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_magenta-e9a7e37d9a53d6f7201c.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_magenta-e9a7e37d9a53d6f7201c.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_orange-984c622173dee9c09f5d.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_orange-984c622173dee9c09f5d.png",
    "filename": "scrollview_border_shulker_box_orange-984c622173dee9c09f5d.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_orange-984c622173dee9c09f5d.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxOrange",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_orange-984c622173dee9c09f5d.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_orange-984c622173dee9c09f5d.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_pink-898c26196c6fd794fc39.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_pink-898c26196c6fd794fc39.png",
    "filename": "scrollview_border_shulker_box_pink-898c26196c6fd794fc39.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_pink-898c26196c6fd794fc39.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxPink",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_pink-898c26196c6fd794fc39.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_pink-898c26196c6fd794fc39.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_purple-74896e72e16080213803.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_purple-74896e72e16080213803.png",
    "filename": "scrollview_border_shulker_box_purple-74896e72e16080213803.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_purple-74896e72e16080213803.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxPurple",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_purple-74896e72e16080213803.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_purple-74896e72e16080213803.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_red-84959f7393b3967b4db1.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_red-84959f7393b3967b4db1.png",
    "filename": "scrollview_border_shulker_box_red-84959f7393b3967b4db1.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_red-84959f7393b3967b4db1.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxRed",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_red-84959f7393b3967b4db1.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_red-84959f7393b3967b4db1.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_white-e4816bc4681e62ae71b4.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_white-e4816bc4681e62ae71b4.png",
    "filename": "scrollview_border_shulker_box_white-e4816bc4681e62ae71b4.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_white-e4816bc4681e62ae71b4.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxWhite",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_white-e4816bc4681e62ae71b4.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_white-e4816bc4681e62ae71b4.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_shulker_box_yellow-4f2867f52158ca3271b9.png": {
    "textureUrl": "/hbui/assets/scrollview_border_shulker_box_yellow-4f2867f52158ca3271b9.png",
    "filename": "scrollview_border_shulker_box_yellow-4f2867f52158ca3271b9.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_yellow-4f2867f52158ca3271b9.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .shulkerBoxYellow",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_shulker_box_yellow-4f2867f52158ca3271b9.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_shulker_box_yellow-4f2867f52158ca3271b9.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/scrollview_border_smoker-adb3cfd44198c71890d0.png": {
    "textureUrl": "/hbui/assets/scrollview_border_smoker-adb3cfd44198c71890d0.png",
    "filename": "scrollview_border_smoker-adb3cfd44198c71890d0.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/scrollview_border_smoker-adb3cfd44198c71890d0.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .smoker",
        "tokenPrefix": "--scrollview",
        "textureUrl": "/hbui/assets/scrollview_border_smoker-adb3cfd44198c71890d0.png",
        "borderImageSource": "url(/hbui/assets/scrollview_border_smoker-adb3cfd44198c71890d0.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/tabBar_neutral_default-40e26ac9318c12909f42.png": {
    "textureUrl": "/hbui/assets/tabBar_neutral_default-40e26ac9318c12909f42.png",
    "filename": "tabBar_neutral_default-40e26ac9318c12909f42.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/tabBar_neutral_default-40e26ac9318c12909f42.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--tabBarNeutralDefault",
        "textureUrl": "/hbui/assets/tabBar_neutral_default-40e26ac9318c12909f42.png",
        "borderImageSource": "url(/hbui/assets/tabBar_neutral_default-40e26ac9318c12909f42.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/tabBar_neutral_default_focused-812a9fcda5a4e49d93d5.png": {
    "textureUrl": "/hbui/assets/tabBar_neutral_default_focused-812a9fcda5a4e49d93d5.png",
    "filename": "tabBar_neutral_default_focused-812a9fcda5a4e49d93d5.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/tabBar_neutral_default_focused-812a9fcda5a4e49d93d5.png)",
      "borderImageSlice": "3 3 5 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--tabBarNeutralFocused",
        "textureUrl": "/hbui/assets/tabBar_neutral_default_focused-812a9fcda5a4e49d93d5.png",
        "borderImageSource": "url(/hbui/assets/tabBar_neutral_default_focused-812a9fcda5a4e49d93d5.png)",
        "borderImageSlice": "3 3 5 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 1rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "1rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/tabBar_neutral_hovered-b73d7029874500714b0f.png": {
    "textureUrl": "/hbui/assets/tabBar_neutral_hovered-b73d7029874500714b0f.png",
    "filename": "tabBar_neutral_hovered-b73d7029874500714b0f.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/tabBar_neutral_hovered-b73d7029874500714b0f.png)",
      "borderImageSlice": "2 2 4 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--tabBarNeutralHovered",
        "textureUrl": "/hbui/assets/tabBar_neutral_hovered-b73d7029874500714b0f.png",
        "borderImageSource": "url(/hbui/assets/tabBar_neutral_hovered-b73d7029874500714b0f.png)",
        "borderImageSlice": "2 2 4 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.8rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.8rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/tabBar_neutral_pressed-9d14d8d1343a1fc3836d.png": {
    "textureUrl": "/hbui/assets/tabBar_neutral_pressed-9d14d8d1343a1fc3836d.png",
    "filename": "tabBar_neutral_pressed-9d14d8d1343a1fc3836d.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/tabBar_neutral_pressed-9d14d8d1343a1fc3836d.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--tabBarNeutralPressed",
        "textureUrl": "/hbui/assets/tabBar_neutral_pressed-9d14d8d1343a1fc3836d.png",
        "borderImageSource": "url(/hbui/assets/tabBar_neutral_pressed-9d14d8d1343a1fc3836d.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/tabBar_neutral_pressed_focused-c05012af3863c527b0a2.png": {
    "textureUrl": "/hbui/assets/tabBar_neutral_pressed_focused-c05012af3863c527b0a2.png",
    "filename": "tabBar_neutral_pressed_focused-c05012af3863c527b0a2.png",
    "layers": [
      "menus-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/tabBar_neutral_pressed_focused-c05012af3863c527b0a2.png)",
      "borderImageSlice": "3 3 3 3 fill",
      "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
      "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem"
    },
    "usages": [
      {
        "layer": "menus-theme",
        "selector": ".menus",
        "tokenPrefix": "--tabBarNeutralPressedFocused",
        "textureUrl": "/hbui/assets/tabBar_neutral_pressed_focused-c05012af3863c527b0a2.png",
        "borderImageSource": "url(/hbui/assets/tabBar_neutral_pressed_focused-c05012af3863c527b0a2.png)",
        "borderImageSlice": "3 3 3 3 fill",
        "borderImageWidth": "0.6rem 0.6rem 0.6rem 0.6rem",
        "borderImageOutset": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderTopWidth": "0.6rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.6rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/text_box_white-0accda1a65f29e021c29.png": {
    "textureUrl": "/hbui/assets/text_box_white-0accda1a65f29e021c29.png",
    "filename": "text_box_white-0accda1a65f29e021c29.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_box_white-0accda1a65f29e021c29.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--textBox",
        "textureUrl": "/hbui/assets/text_box_white-0accda1a65f29e021c29.png",
        "borderImageSource": "url(/hbui/assets/text_box_white-0accda1a65f29e021c29.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png": {
    "textureUrl": "/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png",
    "filename": "text_field_anvil_default-06455f6c8da69ac713e4.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--baseTextFieldDefault",
        "textureUrl": "/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png",
        "borderImageSource": "url(/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--baseTextFieldFilled",
        "textureUrl": "/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png",
        "borderImageSource": "url(/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--baseTextFieldSelected",
        "textureUrl": "/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png",
        "borderImageSource": "url(/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/text_field_anvil_disabled-5558e1a04e4462abd06d.png": {
    "textureUrl": "/hbui/assets/text_field_anvil_disabled-5558e1a04e4462abd06d.png",
    "filename": "text_field_anvil_disabled-5558e1a04e4462abd06d.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_field_anvil_disabled-5558e1a04e4462abd06d.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--baseTextFieldDisabled",
        "textureUrl": "/hbui/assets/text_field_anvil_disabled-5558e1a04e4462abd06d.png",
        "borderImageSource": "url(/hbui/assets/text_field_anvil_disabled-5558e1a04e4462abd06d.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/text_field_anvil_focus-7a3e319cf9e480962828.png": {
    "textureUrl": "/hbui/assets/text_field_anvil_focus-7a3e319cf9e480962828.png",
    "filename": "text_field_anvil_focus-7a3e319cf9e480962828.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_field_anvil_focus-7a3e319cf9e480962828.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--baseTextFieldFocused",
        "textureUrl": "/hbui/assets/text_field_anvil_focus-7a3e319cf9e480962828.png",
        "borderImageSource": "url(/hbui/assets/text_field_anvil_focus-7a3e319cf9e480962828.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/text_field_anvil_hover-7999b5a894b9bf785d15.png": {
    "textureUrl": "/hbui/assets/text_field_anvil_hover-7999b5a894b9bf785d15.png",
    "filename": "text_field_anvil_hover-7999b5a894b9bf785d15.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_field_anvil_hover-7999b5a894b9bf785d15.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--baseTextFieldHovered",
        "textureUrl": "/hbui/assets/text_field_anvil_hover-7999b5a894b9bf785d15.png",
        "borderImageSource": "url(/hbui/assets/text_field_anvil_hover-7999b5a894b9bf785d15.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png": {
    "textureUrl": "/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png",
    "filename": "text_field_menus_default-33dae40b27666a85cc6e.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png)"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .menus",
        "tokenPrefix": "--baseTextFieldDefault",
        "textureUrl": "/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png",
        "borderImageSource": "url(/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png)"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .menus",
        "tokenPrefix": "--baseTextFieldFocused",
        "textureUrl": "/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png",
        "borderImageSource": "url(/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png)"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .menus",
        "tokenPrefix": "--baseTextFieldHovered",
        "textureUrl": "/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png",
        "borderImageSource": "url(/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png)"
      }
    ]
  },
  "/hbui/assets/text_field_menus_disabled-86df31e712ae0ecee323.png": {
    "textureUrl": "/hbui/assets/text_field_menus_disabled-86df31e712ae0ecee323.png",
    "filename": "text_field_menus_disabled-86df31e712ae0ecee323.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_field_menus_disabled-86df31e712ae0ecee323.png)"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .menus",
        "tokenPrefix": "--baseTextFieldDisabled",
        "textureUrl": "/hbui/assets/text_field_menus_disabled-86df31e712ae0ecee323.png",
        "borderImageSource": "url(/hbui/assets/text_field_menus_disabled-86df31e712ae0ecee323.png)"
      }
    ]
  },
  "/hbui/assets/text_field_menus_focus-ded2646cb69de9874f0d.png": {
    "textureUrl": "/hbui/assets/text_field_menus_focus-ded2646cb69de9874f0d.png",
    "filename": "text_field_menus_focus-ded2646cb69de9874f0d.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_field_menus_focus-ded2646cb69de9874f0d.png)"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .menus",
        "tokenPrefix": "--baseTextFieldSelected",
        "textureUrl": "/hbui/assets/text_field_menus_focus-ded2646cb69de9874f0d.png",
        "borderImageSource": "url(/hbui/assets/text_field_menus_focus-ded2646cb69de9874f0d.png)"
      }
    ]
  },
  "/hbui/assets/text_field_recipe_book_default-03662e4f13cb972d1cc2.png": {
    "textureUrl": "/hbui/assets/text_field_recipe_book_default-03662e4f13cb972d1cc2.png",
    "filename": "text_field_recipe_book_default-03662e4f13cb972d1cc2.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_field_recipe_book_default-03662e4f13cb972d1cc2.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .recipeBook",
        "tokenPrefix": "--baseTextFieldFilled",
        "textureUrl": "/hbui/assets/text_field_recipe_book_default-03662e4f13cb972d1cc2.png",
        "borderImageSource": "url(/hbui/assets/text_field_recipe_book_default-03662e4f13cb972d1cc2.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png": {
    "textureUrl": "/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png",
    "filename": "text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .recipeBook",
        "tokenPrefix": "--baseTextFieldDefault",
        "textureUrl": "/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png",
        "borderImageSource": "url(/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .recipeBook",
        "tokenPrefix": "--baseTextFieldDisabled",
        "textureUrl": "/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png",
        "borderImageSource": "url(/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      },
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .recipeBook",
        "tokenPrefix": "--baseTextFieldSelected",
        "textureUrl": "/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png",
        "borderImageSource": "url(/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/text_field_recipe_book_focus-3e8969273f6668b478c5.png": {
    "textureUrl": "/hbui/assets/text_field_recipe_book_focus-3e8969273f6668b478c5.png",
    "filename": "text_field_recipe_book_focus-3e8969273f6668b478c5.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_field_recipe_book_focus-3e8969273f6668b478c5.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .recipeBook",
        "tokenPrefix": "--baseTextFieldFocused",
        "textureUrl": "/hbui/assets/text_field_recipe_book_focus-3e8969273f6668b478c5.png",
        "borderImageSource": "url(/hbui/assets/text_field_recipe_book_focus-3e8969273f6668b478c5.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/text_field_recipe_book_hover-0c8633bccf8b89505af2.png": {
    "textureUrl": "/hbui/assets/text_field_recipe_book_hover-0c8633bccf8b89505af2.png",
    "filename": "text_field_recipe_book_hover-0c8633bccf8b89505af2.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/text_field_recipe_book_hover-0c8633bccf8b89505af2.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay .recipeBook",
        "tokenPrefix": "--baseTextFieldHovered",
        "textureUrl": "/hbui/assets/text_field_recipe_book_hover-0c8633bccf8b89505af2.png",
        "borderImageSource": "url(/hbui/assets/text_field_recipe_book_hover-0c8633bccf8b89505af2.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  },
  "/hbui/assets/tooltip-08949a8857b12050427b.png": {
    "textureUrl": "/hbui/assets/tooltip-08949a8857b12050427b.png",
    "filename": "tooltip-08949a8857b12050427b.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/tooltip-08949a8857b12050427b.png)",
      "borderImageSlice": "2 2 2 2 fill",
      "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--tooltip",
        "textureUrl": "/hbui/assets/tooltip-08949a8857b12050427b.png",
        "borderImageSource": "url(/hbui/assets/tooltip-08949a8857b12050427b.png)",
        "borderImageSlice": "2 2 2 2 fill",
        "borderImageWidth": "0.4rem 0.4rem 0.4rem 0.4rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.4rem",
        "borderRightWidth": "0.4rem",
        "borderBottomWidth": "0.4rem",
        "borderLeftWidth": "0.4rem"
      }
    ]
  },
  "/hbui/assets/touch_selection-dce3bdba6c6eed1ada2c.png": {
    "textureUrl": "/hbui/assets/touch_selection-dce3bdba6c6eed1ada2c.png",
    "filename": "touch_selection-dce3bdba6c6eed1ada2c.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/touch_selection-dce3bdba6c6eed1ada2c.png)",
      "borderImageSlice": "6 6 6 6 fill",
      "borderImageWidth": "1.2rem 1.2rem 1.2rem 1.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerItemTouchSelection",
        "textureUrl": "/hbui/assets/touch_selection-dce3bdba6c6eed1ada2c.png",
        "borderImageSource": "url(/hbui/assets/touch_selection-dce3bdba6c6eed1ada2c.png)",
        "borderImageSlice": "6 6 6 6 fill",
        "borderImageWidth": "1.2rem 1.2rem 1.2rem 1.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "1.2rem",
        "borderRightWidth": "1.2rem",
        "borderBottomWidth": "1.2rem",
        "borderLeftWidth": "1.2rem"
      }
    ]
  },
  "/hbui/assets/viewport_bg_dark-0231e6aa48b98bc0f5fe.png": {
    "textureUrl": "/hbui/assets/viewport_bg_dark-0231e6aa48b98bc0f5fe.png",
    "filename": "viewport_bg_dark-0231e6aa48b98bc0f5fe.png",
    "layers": [
      "gameplay-theme"
    ],
    "defaultSpec": {
      "borderImageSource": "url(/hbui/assets/viewport_bg_dark-0231e6aa48b98bc0f5fe.png)",
      "borderImageSlice": "1 1 1 1 fill",
      "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
      "borderImageOutset": "0 0 0 0"
    },
    "usages": [
      {
        "layer": "gameplay-theme",
        "selector": ".gameplay",
        "tokenPrefix": "--containerPaperdoll",
        "textureUrl": "/hbui/assets/viewport_bg_dark-0231e6aa48b98bc0f5fe.png",
        "borderImageSource": "url(/hbui/assets/viewport_bg_dark-0231e6aa48b98bc0f5fe.png)",
        "borderImageSlice": "1 1 1 1 fill",
        "borderImageWidth": "0.2rem 0.2rem 0.2rem 0.2rem",
        "borderImageOutset": "0 0 0 0",
        "borderTopWidth": "0.2rem",
        "borderRightWidth": "0.2rem",
        "borderBottomWidth": "0.2rem",
        "borderLeftWidth": "0.2rem"
      }
    ]
  }
} as const;

export const NINE_SLICE_TEXTURE_URLS: readonly string[] = [
  "/hbui/assets/baseTextField_default-33dae40b27666a85cc6e.png",
  "/hbui/assets/baseTextField_disabled-86df31e712ae0ecee323.png",
  "/hbui/assets/baseTextField_focused-ded2646cb69de9874f0d.png",
  "/hbui/assets/baseTextField_recessed_default-48a9c2e4290685976110.png",
  "/hbui/assets/baseTextField_recessed_focused-3cceab2cbc0e404f8144.png",
  "/hbui/assets/bubble_action_default-bbef25eabe79ed131a72.png",
  "/hbui/assets/bundle_item_slot_black-6c9d8705fae4bedf2260.png",
  "/hbui/assets/bundle_item_slot_black_hover-7993a150616ae5723760.png",
  "/hbui/assets/bundle_item_slot_blue-fcf5c706b789923127a9.png",
  "/hbui/assets/bundle_item_slot_blue_hover-5466289251758c89f6ca.png",
  "/hbui/assets/bundle_item_slot_brown-240d26f52a6732fbe28d.png",
  "/hbui/assets/bundle_item_slot_brown_hover-1c3c66d1e82835d8e86a.png",
  "/hbui/assets/bundle_item_slot_cyan-dd38a8ff35c58b8b45a1.png",
  "/hbui/assets/bundle_item_slot_cyan_hover-b248ade5137c7671cbd0.png",
  "/hbui/assets/bundle_item_slot_default-563017fcc434a02db028.png",
  "/hbui/assets/bundle_item_slot_default_hover-f568515d07c0d0040cc4.png",
  "/hbui/assets/bundle_item_slot_gray-152b818b2bc473864acd.png",
  "/hbui/assets/bundle_item_slot_gray_hover-7975e39b5add9528377f.png",
  "/hbui/assets/bundle_item_slot_green-e764a2c636d05f3c56e4.png",
  "/hbui/assets/bundle_item_slot_green_hover-db7c48ec9f115bb3f006.png",
  "/hbui/assets/bundle_item_slot_light_blue-014ac97c70922465ef8b.png",
  "/hbui/assets/bundle_item_slot_light_blue_hover-438413a8de93f12fb5a2.png",
  "/hbui/assets/bundle_item_slot_light_gray-9985948d8d134f79a4f6.png",
  "/hbui/assets/bundle_item_slot_light_gray_hover-7c5d48f4b3249263e292.png",
  "/hbui/assets/bundle_item_slot_lime-490536de198aaa4ba4be.png",
  "/hbui/assets/bundle_item_slot_lime_hover-7baf703fd441fd573d35.png",
  "/hbui/assets/bundle_item_slot_magenta-76288e006a511949709d.png",
  "/hbui/assets/bundle_item_slot_magenta_hover-d156decb83110ca6aff6.png",
  "/hbui/assets/bundle_item_slot_orange-1f3f59524781583f5853.png",
  "/hbui/assets/bundle_item_slot_orange_hover-5e9d92225c9272907636.png",
  "/hbui/assets/bundle_item_slot_pink-a4547082a7ddf0e5ca46.png",
  "/hbui/assets/bundle_item_slot_pink_hover-bc4c47a31083181ec89e.png",
  "/hbui/assets/bundle_item_slot_purple-b54f9c802b204294f899.png",
  "/hbui/assets/bundle_item_slot_purple_hover-10953fedd84856e438c2.png",
  "/hbui/assets/bundle_item_slot_red-5c2fd600c13d79dc1f1b.png",
  "/hbui/assets/bundle_item_slot_red_hover-792479629765bfd4aa54.png",
  "/hbui/assets/bundle_item_slot_white-3f995aa77f292e71d7a3.png",
  "/hbui/assets/bundle_item_slot_white_hover-7b46d5d97cd1c6cf217c.png",
  "/hbui/assets/bundle_item_slot_yellow-4a1a72d4d5cbe35b6819.png",
  "/hbui/assets/bundle_item_slot_yellow_hover-fc1e4021938ad68ecc25.png",
  "/hbui/assets/bundle_panel_black-9340164c65c7d3441fc9.png",
  "/hbui/assets/bundle_panel_blue-cdcf75dd551469ad43a1.png",
  "/hbui/assets/bundle_panel_brown-b09abbf919090660ce12.png",
  "/hbui/assets/bundle_panel_cyan-f6739a4ee4d4fd47da38.png",
  "/hbui/assets/bundle_panel_default-116cd44e3a3e0320efc4.png",
  "/hbui/assets/bundle_panel_gray-e5950ca642768288a958.png",
  "/hbui/assets/bundle_panel_green-880bd5f5280d4634b572.png",
  "/hbui/assets/bundle_panel_light_blue-ca16e58f49c6eabd428f.png",
  "/hbui/assets/bundle_panel_light_gray-25adf873e2d0cbe6d66f.png",
  "/hbui/assets/bundle_panel_lime-fe38001ada08e47a0ed0.png",
  "/hbui/assets/bundle_panel_magenta-71ac322f76a7321d0c1b.png",
  "/hbui/assets/bundle_panel_orange-dfca9fa6c2ee858a4a0b.png",
  "/hbui/assets/bundle_panel_pink-a42d82c394e3504dbb31.png",
  "/hbui/assets/bundle_panel_purple-52044d4a32d41c17f086.png",
  "/hbui/assets/bundle_panel_red-d46e02beaf59213a2558.png",
  "/hbui/assets/bundle_panel_white-afd90cf2da18c09f0ee1.png",
  "/hbui/assets/bundle_panel_yellow-80f0c4f5dd63904201b3.png",
  "/hbui/assets/buttonDefault-7a6e2edf98a626b182c2.png",
  "/hbui/assets/buttonDisabled-7f8ff81ef127119ae6bb.png",
  "/hbui/assets/buttonHovered-f1d140342ce6f9a97116.png",
  "/hbui/assets/buttonPressed-d6896b0acebaf542c5df.png",
  "/hbui/assets/calloutBanner_default-d47c1536b27a56dc8182.png",
  "/hbui/assets/container_anvil_slightly_damaged-42e24f765910b55d4464.png",
  "/hbui/assets/container_anvil_undamaged-42e24f765910b55d4464.png",
  "/hbui/assets/container_anvil_very_damaged-42e24f765910b55d4464.png",
  "/hbui/assets/container_barrel-5623230e52833ecc0491.png",
  "/hbui/assets/container_blast_furnace-cc2c8fca75b4123ffe4f.png",
  "/hbui/assets/container_chest-26cecb12be89abe0737f.png",
  "/hbui/assets/container_copper_chest_exposed-a6fdbc138b3ff8ec428f.png",
  "/hbui/assets/container_copper_chest_normal-1561f0e7d5e93039bd21.png",
  "/hbui/assets/container_copper_chest_oxidized-3b60bf6e4e8e375c35f9.png",
  "/hbui/assets/container_copper_chest_weathered-49240ade1750ec4f19c3.png",
  "/hbui/assets/container_dark-658979009a6b615d86f9.png",
  "/hbui/assets/container_default-975442d3d34584ba02bf.png",
  "/hbui/assets/container_ender_chest-5b4b7fe354feae17e34b.png",
  "/hbui/assets/container_furnace_input-ddcdacda8e17517488f9.png",
  "/hbui/assets/container_recipe_book-4adf95d528c65b561298.png",
  "/hbui/assets/container_shulker_box_black-c9571768f69a1b776e8b.png",
  "/hbui/assets/container_shulker_box_blue-27b2f140129ba31147d3.png",
  "/hbui/assets/container_shulker_box_brown-1eae496a27743382c73d.png",
  "/hbui/assets/container_shulker_box_cyan-fa605fdb271458c4c060.png",
  "/hbui/assets/container_shulker_box_default-ff9cf7c4ce9b77aae03e.png",
  "/hbui/assets/container_shulker_box_gray-78d3e291133c25afbb27.png",
  "/hbui/assets/container_shulker_box_green-9943651803f4e54d7c5c.png",
  "/hbui/assets/container_shulker_box_light_blue-55e0c85f0ec0235e1aa3.png",
  "/hbui/assets/container_shulker_box_light_gray-f95cfcecb5141696d3ac.png",
  "/hbui/assets/container_shulker_box_lime-7d7cb096dfad091f9618.png",
  "/hbui/assets/container_shulker_box_magenta-f2f19a23416f97dc83f0.png",
  "/hbui/assets/container_shulker_box_orange-90c4871390392869ddc3.png",
  "/hbui/assets/container_shulker_box_pink-dcc0ce9a7146777248db.png",
  "/hbui/assets/container_shulker_box_purple-cac5bfbdfbc6eed8f39a.png",
  "/hbui/assets/container_shulker_box_red-28070bf4e90b365833b4.png",
  "/hbui/assets/container_shulker_box_white-51aa425eacd86224255f.png",
  "/hbui/assets/container_shulker_box_yellow-4128a0ddb26013de565f.png",
  "/hbui/assets/container_smoker-45b68fb0cb0fbc0fbe4b.png",
  "/hbui/assets/container_workbench-c9bcbeb7c773a28071b5.png",
  "/hbui/assets/cursor_gamepad_brackets-b7955982c177fc5cd30e.png",
  "/hbui/assets/cursor_gamepad_brackets-dce3bdba6c6eed1ada2c.png",
  "/hbui/assets/cursor_gamepad_brackets_inverted-f685f29f5b559541fdd6.png",
  "/hbui/assets/detailed-card-7c80abcb49930a828a00.png",
  "/hbui/assets/detailed-card-action_default-1eacdbf7075ae21526da.png",
  "/hbui/assets/detailed-card-action_disabled-8dd883d650cd0ad144b2.png",
  "/hbui/assets/detailed-card-action_disabled_focused-b335a2c0b3fbda554a86.png",
  "/hbui/assets/detailed-card-action_focused-6b947cba4cdee937c3d4.png",
  "/hbui/assets/detailed-card-action_hovered-987e725848caeabcf02e.png",
  "/hbui/assets/detailed-card-action_pressed-375eebb4a4eea54b415f.png",
  "/hbui/assets/detailed-card-action_pressed_focused-a905f0b3cc3538b55f2d.png",
  "/hbui/assets/detailed-card-additional-action_default-bb25448c4bff7d9e0fd5.png",
  "/hbui/assets/detailed-card-additional-action_focused-b079a1825eb256e61c44.png",
  "/hbui/assets/detailed-card-additional-action_hovered-c2eacb29e052db2f0cc0.png",
  "/hbui/assets/detailed-card-additional-action_pressed-cc4a706dcab1406fe9dc.png",
  "/hbui/assets/detailed-card-additional-action_pressed_focused-df9f9b879e5ce495073d.png",
  "/hbui/assets/filterBar_action_default-d47c1536b27a56dc8182.png",
  "/hbui/assets/fuel_slot_flame_bg_blast_furnace-e5e0e22aeb0822d143b8.png",
  "/hbui/assets/fuel_slot_flame_bg_furnace-ec1792022067c1ab7e0c.png",
  "/hbui/assets/fuel_slot_flame_bg_smoker-ec1792022067c1ab7e0c.png",
  "/hbui/assets/fuel_slot_flame_fill_blast_furnace-74da4661ec5665539dbf.png",
  "/hbui/assets/fuel_slot_flame_fill_furnace-74da4661ec5665539dbf.png",
  "/hbui/assets/fuel_slot_flame_fill_smoker-74da4661ec5665539dbf.png",
  "/hbui/assets/hardcore-mode-border-21960a28069b65307dcd.png",
  "/hbui/assets/hardcore-mode-border-dead-841b901517f46b8adae8.png",
  "/hbui/assets/image-tab-pane-border-inactive-c915165513535c92a784.png",
  "/hbui/assets/image-tab-pane-card-content-border-2dfe6d3a5c871a55f30b.png",
  "/hbui/assets/item_slot_anvil-90af7f6c368b15135c5e.png",
  "/hbui/assets/item_slot_anvil_hover-f3cfc0fc2977ddb783f1.png",
  "/hbui/assets/item_slot_barrel-d81eda0bb1f7bd558824.png",
  "/hbui/assets/item_slot_barrel_hover-ed9ddb918510b2ae4d90.png",
  "/hbui/assets/item_slot_blast_furnace-f017fd21e71d05195046.png",
  "/hbui/assets/item_slot_blast_furnace_hover-18d1a2c9f7142ba04f6c.png",
  "/hbui/assets/item_slot_chest-9941a01875b258f54b14.png",
  "/hbui/assets/item_slot_chest_hover-33b79eb11b32fe6ba122.png",
  "/hbui/assets/item_slot_copper_chest_exposed-cd993d88b22ddc2a64e7.png",
  "/hbui/assets/item_slot_copper_chest_exposed_hover-b1faf48dfa0888770410.png",
  "/hbui/assets/item_slot_copper_chest_normal-81358b722779770a5292.png",
  "/hbui/assets/item_slot_copper_chest_normal_hover-2ffdf898d7b8c8bb26e2.png",
  "/hbui/assets/item_slot_copper_chest_oxidized-29dd081b0bbbcc70f96f.png",
  "/hbui/assets/item_slot_copper_chest_oxidized_hover-87b8b11c65d6b68efdeb.png",
  "/hbui/assets/item_slot_copper_chest_weathered-b98c1e313d1e1fd0110a.png",
  "/hbui/assets/item_slot_copper_chest_weathered_hover-a766c0373595dc96990d.png",
  "/hbui/assets/item_slot_dark-15c3d8e4fec0bbeb2da3.png",
  "/hbui/assets/item_slot_dark_hover-96eba204fac22cd3db7e.png",
  "/hbui/assets/item_slot_default-c1ef92b1c6cb1747d3ef.png",
  "/hbui/assets/item_slot_default_disabled-87997ea64bb332390bed.png",
  "/hbui/assets/item_slot_default_disabled_hover-e5be50ea8dd3345ffbce.png",
  "/hbui/assets/item_slot_default_hover-4af3ad4746cae5e1da9a.png",
  "/hbui/assets/item_slot_ender_chest-62caea0d873f88f1e9ba.png",
  "/hbui/assets/item_slot_ender_chest_hover-206db71c1c9cb4b0fa07.png",
  "/hbui/assets/item_slot_furnace-f209fa5a1ed948749170.png",
  "/hbui/assets/item_slot_furnace_hover-9b1610a0c9dd96300088.png",
  "/hbui/assets/item_slot_hotbar_active-77c7fcc1362a9c853aef.png",
  "/hbui/assets/item_slot_hotbar_default-3f90d01cd31b9f06a5c5.png",
  "/hbui/assets/item_slot_shulker_box_black-554c06a5009bf5ceaa5e.png",
  "/hbui/assets/item_slot_shulker_box_black_hover-3abaf88950a6bed0dfc3.png",
  "/hbui/assets/item_slot_shulker_box_blue-ba1fc72ade0b49d0aa42.png",
  "/hbui/assets/item_slot_shulker_box_blue_hover-dd2950ebf6715556fe9b.png",
  "/hbui/assets/item_slot_shulker_box_brown-eb7b919b1fe28a583f35.png",
  "/hbui/assets/item_slot_shulker_box_brown_hover-8e6e5f431a034047c328.png",
  "/hbui/assets/item_slot_shulker_box_cyan-f16db967db17f7ffac04.png",
  "/hbui/assets/item_slot_shulker_box_cyan_hover-f88b461bdd594a303616.png",
  "/hbui/assets/item_slot_shulker_box_default-a881f88d8a93bc1e3254.png",
  "/hbui/assets/item_slot_shulker_box_default_hover-f7f3bb89c17d2f52cc9c.png",
  "/hbui/assets/item_slot_shulker_box_gray-da0d7996ae57fd8a3cd6.png",
  "/hbui/assets/item_slot_shulker_box_gray_hover-cd26729dc05399029086.png",
  "/hbui/assets/item_slot_shulker_box_green-5967226f955ebc8c8df3.png",
  "/hbui/assets/item_slot_shulker_box_green_hover-6ecdaa4827fa0b9e903f.png",
  "/hbui/assets/item_slot_shulker_box_light_blue-cd954d3b913a12be170f.png",
  "/hbui/assets/item_slot_shulker_box_light_blue_hover-15b7e563551265d5f8e9.png",
  "/hbui/assets/item_slot_shulker_box_light_gray-d9ff5cc8335c492b068b.png",
  "/hbui/assets/item_slot_shulker_box_light_gray_hover-c01d795a69691c580c46.png",
  "/hbui/assets/item_slot_shulker_box_lime-b7603a78151cb71e0154.png",
  "/hbui/assets/item_slot_shulker_box_lime_hover-2544c52fe7b126bfe8aa.png",
  "/hbui/assets/item_slot_shulker_box_magenta-844ee40fc92222565900.png",
  "/hbui/assets/item_slot_shulker_box_magenta_hover-c9aeac7790e68e8c23a2.png",
  "/hbui/assets/item_slot_shulker_box_orange-a386a9ee3a14425b184c.png",
  "/hbui/assets/item_slot_shulker_box_orange_hover-23fb1458d7b0f83da9c7.png",
  "/hbui/assets/item_slot_shulker_box_pink-2bf968a7c932b32ce3c2.png",
  "/hbui/assets/item_slot_shulker_box_pink_hover-d588f66c982910652666.png",
  "/hbui/assets/item_slot_shulker_box_purple-c805376913258adb3f14.png",
  "/hbui/assets/item_slot_shulker_box_purple_hover-60075f114d4f400e3b4c.png",
  "/hbui/assets/item_slot_shulker_box_red-b14094d33f2c892ad2ce.png",
  "/hbui/assets/item_slot_shulker_box_red_hover-7f4a7a311918564c3d17.png",
  "/hbui/assets/item_slot_shulker_box_white-424da68e6586bfb035be.png",
  "/hbui/assets/item_slot_shulker_box_white_hover-a507ef1c8498f652b327.png",
  "/hbui/assets/item_slot_shulker_box_yellow-5ea5921f17163880dd23.png",
  "/hbui/assets/item_slot_shulker_box_yellow_hover-62f74a71b4151a7a1b9e.png",
  "/hbui/assets/item_slot_smoker-f209fa5a1ed948749170.png",
  "/hbui/assets/item_slot_smoker_hover-9b1610a0c9dd96300088.png",
  "/hbui/assets/item_slot_workbench-5395b05d84a411f98864.png",
  "/hbui/assets/item_slot_workbench_hover-9600118c7ea56bde40b9.png",
  "/hbui/assets/keyboard-key-2448512503e959573a67.png",
  "/hbui/assets/keyboard-key-bc363bfe5c88f60a9453.png",
  "/hbui/assets/keyboard_button_fill_default-0ae720e12e917707309f.png",
  "/hbui/assets/label_bg-a5c66d5c7ad929edf5f1.png",
  "/hbui/assets/listItem_action_default-98ec95bb538d5afbcf21.png",
  "/hbui/assets/listItem_action_disabled-e34c7d807fefee0b1152.png",
  "/hbui/assets/listItem_action_disabled_focused-866c570916913c3f41de.png",
  "/hbui/assets/listItem_action_focused-cbd1f45efe632665d4f2.png",
  "/hbui/assets/listItem_action_hovered-25f289553ec4efa5ec61.png",
  "/hbui/assets/listItem_action_pressed-e222de76778d18c90218.png",
  "/hbui/assets/listItem_action_pressed_focused-37eefa99d65e1495bef9.png",
  "/hbui/assets/listItem_disabled_default-3c13faa164820f219a4a.png",
  "/hbui/assets/listItem_disabled_focused-58778a0e0bbcd1814386.png",
  "/hbui/assets/neutral-elevated-control-panel-959f59be1463847c54aa.png",
  "/hbui/assets/outline_sharp-f4d1d15c3f01b310bb10.png",
  "/hbui/assets/output_slot_anvil-c27d2e5583f20de74a0c.png",
  "/hbui/assets/output_slot_anvil_hover-b0d422003179e9764c36.png",
  "/hbui/assets/output_slot_blast_furnace-fb1fe61eb2761fe80ae7.png",
  "/hbui/assets/output_slot_blast_furnace_hover-9871334bb7e467ac69c6.png",
  "/hbui/assets/output_slot_dark-5590a49485772202e94c.png",
  "/hbui/assets/output_slot_dark_hover-d0231b6d5eb5b6d18c2c.png",
  "/hbui/assets/output_slot_default-f000bfc480a3f815d592.png",
  "/hbui/assets/output_slot_default_hover-ede231cadb780fc994d3.png",
  "/hbui/assets/output_slot_ender_chest-598a86d1e8de20c7bdff.png",
  "/hbui/assets/output_slot_ender_chest_hover-91f12b2e83c49efc5734.png",
  "/hbui/assets/output_slot_furnace-5695a279c920f3548cb4.png",
  "/hbui/assets/output_slot_furnace_hover-a4260504cbfba8ae66ea.png",
  "/hbui/assets/output_slot_smoker-5695a279c920f3548cb4.png",
  "/hbui/assets/output_slot_smoker_hover-a4260504cbfba8ae66ea.png",
  "/hbui/assets/output_slot_workbench-b49770e2557bffab65af.png",
  "/hbui/assets/output_slot_workbench_hover-2eb565a06c277e316d43.png",
  "/hbui/assets/pressable_destructive_default-afc23b5e2d0cd6814724.png",
  "/hbui/assets/pressable_destructive_focused-3f550a8290ff176b432c.png",
  "/hbui/assets/pressable_destructive_hovered-13953e14ee36befae1c1.png",
  "/hbui/assets/pressable_destructive_pressed-d5d4943d1b774ef42f85.png",
  "/hbui/assets/pressable_disabled-a357e9f76d6cd047e3a6.png",
  "/hbui/assets/pressable_elevated_destructive_default-a5fb3f173720065fcc13.png",
  "/hbui/assets/pressable_elevated_destructive_focused-cfa496a1b2e3a06a9db4.png",
  "/hbui/assets/pressable_elevated_destructive_hovered-63736c555d7fc6479755.png",
  "/hbui/assets/pressable_elevated_disabled-d849d4185836b2229b5a.png",
  "/hbui/assets/pressable_elevated_neutral_default-48cdf8535bfd48b47c2a.png",
  "/hbui/assets/pressable_elevated_neutral_focused-b28fc482cadde858740c.png",
  "/hbui/assets/pressable_elevated_neutral_hovered-dcbd873ad9e83d24dc7a.png",
  "/hbui/assets/pressable_elevated_primary_default-7a6e2edf98a626b182c2.png",
  "/hbui/assets/pressable_elevated_primary_focused-cc7df0bf833f92bb08dd.png",
  "/hbui/assets/pressable_elevated_primary_hovered-bcb21ab092446cbcecb6.png",
  "/hbui/assets/pressable_elevated_secondary_default-0aacffbfa726a8184fc5.png",
  "/hbui/assets/pressable_elevated_secondary_focused-05d59cd4654230c9b01d.png",
  "/hbui/assets/pressable_elevated_secondary_hovered-758970b376da9eb299da.png",
  "/hbui/assets/pressable_neutral_default-e45d49d1a163c007150f.png",
  "/hbui/assets/pressable_neutral_focused-c5a2eaeda7402012316c.png",
  "/hbui/assets/pressable_neutral_hovered-230f9ad5ccca66468c38.png",
  "/hbui/assets/pressable_neutral_pressed-aad8b64fc0f155676218.png",
  "/hbui/assets/pressable_primary_default-c4a5a4c1b74b2ff70122.png",
  "/hbui/assets/pressable_primary_focused-84b112b857049e079b29.png",
  "/hbui/assets/pressable_primary_hovered-1c8d9125d478e583f435.png",
  "/hbui/assets/pressable_primary_pressed-13b0f01c6c00e07322ca.png",
  "/hbui/assets/pressable_secondary_default-cc6424da5b7759ebfbf5.png",
  "/hbui/assets/pressable_secondary_focused-932363b4cf5981b70bc2.png",
  "/hbui/assets/pressable_secondary_hovered-a18c14fc21f49a22efbf.png",
  "/hbui/assets/pressable_secondary_pressed-87bba1faba891ebfa7fc.png",
  "/hbui/assets/progress_bar_active_fill-daa2d77af68350f9d8fd.png",
  "/hbui/assets/progress_bar_bg-cd68b47968cd219523a9.png",
  "/hbui/assets/progress_bar_default_fill-46871baaf0cd32fd5321.png",
  "/hbui/assets/progress_bar_negative_active_fill-62767725b02910fbeaf9.png",
  "/hbui/assets/progress_bar_negative_bg-0039252960de632a6ee2.png",
  "/hbui/assets/progress_bar_negative_fill-55d0a63285d40cc37732.png",
  "/hbui/assets/radial_progress_bg_furnace-f9fe20e604d7c1215e77.png",
  "/hbui/assets/radial_progress_fill_furnace-6ccd48bb535318bf0db2.png",
  "/hbui/assets/realms_milestone_frame-ae8bb1ddc76cbb8c60b6.png",
  "/hbui/assets/realms_milestone_frame_bottomless-7d731c4d38cc2d929182.png",
  "/hbui/assets/realms_pressable_default-583a8fc492b39f4205d6.png",
  "/hbui/assets/realms_pressable_elevated_default-a49f3c5058e3c40f508e.png",
  "/hbui/assets/realms_pressable_elevated_focused-07d5d2be79a46b337929.png",
  "/hbui/assets/realms_pressable_elevated_hovered-03f68e141be114d2ecf0.png",
  "/hbui/assets/realms_pressable_focused-33636b9842a7b9c74f5e.png",
  "/hbui/assets/realms_pressable_hovered-e43632be3d18caafe836.png",
  "/hbui/assets/realms_pressable_pressed-9c1937ca5814fd7a5f15.png",
  "/hbui/assets/recipe_book_button_latch_active-015927dfcc612ff58c07.png",
  "/hbui/assets/recipe_book_button_latch_default-ddca3280872e1a5f9743.png",
  "/hbui/assets/recipe_book_tab_left_default-2a01df774c82153b396c.png",
  "/hbui/assets/recipe_book_tab_left_hover-f62701657209d9ec38c0.png",
  "/hbui/assets/recipe_book_tab_left_selected-943b28022165e69429c6.png",
  "/hbui/assets/recipe_book_tab_left_selected_hover-bef9958a0689151b5094.png",
  "/hbui/assets/recipe_book_tab_up_default-4d133bc2041b0070c9a7.png",
  "/hbui/assets/recipe_book_tab_up_hover-8ab5c174e043ad04e376.png",
  "/hbui/assets/recipe_book_tab_up_selected-aaf18d3a58e75c2c55d9.png",
  "/hbui/assets/recipe_book_tab_up_selected_hover-627d635a4324c95ca89d.png",
  "/hbui/assets/recipe_slot_default-746609469c3250827a81.png",
  "/hbui/assets/recipe_slot_default_hover-49ff582df50f6f10d56e.png",
  "/hbui/assets/recipe_slot_disabled-740fe137a6f3b9cf8a7b.png",
  "/hbui/assets/recipe_slot_disabled_hover-045290ce93c930019ba6.png",
  "/hbui/assets/recipe_slot_selected-e5b6520fa017a1c24075.png",
  "/hbui/assets/recipe_slot_selected_hover-6b531c4d547475fc2d65.png",
  "/hbui/assets/screen-safe-area-border-a17c15d1d3ebc9875307.png",
  "/hbui/assets/scrollbar_thumb-3a10dd65c89766af7a29.png",
  "/hbui/assets/scrollbar_track-d01ba4a67a6762b1ff7b.png",
  "/hbui/assets/scrollview_border_barrel-24d9ceb44f4794a5ec18.png",
  "/hbui/assets/scrollview_border_blast_furnace-37e5bb17b70287a78df6.png",
  "/hbui/assets/scrollview_border_chest-a6e95f9e8120c3999845.png",
  "/hbui/assets/scrollview_border_copper_chest_exposed-a6271df65e506f63f1a4.png",
  "/hbui/assets/scrollview_border_copper_chest_normal-fd595f28cb1e4b719adc.png",
  "/hbui/assets/scrollview_border_copper_chest_oxidized-4e68d22d479b3253fa33.png",
  "/hbui/assets/scrollview_border_copper_chest_weathered-1268e01cd8d10b592c36.png",
  "/hbui/assets/scrollview_border_dark-4eabcd9562ef6d37950f.png",
  "/hbui/assets/scrollview_border_default-db7d2df1067c12b2b2b5.png",
  "/hbui/assets/scrollview_border_ender_chest-11b481b3c5705c45a6e7.png",
  "/hbui/assets/scrollview_border_furnace-adb3cfd44198c71890d0.png",
  "/hbui/assets/scrollview_border_recipe_book-599c778f85de47123384.png",
  "/hbui/assets/scrollview_border_shulker_box_black-048c2792db3676f2a997.png",
  "/hbui/assets/scrollview_border_shulker_box_blue-871809eb13b1c97dbcc8.png",
  "/hbui/assets/scrollview_border_shulker_box_brown-1efbd04dfd4c423a8dfb.png",
  "/hbui/assets/scrollview_border_shulker_box_cyan-a6caed2944adbf3eb373.png",
  "/hbui/assets/scrollview_border_shulker_box_default-94f7f0ea91c6ec7b9a5a.png",
  "/hbui/assets/scrollview_border_shulker_box_gray-5e674c1cfb59ef31a2b0.png",
  "/hbui/assets/scrollview_border_shulker_box_green-0fc6aa6c957c42537ae1.png",
  "/hbui/assets/scrollview_border_shulker_box_light_blue-c55350695cca354816cb.png",
  "/hbui/assets/scrollview_border_shulker_box_light_gray-f18987f87b6753d70c36.png",
  "/hbui/assets/scrollview_border_shulker_box_lime-8026381b94fcc56d2d59.png",
  "/hbui/assets/scrollview_border_shulker_box_magenta-e9a7e37d9a53d6f7201c.png",
  "/hbui/assets/scrollview_border_shulker_box_orange-984c622173dee9c09f5d.png",
  "/hbui/assets/scrollview_border_shulker_box_pink-898c26196c6fd794fc39.png",
  "/hbui/assets/scrollview_border_shulker_box_purple-74896e72e16080213803.png",
  "/hbui/assets/scrollview_border_shulker_box_red-84959f7393b3967b4db1.png",
  "/hbui/assets/scrollview_border_shulker_box_white-e4816bc4681e62ae71b4.png",
  "/hbui/assets/scrollview_border_shulker_box_yellow-4f2867f52158ca3271b9.png",
  "/hbui/assets/scrollview_border_smoker-adb3cfd44198c71890d0.png",
  "/hbui/assets/tabBar_neutral_default-40e26ac9318c12909f42.png",
  "/hbui/assets/tabBar_neutral_default_focused-812a9fcda5a4e49d93d5.png",
  "/hbui/assets/tabBar_neutral_hovered-b73d7029874500714b0f.png",
  "/hbui/assets/tabBar_neutral_pressed-9d14d8d1343a1fc3836d.png",
  "/hbui/assets/tabBar_neutral_pressed_focused-c05012af3863c527b0a2.png",
  "/hbui/assets/text_box_white-0accda1a65f29e021c29.png",
  "/hbui/assets/text_field_anvil_default-06455f6c8da69ac713e4.png",
  "/hbui/assets/text_field_anvil_disabled-5558e1a04e4462abd06d.png",
  "/hbui/assets/text_field_anvil_focus-7a3e319cf9e480962828.png",
  "/hbui/assets/text_field_anvil_hover-7999b5a894b9bf785d15.png",
  "/hbui/assets/text_field_menus_default-33dae40b27666a85cc6e.png",
  "/hbui/assets/text_field_menus_disabled-86df31e712ae0ecee323.png",
  "/hbui/assets/text_field_menus_focus-ded2646cb69de9874f0d.png",
  "/hbui/assets/text_field_recipe_book_default-03662e4f13cb972d1cc2.png",
  "/hbui/assets/text_field_recipe_book_disabled-1b2e6137d43cd8f271e3.png",
  "/hbui/assets/text_field_recipe_book_focus-3e8969273f6668b478c5.png",
  "/hbui/assets/text_field_recipe_book_hover-0c8633bccf8b89505af2.png",
  "/hbui/assets/tooltip-08949a8857b12050427b.png",
  "/hbui/assets/touch_selection-dce3bdba6c6eed1ada2c.png",
  "/hbui/assets/viewport_bg_dark-0231e6aa48b98bc0f5fe.png"
] as const;
