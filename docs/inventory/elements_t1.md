# 步骤 2：国际版 Bedrock 1.26.71 Ore UI 全量基础元素盘点报告（集合 T1）

> **数据来源**：6 套 `hbui` JS Bundle + 8 份 CSS/主题样式表源码级解析 + `Minecraft.Windows.exe.i64` IDA Pro C++ DDUI 与原生交互桥接逆向。
> **完整机读规格（含逐项精确 CSS 规则、全部 Design Tokens、全部 Props/变体/状态机）**：见同目录 [elements_t1.json](elements_t1.json)。
> 转写前查[组件源码索引](component_sources.json)中的 JS、CSS、注册入口、资源和逐项复核条件。三层查阅顺序见[准备索引](preparation.md)。

---

## 一、集合 T1 总规模与分层概览

国际基岩版 `1.26.7101.0` Ore UI 共计盘点并验证 **272 个基础 UI 元素（集合 T1）**，横跨 5 个技术分层：

| 分层 (`layer`) | 来源 Bundle / 模块 | 元素数量 | 核心特征 |
| --- | --- | ---: | --- |
| **`menus`** | `index-*.js/css`、`editor-menu-*.js/css`、`menus-theme-*.css` | **106** | 菜单通用设计系统：1,103 项主题令牌 + 11 套运行时语义令牌集（32 角色×6 状态）+ 133 CSS-mask 图标 + 8 项验证音效；`editor-menu` 与 `index` 共享 97.1% CSS 类 |
| **`gameplay_react`** | `gameplay-*.js/css`、`gameplay-react-*.js/css`、`gameplay-theme-*.css` | **36** | 局内 React 控件：容器面板/槽位/3D 物品/Tooltip/拆分器/交易/进度条/滚动条/死亡与睡觉/调试抽屉；913 项局内主题令牌（57 作用域） |
| **`ddui`** | `gameplay*.js` + `script_ui` + C++ `sub_14B0F4070` | **34** | 数据驱动 UI 控件：3 控制流 + 13 `minecraft:form_*` + 12 容器/面板/交易旧标识 + 6 新一代点号/Solid 原语；对应 C++ 33 布局组件 + 3 样式组件 + 41 默认 CSS 令牌 |
| **`gameplay_solid`** | `gameplay-solid-*.js/css` + `gameplay-theme-*.css` | **42** | 新一代 SolidJS 局内界面：**35 个 `mc-*` Web Custom Elements**（32 Shadow DOM + 3 Light DOM）+ 4 顶层浮层 + 3 内部辅助控件 |
| **`editor`** | `editor-project-*.js/css` + `resource_packs/editor` | **54** | Bedrock Editor 编辑器全套控件：涵盖全部 30 种 `editorUI:*` 远端属性项、停靠窗格/菜单栏/工具栏/拾色器/时间轴/图表/小地图、4 套内置主题（52 色板属性）+ 118 图标 |
| **合计（集合 T1）** | **全部 6 入口 + C++ 宿主** | **272** | 全部具备源码级模块定位、DOM 标签、Props、变体、状态机与精确 CSS 规则 |

---

## 二、关键基础设施发现（直接决定步骤 4～7 逐像素还原）

1. **全局像素缩放基准（Menus / Gameplay）**：JS 根据 `core.device.display` 的 `guiScale` 动态设置 `html.style.fontSize = 5 * guiScale`（px），即 **`1rem = 5 * guiScale` 物理像素**（`0.2rem = 1` 逻辑像素），同步写入 `--baseFontSize`、`--base1Scale`、`--base1ScaleNeg`、`--minBorderWidth`。C++ DDUI 九宫格宽度序列化公式 `sub_1479D64C0` 也严格验证为 `slice[i] * 0.2rem`。
2. **三套主题与语义色板体系**：
   - **Menus 主题（`menus-theme`）**：1,103 项 CSS 变量（`.menus` 986 + `.menus .realms` 81 紫色覆写 + `.menus .neutral90` 36 暗色输入框覆写），叠加运行时注入 `<style id="semantic-tokens-collection-id-{id}">` 的 11 套语义色板（`vanilla`, `marketplace`, `realms`, `marketplacePass`, `modalCollection` 等，32 语义角色 × 6 交互态）；
   - **Gameplay 主题（`gameplay-theme`）**：913 项 CSS 变量 × 57 个容器作用域（默认、4 种铁砧破损态、熔炉/烟熏炉/高炉、工作台、箱子/陷阱箱/末影箱/木桶、4 种铜箱氧化态、17 色潜影盒、16 色收纳袋、配方书、大触控区、暗黑/袖珍/弹窗/提示框）；
   - **Editor 主题**：4 套内置主题（`dark`, `light`, `redstone`, `high_contrast`）× 52 项 `--camelCase` 颜色变量。
3. **Cohtml 专属自定义标签与 Shadow DOM**：React 侧广泛使用 Cohtml 优化标签（`fast-div`, `fast-img`, `fast-input`, `fast-p`, `fast-span`, `fast-text`, `fast-textarea`, `fast-svg`/`fast-path`/`fast-line`/`fast-rect`）与 `<p cohinline="">`；SolidJS 侧将全部 14 种方块实体容器与背包迁移到了 35 个 `mc-*` Shadow DOM 自定义元素（`gameplay-react.js` 中的对应路由已置空 `() => null`）。
4. **无 React Toast 组件**：`index`/`editor-menu` 中不存在 DOM Toast/Snackbar 组件，提示条由 C++ `vanilla.notifications` Facet（`queueSnackbar`）原生渲染。

---

## 三、C++ 侧 DDUI 与原生交互桥接（IDA Pro 逆向验证）

### 3.1 C++ DDUI 架构
- 目录解析器：`ddui/root`（`0x146372180`, `minecraft:ui-root`）、`ddui/composition`（`0x146373e30`, `minecraft:ui-composition`）、`ddui/styling`（`0x146375b50`, `minecraft:ui-style`）。
- C++ `WidgetComponentType` 注册表（`sub_14B0F4070`）共计 **33** 个布局控件标识；`minecraft:ui-style` 支持 **3** 个样式目标（`minecraft:form_panel`, `minecraft:form_label`, `minecraft:form_textfield`）；`sub_1479E50D0` 初始化 **41** 项默认 DDUI CSS 令牌。

### 3.2 原生交互桥接（步骤 4 Mock Engine 必备契约）
| 桥接模块 | 地址 / 标识 | 关键属性 / 事件 / 命令 |
| --- | --- | --- |
| `core.input` | `0x14efdf610` | 属性：`swapABButton`, `swapXYButton`, `lastInputMethod`, `pointerInputMethod`, `focusInputMethod`, `supportedInputMethods`, `enableControllerHints`, `keyboardType`, `interactionModelLocked`；事件：`engine:gamepad:onPress/Release/LongPress/JoystickMovement`、`core:mouse:delta`、`core:touchdevice:back` |
| `core:focus:*` | `sub_147233C10` | 入站 7 事件（`applyNodes`/`removeNodes`/`applyShortcuts`/`removeShortcuts`/`requestFocus`/`reset`/`navigate`）；出站 `core:focus:changed`；绑定 `core.FocusNode` / `FocusNodeShortcuts` / `FocusShortcut` |
| `core:keyboard:*` | `0x148c762c0` | 出站 `core:keyboard:changed`（`core.TextInputChange`：`addedChars`/`removedChars`/`invalidChars`）、`submitted`、`dismissed` |
| `core.animation` | `0x14740b9c0` | `screenAnimationEnabled` |
| `core.screenReader` | `0x14efe7320` | 属性 `isChatTextToSpeechEnabled`, `isUITextToSpeechEnabled`, `isIdle`；命令 `read`, `clear` |
| `coreHapticsCommandGroup` | `0x14723b960` | `vibrate` |
| `corePaperDollCommandGroup` | `0x14ef5f130` | `setScreenBounds`, `setBodyRotation` |

---

## 四、集合 T1 完整 272 项基础元素总目录

### 4.1 Menus 设计系统基础元素 (`menus`) — 共 106 项

| # | ID | 名称 | 分类 | DOM 标签 | 主要变体 / 状态 | 核心 Props 摘录 |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `interactive_primitive` | `InteractivePrimitive` | `primitive` | fast-div, fast-span | V: element_tag, conditional_wrapper / S: default, hovered, focused, pressed (+2) | children, tag, className, classNameHovered, classNameFocused (+50) |
| 2 | `focus_border` | `FocusBorder` | `primitive` | div | V: inset, hasTexture, withoutBorders / S: hidden, focused | interactive, role, className, withoutBorders, inset (+2) |
| 3 | `floating_focus_indicator` | `FloatingFocusIndicator` | `primitive` | — | V: theme_tokens / S: inactive, active, tracking_target_rect | children, clientX, clientY, width, height (+1) |
| 4 | `focus_container` | `FocusContainer` | `primitive` | fast-div | V: primitives / S: enabled, disabled, hidden, focus_bound | children, containerRef, disabled, hidden, resetDelegationMemoryOnDisabled (+9) |
| 5 | `shortcut` | `Shortcut` | `primitive` | — | V: trigger_inputs / S: enabled, disabled | options, onClick |
| 6 | `lighting_effect` | `LightingEffect` | `primitive` | fast-div | V: effect, thickness, reversed (+1) / S: default, hovered, pressed, selected (+1) | effect, role, interactive, reversed, thin (+6) |
| 7 | `drag_and_drop` | `DragAndDrop` | `primitive` | fast-div | V: input_mode / S: idle, dragging, reordering, cancelled | children |
| 8 | `screen_transition` | `ScreenTransition` | `primitive` | div, fast-div | V: transitions / S: entering, entered, exiting, exited | visible, unmountOnExit, alwaysMounted, inlineLayout, inverse (+8) |
| 9 | `semantic_token_provider` | `SemanticTokenProvider` | `primitive` | style | V: collections / S: base, hovered, pressed, disabled (+2) | collection, role, children |
| 10 | `typography` | `Typography` | `typography` | div, fast-div, fast-p, fast-span (+2) | V: type, variant, align (+3) / S: default, interactive, disabled, shadow (+1) | children, role, type, variant, align (+14) |
| 11 | `ellipsis_text` | `EllipsisText` | `typography` | fast-div, fast-text | V: modes / S: normal, truncated_with_tooltip | children, innerRef, className |
| 12 | `inline_paragraph` | `InlineParagraph` | `typography` | p | V: — / S: default | children |
| 13 | `form_label_and_description` | `FormLabelAndDescription` | `typography` | fast-div, fast-span, fast-text | V: components / S: default, disabled, transparent | children, disabled, role, className, wrapperRole (+6) |
| 14 | `spacing` | `Spacing` | `layout` | div, fast-div | V: size / S: static, facet_reactive | size |
| 15 | `divider` | `Divider` | `layout` | fast-div | V: orientation, reversed / S: default | role, reversed |
| 16 | `grid` | `Grid` | `layout` | div, fast-div | V: breakpoints, column_sizes, gutters / S: wide, narrow, fullHeight, centerContentVertically | children, narrowBreakpointWidth, noGutters, centerContentVertically, maxWidth (+1) |
| 17 | `responsive_column_grid` | `ResponsiveGrid` | `layout` | div, fast-div | V: pagination / S: default, loading_continuation, empty | items, renderItem, enablePagination, itemsPerPage, maxColumns (+4) |
| 18 | `option_panel` | `OptionPanel` | `layout` | div, fast-div | V: density, surface, nesting (+1) / S: default, focused, disabled | children, isTransparent, compact, focusable, narrationText (+10) |
| 19 | `panel_with_action` | `PanelWithAction` | `layout` | div, fast-div | V: buttonPosition, stackedButtons / S: default, focused | title, roleNarrationOverride, description, buttons, stackedButtons (+7) |
| 20 | `centered_page_layout` | `CenteredPageLayout` | `layout` | fast-div | V: width_mode, surface, align / S: default | children, role, className, centerContentVertically, narrow (+5) |
| 21 | `vanilla_screen_layout` | `VanillaScreenLayout` | `layout` | div, fast-div | V: drawers, footer / S: default, back_disabled, debug_drawer_open | title, children, onBack, disableBackButton, navbarRight (+11) |
| 22 | `safe_area_provider_and_overlay` | `SafeAreaProviderAndOverlay` | `layout` | div, fast-div | V: components / S: default | children, safeAreaX, safeAreaY, screenPositionX, screenPositionY (+4) |
| 23 | `image` | `Image` | `media` | fast-div, fast-img, img | V: aspectRatio, imageRendering, render_mode / S: default, grayscale, animated, cover | src, className, imageRendering, height, width (+5) |
| 24 | `async_image` | `AsyncImage` | `media` | fast-div, fast-img, img | V: fetch_status / S: loading, loaded, fallback | src, fallbackSrc |
| 25 | `animated_gif_image` | `AnimatedGifImage` | `media` | fast-div, fast-img, img | V: motion_preference / S: animated, static | gifSrc, imageSrc, className, aspectRatio, disableAnimation |
| 26 | `background_image` | `BackgroundImage` | `media` | div, fast-div, fast-img | V: — / S: default | src, backgroundColor, transform, filter, imageClassName (+1) |
| 27 | `icon` | `Icon` | `media` | fast-div | V: type, color_source, library_size / S: default, disabled | type, role, variant, color, width (+9) |
| 28 | `sprite_animation` | `SpriteAnimation` | `media` | fast-div | V: repeat / S: playing, paused | src, frames, duration, width, height (+3) |
| 29 | `highlight_icon` | `HighlightIcon` | `media` | div, fast-div | V: variant, border / S: default, selected (triggers 8-frame 500ms sheen sprite), grayscale | iconSrc, selected, border, variant, isGrayscale |
| 30 | `button_icon` | `ButtonIcon` | `media` | fast-div, fast-text | V: gamepad_families, gamepad_contexts, keyboard (+1) / S: default | button, keyCode, mouseButton |
| 31 | `player_avatar` | `PlayerAvatar` | `media` | div, fast-div | V: variant, status, composites / S: default, grayscale, status_badge, identity_badge (+1) | src, variant, status, statusBadge, identityBadge (+10) |
| 32 | `qr_code` | `QRCode` | `media` | fast-div, fast-img | V: — / S: default | qrCodeSrc, foregroundColor, backgroundColor, height, width |
| 33 | `paper_doll` | `PaperDoll` | `media` | div, fast-div, fast-img | V: interaction / S: idle, dragging, inertia_spinning | paperDollIdFacet, sizeInRem, referenceHeightInRem, rotationDegreesRef, disableRotation (+2) |
| 34 | `video_preview` | `VideoPreview` | `media` | div, fast-div, video | V: control_schemes / S: playing_loop, selected | startWorld, onBack, navbarRight, role |
| 35 | `pressable` | `Pressable` | `action` | div, fast-div | V: variant, elevation, reflection (+1) / S: default, hovered, focused, pressed (+1) | children, variant, isElevated, height, horizontal (+32) |
| 36 | `nine_slice_pressable` | `NineSlicePressable` | `action` | fast-div | V: variant, isElevated, theme_override / S: default, hovered, focused, pressed (+1) | variant, height, isElevated, style, className (+8) |
| 37 | `button` | `Button` | `action` | fast-div | V: variant, theme_collections, isElevated (+2) / S: default, hovered, focused, pressed (+1) | children, variant, Icon, imgSrc, linebreak (+19) |
| 38 | `nine_slice_button` | `NineSliceButton` | `action` | div, fast-div | V: variant, fullWidth / S: default, hovered, focused, pressed (+1) | children, variant, Icon, narrationText, fullWidth (+1) |
| 39 | `icon_button` | `IconButton` | `action` | div, fast-div | V: role / S: default, hovered, focused, pressed (+2) | children, role, narrationText, inputLegend, disabled (+7) |
| 40 | `square_icon_button` | `SquareIconButton` | `action` | div, fast-div | V: variant, isElevated / S: default, hovered, focused, pressed (+1) | children, className, variant, isElevated, enumerationIndexOverride |
| 41 | `navigation_buttons` | `NavigationActionButtons` | `action` | div, fast-div | V: buttons, help_button_pattern / S: default, hovered, focused, pressed (+2) | onClick, gamepadAlias, disabled, hint, light (+9) |
| 42 | `link` | `Link` | `action` | div, fast-span, fast-text | V: underline / S: default, hovered, focused, pressed (+1) | children, disabled, onClick, withUnderlinePolyfill, soundEffectPressed (+9) |
| 43 | `text_field_button` | `TextFieldButton` | `action` | div, fast-div | V: hasShadow, placeholderIcon / S: default, hovered, focused, pressed (+1) | label, narrationText, role, onClick, hasShadow (+3) |
| 44 | `base_text_field` | `BaseTextField` | `input` | canvas, div, fast-div, fast-input (+1) | V: mode, role, features / S: default, hovered, focused, selected_editing (+2) | value, placeholder, placeholderIcon, label, rows (+26) |
| 45 | `text_field` | `TextField` | `input` | div, fast-div, fast-input, fast-textarea | V: compositions, ValidationResult / S: default, focused, disabled, transparent (+1) | label, description, value, placeholder, rows (+25) |
| 46 | `profanity_filtered_text_field` | `ProfanityFilteredTextField` | `input` | div, fast-div, fast-input, fast-textarea | V: compositions / S: default, profanity_rejected_modal | onBlur, filterProfanity, clearOnProfanity, buttonVariant |
| 47 | `keybind_input_field` | `KeybindInputField` | `input` | div, fast-div | V: mode / S: default, hovered, focused, capture_mode (+2) | value, valueText, title, isCaptureMode, isDefaultValue (+9) |
| 48 | `slider` | `Slider` | `input` | div, fast-div | V: components, mode, roles / S: default, hovered, focused, selected_gamepad (+2) | value, range, step, showSteps, unit (+21) |
| 49 | `checkbox` | `Checkbox` | `selection` | fast-div | V: checkedRole, uncheckedRole / S: unchecked, checked, hovered, focused (+2) | value, disabled, narrationText, onClick, soundEffectPressed (+4) |
| 50 | `checkbox_row` | `CheckboxRow` | `selection` | div, fast-div | V: size / S: unchecked, checked, hovered, focused (+2) | onChange, value, title, description, disabled (+5) |
| 51 | `base_switch` | `BaseSwitch` | `selection` | div, fast-div, span | V: showOnOffText, roles, custom_thumb_icon / S: off, on, hovered, focused (+4) | value, onChange, disabled, onFocusChanged, showOnOffText (+13) |
| 52 | `switch` | `Switch` | `selection` | div, fast-div | V: indentedPanel, wrapperRole / S: off, on, hovered, focused (+2) | title, description, value, onChange, disabled (+17) |
| 53 | `radio_box` | `RadioBox` | `selection` | div, fast-div | V: checkedRole, uncheckedRole, textRole / S: unchecked, checked, hovered, focused (+2) | onClick, checked, label, description, disabled (+8) |
| 54 | `radio_group` | `RadioGroup` | `selection` | div, fast-div | V: density, indentedPanel / S: default, disabled, partial_disabled_values | options, title, onChange, value, disabled (+9) |
| 55 | `toggle_button` | `ToggleButton` | `selection` | div, fast-div, fast-text | V: components, roles, wrapText / S: unselected, selected, hovered, focused (+3) | children, Icon, selected, disabled, onClick (+7) |
| 56 | `toggles_segmented_control` | `Toggles` | `selection` | div, fast-div | V: layout_adaptation / S: default, selected, disabled, skeleton | options, title, description, value, onChange (+12) |
| 57 | `base_dropdown` | `BaseDropdown` | `selection` | div, fast-div | V: isElevated, hideDownArrow, roles / S: collapsed, expanded, hovered, focused (+3) | options, value, onChange, disabled, placeholder (+18) |
| 58 | `dropdown` | `Dropdown` | `selection` | div, fast-div | V: compositions / S: collapsed, open, selected, disabled | label, title, description, options, value (+23) |
| 59 | `title_bar` | `TitleBar` | `navigation` | div, fast-div | V: slots, role / S: default | children, left, right, role, className (+2) |
| 60 | `navigation_bar` | `NavigationBar` | `navigation` | div, fast-div | V: showDropShadow, safeZone / S: default, disabled | left, center, right, safeZone, innerRef (+4) |
| 61 | `navigation_bar_layout` | `NavigationBarLayout` | `navigation` | div, fast-div | V: sidebars, footer / S: default, left_sidebar_collapsed, right_sidebar_collapsed, back_disabled | children, left, center, right, leftSidebar (+17) |
| 62 | `tab_bar` | `TabBar` | `navigation` | div, fast-div | V: density, hideLabel, badges / S: default, hovered, focused, pressed (+2) | tabs, value, onChange, gamepadAliasNamespace, narrationTitle (+7) |
| 63 | `nine_slice_tab_bar` | `NineSliceTabBar` | `navigation` | div, fast-div | V: density / S: default, hovered, focused, pressed (+2) | tabs, value, onChange, gamepadAliasNamespace, narrationTitle (+6) |
| 64 | `image_tab_pane` | `ImageTabPane` | `navigation` | div, span | V: content_slot, tag_badge / S: inactive, selected (expanded by selectedFactor=0.2), focused | tabs, selected, onChange, selectedFactor |
| 65 | `chat_rail` | `ChatRail` | `navigation` | div, fast-div | V: orientation / S: default, hovered, focused, pressed (+1) | tabs, value, onChange, gamepadAliasNamespace, onTabHoveredSoundEffect (+3) |
| 66 | `side_menu` | `SideMenu` | `navigation` | div, fast-div | V: responsive / S: default, selected, hovered, focused (+2) | children, header, footer, role, loading (+12) |
| 67 | `sidebar` | `Sidebar` | `navigation` | div, fast-div | V: align, mode / S: expanded, collapsed | children, collapsed, floating, onDismiss, align |
| 68 | `pagination` | `Pagination` | `navigation` | div, fast-div, fast-text | V: counterStyle, buttonVariant, buttonIsElevated / S: default, first_page (prev disabled), last_page (next disabled), active_page | currentPage, totalPages, onChange, maxIndices, counterStyle (+14) |
| 69 | `filter_bar` | `FilterBar` | `navigation` | div | V: — / S: default | className, children |
| 70 | `scrollbar` | `Scrollbar` | `container` | div, fast-div | V: modes, orientation, themes / S: hidden (no overflow), visible, hovered, dragging | scrollingContainerRef, horizontal, floating, alwaysVisible, darkTheme (+11) |
| 71 | `scroll_view` | `ScrollView` | `container` | div, fast-div | V: orientation, scrollbar, loading_overlay / S: idle, scrolling, loading, empty_focusable (+1) | children, horizontal, scrollIntoViewAlign, scrollIntoViewSpeedFactor, scrollIntoViewOffset (+17) |
| 72 | `scrollable_list_and_grid_list` | `ScrollableListAndGridList` | `container` | div, fast-div | V: components / S: populated, loading, empty (renders emptyMessage) | data, renderItem, columns, horizontal, header (+18) |
| 73 | `section_list` | `SectionList` | `container` | div, fast-div | V: implementations, header / S: populated, loading, empty | data, renderItem, renderSectionHeader, header, footer (+15) |
| 74 | `virtual_list` | `VirtualList` | `container` | div, fast-div | V: anchor_direction, measurement / S: scrolling, measuring, loading | data, renderItem, height, loading, padSpinnerVertically (+12) |
| 75 | `virtual_grid_list` | `VirtualGridList` | `container` | div, fast-div | V: layout / S: scrolling, loading | data, dataLength, renderItem, isGrid, gridCellWidth (+17) |
| 76 | `list_item` | `ListItem` | `container` | div, fast-div | V: size, subcomponents / S: default, hovered, focused, pressed (+3) | children, tall, small, isFocusable, onClick (+24) |
| 77 | `semantic_list_item` | `SemanticListItem` | `container` | div, fast-div | V: size, subcomponents / S: default, hovered, focused, pressed (+2) | children, tall, small, isFocusable, role (+18) |
| 78 | `accordion` | `Accordion` | `container` | div, fast-div, fast-text | V: components, collapsible / S: collapsed, expanded, hovered, focused (+1) | label, count, children, expandedFacet, setExpanded (+6) |
| 79 | `section_header` | `SectionHeader` | `container` | div, fast-div, fast-text | V: compositions / S: default, focused (when TTS active on Ime) | title, action, description, role, narrationText (+1) |
| 80 | `description_list` | `DescriptionList` | `container` | div | V: subcomponents / S: default | children, role, label, value, icon (+1) |
| 81 | `card` | `Card` | `container` | div, fast-div | V: shadow / S: default, hovered, focused, pressed | children, role, onClick, inputLegend, gamepadAlias (+12) |
| 82 | `detailed_card` | `DetailedCard` | `container` | div, fast-div | V: subcomponents / S: default, hovered, focused, pressed (+3) | children, className, containerRef, innerRef, role (+14) |
| 83 | `hero_media_card` | `HeroMediaCard` | `container` | div, fast-div | V: textSide, media, showBorder / S: default, focused (when interactive=true) | title, subtitle, description, imageSrc, gifSrc (+13) |
| 84 | `world_card_and_list_item` | `WorldCardAndListItem` | `container` | div, fast-div | V: layouts, badges / S: default, hovered, focused, pressed (+3) | id, title, subtitle, imageSrc, worldType (+20) |
| 85 | `marketplace_content_card` | `MarketplaceContentCard` | `container` | div, fast-div | V: badge_corners / S: default, on_sale (live expiration countdown), hovered, focused (+1) | item, telemetryScreen |
| 86 | `responsive_shelf` | `ResponsiveShelf` | `container` | div | V: variant / S: default, paginated_multi_page | variant, title, items, renderItem, maxItems (+3) |
| 87 | `banner` | `Banner` | `feedback` | div, fast-div | V: role, subcomponents, align / S: visible, dismissible, focused | children, role, align, height, onClick (+6) |
| 88 | `inline_message` | `InlineMessage` | `feedback` | div, fast-div | V: role, subcomponents / S: default, focused (when TTS active & no inner link) | children, icon, role, focusable, onClick (+4) |
| 89 | `count_badge` | `CountBadge` | `feedback` | div, fast-div | V: mode, role / S: default | role, children, overflowCount, disableAlignSelf |
| 90 | `tag` | `Tag` | `feedback` | div, fast-div, span | V: role, bordered, spacious (+1) / S: default | children, role, icon, align, bordered (+4) |
| 91 | `bubble` | `Bubble` | `feedback` | div | V: role / S: default | children, role, className, narrationString, gamepadAlias |
| 92 | `tutorial_bubble` | `TutorialBubble` | `feedback` | div | V: handleLocation, hideSideEdges / S: default | children, hideSideEdges, role, handleLocation |
| 93 | `progress_bar` | `ProgressBar` | `feedback` | fast-div | V: height, fillColorThresholds, fillComplement / S: determinate (0..100%) | percentage, tall, fillColor, fillColorThresholds, fillComplement |
| 94 | `loading_spinner` | `LoadingSpinner` | `feedback` | img, fast-img | V: — / S: spinning | — |
| 95 | `integrated_loading_pane` | `IntegratedLoadingPane` | `feedback` | div, fast-div | V: — / S: content_visible, loading_spinner_pane | children, loadingIds |
| 96 | `empty_state_message` | `EmptyStateMessage` | `feedback` | div, fast-div | V: style, composition / S: default | title, text, imgSrc, imgClass, buttons (+6) |
| 97 | `ping_and_player_indicators` | `PingAndPlayerIndicators` | `feedback` | div, fast-div | V: ping_levels, player_count / S: high, medium, low, none (+2) | pingStatus, amountOfPlayersOnline, capacity, playerCount, maximumCapacity (+4) |
| 98 | `input_legend` | `InputLegend` | `feedback` | div, fast-div, fast-text, span | V: input_sources, layout_slots, themes / S: visible, hidden, clickable | enableMouseInputLegend, enableKeyboardInputLegend, isClickable, ignoreList, enableMouse (+9) |
| 99 | `overlay` | `Overlay` | `overlay` | div | V: role / S: visible | onClick, innerRef, children, role, data-testid |
| 100 | `modal` | `Modal` | `overlay` | div, fast-div, span | V: subcomponents, semantic_collection / S: mounted_visible, dismissing | children, defaultFocusAlias, overlay, onOverlayClick, role (+11) |
| 101 | `specialized_modals` | `SpecializedModals` | `overlay` | div | V: templates / S: visible, cancellable, non_cancellable | title, errorMessage, action, onDismiss, onClose (+7) |
| 102 | `wide_announcement_modal` | `WideAnnouncementModal` | `overlay` | div, fast-div | V: grid_span, disableSpecular / S: visible | children, role, className, containerRef, outerRef (+12) |
| 103 | `modal_menu` | `ModalMenu` | `overlay` | div, fast-div | V: modes / S: closed, open, item_selected, item_disabled | title, isOpen, items, groupedItems, onClose (+10) |
| 104 | `drawer` | `Drawer` | `overlay` | div, fast-div | V: anchor, slots / S: closed, opening, open, closing | isOpen, anchor, drawerContent, companionContent, overlayContent (+10) |
| 105 | `tooltip` | `Tooltip` | `overlay` | fast-div | V: components / S: hidden, visible (hover/focus triggered with priority resolution) | text, targetRef, visible, priority, margin (+6) |
| 106 | `texture_preloader` | `TexturePreloader` | `overlay` | fast-div | V: — / S: chunk_loading, loaded | textures, chunkSize |

### 4.2 Gameplay React 局内基础元素 (`gameplay_react`) — 共 36 项

| # | ID | 名称 | 分类 | DOM 标签 | 主要变体 / 状态 | 核心 Props 摘录 |
| ---: | --- | --- | --- | --- | --- | --- |
| 107 | `gameplay_react.panel` | `GameplayPanel` | `panels_and_containers` | fast-div | V: default, stacked, colorMode (dark, modalForm, recipeBook, anvil*, furnace, smoker, blastFurnace, workbench, chest, enderChest, barrel, copperChest*, shulkerBox*) / S: default, stacked | children, stacked, colorMode, data-testid, ...style |
| 108 | `gameplay_react.panel_close_button` | `PanelCloseButton` | `panels_and_containers` | div, fast-p | V: default / S: default, hovered (qT hoverable), KeyE shortcut, Gamepad B shortcut | onClick, soundEffectPressed |
| 109 | `gameplay_react.panel_decoration` | `PanelDecoration` | `panels_and_containers` | div | V: decoration (top latch/chest trim), visualEffects (overlay effects) / S: default | — |
| 110 | `gameplay_react.panel_text_and_spacing` | `PanelText & PanelSpacing (GameplayTypography)` | `typography_and_spacing` | fast-div, fast-p, p | V: body, header, multiline (div + p paragraphs with § formatting codes) (+1) / S: default, hoverable (:hover color) | text, type, multiline, hoverable, data-testid (+1) |
| 111 | `gameplay_react.internal_panel` | `InternalPanel` | `panels_and_containers` | div, fast-div | V: default, compact, isTransparent (+3) / S: default, focused, disabled | children, isTransparent, compact, focusable, role (+7) |
| 112 | `gameplay_react.container_layout` | `ContainerLayout` | `panels_and_containers` | div, fast-div | V: vertical (stacked), horizontal (side-by-side / narrow screen), largerTouchAreas (touch devices <7.5in) / S: default, detachedHotbar | children, horizontal, layoutRef |
| 113 | `gameplay_react.container_inventory` | `ContainerInventory & DetachedHotbar` | `panels_and_containers` | div, fast-div | V: integrated hotbar, detachedHotbar (narrow/mobile screen) / S: default, stacked | detachedHotbar, stacked |
| 114 | `gameplay_react.container_fixed_grid` | `ContainerFixedGridLayout` | `panels_and_containers` | fast-div | V: grid (columns x rows, default 9x3) / S: default | children, columns, rows |
| 115 | `gameplay_react.item_slot` | `ItemSlot (Input / Output / Hotbar / TouchSelection)` | `slots_and_items` | div, fast-div, fast-img, fast-text | V: input (default), output (larger output slot with --outputOffsetY), hotbar (detached hotbar slot) (+1) / S: default, hovered, focused, pressed (+4) | item, variant, x, y, container (+3) |
| 116 | `gameplay_react.geo_item_icon` | `GeoItemIcon` | `slots_and_items` | fast-img | V: slot (3.2rem default), floating (cursor drag), custom width/height (+1) / S: visible, hidden (empty itemID), hideShadow | itemID, width, height, floating, hideShadow (+1) |
| 117 | `gameplay_react.item_stack_display` | `ItemStackDisplay (Amount Badge, Durability/Fullness Bar, Open Bundle Overlay)` | `slots_and_items` | fast-div, fast-text, div, fast-img | V: Damage status bar (15-step HSL 106->14 hue), Fullness status bar (15-step rgb(102,102,255) / full rgb(255,102,102)), OpenBundleSlotOverlay (17 bundle variants: default + 16 colors) / S: amount < 2 hidden, amount > 100 capped as '99+', statusValue > 0 visible | item, floating, color |
| 118 | `gameplay_react.floating_cursor_item` | `FloatingCursorItem & ItemTransferAnimator` | `slots_and_items` | fast-div, div | V: mouse cursor tracking, gamepad cursor tracking, 150ms cubic-bezier(.29,.71,.48,1) slot-to-slot transfer animation / S: hidden, visible (amount != 0), mouseActive | itemAnimationComponent |
| 119 | `gameplay_react.gameplay_tooltip` | `GameplayTooltip` | `tooltips_and_bundles` | div, fast-div, p | V: multiline Minecraft § formatting tooltip (maxWidth 30rem, margin 1.6rem, offset 0.4rem) / S: visible (mouse/gamepad), suppressed on touch | text, innerRef |
| 120 | `gameplay_react.bundle_tooltip` | `BundleTooltip / BundlePanel / BundleItem` | `tooltips_and_bundles` | fast-div, div, span, fast-img | V: default + 16 dye color scopes (black, blue, brown, cyan, gray, green, lightBlue, lightGray, lime, magenta, orange, pink, purple, red, white, yellow), 4-column x up to 4-row grid / S: empty ('Empty' bar), partial (positive fullness bar), full ('Full' negative bar), slot hovered/clickable | bundle |
| 121 | `gameplay_react.split_amount_selector` | `SplitAmountSelector` | `tooltips_and_bundles` | fast-div, fast-text | V: touch long-press horizontal drag split bar anchored 0.4rem above slot / S: inactive, active (isActive) | amount, max, isActive, anchor |
| 122 | `gameplay_react.progress_bar_slider` | `ProgressBarSlider (Bundle Fullness / Split Bar)` | `progress_and_indicators` | fast-div, fast-text | V: positive (default), negative (full/warning) / S: default, isActive, empty (opacity 0) | semantic, amount, max, isActive, labelFormatter (+1) |
| 123 | `gameplay_react.container_progress_bar_and_text` | `ContainerProgressBar & ContainerText` | `progress_and_indicators` | div, fast-div, fast-text | V: fixed-grid positioned progress bar (0..100% width), fixed-grid positioned text label / S: visible, hidden (display:none) | value, text, x, y, hidden |
| 124 | `gameplay_react.ore_progress_bar` | `OreProgressBar` | `progress_and_indicators` | fast-div | V: standard height, tall, fillComplement (amber #ffb366 / custom) (+1) / S: 0%..100% | percentage, tall, fillColor, fillColorThresholds, fillComplement |
| 125 | `gameplay_react.gamepad_focus_indicator` | `GamepadFocusIndicator (FloatingFocusIndicator)` | `progress_and_indicators` | fast-div | V: default, inverted / S: visible (gamepad/keyboard focus), hidden (display:none) | x, y, width, height, variant (+1) |
| 126 | `gameplay_react.container_scroll_bar` | `ContainerScrollableGrid & ContainerScrollBar (Track / Thumb / Border)` | `scrolling` | fast-div, div | V: vertical container slot grid with 9-slice track, rail, thumb, and inset border / S: scrollable (contentHeight > visibleHeight), non-scrollable | children, gridSize, scrollViewRef |
| 127 | `gameplay_react.scroll_view` | `ScrollView & MouseScrollbar` | `scrolling` | div, fast-div | V: vertical, horizontal, floating / S: idle, scrolling, scrollbar hovered, scrollbar dragging (+1) | children, horizontal, floating, scrollingContainerRef, scrollViewSafeZoneBottom |
| 128 | `gameplay_react.base_text_field` | `BaseTextField & TextField` | `inputs_and_forms` | div, fast-div, input, textarea | V: single-line (rows=1), multiline (rows>1), number (isNumber) (+3) / S: default, hovered, focused, selected (+2) | value, label, description, placeholder, disabled (+9) |
| 129 | `gameplay_react.base_switch` | `BaseSwitch & FormSwitch` | `inputs_and_forms` | div, fast-div, span | V: default (6rem x 2.8rem), with showOnOffText (Minecraft Ten v2 2rem labels), custom thumb icon (imgSrc) / S: off, on, animating on/off (250ms step-start), hovered (+3) | value, title, description, disabled, showOnOffText (+6) |
| 130 | `gameplay_react.base_slider` | `BaseSlider & FormSlider` | `inputs_and_forms` | fast-div, div | V: continuous / stepped (showSteps tick notches), with title + formatted value + description + hint / S: default, hovered, focused, selected (gamepad left/right scrub) (+2) | value, range, step, showSteps, title (+6) |
| 131 | `gameplay_react.dropdown` | `Dropdown, DropdownMenu & DropdownItem` | `inputs_and_forms` | fast-div, div | V: beveled toggle button + dropdown menu (max-height 30rem, z-index 9999/10000), optional portal containerRef, selectable with checkmark / S: collapsed, expanded, item selected, item hovered (+2) | options, value, label, description, placeholder (+5) |
| 132 | `gameplay_react.checkbox` | `Checkbox` | `inputs_and_forms` | div, fast-div | V: checkbox with label and captionShort description / S: unchecked, checked, hovered, focused (+1) | checked, disabled, label, description, onChange |
| 133 | `gameplay_react.button` | `OreButton (3D Beveled Button)` | `inputs_and_forms` | div, fast-div | V: primary, secondary, hero (+3) / S: default, hovered, focused, pressed (depressed) (+1) | variant, disabled, onClick, inputLegend, imgSrc (+4) |
| 134 | `gameplay_react.flex_padding_container` | `FlexPaddingContainer` | `layout` | div | V: flex container (row/column via style props) / S: default | children, ...style |
| 135 | `gameplay_react.input_legend` | `InputLegend & ButtonGlyphs` | `navigation_and_hints` | div, span | V: Gamepad (Xbox/PlayStation/Switch), Keyboard (A-Z, Enter, Escape, Shift, Control, Alt, Space, Tab, Arrows, Brackets, F2), Mouse (Left/Middle/Right/Wheel/Movement) / S: visible, hidden, clickable (hovered/pressed) | enableKeyboardInputLegend, enableMouseInputLegend, isClickable |
| 136 | `gameplay_react.modal_dialog` | `ModalDialog & Spinner` | `overlays_and_modals` | div, fast-div | V: ErrorModal, generic Modal (Header + Content + Text + Buttons + Spinner) / S: open, closed | errorMessage, onDismiss, action |
| 137 | `gameplay_react.ore_typography_and_spacing` | `OreTypography & Spacing` | `typography_and_spacing` | fast-div, div, span | V: header1..header5B, sectionHeader, subtitle1..2, body, captionTiny/Short/Long, FormattingCodes, Spacing size1..size8 / S: default, dimmer, dimmest, shadow (+1) | type, align, shadow, variant, size |
| 138 | `gameplay_react.trade_tier_and_offer` | `TradeTier & TradeOffer` | `gameplay_screens_and_widgets` | fast-div, div, fast-text, fast-img | V: 1-ingredient or 2-ingredient villager trade row (buyA [+ buyB] --> sell) / S: visible / hidden (!isTierVisible), unlocked / locked (!isTierUnlocked, #757575), affordable / unaffordable (!playerHasItemsForTrade), out of uses (-X->) (+1) | tradeTier, tradeOffer, interactionTradeTier, interactionTradeOffer |
| 139 | `gameplay_react.death_screen` | `DeathScreen` | `gameplay_screens_and_widgets` | fast-div, div | V: Survival (Respawn + Game Menu), Hardcore (Exit World + Spectate World), Immediate Respawn (spinner only) / S: 12 stages: Start, ImmediateRespawnInitialWait, OverlayStart, ContentPrompt, ContentButton, ContentButtonInstant, ContentEnd, Respawning, ExitingWorld, End, Hidden, Background, animationEnabled (800ms opacity, 5000ms radial-gradient zoom) | deathInfo, stage, isHardcoreMode, isScreenAnimationEnabled, isSecondaryButtonVisible (+3) |
| 140 | `gameplay_react.bedtime_screen` | `BedtimeScreen` | `gameplay_screens_and_widgets` | fast-div, div | V: singleplayer (Leave Bed), multiplayer (Leave Bed + Open Chat), night vs thunderstorm messaging / S: hidden, showScreen (2400ms eyelid curtain height transition + staggered 200ms/1200ms 1000ms text/button fades), chatAvailability: Normal | ChattingDisabled | ChatScreenDisabled | sleepingPlayerCount, requiredSleepingPlayerCount, remotePlayersCount, isAbleToSleep, isLightning (+4) |
| 141 | `gameplay_react.drawer_and_debug_drawer` | `Drawer & DebugDrawer` | `overlays_and_modals` | fast-div | V: 4 anchor edges: Top, Right, Bottom, Left, companionContent + overlayContent + drawerContent, DebugDrawer wrapper (_k) / S: closed (translate ±100%, opacity 0), open (translate 0%, 275ms ease-in-out), disableAnimation (transition: none), disabled | anchor, isOpen, drawerContent, companionContent, overlayContent (+4) |
| 142 | `gameplay_react.resource_pack_override_provider` | `ResourcePackOverrideProvider` | `theming_and_overrides` | — | V: translates legacy JSON UI pack:// 9-slice textures and RGB tint arrays into Ore UI borderImageSource/Slice/Width + coh-color-matrix() / S: default, hover/focused, pressed/selected, locked/disabled | children, disablePackProtocol |

### 4.3 Data-Driven UI 组件 (`ddui`) — 共 34 项

| # | ID | 名称 | 分类 | DOM 标签 | 主要变体 / 状态 | 核心 Props 摘录 |
| ---: | --- | --- | --- | --- | --- | --- |
| 143 | `ddui.minecraft_context` | `minecraft:context (alias Context)` | `control_flow` | Fragment (Context.Provider) | V: $path (absolute), $relativePath (scoped) / S: — | data, children |
| 144 | `ddui.minecraft_context_list` | `minecraft:context_list (alias Context.List)` | `control_flow` | Fragment (repeating children for index 0..length-1) | V: array repetition bound to $.length / S: — | data, children |
| 145 | `ddui.minecraft_visibility` | `minecraft:visibility` | `control_flow` | Fragment (conditional mount) | V: visible=true (default if null), visible=false (unmounted) / S: visible, hidden | visible, children |
| 146 | `ddui.minecraft_form_panel` | `minecraft:form_panel` | `form_layout` | fast-div | V: colorMode (modalForm, dark, custom ddui-style-id-*) / S: default, stacked | colorMode, stacked, children |
| 147 | `ddui.minecraft_form_text` | `minecraft:form_text` | `form_display` | fast-div, fast-p, p | V: type: 'body' (default) | 'header', multiline: boolean, styleId colorMode wrapper / S: default | text, type, multiline, styleId |
| 148 | `ddui.minecraft_form_spacing` | `minecraft:form_spacing` | `form_layout` | fast-div | V: default (--panelSpacingSize) / S: — | — |
| 149 | `ddui.minecraft_form_close_button` | `minecraft:form_close_button` | `form_controls` | div, fast-p | V: Creator DDUI plays 'random.click' on press / S: default, hovered, KeyE / Gamepad B | onClick |
| 150 | `ddui.minecraft_form_textfield` | `minecraft:form_textfield` | `form_controls` | fast-div, div, input | V: hardcoded maxLength: 5000, styleId colorMode wrapper / S: default, hovered, focused, selected (+1) | disabled, label, onChange, value, description (+3) |
| 151 | `ddui.minecraft_form_switch` | `minecraft:form_switch` | `form_controls` | fast-div, div, span | V: toggle switch inside InternalPanel / S: off, on, animating, hovered (+2) | disabled, title, value, description, tooltip (+3) |
| 152 | `ddui.minecraft_form_slider` | `minecraft:form_slider` | `form_controls` | fast-div, div | V: range defaults to [0, 100], step defaults to 1 if null/0, value defaults to 0 if null / S: default, hovered, focused, selected (+2) | disabled, title, onChange, value, description (+7) |
| 153 | `ddui.minecraft_form_dropdown` | `minecraft:form_dropdown` | `form_controls` | fast-div, div | V: options defaults to [] if null / S: collapsed, expanded, selected, hovered (+2) | disabled, label, onChange, value, options (+5) |
| 154 | `ddui.minecraft_form_button` | `minecraft:form_button` | `form_controls` | div, fast-div | V: vertical stack (formButtonWrapper), horizontal stack via HN context (formButtonWrapperHorizontal), with optional pack:// imageSrc icon / S: default, hovered, focused, pressed (+1) | disabled, label, onClick, tooltip, imageSrc (+4) |
| 155 | `ddui.minecraft_form_divider` | `minecraft:form_divider` | `form_layout` | fast-div | V: horizontal 2-tone bevel divider (--formDividerBorderTop/BottomColor) / S: default | styleId |
| 156 | `ddui.minecraft_form_scroll_view` | `minecraft:form_scroll_view` | `form_layout` | div, fast-div | V: floating scrollbar (default true), size='small' (passed in templates) / S: scrollable, non-scrollable | children, floating, size |
| 157 | `ddui.minecraft_form_image` | `minecraft:form_image` | `form_display` | fast-div, div | V: width ratio (0..1 -> percentage, <=0 or >1 -> 100%), static vs clickable / S: default, focused (if clickable) | src, pack, width, tooltip, onClick (+2) |
| 158 | `ddui.minecraft_form_horizontal_stack` | `minecraft:form_horizontal_stack` | `form_layout` | div | V: horizontal centered button/control row / S: default | children |
| 159 | `ddui.panel` | `Panel` | `container_ddui` | fast-div | V: colorMode / S: default | children, colorMode |
| 160 | `ddui.panel_text` | `Panel.Text` | `container_ddui` | fast-div, fast-p | V: body, header, multiline / S: default | text, type, multiline |
| 161 | `ddui.panel_spacing` | `Panel.Spacing` | `container_ddui` | fast-div | V: default / S: — | — |
| 162 | `ddui.panel_close_button` | `Panel.CloseButton` | `container_ddui` | div, fast-p | V: default / S: hovered | onClick |
| 163 | `ddui.container_layout` | `Container.Layout` | `container_ddui` | div, fast-div | V: vertical, horizontal / S: — | children, horizontal |
| 164 | `ddui.container_fixed_grid_layout` | `Container.FixedGridLayout` | `container_ddui` | fast-div | V: columns x rows / S: — | children, columns, rows |
| 165 | `ddui.container_slot` | `Container.Slot` | `container_ddui` | div, fast-div, fast-img | V: input, output, hotbar / S: hovered, focused, pressed, disabled (+3) | variant, x, y, item |
| 166 | `ddui.container_progress_bar` | `Container.ProgressBar` | `container_ddui` | div, fast-div | V: 0..1 progress / S: — | value, x, y, visible |
| 167 | `ddui.container_text` | `Container.Text` | `container_ddui` | fast-div, fast-text | V: grid-positioned text / S: visible, hidden | text, x, y, hidden |
| 168 | `ddui.trade_tier` | `Trade.Tier` | `container_ddui` | fast-div, fast-text | V: tier group / S: visible/hidden, unlocked/locked | tradeTier, children |
| 169 | `ddui.trade_offer` | `Trade.Offer` | `container_ddui` | fast-div, div, fast-text, fast-img | V: 1 or 2 buy ingredients -> sell item / S: selected, unaffordable, outOfUses, disabled (locked tier) | tradeOffer |
| 170 | `ddui.test_source_pack` | `Test.SourcePack` | `debug_ddui` | fast-div, fast-p | V: debug display of FN.pack & isCreatorDataDriven / S: — | — |
| 171 | `ddui.minecraft_form_dot_panel` | `minecraft:form.panel` | `nextgen_solid_ddui` | mc-panel | V: style_id: 'modalForm' (or any theme scope) / S: default | style_id, children |
| 172 | `ddui.minecraft_form_dot_text` | `minecraft:form.text` | `nextgen_solid_ddui` | mc-panel-text | V: default / S: default | text |
| 173 | `ddui.minecraft_form_dot_spacing` | `minecraft:form.spacing` | `nextgen_solid_ddui` | mc-panel-spacing | V: default / S: — | — |
| 174 | `ddui.minecraft_form_dot_close_button` | `minecraft:form.close_button` | `nextgen_solid_ddui` | mc-panel-close-button | V: default / S: hovered, pressed | — |
| 175 | `ddui.minecraft_primitive_checkbox` | `minecraft:primitive_checkbox` | `nextgen_solid_ddui` | mc-primitive-input-checkbox | V: default / S: unchecked, checked, disabled | checked |
| 176 | `ddui.minecraft_form_dot_textfield` | `minecraft:form.textfield` | `nextgen_solid_ddui` | mc-primitive-input-text | V: default / S: default, hovered, focused, filled (+1) | value, label, max_length |

### 4.4 Gameplay SolidJS 自定义元素与浮层 (`gameplay_solid`) — 共 42 项

| # | ID | 名称 | 分类 | DOM 标签 | 主要变体 / 状态 | 核心 Props 摘录 |
| ---: | --- | --- | --- | --- | --- | --- |
| 177 | `gameplay_solid.mc_primitive_button` | `mc-primitive-button` | `primitives` | mc-primitive-button, button, style | V: default (9-slice --mcPrimitiveButton*) / S: default, hover, active/pressed, focused (+1) | text, disabled |
| 178 | `gameplay_solid.mc_primitive_image` | `mc-primitive-image` | `primitives` | mc-primitive-image, div, img, style | V: unsliced (<img>), 9-slice (<div> border-image with slice & scale) / S: default | src, slice, scale |
| 179 | `gameplay_solid.mc_primitive_input_checkbox` | `mc-primitive-input-checkbox` | `primitives` | mc-primitive-input-checkbox, div, img, style | V: 2.4rem x 2.4rem pixelated checkbox / S: unchecked, checked, hover, focused (+1) | checked, disabled |
| 180 | `gameplay_solid.mc_primitive_input_text` | `mc-primitive-input-text` | `primitives` | mc-primitive-input-text, div, input, style | V: default, icon='search' (with --iconsSearch*) / S: default, hovered, focused, filled (+1) | value, disabled, placeholder, icon, maxlength |
| 181 | `gameplay_solid.mc_anvil_name_input` | `mc-anvil-name-input` | `block_actors` | mc-anvil-name-input, mc-primitive-input-text, style | V: 9-slot-wide anvil rename input wrapping mc-primitive-input-text / S: enabled (anvilModel.hasInputItem), disabled | — |
| 182 | `gameplay_solid.mc_container_slots` | `mc-container-slots` | `containers_and_slots` | mc-container-slots | V: scrollable or fixed slot grid / S: scrollable, non-scrollable, focus-hidden | container, columns, focus-hidden, focus-offset-x, focus-offset-y |
| 183 | `gameplay_solid.mc_container` | `mc-container` | `containers_and_slots` | mc-container | V: container context wrapper / S: default | container |
| 184 | `gameplay_solid.mc_container_slot` | `mc-container-slot` | `containers_and_slots` | mc-container-slot | V: input, output, hotbar (+1) / S: default, hovered, focused, selected (+4) | container, index, x, y |
| 185 | `gameplay_solid.mc_container_cursor` | `mc-container-cursor` | `containers_and_slots` | mc-container-cursor | V: floating held item following pointer/gamepad / S: hidden, visible | — |
| 186 | `gameplay_solid.mc_focus_grid` | `mc-focus-grid` | `layout_and_focus` | mc-focus-grid, slot, style | V: 2D gamepad focus navigation grid / S: default | columns, row-span, focus-offset-x, focus-offset-y |
| 187 | `gameplay_solid.mc_container_fixed_grid` | `mc-container-fixed-grid` | `containers_and_slots` | mc-container-fixed-grid, div, slot, style | V: fixed-coordinate block actor slot grid / S: default | rows, columns, focus-offset-x, focus-offset-y |
| 188 | `gameplay_solid.mc_container_icon` | `mc-container-icon` | `decorations_and_progress` | mc-container-icon, div, style | V: arrow, plus, disabled-cross / S: visible, hidden (data-bind-if) | type, x, y, visible |
| 189 | `gameplay_solid.mc_container_slot_icon_decoration` | `mc-container-slot-icon-decoration` | `decorations_and_progress` | mc-container-slot-icon-decoration, div, style | V: helmet, chestplate, leggings (+6) / S: visible, hidden | variant, visible |
| 190 | `gameplay_solid.mc_container_slot_progress_decoration` | `mc-container-slot-progress-decoration` | `decorations_and_progress` | mc-container-slot-progress-decoration, div | V: radial (furnace/smoker/blastFurnace flame), linear-decay (smelt arrow/decay bar) / S: idle (progress==0), active (progress!=0), populated | variant, progress, populated |
| 191 | `gameplay_solid.mc_input_legend` | `mc-input-legend` | `navigation_and_hints` | mc-input-legend, div, style | V: gamepad button glyph hints bar / S: visible (gamepad), hidden (!isFocusInputGamepad) | — |
| 192 | `gameplay_solid.mc_panel` | `mc-panel` | `panels_and_layout` | mc-panel, slot, style | V: 9-slice themed container panel (color-mode: dark, furnace, smoker, blastFurnace, workbench, anvil*, chest, copperChest*, enderChest, barrel, shulkerBox*, recipeBook, modalForm) / S: default | colorMode |
| 193 | `gameplay_solid.mc_panel_spacing` | `mc-panel-spacing` | `panels_and_layout` | mc-panel-spacing, style | V: --panelSpacingSize spacer / S: default | — |
| 194 | `gameplay_solid.mc_panel_text` | `mc-panel-text` | `panels_and_layout` | mc-panel-text, div, style | V: themed panel title/body text / S: default | text |
| 195 | `gameplay_solid.mc_inventory` | `mc-inventory` | `inventory` | mc-inventory, div, mc-container-slots, mc-panel (+3) | V: player inventory panel + integrated/detached hotbar / S: wide (integrated hotbar), narrow (detached hotbar), replaced by recipe book | — |
| 196 | `gameplay_solid.mc_recipebook_open_close_toggle` | `mc-recipebook-open-close-toggle` | `recipe_book` | mc-recipebook-open-close-toggle, div, style | V: crafting-table, inventory, detached (beside hotbar) / S: closed, open, hovered, focused | x, y, variant, detached, checked |
| 197 | `gameplay_solid.mc_inventory_crafting` | `mc-inventory-crafting` | `inventory` | mc-inventory-crafting, div, mc-container-fixed-grid, mc-container-icon (+4) | V: 2x2 player crafting grid + arrow + output + recipe book toggle / S: default | x, y |
| 198 | `gameplay_solid.mc_inventory_equipment` | `mc-inventory-equipment` | `inventory` | mc-inventory-equipment, mc-container-slot, mc-container-slot-icon-decoration | V: 4-slot vertical armor column (helmet, chestplate, leggings, boots) / S: default | x, y |
| 199 | `gameplay_solid.mc_inventory_offhand_slot` | `mc-inventory-offhand-slot` | `inventory` | mc-inventory-offhand-slot, mc-container-slot, mc-container-slot-icon-decoration | V: single offhand slot with shield decoration / S: default | x, y |
| 200 | `gameplay_solid.mc_label` | `mc-label` | `panels_and_layout` | mc-label, div, style | V: default (--labelBorder*), positive (--typographySentimentPositiveColor), negative (--typographySentimentNegativeColor) / S: default, positive, negative | text, sentiment |
| 201 | `gameplay_solid.mc_layout` | `mc-layout` | `panels_and_layout` | mc-layout, div, mc-container-cursor, mc-focus-grid (+3) | V: safeZone viewport shell hosting blockActor, inventory, recipe-book, side-panel, detachedHotbarArea, cursor / S: default, sideBySide (narrow), withRecipeBook, inventoryReplaced (+1) | sidePanel, focus-offset-x, focus-offset-y |
| 202 | `gameplay_solid.mc_loom_patterns` | `mc-loom-patterns` | `block_actors` | mc-loom-patterns, div, style | V: scrollable loom banner pattern grid / S: default, selected, hovered, focused | — |
| 203 | `gameplay_solid.mc_panel_close_button` | `mc-panel-close-button` | `panels_and_layout` | mc-panel-close-button, style | V: top-right X close button / S: default, hovered, pressed | — |
| 204 | `gameplay_solid.mc_panel_decoration` | `mc-panel-decoration` | `panels_and_layout` | mc-panel-decoration, style | V: panel top latch/trim decoration (chest/copper chest/ender chest) / S: default | — |
| 205 | `gameplay_solid.mc_paperdoll` | `mc-paperdoll` | `inventory` | mc-paperdoll, img, style | V: live 3D rendered player paperdoll inside inventory (--containerPaperdoll*) / S: default | x, y |
| 206 | `gameplay_solid.mc_recipebook_craftable_toggle` | `mc-recipebook-craftable-toggle` | `recipe_book` | mc-recipebook-craftable-toggle, div, style | V: toggleable craftable-only filter latch / S: unchecked (default), checked (active), hovered, focused | checked, focus-offset-x, focus-offset-y |
| 207 | `gameplay_solid.mc_recipebook_search` | `mc-recipebook-search` | `recipe_book` | mc-recipebook-search, mc-panel-spacing, mc-primitive-input-text, style | V: recipe book search bar wrapping mc-primitive-input-text icon='search' / S: default, focused | — |
| 208 | `gameplay_solid.mc_recipebook_tabs` | `mc-recipebook-tabs` | `recipe_book` | mc-recipebook-tabs, div, style | V: horizontal tabs (wide), vertical tabs (narrow screen) / S: default, selected, hovered, focused | vertical |
| 209 | `gameplay_solid.mc_scrollable` | `mc-scrollable` | `scrolling` | mc-scrollable, div, slot, style | V: shadow-DOM scroll viewport with 9-slice border & scrollbar track / S: scrollable, non-scrollable | — |
| 210 | `gameplay_solid.mc_virtual_container` | `mc-virtual-container` | `containers_and_slots` | mc-virtual-container, div, style | V: virtualized recipe book slot grid with rowProbe / S: scrolling | container, columns, slotCount, scrollViewTop, scrollViewHeight (+2) |
| 211 | `gameplay_solid.mc_recipebook` | `mc-recipebook` | `recipe_book` | mc-recipebook, div, mc-panel, mc-panel-spacing (+6) | V: complete recipe book panel (tabs + header + craftable toggle + search + scrollable virtual container) / S: closed, open, parked | colorMode, open, parked |
| 212 | `gameplay_solid.floating_focus_indicator` | `SolidFloatingFocusIndicator (gs)` | `overlays` | div | V: tracks focused custom element bounding rect via RAF / S: visible (display:block), hidden (display:none) | — |
| 213 | `gameplay_solid.bundle_tooltip` | `SolidBundleTooltip (hs)` | `overlays` | div | V: 16 dye color modes via data-bind-mc-color-mode, RightStick gamepad slot navigation / S: visible, empty, full, slot selected | — |
| 214 | `gameplay_solid.split_amount_selector` | `SolidSplitAmountSelector (ys)` | `overlays` | div | V: bound to customSplitModel.fillWidth & customSplitModel.amount / S: visible (opacity:1), hidden (opacity:0) | — |
| 215 | `gameplay_solid.gameplay_tooltip` | `SolidGameplayTooltip (Cs)` | `overlays` | div, p | V: 400ms hover delay, Minecraft § formatting code renderer / S: visible, hidden | — |
| 216 | `gameplay_solid.internal_scrollbar_track` | `SolidScrollbarTrack (internal helper)` | `scrolling` | div | V: draggable vertical scrollbar track + thumb used by mc-container-slots, mc-scrollable, mc-virtual-container / S: idle, dragging | — |
| 217 | `gameplay_solid.internal_scrollable_grid` | `SolidScrollableGrid (internal helper)` | `scrolling` | div | V: scrollable container slot grid wrapper with inset border + SolidScrollbarTrack / S: scrollable, non-scrollable | — |
| 218 | `gameplay_solid.internal_hotbar` | `SolidHotbar (Ga internal helper)` | `inventory` | div, mc-container-slots | V: integrated, detached (.hotbar.detached with 9-slice --containerDetachedHotbar*) / S: default, detached | — |

### 4.5 Bedrock Editor 编辑器基础元素 (`editor`) — 共 54 项

| # | ID | 名称 | 分类 | DOM 标签 | 主要变体 / 状态 | 核心 Props 摘录 |
| ---: | --- | --- | --- | --- | --- | --- |
| 219 | `editor.theme_provider` | `EditorThemeProvider & UIZoomProvider` | `theming_and_primitives` | fast-div, div, style | V: Dark, Light, Redstone (+3) / S: default | children, forcedTheme, variant |
| 220 | `editor.image` | `EditorImage` | `theming_and_primitives` | fast-div, div, img | V: Static, Animated (sprite-sheet), Gif (+2) / S: active, default, mute, disabled (+1) | src, type, filtering, width, height (+4) |
| 221 | `editor.icon` | `EditorIcon (118 Built-in CSS-Mask Icons)` | `theming_and_primitives` | fast-div | V: 118 named icons in DI, Small (0.5rem), Medium (1rem) (+2) / S: active, default, mute, disabled | icon, imageState, variant, iconSize, rotationClockWise (+3) |
| 222 | `editor.data_image` | `EditorDataImage (Block / GeoItem / Structure / Icon Thumbnail)` | `theming_and_primitives` | fast-div, fast-img | V: Default (URL), Block (atlas + fallback map + live geo-item://), Icon (BI) (+1) / S: default, disabled, hasBorder | value, type, size, disabled, variant (+1) |
| 223 | `editor.text` | `EditorText` | `theming_and_primitives` | fast-div, span | V: primaryActive, primaryDefault, primaryMute (+8) / S: default, bold, inline, breakWord | children, variant, align, verticalAlign, inline (+3) |
| 224 | `editor.text_markup` | `EditorTextMarkup` | `theming_and_primitives` | fast-div, span, div | V: rich inline markup, useTextOnlyTags, inline vs block / S: default | text, bold, align, useTextOnlyTags, inline |
| 225 | `editor.flex_box` | `EditorFlexBox (Property Container)` | `layout_and_chrome` | fast-div, div | V: direction: Column | Row, margins: None | Top | Right | Bottom | Left | All, alignment: Start | Center | End (+1) / S: visible, hidden | children, direction, margins, visible, wrap (+7) |
| 226 | `editor.divider` | `EditorDivider (editorUI:Divider)` | `layout_and_chrome` | div | V: horizontal (default), vertical / S: default | vertical |
| 227 | `editor.keycap_badge` | `EditorKeycapBadge` | `theming_and_primitives` | fast-div, div | V: primary, secondary, theme-inverted light/dark pill / S: default | label, variant |
| 228 | `editor.button` | `EditorButton (editorUI:Button)` | `buttons_and_actions` | div, fast-div | V: primary, secondary, confirmation (success) (+2) / S: default, hovered, focused (insetFocus option), pressed (+1) | children, icon, variant, disabled, onClick (+6) |
| 229 | `editor.icon_button` | `EditorIconButton` | `buttons_and_actions` | div, fast-div | V: compact icon-only button, primary / secondary / mute, 0/90/180/270 iconRotation / S: default, hovered, focused, pressed (+1) | onClick, icon, iconRotation, iconSize, iconAnimation (+5) |
| 230 | `editor.button_pane` | `EditorButtonPane (editorUI:ButtonPane)` | `buttons_and_actions` | fast-div, div | V: Vertical, Horizontal, Wrapping / S: default | pane, margins, itemWidth, paneContext |
| 231 | `editor.link` | `EditorLink (editorUI:Link)` | `buttons_and_actions` | div, fast-div | V: primary, coordinate3 (blue), underline (+2) / S: default, hovered, focused, disabled | text, link, variant, underline, showIcon (+4) |
| 232 | `editor.checkbox` | `EditorCheckbox (editorUI:Boolean Checkbox)` | `inputs_and_property_items` | div, fast-div | V: Checkbox (default size 3.2rem), custom icon + showIconUnchecked, with label & description / S: unchecked, checked, hovered, focused (+1) | value, title, description, disabled, hideLabel (+4) |
| 233 | `editor.toggle_switch` | `EditorToggleSwitch (editorUI:Boolean ToggleSwitch)` | `inputs_and_property_items` | div, fast-div, span | V: ToggleSwitch variant of editorUI:Boolean wrapping Ore BaseSwitch / S: off, on, animating, hovered (+2) | title, value, enable, variant, hideLabel (+2) |
| 234 | `editor.toggle_button_and_group` | `EditorToggleButton, ToggleHeader & ToggleContainer (editorUI:ToggleGroup)` | `buttons_and_actions` | div, fast-div | V: icon+text toggle button, textToggle, inlineContent (+3) / S: unselected, selected, hovered, focused (+3) | items, value, enable, hideLabel, hideEntryLabels (+5) |
| 235 | `editor.text_field` | `EditorTextField (editorUI:String)` | `inputs_and_property_items` | div, fast-div, input, textarea | V: single-line, multiline (multilineHeight), inlineLabel (+3) / S: default, hovered, focused, error (invalid regex) (+1) | value, title, description, placeholder, disabled (+7) |
| 236 | `editor.number_input_and_slider` | `EditorNumberInput & NumberSlider (editorUI:Number)` | `inputs_and_property_items` | div, fast-div, input | V: InputField, InputFieldAndSlider (with BaseSlider), Integer vs Float (isInteger) (+1) / S: default, hovered, focused, dragging (+2) | title, value, min, max, isInteger (+5) |
| 237 | `editor.vector_input` | `EditorVector2 & EditorVector3 Input (editorUI:Vector2 / Vector3)` | `inputs_and_property_items` | div, fast-div, input | V: Vector2 (hideZAxis), Vector3 (X/Y/Z), Integer vs Float (+1) / S: default, focused, error, disabled | label, value, minX/Y/Z, maxX/Y/Z, defaultX/Y/Z (+6) |
| 238 | `editor.keybinding_field` | `EditorKeybindingField` | `inputs_and_property_items` | div, fast-div | V: key + modifier (None/Alt/Control/Shift/Any) capture field with exclusive checkbox / S: idle, recording/focused, confirm, conflict error (+1) | key, modifier, disabled, alwaysNotifyOnBlur, onBindingChanged (+1) |
| 239 | `editor.dropdown` | `EditorDropdown (editorUI:Dropdown + MenuOnly Context Menu)` | `selection_and_pickers` | div, fast-div | V: standard trigger + dropdown menu, menuOnly (anchored context menu), image/icon options (+1) / S: closed, open, item selected, hovered (+2) | options, value, menuOnly, maxVisibleOptionCount, disabled (+1) |
| 240 | `editor.combobox_list_search` | `EditorListSearchField & ComboBox (editorUI:ComboBox)` | `selection_and_pickers` | div, fast-div, input | V: Custom entries, Block picker (with block thumbnail), Entity picker (+1) / S: closed, searching/open, noResults, disabled | title, value, dataType, entries, defaultValue (+5) |
| 241 | `editor.color_picker` | `EditorColorPicker (editorUI:ColorPicker)` | `selection_and_pickers` | div, fast-div, input | V: Default (popup gradient), Inline, Expanded (+2) / S: closed, popup open, dragging 2D gradient/hue/alpha, disabled | value, variant, hideAlpha, hideGradient, hideLabel (+3) |
| 242 | `editor.tag_container` | `EditorTagContainer (editorUI:TagContainer)` | `selection_and_pickers` | div, fast-div | V: Primary, Inverted, removable tag chips + pool selector menu + add-new-tag modal / S: default, menuOpen, hovered, disabled | tags, tagsPool, variant, canAddNewTag, menuLocation (+3) |
| 243 | `editor.data_picker_modal` | `EditorDataPickerModal (Block / Entity / Structure Picker)` | `selection_and_pickers` | div, fast-div, fast-img | V: Search by Name vs Search by Color (zD), Recently Used list, averageColor swatch (+1) / S: default, hovered, pressed, selected | dataType, defaultId, initialViewMode, onDataPicked, onClosed (+1) |
| 244 | `editor.block_list_and_table` | `EditorBlockList, BlockTable & PaletteItem (editorUI:BlockList / BlockTable)` | `selection_and_pickers` | div, fast-div, fast-img | V: BlockList (add/remove/clear/change rows), BlockTable (grid/table of blocks with menu button), PaletteItem: Simple vs Probability weighted / S: default, hovered, focused, pressed | blockList, numOfItems, showMenuButton, onBlockAdded/Removed/Change |
| 245 | `editor.progress_indicator` | `EditorProgressIndicator (editorUI:ProgressIndicator)` | `display_and_data` | div, fast-div | V: Spinner (indeterminate), ProgressBar (determinate 0..1) / S: loading, progress 0..100% | variant, title, progressValue, hiddenLabel, tooltip (+1) |
| 246 | `editor.property_text_and_image` | `EditorPropertyText & PropertyImage (editorUI:Text / Image)` | `display_and_data` | div, fast-div, fast-img | V: bordered/unbordered read-only text with alignment, static/clickable PropertyImage (Default/Block/Icon/Structure) / S: default, clickable | value, border, alignment, imageType, imageWidth (+3) |
| 247 | `editor.data_table` | `EditorDataTable (editorUI:DataTable)` | `display_and_data` | div, fast-div | V: bordered key-value / multi-column table with header row / S: default | title, entries, containerSize |
| 248 | `editor.list_view_control` | `EditorListViewControl` | `display_and_data` | div, fast-div | V: item count header + sort dropdown (8 sort orders) + name filter + tag filter + show options / S: filterInactive, filterActive | dataCount, sortOptions, selectedSortOption, nameFilter, tagFilter (+3) |
| 249 | `editor.collection_tree` | `EditorCollectionTree (editorUI:CollectionTree)` | `display_and_data` | div, fast-div | V: hierarchical collapsible folder tree with entry rows, sorting, name filtering, header actions, drag-and-drop relocation / S: collapsed, expanded, selected, dragging/drop-target | folders, sortType, nameFilter, canDragDropEntries |
| 250 | `editor.list_pane` | `EditorListPane & VirtualizedGrid (editorUI:ListPane)` | `display_and_data` | div, fast-div | V: slot variants: Button, Bool, Image, Text, layout sizing: Fixed, Fit, Expand, multi-column virtualized grid (+1) / S: default, selected, hovered, clickable (+1) | slotLayout, slotHeight, slotVariant, columnCount, hasSlotOutline (+2) |
| 251 | `editor.graph` | `EditorGraph (SVG Linear / Bezier Curve Editor)` | `graphs_and_timelines` | div, fast-div, svg, path (+1) | V: 2D curve graph, 1D timeline graph (isOneDimension), Linear vs Bezier (Xz) (+2) / S: default, keyboardFocus, navigationFocus, node dragging (+2) | nodes, isOneDimension, precision, graphMinBound, graphMaxBound (+3) |
| 252 | `editor.timelines` | `EditorColorTimeline, NumberTimeline & Vector3Timeline` | `graphs_and_timelines` | div, fast-div, svg | V: ColorTimeline (gradient backdrop + RGBA swatches), NumberTimeline (2D curve + grid step/slice), Vector3Timeline (3-channel X/Y/Z timeline) / S: editable, isReadOnlyGraph, disableAddRemoveNodes | title, value, precision, minBound, maxBound (+3) |
| 253 | `editor.timeline_player` | `EditorTimelinePlayer & DurationHandle (editorUI:TimelinePlayer)` | `graphs_and_timelines` | div, fast-div | V: multi-track keyframe timeline player with time ruler (P$/x$), playhead, group selector, redistribute button, draggable duration handle (w$) / S: Stopped, Playing, dragging playhead/duration/keyframe, keyframe selected (+1) | duration, time, precision, isPlaying, groups (+5) |
| 254 | `editor.minimap` | `EditorMinimap (editorUI:Minimap)` | `graphs_and_timelines` | div, fast-div | V: FollowPlayer vs FreeCenter tracking, rotatable player arrow, clickable markers: Multiplayer, Location, Custom / S: default, marker hovered/clicked, disabled (opacity: 0.4) | data, variant, onMarkerClick |
| 255 | `editor.menu_bar` | `EditorMenuBar` | `layout_and_chrome` | div, fast-div | V: horizontal top application menu bar with dynamic overflow menu ('...') / S: closed, menu open, item hovered/focused | menusState |
| 256 | `editor.menu_and_menu_item` | `EditorMenu & MenuItem (editorUI:Menu)` | `layout_and_chrome` | div, fast-div | V: recursive cascading dropdown/context menu, submenu arrows, checkmark toggle items (+2) / S: default, hovered, focused, submenu open (+2) | id, items, depth, closeOnActionItemClick, onItemClicked |
| 257 | `editor.action_bar_and_tray` | `EditorActionBar, ActionTray, ActionItem & ActionItemSelector` | `layout_and_chrome` | div, fast-div | V: customizable left & right action trays (maxTrayItemCount=10), ActionItem with optional submenu chevron & notification badge, ActionItemSelector popover for customizing tray slots / S: default, selected, hovered, focused (+3) | maxTrayItemCount, disablePersistence, title, icon, hasMenu (+3) |
| 258 | `editor.tool_rail` | `EditorToolRail` | `layout_and_chrome` | div, fast-div | V: vertical left modal tool rail (Selection, BrushPaint, PastePreview, extensions), tool hover expands ToolDrawer / S: default, selected tool, hovered, focused | onHoverChanged |
| 259 | `editor.status_bar` | `EditorStatusBar & StatusBarItem` | `layout_and_chrome` | div, fast-div | V: Left & Right aligned bottom status bar regions, icon + EditorTextMarkup + TopStart tooltip / S: visible, hidden | item |
| 260 | `editor.hotbar` | `EditorHotbar, HotbarSlot & HotbarPanel` | `layout_and_chrome` | div, fast-div, fast-img | V: 9-slot floating bottom hotbar with Simple & Probability block previews, active hotbar outline (--hotbarOutline), hotbar switcher & palette management panel / S: default, selected slot, hovered, disabled | index, data, selectedIndex, maxSlotCount, hideControlButtons (+1) |
| 261 | `editor.drawer_and_split_layout` | `EditorDrawer, SplitLayout (gO.*) & DockStorage` | `layout_and_chrome` | div, fast-div | V: ToolDrawer (leading 25.6rem), RightDrawer (trailing), BottomDrawer (trailing 19.2rem) (+3) / S: expanded, collapsed, locked/unlocked, hover-to-expand (+2) | id, defaultSize, collapsed, locked, hidden (+4) |
| 262 | `editor.panel_content_header` | `EditorPanelContentHeader` | `layout_and_chrome` | div, fast-div | V: dockable/collapsible panel title bar with icon, title, infoTooltip, badge, dock/undock, expand/collapse, close buttons / S: expanded, collapsed, draggable, noBorders | title, icon, infoTooltip, expanded, expandable (+5) |
| 263 | `editor.window_panel` | `EditorWindowPanel (Floating Resizable Window)` | `layout_and_chrome` | div, fast-div | V: floating draggable window with 8-way edge/corner drag resize (Horizontal/Vertical/Both), active window z-index management, collapse-to-titlebar / S: expanded, collapsed, active/focused, dragging (+1) | title, windowId, defaultWidth, defaultHeight, minSizeX/Y (+5) |
| 264 | `editor.tab_container` | `EditorTabContainer & EditorTab` | `layout_and_chrome` | div, fast-div | V: horizontal tab bar with icon+label tabs, shrinkable tabs, pagination / scroll-to-change-pages, overflow menu / S: unselected, selected, hovered, focused (+1) | tabs, selectedTab, shrinkable, scrollToChangePages, onMenuClick |
| 265 | `editor.expander` | `EditorExpander (Collapsible SubPane Section)` | `layout_and_chrome` | div, fast-div | V: primary / secondary, optional header checkbox (hasCheckbox), custom headerContent (+2) / S: expanded, collapsed, disabled, noAnimation | title, children, expanded, disabled, icon (+6) |
| 266 | `editor.remote_pane` | `EditorRemotePane (SubPane / SubPaneHeader / ProxyPane Host)` | `layout_and_chrome` | div, fast-div | V: Root, Sub, SubPaneHeader, ProxyPane, ModalOverlay, ModalControl, ModalDialog, List, CollectionTreeFolder, ListViewControl, Introduction, TimelinePlayer / S: visible, collapsed, loading | data, proxyFactory, paneContext, hasExternalActivator |
| 267 | `editor.modal` | `EditorModal, ErrorModal & ConflictMessagesPopup` | `overlays_and_modals` | div, fast-div | V: default modal, overlay modal with optional viewport rect cutout, ErrorModal (+2) / S: open, closed, Escape-to-close | title, children, maxWidth, showCloseButton, titleAlignment (+3) |
| 268 | `editor.tooltip` | `EditorTooltip (12-Direction Anchored Tooltip)` | `overlays_and_modals` | div, fast-div | V: 12 directional placements (ZC), interactive vs pointer-events:none, rich content + title/description/image / S: hidden, visible (z-index: 1000) | activatorRef, tooltip, defaultPosition, interactive, pointer |
| 269 | `editor.toast` | `EditorToast (Notification Banner)` | `overlays_and_modals` | div, fast-div | V: Info, Warning, Error (+3) / S: hidden, entering/visible, exiting | toastNotification |
| 270 | `editor.tutorial_overlay` | `EditorTutorialOverlay` | `overlays_and_modals` | div, fast-div | V: dimmed viewport spotlight with tutorial step instructions and action buttons / S: active, inactive | data, onOverlayButtonClick |
| 271 | `editor.crosshair_and_marquee` | `EditorCrosshairMode Banner & EraseSelectionMarquee` | `overlays_and_modals` | fast-div, div, fast-text | V: Crosshair mode HUD pill banner, 2D drag-box EraseSelectionMarquee overlay / S: visible, hidden | text, when |
| 272 | `editor.log_and_structure_panels` | `EditorLogPanel & EditorStructurePanel` | `built_in_panels` | div, fast-div | V: LogPanel (severity filters Info/Warning/Error/Debug, autoScroll, copy), StructurePanel (GridView/ListView, Small/Medium/Large cards, Import/Export/Tag/Delete) / S: default, selected, readOnly, filtering | noCopyToClipboard, defaultVisible |
