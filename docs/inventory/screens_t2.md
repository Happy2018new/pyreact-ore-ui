# 步骤 3：国际版 Bedrock 1.26.71 Ore UI 全量实装界面盘点报告（集合 T2）

> **数据来源**：3 份路由清单（`routes.json` / `routes-react.json` / `routes-solid.json`）+ 全部 6 套前端 JS Bundle 路由/面板/弹窗源码解析 + `Minecraft.Windows.exe.i64` IDA Pro C++ Router / 特性门控 / Facet & CommandGroup 总注册表逆向。
> **完整机读清单（含逐页路由、子页签枚举、依赖 Facets、使用到的 T1 组件及 C++ 全部 114 Facets + 103 Queries + 49 CommandGroups）**：见同目录 [screens_t2.json](screens_t2.json)。
> 按相同的页面 ID 查[转写规格](page_specs.json)、[组合模板](ui_templates.json)和[官方网页场景](web_scenarios.json)。入口类型与证据范围见[准备索引](preparation.md)。

---

## 一、集合 T2 总规模与分布

国际基岩版 `1.26.7101.0` Ore UI 共盘点出 **216 个界面/路由/面板/弹窗条目**（含 **494** 个已核实的子页签/变体状态），覆盖全部 6 个 HTML 入口：

### 1.1 按实现状态统计
| 状态 (`implementation_status`) | 数量 | 说明 |
| --- | ---: | --- |
| `implemented` | **188** | 完整实装页面、方块实体容器界面、全局抽屉、编辑器面板与弹窗 |
| `variant_of_route` | **5** | 同一宿主路由下的具体内置模板或模式视图（如 `minecraft:custom_form` / `message_box` / `mc_custom_form` / 编辑器模式层） |
| `redirect` | **14** | 路由重定向条目（跳转至规范路由） |
| `alias` | **4** | 路由别名条目 |
| `stub` | **5** | 源码确认空桩（`gameplay-react` 2 条已迁往 Solid、`pause-menu/debug-drawer` 发布版剥离、1 条菜单空桩、1 条编辑器未引用死代码弹窗） |

### 1.2 按 HTML 入口统计
| 入口文件 (`entry_html`) | 条目数 |
| --- | ---: |
| `/hbui/editor-menu.html` | **9** |
| `/hbui/editor-project.html` | **37** |
| `/hbui/gameplay-react.html` | **3** |
| `/hbui/gameplay-solid.html` | **20** |
| `/hbui/gameplay.html` | **8** |
| `/hbui/index.html` | **139** |

### 1.3 按功能模块分组（共 25 组，步骤 6 & 步骤 7 无差别全量模板化清单）
| 模块分组 (`module_group`) | 条目数 |
| --- | ---: |
| `realms` | **40** |
| `editor_panels_and_modals` | **34** |
| `gameplay_block_actors` | **16** |
| `play` | **12** |
| `editor_menu` | **9** |
| `marketplace` | **9** |
| `pre_start` | **9** |
| `friends_and_party` | **8** |
| `gameplay_screens` | **8** |
| `new_player_path` | **8** |
| `sign_in_and_account` | **8** |
| `disconnected_and_errors` | **6** |
| `edit_world` | **6** |
| `gameplay_ddui` | **6** |
| `misc_and_overlays` | **6** |
| `screenshots` | **6** |
| `create_world` | **5** |
| `inbox_and_announcements` | **4** |
| `profile_and_achievements` | **4** |
| `storage` | **4** |
| `editor_workspace` | **3** |
| `settings` | **2** |
| `chat` | **1** |
| `gameplay_inventory` | **1** |
| `main_menu` | **1** |

---

## 二、C++ 宿主路由门控与全量数据桥接总表（步骤 4 离线框架一手契约）

1. **C++ 完整注册表规模（IDA 数学证明无遗漏）**：
   - **Legacy Facets**：**114** 个（`core.screenReader` 1 + `vanilla.editor*` 11 + `vanilla.*` 102，`sub_147233A40` 全局 228 次调用 = 114×2）；
   - **现代 `*Query`**：**103** 个（`editor.*` 7 + Core/通用 8 + `vanilla.*`/Realms 63 + `vanillaGameplay*` 25）；
   - **`__commands__` CommandGroups**：**49** 个（36 主池 + 13 Realms/Marketplace 池）；
   - **独立 Core 模型**：`core.input`, `core.safeZone`, `core.animation`, `core.locale`, `core.device.{display,network,platform,storage}`, `core.RouterState`, `core.RouterLocation` 等 17 项。
2. **`OreUI::Router` 事件协议（`sub_147234D90` / `sub_147234FF0`）**：
   - 入站 5 事件：`core:router:push`, `core:router:replace`, `core:router:back`, `core:router:go`, `core:router:requestState`；
   - 出站 1 事件：`core:router:changed`（载荷 `core.RouterState { length, action, location, history }`）。
3. **前端入口选择与特性门控（`sub_1466BF110` / `sub_14202BDD0`）**：
   - Option `593`：`val == 1` 加载 `/hbui/gameplay-react.html` + `routes-react.json`；`val == 3` 加载 `/hbui/gameplay-solid.html` + `routes-solid.json`；`0`/`2` 跳过；
   - 动态重写器：`/settings` → `/oreui-settings`（`sub_142058A30`）；`/main-menu` ↔ `/legacy-main-menu`（`sub_142926C60`）。
4. **C++ vs JS 局内路由差异核对**：C++ 23 项静态局内路由表（`0x15034fab8`）中包含 `/gameplay/block-actors/brewing-stand`，其在 `1.26.71` `gameplay-solid.js` 中尚未挂载实现（`gameplay-solid` 已实装其余全部 16 种方块实体容器 + 背包 + DDUI）。

---

## 三、集合 T2 完整 216 项实装界面总目录

### `chat` — 共 1 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 121 | `text_chat_options` | `TextChatOptions` | `index.html` | `/text-chat/options` | `implemented` | CopyOrReportMessages, MuteOrReportPlayers | — |

### `create_world` — 共 5 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 17 | `create_new_world_seed_templates` | `SeedTemplates` | `index.html` | `/create-new-world/seed-templates` | `implemented` | — | vanilla.createNewWorld, vanilla.seedTemplates |
| 18 | `create_new_world` | `CreateNewWorld` | `index.html` | `/create-new-world/:tab/:worldTemplateId?` | `implemented` | general, advanced, multiplayer, cheats (+6) | core.animation, core.device.platform, core.screenReader (+30) |
| 45 | `start_from_template` | `StartFromTemplate` | `index.html` | `/start-from-template/:tab` | `implemented` | marketplace-pass, featured-creators, owned-by-me | core.device.network, core.device.platform, vanilla.featuredWorldTemplateList (+10) |
| 124 | `redirect_create_new_world` | `RedirectCreateNewWorld` | `index.html` | `/create-new-world` | `redirect` | redirect_to:/create-new-world/general | — |
| 126 | `redirect_start_from_template` | `RedirectStartFromTemplate` | `index.html` | `/start-from-template` | `redirect` | redirect_to:/start-from-template/marketplace-pass | — |

### `disconnected_and_errors` — 共 6 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 75 | `player_banned_modal` | `PlayerBannedModal` | `index.html` | `/player-banned-modal` | `implemented` | banType:0(minecraft), banType:1(xboxLive), isPermanent:0(temporary), isPermanent:1(permanent) | vanilla.playerBanned |
| 76 | `player_report` | `PlayerReport` | `index.html` | `/player-report` | `implemented` | optionsSource:service, optionsSource:legacy | core.screenReader, vanilla.currentParty.dataQuery, vanilla.partyChat.enabledQuery (+6) |
| 94 | `disconnected` | `Disconnected` | `index.html` | `/disconnected` | `implemented` | Standard, Server, ClientMismatch | core.device.platform, vanilla.connectionErrorInfoFacet, vanilla.menus.clientUpdatesSupportQuery |
| 95 | `disconnected_details` | `DisconnectedDetails` | `index.html` | `/disconnected/details` | `implemented` | — | — |
| 139 | `global_experience_join_error_modal` | `GlobalExperienceJoinErrorModal` | `index.html` | `*(overlay/modal)*` | `implemented` | — | — |
| 141 | `global_error_modal_index` | `GlobalErrorModalIndex` | `index.html` | `*(overlay/modal)*` | `implemented` | — | — |

### `edit_world` — 共 6 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 86 | `edit_realm_world` | `EditRealmWorld` | `index.html` | `/edit-realm-world/:id/:tab/:worldTemplateId?` | `implemented` | general, advanced, multiplayer, cheats (+6) | core.animation, core.commandState, core.device.platform (+36) |
| 87 | `edit_world` | `EditWorld` | `index.html` | `/edit-world/:id/:tab/:worldTemplateId?` | `implemented` | general, advanced, multiplayer, cheats (+6) | core.animation, core.commandState, core.device.platform (+34) |
| 88 | `edit_world_thumbnail` | `EditWorldThumbnail` | `index.html` | `/edit-world-thumbnail/:id` | `implemented` | — | core.device.platform, vanilla.screenshotGallery, vanilla.userAccount (+1) |
| 89 | `export_world` | `ExportWorld` | `index.html` | `/export-world/:id/:type` | `implemented` | regular, template | vanilla.notifications, vanilla.worldEditor, vanilla.worldOperations |
| 129 | `redirect_edit_realm_world` | `RedirectEditRealmWorld` | `index.html` | `/edit-realm-world/:id` | `redirect` | redirect_to:/edit-realm-world/:id/general | — |
| 130 | `redirect_edit_world` | `RedirectEditWorld` | `index.html` | `/edit-world/:id` | `redirect` | redirect_to:/edit-world/:id/general | — |

### `editor_menu` — 共 9 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 132 | `editor_menu_servers_add` | `EditorAddServer` | `editor-menu.html` | `/editor-menu/play/servers/add` | `implemented` | mode:add | core.commandState, core.input, vanilla.clipboard (+31) |
| 133 | `editor_menu_servers_edit` | `EditorEditServer` | `editor-menu.html` | `/editor-menu/play/servers/:id/:type/edit` | `alias` | mode:edit, type:external, type:third-party, type:realm (+1) | core.commandState, core.input, vanilla.clipboard (+31) |
| 134 | `editor_menu_play` | `EditorPlayScreen` | `editor-menu.html` | `/editor-menu/play/:tab/:id?/:type?` | `implemented` | projects, servers | core.commandState, core.input, vanilla.clipboard (+34) |
| 135 | `editor_menu_root_default_redirect` | `EditorMenuDefaultRedirect` | `editor-menu.html` | `/` | `redirect` | redirect_to:/editor-menu/play | — |
| 136 | `redirect_editor_menu_play` | `RedirectEditorMenuPlay` | `editor-menu.html` | `/editor-menu/play` | `redirect` | redirect_to:/editor-menu/play/projects | — |
| 145 | `global_error_modal_editor_menu` | `GlobalErrorModalEditorMenu` | `editor-menu.html` | `*(overlay/modal)*` | `implemented` | — | — |
| 146 | `global_modal_manager_editor_menu` | `GlobalModalManagerEditorMenu` | `editor-menu.html` | `*(overlay/modal)*` | `implemented` | — | — |
| 147 | `editor_menu_account_drawer` | `EditorMenuAccountDrawer` | `editor-menu.html` | `*(overlay/modal)*` | `implemented` | query:accountDrawerTab | core.commandState, core.input, vanilla.clipboard (+22) |
| 148 | `editor_menu_quit_game_modal` | `EditorMenuQuitGameModal` | `editor-menu.html` | `*(overlay/modal)*` | `implemented` | — | — |

### `editor_panels_and_modals` — 共 34 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 183 | `editor.menu_bar` | `Editor Top Menu Bar` | `editor-project.html` | `/editor#chrome:menu-bar` | `implemented` | Dynamic top-level script-registered menus (`TL` context) with nested submenus, Automatic responsive overflow '...' menu (`editor-menu-bar-overflow`) when width exceeded, Staging mode menu filtering (`VW`) | vanilla.editorScripting, vanilla.editorInputBinding |
| 184 | `editor.action_bar` | `Editor Top Action Bar (Left/Right Customizable Trays + Action Selector)` | `editor-project.html` | `/editor#chrome:action-bar` | `implemented` | Left Action Tray (`Editor.ActionBar.LeftTray`, default: [Undo, Redo]; Tutorial override: [Fill]), Center Block Hotbar slot (`AV`), Right Action Tray (`Editor.ActionBar.RightTray`, default: [Playtest, Settings]; Tutorial override: []), Customizable Action Item Selector popup (`EditorActionItemSelector` / `XV`) persisted in `vanilla.editorSettings` (+2) | vanilla.editor, vanilla.editorSettings, vanilla.editorScripting (+6) |
| 185 | `editor.hotbar` | `Editor Center Block Palette Hotbar` | `editor-project.html` | `/editor#chrome:hotbar` | `implemented` | 9-slot active block palette strip (`IV` `EditorHotbarSlot`) supporting Simple blocks and Weighted Probability palettes, Previous / Next hotbar switcher arrows, Hotbar Options Context Menu (`NV`, `editor:hotbarMenu`): Select Hotbar, Save to Hotbar, Save as New (`OV`), Manage Hotbars (`Sy.HotbarManagement`), Clicking active slot opens Block Picker (`YD`) for Simple items or Active Hotbar Panel (`Sy.HotbarActive`) for Probability items; hotkeys `Hotbar1..9` | vanilla.editorBlockPalette, vanilla.editorInputBinding, vanilla.editorProjectConstants |
| 186 | `editor.tool_rail` | `Editor Left Modal Tool Rail` | `editor-project.html` | `/editor#chrome:tool-rail` | `implemented` | Vertical modal tool group strip (`minecraft:core` default group + collapsible extension tool groups), Paginated / scroll-to-change-pages vertical list, Tutorial mode restricts rail to core selection tool (`nF`), Hidden during staging (`GB().isStaging`); mouse hover auto-expands left `ToolDrawer` | vanilla.editorSettings, vanilla.editorScripting, vanilla.editorTutorial |
| 187 | `editor.status_bar` | `Editor Bottom Status Bar` | `editor-project.html` | `/editor#chrome:status-bar` | `implemented` | Left-aligned (`Wy.Left`) and Right-aligned (`Wy.Right`) status items (`IL` context), Rich text markup (`EditorTextMarkup` / `GP`) supporting live `editor.projectInfo.systemQuery` & `editor.projectInfo.playerQuery` tokens (FPS, FrameTime, ServerTime, GPUTime, MemoryUsed, PlayerPos, CursorPos, CursorDeltaPos, TargetBlock, TargetBiome) | vanilla.editorScripting, editor.projectInfo.systemQuery, editor.projectInfo.playerQuery |
| 188 | `editor.panel.ui_settings` | `UI Settings Panel (Standalone & Settings Proxy Pane)` | `editor-project.html` | `/editor#panel:editor:paneClient:uiSettings` | `implemented` | UI Scale zoom dropdown (`allowedZoomLevels`), Font Size dropdown (50%, 75%, 100%, 125%, 150%, 175%, 200%), Color Theme dropdown (Dark, Light, Redstone, High Contrast + custom themes), New Content Badges controls: Suppress New Badges toggle, Clear All Badges, Restore All Badges (+1) | vanilla.editorSettings, editor.contentBadge.settingsQuery, editorContentBadgeCommandGroup (+1) |
| 189 | `editor.panel.control_help` | `Controls Help Panel & Active Tool Controls Sub-Drawer` | `editor-project.html` | `/editor#panel:editor:paneClient:controlHelp` | `implemented` | Main pane: Universal Controls (Global Project Shortcuts, Viewport Controls, Tool Mode Controls), Responsive WASD movement keycap visualizer: Wide (`movement-layout-wide` >25rem), Medium/Compact (`movement-layout-compact` >20rem), Narrow (`movement-layout-narrow`), Trailing sub-drawer `Editor.ControlHelp.ToolPane` (`Dq`, `active-tool-pane`): shows active modal tool's context bindings when a tool is selected, Direct gear-icon buttons opening `EditorKeyboardSettings` modal (`FK`) pre-selected to Global/Viewport/ToolMode/ActiveTool context | vanilla.editorInputBinding, vanilla.editorSettings, vanilla.editorScripting |
| 190 | `editor.panel.log` | `Editor Log Panel` | `editor-project.html` | `/editor#panel:editor:paneClient:log` | `implemented` | Default panel in `yy.BottomDrawer` (auto-opens on `editor:logError` event; suppresses viewport log toast while visible & expanded), Filter bar: Tag dropdown (`tagList`), Clear (`flush`), 4 severity checkboxes (Info, Warning, Error, Debug), Auto-scroll toggle, Filter & auto-scroll state persisted to `vanilla.editorSettings`, Per-entry severity icon, timestamp, tags, rich markup message, and Copy to Clipboard button | vanilla.editorLogging, vanilla.editorSettings, vanilla.clipboard |
| 191 | `editor.panel.structures` | `Structure Library Panel & Structure Details Sub-Drawer` | `editor-project.html` | `/editor#panel:editor:paneClient:structures` | `implemented` | List/Grid browsing of `vanilla.editorStructure.structureList` with Name search, Tag filter, and 4 Sort modes (`aY`: Atoz, Ztoa, BySource, ByTags), Batch multi-selection & action menu (`HY`: CheckAll, EditTags -> `MY`, Delete -> `kY`), Creation/IO actions (`cY`): Import, Export, New from Clipboard, New from Selection, Drag-and-drop structure item onto 3D Viewport triggers `copyToClipboard` + switches to `IC.PastePreview` modal tool (+1) | vanilla.editorStructure, vanilla.clipboard, vanilla.editorProjectConstants |
| 192 | `editor.panel.hotbar_active` | `Active Hotbar / Block Palette Editor Panel` | `editor-project.html` | `/editor#panel:editor:paneClient:hotbar` | `implemented` | Edits active block palette (`SS`) slots (`qX` / `$X`), Supports Simple Block slots and Weighted Probability Block List slots (add/remove/change block via `YD`, adjust weights, equalize/balance weights, convert Simple <-> Probability) | vanilla.editorBlockPalette, vanilla.editorProjectConstants |
| 193 | `editor.panel.hotbar_management` | `Multi-Hotbar Management Panel` | `editor-project.html` | `/editor#panel:editor:paneClient:hotbars` | `implemented` | Lists all saved block palettes (`yS`) as collapsible `EditorExpander` sections (`tY`), Active palette auto-expanded; per-palette options menu (`editor:hotbarsMenu`): Rename (opens `OV`) and Delete (`removeBlockPalette`, disabled when <=1 palette), Inline editing of every palette's slots via `qX` | vanilla.editorBlockPalette, vanilla.editorProjectConstants |
| 194 | `editor.panel.client_test` | `Client Test Panel (Experimental / Dev Only)` | `editor-project.html` | `/editor#panel:editor:paneClient:test` | `implemented` | Gated behind `vanilla.editor.experimentalFeature` (`dy`), Includes button 'Show Introduction Window' opening `Cy.IntroductionPanel` with `editor:clientPane:testPaneIntro` (`hX`) | vanilla.editor.experimentalFeature |
| 195 | `editor.panel.remote_pane_host` | `Script-Driven Remote Property Pane Host (Tool Panes, Settings, Minimap, Timeline, Extensions)` | `editor-project.html` | `/editor#panel:remote-pane-host` | `implemented` | Renders ALL C++/TypeScript script-defined `uC.Root` property panes (including default `wy.Settings = 'editor:pane:settings'`, active modal tool panes in `yy.ToolDrawer`, viewport panes `dC.Viewport`, bottom panes `dC.Bottom`, right-drawer panes, and undocked floating windows `oZ`), Supports all 30 `Vy` (`editorUI:*`) control/sub-pane types: BlockList, BlockTable, Boolean, Button, ButtonPane, CollectionTree, ColorPicker, ColorTimeline, ComboBox, DataTable, Divider, Dropdown, Image, Link, ListPane, Menu, Minimap (`vanilla.editorMinimap` + `editor.minimap.markersQuery`), Number, NumberTimeline, ProgressIndicator, ProxyPane (`Iy.UISettings`), String, SubPane (with optional SubPaneHeader checkbox/menu), TagContainer, Text, TimelinePlayer (`uC.TimelinePlayer`), ToggleGroup, Vector2, Vector3, Vector3Timeline, Supports collapsible trailing sub-drawer (`drawerSubPaneId`) and inline pane-scoped Modal Overlay (`BW`: `uC.ModalOverlay` + `uC.ModalControl`) | vanilla.editorScripting, vanilla.editor.paneCollapseAPI, vanilla.editorMinimap (+3) |
| 196 | `editor.window.floating_host` | `Undocked Floating Panel Window Host` | `editor-project.html` | `/editor#window:floating-host` | `implemented` | Hosts any contentId moved into `yy.Window` storage (client panels or remote panes) when `editor.panelDocking` is enabled, Draggable, resizable (`width: 40rem`, `height: 50rem` default), collapsible, dockable back to drawers | editor.panelDocking, core.editorFeatureFlag, vanilla.editor (+1) |
| 197 | `editor.window.introduction` | `Welcome / Introduction Guide Floating Window` | `editor-project.html` | `/editor#window:EditorUI.IntroductionPanel` | `implemented` | Triggered by `uC.Introduction` remote panes becoming visible or `editor-custom-event` with `action === py.ShowIntroductionPanel` (`{id, tab}`), Multi-tab guide layout (`vX` / `SX`) with optional tab icon, hero image (`contentImage`), header (`contentHeader`), and remote pane tab content (`CX` -> `qW`), Includes built-in 7-tab dev test fixture `hX` (`editor:clientPane:testPaneIntro` with `testImage.png`) | vanilla.editorScripting, vanilla.editor |
| 198 | `editor.window.debug_info` | `Debug Info / Performance Stats Floating Window (Experimental)` | `editor-project.html` | `/editor#window:EditorUI.DebugPanel` | `implemented` | Gated by `vanilla.editor.experimentalFeature` (`dy`); opened via ActionBar `JC.DebugWindowPanel`, Displays live FPS, Frame Time (with Min/Max), Server Time (with Min/Max), GPU Time, Memory Used, Memory Free, Expander context menu (`editor:debugStatsMenu`): 'Clear Tracked Limits' | vanilla.editor.experimentalFeature, editor.projectInfo.systemQuery, vanilla.editor |
| 199 | `editor.overlay.tutorial` | `Interactive Editor Tutorial Overlay` | `editor-project.html` | `/editor#overlay:editor:tutorialWindow` | `implemented` | Full-screen spotlight dimmer + positioned instruction window (`editor:tutorialWindow`) blocking non-target UI during active tutorial, 11 stages (`vw` enum): `tutorial.idle`, `tutorial.start`, `tutorial.movement`, `tutorial.hotbar`, `tutorial.selectionActivate`, `tutorial.selectionCreate`, `tutorial.selectionFill`, `tutorial.brushActivate`, `tutorial.brushAdd`, `tutorial.brushDelete`, `tutorial.end` | vanilla.editorTutorial, vanilla.editorInputState, vanilla.editorSettings |
| 200 | `editor.overlay.viewport_focus` | `3D Viewport Input Capture & Drop-Target Overlay` | `editor-project.html` | `/editor#overlay:viewport-focus` | `implemented` | Captures viewport mouse down/move/wheel/drag & keyboard focus (`LOCAL_TOOLMODE_VIEWPORT`), Reports viewport bounds via `onViewportFocusAreaResized`, Displays 1500ms error flash border (`VB`) on `editor:logError`, Drop target for `TransientStructureData` dragged from Structures Panel -> activates `PastePreview` tool | vanilla.editor, vanilla.editorInputState, vanilla.editorStructure |
| 201 | `editor.overlay.log_toast` | `Viewport Log Notification Toast Banner` | `editor-project.html` | `/editor#overlay:log-toast` | `implemented` | Dequeues notifications from `vanilla.editorLogging` when `notificationsEnabled` is true (suppressed when Log Panel is open & expanded), Severity icon & color for Info, Warning, Error, Debug; 5s deduplication window with counter; 3s auto-dismiss + 600ms fade-out | vanilla.editorLogging |
| 202 | `editor.overlay.annotations_erase_marquee` | `Annotations Erase Selection Marquee Overlay` | `editor-project.html` | `/editor#overlay:annotations-erase-marquee` | `implemented` | Dynamic translucent selection rectangle positioned at `(x, y)` with `(|width|, |height|)` supporting negative-drag quadrants | editor.annotations.eraseSelectionQuery |
| 203 | `editor.modal.session_start` | `Editor Session Initializing Modal` | `editor-project.html` | `/editor#modal:session-start` | `implemented` | Blocking spinner modal displayed while `editor.sessionStateQuery.isStarted === false` | editor.sessionStateQuery |
| 204 | `editor.modal.keyboard_settings` | `Keyboard Settings / Keybindings Modal & Conflict Resolution Popup` | `editor-project.html` | `/editor#modal:keyboard-settings` | `implemented` | 75vw overlay modal triggered via ActionBar `JC.KeyboardSettings`, Control Help panel gear icons, or `py.ShowKeyboardSettings` custom event, Edits contexts: Global Editor (`global.editor`), Global Tool Mode (`global.toolMode`), Viewport (`local.toolMode.viewport`), and per-Tool input contexts, Live keybinding capture (`EditorKeybindingField`) with single/multi conflict detection & indicator badges, Embedded Conflict Messages Popup (`sK` `EditorConflictMessagesPopup`): supports Confirm & Clear, Confirm & Go To, Reset Current/All, Restore Current/All, Save All & Close, Revert Changes & Close (`iK` enum) | vanilla.editorInputBinding, vanilla.editorSettings, vanilla.editorScripting |
| 205 | `editor.modal.data_picker` | `Data / Block Picker Modal (Name & Color Search)` | `editor-project.html` | `/editor#modal:EditorUI:DataPickerModal` | `implemented` | Data type enum `HD`: currently `Block(0)`, 2 View Modes (`zD`): `Name` (fuzzy text search over block ID/label) and `Color` (average block color RGB picker & color-distance search), Middle-click eyedropper samples block under 3D cursor (`cS.getCursorBlockName()`), Optional 'Make List' callback to convert a simple slot into a probability block list (+1) | vanilla.editor, vanilla.editorProjectConstants, vanilla.editorScripting |
| 206 | `editor.modal.custom_script_dialog` | `Script-Driven Custom Modal Dialog Host (Export / Playtest / Realms / Extension Dialogs)` | `editor-project.html` | `/editor#modal:custom-script-dialog` | `implemented` | Handles `Gy.Custom` modal dialog requests dispatched via `NL` modal request context (`mV` -> `bV` -> `gV`), Composes a `uC.ModalDialog` root with optional `uC.Sub` content pane (`KW`) and `uC.ModalControl` button footer pane (`KW`), Configurable width (default 50rem), height, title, and `canUserDismiss` (controls close button & Escape key), Sends `yC.ModalDialogResponse` and `yC.DismissModalDialog` back over `OC.ClientUXEvents` | vanilla.editorScripting |
| 207 | `editor.modal.update_info` | `What's New / Editor Update Info Modal` | `editor-project.html` | `/editor#modal:update-info` | `implemented` | Auto-displayed once per version when stored `Editor.UpdateModal.Data` < `currentGameVersion` (unless tutorial active or experimental flag set); also manually openable via `py.ShowUpdateInfo`, Displays `welcome_graphic.png`, welcome message, and localized changelog list (`editor.updateInfo.26u7.annotationsWithComment`, `editor.updateInfo.26u6.layouts`, `editor.updateInfo.26u7.guidePlanes`), Dismiss button + 'Clear Highlights' checkbox firing `EditorClearedContentBadges` telemetry & `clearAllBadges` | vanilla.editorSettings, vanilla.editorTutorial, vanilla.editor.experimentalFeature (+2) |
| 208 | `editor.modal.block_palette_operation` | `Block Palette Save-As / Rename Modal` | `editor-project.html` | `/editor#modal:block-palette-operation` | `implemented` | Action modes (`xV`): `SaveAsNewHotbar` ('saveAsNew') and `RenameHotbar` ('renameHotbar'), Validated text input with clear button, Cancel and Confirm buttons | vanilla.editorBlockPalette |
| 209 | `editor.modal.structure_delete` | `Structure Delete Confirmation Modal` | `editor-project.html` | `/editor#modal:structure-delete` | `implemented` | 3 variants (`_Y` enum): `Single(0)` (shows structure displayName), `Multiple(1)` (shows count), `ReadOnly(2)` (informs only read-only selected, OK button only), Shows read-only skipped note when selection mixes editable & read-only structures | vanilla.editorStructure |
| 210 | `editor.modal.structure_update_from_clipboard` | `Structure Update-from-Clipboard Confirmation Modal` | `editor-project.html` | `/editor#modal:structure-update-from-clipboard` | `implemented` | Confirms overwriting an existing structure's block data with current editor clipboard contents | vanilla.editorStructure |
| 211 | `editor.modal.structure_multi_tags_edit` | `Structure Multi-Tags Edit Modal` | `editor-project.html` | `/editor#modal:EditorUI:MultiTagsEditModal` | `implemented` | 3 View Modes (`iY` enum): `Default` (batch add/remove shared tags across checked structures), `AddNewTag` (`LY`), `NoStructures` (`BY`), Width 75rem modal | vanilla.editorStructure |
| 212 | `editor.modal.tag_container_new_tag` | `Add New Tag Modal` | `editor-project.html` | `/editor#modal:tag-container-new-tag` | `implemented` | Text input with duplicate-tag validation (case-insensitive check against `currentTags` and `tagsPool`) and Cancel / Confirm buttons | — |
| 213 | `editor.modal.external_link_warning` | `External Link Navigation Warning Modal` | `editor-project.html` | `/editor#modal:external-link-warning` | `implemented` | Displays target URL and asks Continue (`cS.navigateUri(link)`) vs Cancel before opening external browser links (e.g., docs/learn-more links) | vanilla.editor |
| 214 | `editor.modal.profanity_warning` | `Profanity Filter Warning Modal` | `editor-project.html` | `/editor#modal:profanity-warning` | `implemented` | Ore UI `Nb` modal triggered globally via `rM` (`ProfanityCheckProvider` in `SF`) when `vanilla.profanityFilter.isProfanityInString` rejects user input | vanilla.profanityFilter |
| 215 | `editor.modal.error` | `Editor Fatal Error Modal` | `editor-project.html` | `/editor#modal:error` | `implemented` | Router `errorComponent` on `SZ` (can also be triggered experimentally via `JC.TriggerError`), Displays errorMessage (or localized default) with Reload (`JS.reload()`) and Quit (`cS.openPauseMenu()`) buttons | vanilla.editorScripting, vanilla.editor |
| 216 | `editor.modal.progress_spinner_dead` | `Progress Spinner Modal (Unreferenced Shared Bundle Code)` | `editor-project.html` | `/editor#modal:progress-spinner-unreferenced` | `stub` | Anonymous `pd(...)` modal definition retained from shared Ore UI library; never assigned or invoked in `editor-project.js` | core.locale, core.screenReader |

### `editor_workspace` — 共 3 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 180 | `editor.workspace_root` | `Bedrock Editor Main Workspace (/editor)` | `editor-project.html` | `/editor` | `implemented` | 3 Editor Modes (`KC` enum): Disabled(0), Tool(1 — full IDE workspace `iZ`), Crosshair(2 — viewport + mode toast `mZ`), 5 Dock/Storage Zones (`yy` enum): `editor:toolDrawer` (left active tool drawer), `editor:rightDrawer` (default `editor:pane:settings`), `editor:bottomDrawer` (default `editor:paneClient:log`), `editor:viewport` (viewport static overlay), `editor:window` (floating resizable windows when `editor.panelDocking` enabled), 4 Built-in Color Themes (`qC` enum): `minecraft:editor:theme:dark`, `light`, `redstone`, `high_contrast` (+ custom themes via `vanilla.editorSettings.themesMap`), Feature-flag gated docking/stacking (`editor.panelDocking`, `editor.panelStacking`) and experimental UI (`vanilla.editor.experimentalFeature`) | vanilla.editor, vanilla.editor.enableUI, vanilla.editor.experimentalFeature (+25) |
| 181 | `editor.ui_disabled_fallback` | `Editor UI Disabled Fallback Screen` | `editor-project.html` | `/editor#<fallback:enableUI=false>` | `variant_of_route` | Displayed when `vanilla.editor.enableUI` is false and `editorMode === KC.Tool`, Actions: switch to Crosshair Mode (`e.editorMode = KC.Crosshair`), EXIT (`e.openPauseMenu()`) | vanilla.editor.enableUI, vanilla.editor |
| 182 | `editor.crosshair_mode_overlay` | `Editor Crosshair Mode Overlay & Mode-Switch Toast` | `editor-project.html` | `/editor#<mode:Crosshair>` | `variant_of_route` | Visible when `editorMode === KC.Crosshair` (`sS`), Mode-switch shortcut toast banner (`fZ`) shown when `canShowModeShortcutToast` (`dS`) is true with dynamic `RC.ToggleMode` keybinding string | vanilla.editor, vanilla.editorInputBinding |

### `friends_and_party` — 共 8 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 3 | `friends_drawer_route` | `FriendsDrawerRoute` | `index.html` | `/friends-drawer/:tab?` | `alias` | people, party, world | core.animation |
| 93 | `add_friend` | `AddFriend` | `index.html` | `/add-friend/:openKeyboard?` | `implemented` | openKeyboard:true, openKeyboard:false | core.commandState, core.device.platform, core.input (+24) |
| 104 | `player_permissions` | `PlayerPermissions` | `index.html` | `/player-permissions/:playerId` | `implemented` | — | core.device.platform, vanilla.levelInfo, vanilla.notifications (+3) |
| 111 | `create_party` | `CreateParty` | `index.html` | `/create-party` | `implemented` | privacy:Open, privacy:InviteOnly | core.commandState, core.device.platform, vanilla.currentParty.dataQuery (+18) |
| 112 | `invite_to_party` | `InviteToParty` | `index.html` | `/invite-to-party` | `implemented` | — | core.commandState, core.device.platform, vanilla.currentParty.dataQuery (+18) |
| 113 | `party_modal` | `PartyModal` | `index.html` | `/party-modal/:modal` | `implemented` | decline-travel, invite-party-to-created-realm, invite-party-to-realm | core.commandState, vanilla.currentParty.dataQuery, vanilla.currentParty.membersQuery (+3) |
| 137 | `global_social_drawer` | `GlobalSocialDrawer` | `index.html` | `*(overlay/modal)*` | `implemented` | people, party, world, companion:party-chat | core.animation, core.commandState, core.device.network (+42) |
| 138 | `global_legacy_friends_drawer` | `GlobalLegacyFriendsDrawer` | `index.html` | `*(overlay/modal)*` | `implemented` | world-tab(in-game), friends-list(out-of-game) | core.commandState, core.device.network, core.device.platform (+31) |

### `gameplay_block_actors` — 共 16 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 163 | `block_actor.anvil` | `Block Actor: Anvil` | `gameplay-solid.html` | `/gameplay/block-actors/anvil` | `implemented` | Dynamic damage-state color-modes in gameplay-theme.css (3 damage tiers / 4 CSS classes): anvil / anvilUndamaged, anvilSlightlyDamaged, anvilVeryDamaged, Cost label sentiment states (`anvilModel.costSentiment`): positive (green), negative (red/too expensive), Output arrow vs disabled-cross toggle (`anvilModel.shouldCrossOutIconBeVisible`), Item rename text input (`mc-anvil-name-input`, disabled when `!anvilModel.hasInputItem`) | core.device.display, core.device.platform, core.FocusNode (+11) |
| 164 | `block_actor.barrel` | `Block Actor: Barrel` | `gameplay-solid.html` | `/gameplay/block-actors/barrel` | `implemented` | Static 'barrel' color-mode theme in gameplay-theme.css, Responsive scrollable container grid via DeviceLayoutModel.containerGrid (27 slots) | core.device.display, core.device.platform, core.FocusNode (+10) |
| 165 | `block_actor.blast_furnace` | `Block Actor: Blast Furnace` | `gameplay-solid.html` | `/gameplay/block-actors/blast-furnace` | `implemented` | Static 'blastFurnace' color-mode theme in gameplay-theme.css, Radial smelting progress decoration (`furnaceModel.burnProgress`) on ingredient slot, Linear-decay fuel flame progress decoration (`furnaceModel.litProgress`) on fuel slot | core.device.display, core.device.platform, core.FocusNode (+11) |
| 166 | `block_actor.chest` | `Block Actor: Chest (Single & Large / Double Chest)` | `gameplay-solid.html` | `/gameplay/block-actors/chest` | `implemented` | Dynamic `containerModel.colorMode` -> `.chest` theme in gameplay-theme.css (with decorative latch via `mc-panel-decoration`), Single Chest (27 slots) and Large/Double Chest (54 slots) handled dynamically by `mc-container` + `DeviceLayoutModel.containerGrid`, defaultRoute in routes-solid.json | core.device.display, core.device.platform, core.FocusNode (+10) |
| 167 | `block_actor.copper_chest` | `Block Actor: Copper Chest (4 Oxidation States)` | `gameplay-solid.html` | `/gameplay/block-actors/copper-chest` | `implemented` | 4 dynamic oxidation color-modes in gameplay-theme.css: copperChest, copperChestExposed, copperChestWeathered, copperChestOxidized, Decorative chest latch (`mc-panel-decoration`) styled per oxidation state, Single (27 slots) and Large/Double (54 slots) container via `levelEntityContainerItemsModel` | core.device.display, core.device.platform, core.FocusNode (+10) |
| 168 | `block_actor.dispenser` | `Block Actor: Dispenser` | `gameplay-solid.html` | `/gameplay/block-actors/dispenser` | `implemented` | Static 'dark' color-mode theme, Fixed 3x3 slot grid (indices 0..8) | core.device.display, core.device.platform, core.FocusNode (+10) |
| 169 | `block_actor.dropper` | `Block Actor: Dropper` | `gameplay-solid.html` | `/gameplay/block-actors/dropper` | `implemented` | Static 'dark' color-mode theme, Fixed 3x3 slot grid (indices 0..8) | core.device.display, core.device.platform, core.FocusNode (+10) |
| 170 | `block_actor.ender_chest` | `Block Actor: Ender Chest` | `gameplay-solid.html` | `/gameplay/block-actors/ender-chest` | `implemented` | Dynamic `containerModel.colorMode` -> `.enderChest` theme in gameplay-theme.css, Decorative obsidian/eye latch (`mc-panel-decoration`) + 27-slot container | core.device.display, core.device.platform, core.FocusNode (+10) |
| 171 | `block_actor.furnace` | `Block Actor: Furnace` | `gameplay-solid.html` | `/gameplay/block-actors/furnace` | `implemented` | Static 'furnace' color-mode theme in gameplay-theme.css, Radial smelting progress decoration (`furnaceModel.burnProgress`) on ingredient slot, Linear-decay fuel flame progress decoration (`furnaceModel.litProgress`) on fuel slot | core.device.display, core.device.platform, core.FocusNode (+11) |
| 172 | `block_actor.grindstone` | `Block Actor: Grindstone` | `gameplay-solid.html` | `/gameplay/block-actors/grindstone` | `implemented` | Static 'dark' color-mode theme, 3x3 fixed grid with 2 vertical input slots + arrow + 1 output preview slot | core.device.display, core.device.platform, core.FocusNode (+10) |
| 173 | `block_actor.hopper` | `Block Actor: Hopper` | `gameplay-solid.html` | `/gameplay/block-actors/hopper` | `implemented` | Static 'dark' color-mode theme, Fixed 1x5 horizontal slot grid (indices 0..4) | core.device.display, core.device.platform, core.FocusNode (+10) |
| 174 | `block_actor.loom` | `Block Actor: Loom` | `gameplay-solid.html` | `/gameplay/block-actors/loom` | `implemented` | Side-panel layout (`mc-layout side-panel=true`) hosting scrollable 6-column Banner Pattern Selector (`mc-loom-patterns`), Slot silhouette icon decorations: `banner`, `dye`, `pattern` (hidden when slot populated) | core.device.display, core.device.platform, core.FocusNode (+11) |
| 175 | `block_actor.shulker_box` | `Block Actor: Shulker Box (Undyed + 16 Dyed Colors)` | `gameplay-solid.html` | `/gameplay/block-actors/shulker-box` | `implemented` | 17 dynamic color-modes in gameplay-theme.css: undyed `shulkerBox` + 16 dyed variants (shulkerBoxBlack, shulkerBoxBlue, shulkerBoxBrown, shulkerBoxCyan, shulkerBoxGray, shulkerBoxGreen, shulkerBoxLightBlue, shulkerBoxLightGray, shulkerBoxLime, shulkerBoxMagenta, shulkerBoxOrange, shulkerBoxPink, shulkerBoxPurple, shulkerBoxRed, shulkerBoxWhite, shulkerBoxYellow), 27-slot container bound to `shulkerBoxContainerItemsModel` | core.device.display, core.device.platform, core.FocusNode (+10) |
| 176 | `block_actor.smoker` | `Block Actor: Smoker` | `gameplay-solid.html` | `/gameplay/block-actors/smoker` | `implemented` | Static 'smoker' color-mode theme in gameplay-theme.css, Radial cooking progress decoration (`furnaceModel.burnProgress`) on ingredient slot, Linear-decay fuel flame progress decoration (`furnaceModel.litProgress`) on fuel slot | core.device.display, core.device.platform, core.FocusNode (+11) |
| 177 | `block_actor.trapped_chest` | `Block Actor: Trapped Chest (Single & Large / Double)` | `gameplay-solid.html` | `/gameplay/block-actors/trapped-chest` | `implemented` | Dynamic `containerModel.colorMode` -> `.trappedChest` theme (shares rule with `.chest` in gameplay-theme.css), Decorative latch (`mc-panel-decoration`) + Single (27) / Double (54) container via `levelEntityContainerItemsModel` | core.device.display, core.device.platform, core.FocusNode (+10) |
| 178 | `block_actor.workbench` | `Block Actor: Crafting Table (Workbench + Recipe Book)` | `gameplay-solid.html` | `/gameplay/block-actors/workbench` | `implemented` | Static 'workbench' color-mode theme, title 'Crafting', 3x3 crafting grid (`craftingInputContainerItemsModel[0..8]`) + arrow + output preview (`craftingOutputPreviewContainerItemsModel[0]`), Integrated collapsible Recipe Book (`mc-recipebook`, keepAlive/parked optimization, `recipeBookModel.open`) with `mc-recipebook-open-close-toggle` (variant='crafting-table'), 5 tabs (RecipeSearch/ItemSearch, Construction, Nature, Equipment, Items), search bar, craftable filter toggle, and virtualized recipe grid, Responsive narrow/pocket mode: detached recipe book toggle & recipe book replacing inventory area (`DeviceLayoutModel.hints`) | core.device.display, core.device.platform, core.FocusNode (+10) |

### `gameplay_ddui` — 共 6 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 157 | `gameplay.data_driven` | `React Data-Driven UI (DDUI) Host Screen` | `gameplay.html` | `/gameplay/data-driven` | `implemented` | Dynamic root screen resolved at runtime by `vanilla.ddui.screenId` -> `vanilla.CoreDataDrivenUIDefinitionQuery(Root, screenId)`, Known shipped root templates: `minecraft:custom_form`, `minecraft:message_box` (plus creator pack custom roots), Wraps rendered DDUI tree in `rA(theme='menus')` with dynamic pack stylesheet injection `pack://styling/data-driven-style.css?v={versionId}`, 27 registered component types in `WA` + `VA` (`minecraft:form_*`, `minecraft:visibility`, `minecraft:context`, `minecraft:context_list`, `Container.*`, `Panel.*`, `Trade.*`, plus optional `Test.SourcePack`) | vanilla.ddui.screenId, vanilla.CoreDataDrivenUIDefinitionQuery, vanilla.CoreDataDrivenUIStyleVersionQuery (+14) |
| 158 | `gameplay.ddui.custom_form` | `DDUI Root Template: minecraft:custom_form` | `gameplay.html` | `/gameplay/data-driven?screenId=minecraft:custom_form` | `variant_of_route` | Optional top-right close button (`$.top_close_button_visible`), Dynamic `$.layout` item list supporting 11 widget branches via `minecraft:visibility`: button, divider, dropdown, slider, toggle (switch), textfield, spacer, header, label, image, horizontal button row (`minecraft:form_horizontal_stack` + nested `context_list`), Optional bottom close button (`$.closeButton.visible`), Dynamic panel/widget styling via `$.style_id` (`colorMode` / `styleId`) | vanilla.ddui.screenId, vanilla.CoreDataDrivenUIDefinitionQuery, vanilla.CoreDataDrivenUIStyleVersionQuery (+6) |
| 159 | `gameplay.ddui.message_box` | `DDUI Root Template: minecraft:message_box` | `gameplay.html` | `/gameplay/data-driven?screenId=minecraft:message_box` | `variant_of_route` | Vertical button layout (`$.is_vertical`): button1, divider, button2, optional divider + button3 (`$.button3.visible`), Horizontal button layout (`$.is_horizontal`): `minecraft:form_horizontal_stack` with button1, button2, optional button3, Scrollable multiline body text with independent `$.body_style_id` and panel `$.style_id`, Optional button icons (`image_src`, `image_pack_id`) and tooltips | vanilla.ddui.screenId, vanilla.CoreDataDrivenUIDefinitionQuery, vanilla.CoreDataDrivenUIStyleVersionQuery (+4) |
| 160 | `gameplay_solid.new_data_driven` | `Next-Gen SolidJS Data-Driven UI Host Screen` | `gameplay-solid.html` | `/gameplay/new-data-driven` | `implemented` | Dynamic root screen resolved at runtime by `vanilla.ddui.screenId` -> `vanilla.CoreDataDrivenUIDefinitionQuery(Root, screenId)`, Translates C++ DDUI definition AST nodes into DOM custom elements wrapped in `<mc-layout>` with typed attribute conversion (int/string/bool/float) and `data-bind-mc-*` mapping for `mc-primitive-*` elements, Known shipped next-gen root template: `minecraft:mc_custom_form` | core.device.display, core.device.platform, core.FocusNode (+10) |
| 161 | `gameplay_solid.ddui.mc_custom_form` | `Next-Gen DDUI Root Template: minecraft:mc_custom_form` | `gameplay-solid.html` | `/gameplay/new-data-driven?screenId=minecraft:mc_custom_form` | `variant_of_route` | Sample static form ('Data Driven UI Sample') with style_id='modalForm', 2 primitive checkboxes (checked=true, checked=false) + 1 text field (placeholder/label='Enter text', max_length=32) | vanilla.ddui.screenId, vanilla.CoreDataDrivenUIDefinitionQuery, vanilla.CoreDataDrivenUIStyleVersionQuery (+3) |
| 162 | `gameplay_solid.demo_data_driven` | `SolidJS Primitive Components Demo Screen` | `gameplay-solid.html` | `/gameplay/demo-data-driven` | `implemented` | Checkbox states showcase: default, checked, disabled, checked+disabled, data-bound to `{{recipeBookModel.filtering}}`, Button states showcase: 'Play' (enabled), 'No Play' (disabled), Image 9-slice showcase: unsliced vs `slice='4' scale=2` using `imageNineSliceDemo-280a7470e51e744ffe6f.svg`, Paired with standard `<mc-inventory slot='inventory'>` panel | core.device.display, core.device.platform, core.FocusNode (+9) |

### `gameplay_inventory` — 共 1 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 179 | `gameplay_solid.inventory` | `Player Inventory Screen (Survival Equipment, Paperdoll, 2x2 Crafting, Hotbar & Recipe Book)` | `gameplay-solid.html` | `/gameplay/inventory` | `implemented` | Survival Inventory Panel (`color-mode='dark'`): 4-slot Armor Equipment (`mc-inventory-equipment`: helmet, chestplate, leggings, boots silhouettes), Live 3D Player Paperdoll (`mc-paperdoll`), Offhand Shield slot (`mc-inventory-offhand-slot`), 2x2 Crafting grid + Recipe Book Toggle (`mc-inventory-crafting`, variant='inventory'), Main Inventory & Hotbar Panel (`mc-inventory`): 27-slot main inventory + 9-slot hotbar (inline on wide screens; detached bottom bar in `mc-layout` when `DeviceLayoutModel.hints.isNarrowScreen`), Collapsible Recipe Book Side Panel (`mc-recipebook`, `color-mode='recipeBook'`): 6 `Ne` tab IDs — `RecipeSearch(0)`, `ItemSearch(1)`, `RecipeConstruction(2)`, `RecipeNature(3)`, `RecipeEquipment(4)`, `RecipeItems(5)` — with horizontal/vertical tab layout, craftable-only toggle (`mc-recipebook-craftable-toggle`), search bar on `RecipeSearch`/`ItemSearch` tabs (`mc-recipebook-search`), and virtualized grid (`mc-virtual-container`), Responsive / Pocket Touch Layout variants driven by `DeviceLayoutModel.hints` (`hasLargeSlots`, `isNarrowScreen`, `isInventoryReplacedByRecipeBook`, `isRecipeBookToggleDetached`) (+1) | core.device.display, core.device.platform, core.FocusNode (+15) |

### `gameplay_screens` — 共 8 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 149 | `gameplay.death` | `Death Screen (Normal / Hardcore / Immediate Respawn)` | `gameplay.html` | `/gameplay/death` | `implemented` | Normal Mode (isHardcoreMode=false): 'You Died', Respawn (hero) + Game Menu (secondary, navigates to external '/gameplay/menu'), Hardcore Mode (isHardcoreMode=true): 'Game Over', Exit World (hero, leaveGame) + Spectate World (secondary, gamepad Y), Immediate Respawn Mode (immediateRespawn=true): skips prompt/buttons -> ImmediateRespawnInitialWait -> Respawning (1000ms retry loop), 12 animation/lifecycle stages (nO enum): Start(0), ImmediateRespawnInitialWait(1), OverlayStart(2), ContentPrompt(3), ContentButton(4), ContentEnd(5), Respawning(6), ExitingWorld(7), End(8), Hidden(9), Background(10), ContentButtonInstant(11) | vanillaGameplayIsLocalPlayerAliveQuery, vanillaGameplayActiveLevelHardcoreModeQuery, vanillaGameplayImmediateRespawnQuery (+10) |
| 150 | `gameplay.bedtime` | `Bedtime / Sleeping Screen` | `gameplay.html` | `/gameplay/bedtime` | `implemented` | Singleplayer (remotePlayersCount=0): Leave Bed button only, Multiplayer (remotePlayersCount>0): Leave Bed + Open Chat button (navigates to external '/gameplay/chat'), Chat availability states (rO enum): ChatScreenDisabled(0), ChattingDisabled(1), Normal(2), Sleep status & weather message variants: Night vs Thunderstorm (isLightning), Waiting for 1 other vs N others vs All players sleeping, Sleeping not possible (World Owner vs Non-World Owner) | vanillaGameplayBedtimeQuery, vanillaGameplayLocalPlayerWeatherLightningQuery, vanillaGameplayLocalPlayerWakeUpCommand (wakeUp) (+6) |
| 151 | `gameplay.trade` | `Villager / Wandering Trader Trade Screen (React Internal DDUI)` | `gameplay.html` | `/gameplay/trade` | `implemented` | Dynamic trader tiers list ($.minecraft.container.tradeTiers) with locked/unlocked/hidden tier states, Dynamic trade offers per tier (buyA + optional buyB -> sell item, out-of-uses state, selected state, playerHasItemsForTrade highlight), Optional Experience Progress & Possible Experience bars (visible when $.trade.isExperienceBarVisible), 4x1 Trade slot grid: trade2Ingredient1Container[0], trade2Ingredient2Container[0], '<->' text, trade2ResultPreviewContainer[0] | vanillaGameplayTradeOverviewQuery, vanillaGameplayTradeTierQuery, vanillaGameplayTradeOfferQuery (+9) |
| 152 | `gameplay.pause_menu_debug_drawer` | `Pause Menu Debug Drawer (Release-Stripped Stub)` | `gameplay.html` | `/gameplay/pause-menu/debug-drawer` | `stub` | Configured options prop ['toggle-gameplay-ui', 'toggle-gamepad-floating-cursor'] (unused/stripped in release), Right-anchored Drawer overlay; clicking overlay dismisses and invokes history.goBack() | core.safeZone, core.input, vanilla.resourcePackOverrides (+1) |
| 153 | `gameplay.error_modal` | `Gameplay Router Error Modal` | `gameplay.html` | `<router:errorComponent>` | `implemented` | Default message ('goingBack') with Go Back button, Custom errorMessage with optional primary action button + secondary Go Back button | core.locale, core.screenReader, core.input |
| 154 | `gameplay_react.block_actors_stub` | `Legacy React Block Actors Route (Null Stub — Migrated to SolidJS)` | `gameplay-react.html` | `/gameplay/block-actors/:id` | `stub` | defaultRoute in routes-react.json: /gameplay/block-actors/chest, No concrete block actor dispatchers mounted; component unconditionally returns null | vanilla.resourcePackOverrides (active in wrapper lN -> rO), core.input (active in tooltip provider aO.Provider) |
| 155 | `gameplay_react.inventory_stub` | `Legacy React Inventory Route (Null Stub — Migrated to SolidJS)` | `gameplay-react.html` | `/gameplay/inventory` | `stub` | No inventory tabs or views mounted; component unconditionally returns null | vanilla.resourcePackOverrides (active in wrapper lN -> rO), core.input (active in tooltip provider aO.Provider) |
| 156 | `gameplay_react.error_modal` | `Legacy React Gameplay Router Error Modal` | `gameplay-react.html` | `<router:errorComponent>` | `implemented` | Default message ('goingBack') with Go Back button, Custom errorMessage with optional primary action + secondary Go Back button | core.locale, core.screenReader, core.input |

### `inbox_and_announcements` — 共 4 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 72 | `announcement_modal` | `AnnouncementModal` | `index.html` | `/announcement-modal/:id` | `implemented` | ImageText, ImageThumbnailCTA, HeroImageCTA, HeroImageCTA_RealmsLink (+3) | vanilla.playermessagingservice |
| 83 | `inbox` | `Inbox` | `index.html` | `/inbox/:tab?` | `implemented` | news, invites, realms, marketplacepass (+2) | core.device.platform, vanilla.inbox, vanilla.realmsListFacet (+4) |
| 84 | `inbox_settings` | `InboxSettings` | `index.html` | `/inbox-settings` | `implemented` | — | vanilla.inbox, vanilla.telemetry |
| 85 | `inbox_message_details` | `InboxMessageDetails` | `index.html` | `/message/:messageId/:instanceId?` | `implemented` | — | core.screenReader, vanilla.inbox, vanilla.notifications (+3) |

### `main_menu` — 共 1 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `main_menu` | `MainMenu` | `index.html` | `/main-menu` | `implemented` | default, discovery-surface | core.commandState, core.device.platform, core.safeZone (+28) |

### `marketplace` — 共 9 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 4 | `gifting_friends` | `GiftingFriends` | `index.html` | `/gifting-friends` | `implemented` | — | core.commandState, core.device.platform, vanilla.currentParty.dataQuery (+16) |
| 5 | `gifting_purchase_confirm` | `GiftingPurchaseConfirm` | `index.html` | `/gifting-purchase-confirm` | `implemented` | virtual-currency, cash | core.device.platform, core.screenReader, vanilla.giftingFriends.purchaseConfirmationQuery (+1) |
| 6 | `gifting_purchase_complete` | `GiftingPurchaseComplete` | `index.html` | `/gifting-purchase-complete` | `implemented` | — | vanilla.giftingFriends.purchaseConfirmationQuery |
| 21 | `marketplace_pass_pdp` | `MarketplacePassPDP` | `index.html` | `/marketplace-pass-pdp` | `implemented` | — | core.device.platform, vanilla.menus.fabQuery, vanilla.menus.layoutQuery (+2) |
| 116 | `oreui_marketplace_wishlist` | `MarketplaceWishlist` | `index.html` | `/oreui-marketplace/wishlist` | `implemented` | — | vanilla.menus.fabQuery, vanilla.menus.imageQuery, vanilla.menus.layoutQuery (+1) |
| 117 | `oreui_marketplace_redeem` | `MarketplaceRedeem` | `index.html` | `/oreui-marketplace/redeem` | `implemented` | CodeInput, PreparingRedeem, Preview, ConfirmingRedeem (+3) | core.commandState, vanilla.menus.imageQuery, vanilla.menus.localWorldListQuery (+5) |
| 118 | `oreui_marketplace_search` | `MarketplaceSearch` | `index.html` | `/oreui-marketplace/search` | `stub` | — | — |
| 119 | `oreui_marketplace_search_see_more` | `MarketplaceSearchSeeMore` | `index.html` | `/oreui-marketplace/search/see-more/:layoutId` | `implemented` | — | vanilla.menus.fabQuery, vanilla.menus.imageQuery, vanilla.menus.layoutQuery (+1) |
| 120 | `oreui_marketplace_skin_missing_mario_mash_up` | `SkinMissingMarioMashUpModal` | `index.html` | `/oreui-marketplace/skin-missing-mario-mash-up` | `implemented` | — | vanilla.options |

### `misc_and_overlays` — 共 6 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 2 | `idle_route` | `IdleScreen` | `index.html` | `/idle-route` | `implemented` | — | — |
| 122 | `index_root_default_redirect` | `IndexDefaultRedirect` | `index.html` | `/` | `redirect` | redirect_to:/create-new-world | — |
| 140 | `global_server_join_flow_overlay` | `GlobalServerJoinFlowOverlay` | `index.html` | `*(overlay/modal)*` | `implemented` | stage:eligibility, stage:joining | vanilla.currentParty.dataQuery, vanilla.currentParty.membersQuery, vanilla.networkWorldDetails (+3) |
| 142 | `global_modal_manager_index` | `GlobalModalManagerIndex` | `index.html` | `*(overlay/modal)*` | `implemented` | — | — |
| 143 | `global_input_legend_index` | `GlobalInputLegendIndex` | `index.html` | `*(overlay/modal)*` | `implemented` | keyboard-and-mouse, gamepad | core.input |
| 144 | `global_texture_preloader_index` | `GlobalTexturePreloaderIndex` | `index.html` | `*(overlay/modal)*` | `implemented` | default-menu-textures, new-player-path-textures | core.device.platform |

### `new_player_path` — 共 8 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 9 | `new_player_path_mode` | `NewPlayerPathMode` | `index.html` | `/new-player-path/mode` | `implemented` | survival, creative | core.device.platform, vanilla.ab.newPlayerPathV3.B.noSignInScreen, vanilla.ab.newPlayerPathV3.C.allScreens (+8) |
| 11 | `new_player_path_tutorial` | `NewPlayerPathTutorial` | `index.html` | `/new-player-path/tutorial` | `implemented` | — | vanilla.telemetry, vanilla.webBrowserFacet |
| 12 | `new_player_path_survival_difficulty` | `NewPlayerPathSurvivalDifficulty` | `index.html` | `/new-player-path/survival/difficulty` | `implemented` | peaceful, easy, normal, hard | core.device.platform, vanilla.ab.newPlayerPathV3.B.noSignInScreen, vanilla.ab.newPlayerPathV3.C.allScreens (+6) |
| 13 | `new_player_path_character_selector` | `NewPlayerPathCharacterSelector` | `index.html` | `/new-player-path/character-selector/:mode/:difficulty` | `implemented` | mode:0(survival), mode:1(creative), difficulty:0(peaceful), difficulty:1(easy) (+2) | core.device.platform, vanilla.ab.newPlayerPathV3.B.noSignInScreen, vanilla.ab.newPlayerPathV3.C.allScreens (+5) |
| 14 | `new_player_path_touch_control_selection` | `NewPlayerPathTouchControlSelection` | `index.html` | `/new-player-path/:mode/:difficulty/touch-control-selection` | `implemented` | TOUCH, CROSSHAIR, CLASSIC | vanilla.ab.newPlayerPathV3.B.noSignInScreen, vanilla.ab.newPlayerPathV3.C.allScreens, vanilla.ab.newPlayerPathV3.D.noControlScreen (+4) |
| 15 | `new_player_path_sign_in` | `NewPlayerPathSignIn` | `index.html` | `/new-player-path/sign-in/:mode/:difficulty` | `implemented` | mode:0(survival), mode:1(creative), difficulty:0(peaceful), difficulty:1(easy) (+2) | vanilla.ab.newPlayerPathV3.B.noSignInScreen, vanilla.ab.newPlayerPathV3.C.allScreens, vanilla.ab.newPlayerPathV3.D.noControlScreen (+1) |
| 16 | `new_player_path_summary` | `NewPlayerPathSummary` | `index.html` | `/new-player-path/summary/:mode/:difficulty` | `implemented` | mode:0(survival), mode:1(creative), difficulty:0(peaceful), difficulty:1(easy) (+2) | core.device.platform, vanilla.ab.newPlayerPathV3.B.noSignInScreen, vanilla.ab.newPlayerPathV3.C.allScreens (+9) |
| 123 | `redirect_new_player_path` | `RedirectNewPlayerPath` | `index.html` | `/new-player-path` | `redirect` | redirect_to:/new-player-path/mode | — |

### `play` — 共 12 项

转写前的组件依赖、模板规则、数据分支和入口操作见 [Play 规格](play.md) 与[机器清单](play.json)。

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 19 | `play_touch_control_selection` | `PlayTouchControlSelection` | `index.html` | `/play/touch-control-selection/:id` | `implemented` | TOUCH, CROSSHAIR, CLASSIC | core.device.platform, vanilla.currentParty.dataQuery, vanilla.currentParty.membersQuery (+7) |
| 28 | `join_experience` | `JoinExperience` | `index.html` | `/join-experience/:experienceId` | `implemented` | — | vanilla.currentParty.dataQuery, vanilla.currentParty.membersQuery, vanilla.networkWorldJoiner (+4) |
| 29 | `play_servers_add` | `AddServer` | `index.html` | `/play/servers/add` | `implemented` | mode:add | vanilla.externalServerWorldList, vanilla.menus.externalServerForm, vanilla.networkWorldDetails (+5) |
| 30 | `play_servers_saved` | `MyServers` | `index.html` | `/play/servers/saved` | `implemented` | — | vanilla.currentParty.dataQuery, vanilla.currentParty.membersQuery, vanilla.externalServerWorldList (+6) |
| 31 | `play_servers_experience_details` | `ExperienceDetails` | `index.html` | `/play/servers/experience/:experienceId/:layoutId` | `implemented` | — | vanilla.currentParty.dataQuery, vanilla.currentParty.membersQuery, vanilla.menus.fabQuery (+9) |
| 32 | `play_servers_edit` | `EditServer` | `index.html` | `/play/servers/:id/:type/edit` | `alias` | mode:edit, type:external, type:third-party, type:realm (+1) | vanilla.externalServerWorldList, vanilla.menus.externalServerForm, vanilla.networkWorldDetails (+5) |
| 33 | `play` | `PlayScreen` | `index.html` | `/play/:tab/:id?/:type?` | `implemented` | all, realms, servers, type:external (+3) | core.animation, core.device.network, core.device.platform (+46) |
| 34 | `online_play_warning` | `OnlinePlayWarning` | `index.html` | `/online-play-warning/:type/:id` | `implemented` | LAN, realm, external, third-party | core.commandState, core.device.platform, vanilla.currentParty.dataQuery (+12) |
| 46 | `mobile_data_blocked_modal` | `MobileDataBlockedModal` | `index.html` | `/mobile-data-blocked-modal/show-modal` | `implemented` | — | vanilla.options, vanilla.telemetry |
| 47 | `render_distance_warning_modal` | `RenderDistanceWarningModal` | `index.html` | `/render-distance-warning-modal` | `implemented` | — | core.screenReader, vanilla.options |
| 48 | `touch_control_selection` | `TouchControlSelection` | `index.html` | `/touch-control-selection` | `implemented` | TOUCH, CROSSHAIR, CLASSIC | vanilla.options |
| 125 | `redirect_play` | `RedirectPlay` | `index.html` | `/play` | `redirect` | redirect_to:/play/all | — |

### `pre_start` — 共 9 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 35 | `pre_start` | `PreStartDispatcher` | `index.html` | `/pre-start` | `redirect` | target:/cloud-sync, target:/pre-start/accessibility-settings, target:/pre-start/screen-size, target:/pre-start/auto-save (+5) | vanilla.menus.cloudSyncFlow, vanilla.menus.preStartFlow |
| 36 | `pre_start_accessibility_settings` | `PreStartAccessibilitySettings` | `index.html` | `/pre-start/accessibility-settings` | `implemented` | — | core.option.bool, vanilla.menus.accessibilityScreen, vanilla.menus.extraLargeUI |
| 37 | `pre_start_screen_size` | `PreStartScreenSize` | `index.html` | `/pre-start/screen-size` | `implemented` | — | core.option.bool, core.option.float |
| 38 | `pre_start_platform_sign_in` | `PreStartPlatformSignIn` | `index.html` | `/pre-start/platform-sign-in` | `implemented` | nsa, psn | core.commandState, core.device.platform, core.option.bool |
| 39 | `pre_start_brand_moment` | `PreStartBrandMoment` | `index.html` | `/pre-start/brand-moment/:phase?` | `implemented` | default(loading), new-player-path | core.animation, core.device.platform, core.isPaperDollSkinReady (+5) |
| 40 | `pre_start_auto_save` | `PreStartAutoSave` | `index.html` | `/pre-start/auto-save` | `implemented` | — | core.animation, core.option.bool, core.screenReader |
| 41 | `pre_start_msa_profile` | `PreStartMsaProfile` | `index.html` | `/pre-start/msa-profile` | `alias` | — | vanilla.menus.xblPlayerProfile, vanilla.userAccount |
| 42 | `pre_start_first_time_sign_in` | `PreStartFirstTimeSignIn` | `index.html` | `/pre-start/first-time-sign-in` | `implemented` | — | core.commandState, core.device.platform, core.option.bool (+7) |
| 44 | `cloud_sync` | `CloudSync` | `index.html` | `/cloud-sync` | `implemented` | Waiting, Error, Done, Idle (+1) | core.screenReader, vanilla.menus.cloudSyncFlow |

### `profile_and_achievements` — 共 4 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 7 | `achievements` | `Achievements` | `index.html` | `/achievements/:tab?` | `implemented` | filter:DEFAULT, filter:NEW_TO_OLD, filter:IN_PROGRESS, filter:NOT_STARTED (+7) | core.animation, core.screenReader, vanilla.achievementCategories (+4) |
| 8 | `achievement_detail` | `AchievementDetail` | `index.html` | `/achievement-detail/:id` | `implemented` | — | core.screenReader, vanilla.achievements, vanilla.achievementsReward (+1) |
| 96 | `profile` | `Profile` | `index.html` | `/profile/:tab` | `implemented` | overview, stats, friends-list, compare-stats (+2) | core.commandState, core.device.network, core.device.platform (+30) |
| 131 | `redirect_profile` | `RedirectProfile` | `index.html` | `/profile` | `redirect` | redirect_to:/profile/overview | — |

### `realms` — 共 40 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 20 | `realms_pdp` | `RealmsPDP` | `index.html` | `/realms-pdp` | `implemented` | show-default, parental-online-safety, platform-multiplayer-disabled | core.device.platform, vanilla.RealmsPDPFacet, vanilla.inGame (+6) |
| 22 | `realms_plan_picker_v1` | `RealmsPlanPickerV1` | `index.html` | `/realms-plan-picker-v1` | `implemented` | core, plus | core.device.platform, core.screenReader, vanilla.RealmsPDPFacet (+10) |
| 23 | `realms_plan_picker_v2` | `RealmsPlanPickerV2` | `index.html` | `/realms-plan-picker-v2` | `implemented` | core, plus | core.device.platform, core.screenReader, vanilla.menus.entitlementServicesQuery (+7) |
| 24 | `realms_plan_picker_in_game_v1` | `RealmsPlanPickerInGameV1` | `index.html` | `/realms-plan-picker-in-game-v1` | `implemented` | — | — |
| 25 | `realms_plan_picker_in_game_v2` | `RealmsPlanPickerInGameV2` | `index.html` | `/realms-plan-picker-in-game-v2` | `implemented` | — | — |
| 26 | `join_realms_server` | `JoinRealmsServer` | `index.html` | `/join-realms-server` | `implemented` | — | vanilla.inbox, vanilla.realmsMembership, vanilla.telemetry (+1) |
| 27 | `join_realms_server_code` | `JoinRealmsServerTransient` | `index.html` | `/join-realms-server/:code` | `implemented` | — | core.screenReader, vanilla.notifications, vanilla.playerProfile (+4) |
| 43 | `realms_plus_ended_screen` | `RealmsPlusEndedModal` | `index.html` | `/realms-plus-ended-screen` | `implemented` | — | — |
| 49 | `realms_choose_realm` | `ChooseRealm` | `index.html` | `/realms-choose-realm/:tab` | `implemented` | realm-subscriptions, preview-realms | vanilla.RealmWorldUploaderFacet, vanilla.createNewWorld, vanilla.createPreviewRealmFacet (+4) |
| 50 | `reconcile_realm` | `ReconcileRealm` | `index.html` | `/reconcile-realm` | `implemented` | — | vanilla.menus.realms.realmsAvailableEntitlementQuery, vanilla.menus.realmsPurchase.realmsPurchaseQuery, vanilla.playerProfile (+4) |
| 51 | `realms_help_guides` | `RealmsHelpGuides` | `index.html` | `/realms-help-guides` | `implemented` | changingWorld, invitingMembers, inviteLinks, admins (+2) | vanilla.telemetry |
| 52 | `realms_upload_world` | `RealmsUploadWorld` | `index.html` | `/realms/:realmId/upload-world` | `implemented` | — | core.device.platform, core.safeZone, vanilla.menus.localWorldListQuery (+10) |
| 53 | `realms_hub` | `RealmsHub` | `index.html` | `/realms/:realmId/hub` | `implemented` | tab:Community, item:StoryFeed, item:Members, item:AdminLog (+10) | core.commandState, core.device.network, core.device.platform (+40) |
| 54 | `realms_storage` | `RealmsStorage` | `index.html` | `/realms/:realmId/storage` | `implemented` | — | core.commandState, vanilla.menus.realms.realmsSavesQuery, vanilla.realmSlots (+2) |
| 55 | `realms_member_roles_and_permissions` | `RealmsMemberRolesAndPermissions` | `index.html` | `/realms/:realmId/members/:playerId/roles-and-permissions/:tab` | `implemented` | permissions, roles | core.safeZone, vanilla.notifications, vanilla.realmsFeatureFlags (+1) |
| 56 | `realms_members_invite` | `RealmsInviteMembers` | `index.html` | `/realms/:realmId/members/invite` | `implemented` | — | core.commandState, core.device.platform, core.safeZone (+23) |
| 57 | `realms_member_settings` | `RealmsMemberSettings` | `index.html` | `/realms/:realmId/member-settings` | `implemented` | — | core.safeZone, vanilla.realmsFeatureFlags, vanilla.realmsStories.realmData (+2) |
| 58 | `realms_purchase_complete_v1` | `RealmsPurchaseCompleteV1` | `index.html` | `/realms-purchase-complete-v1/:realmId` | `implemented` | — | core.commandState, core.device.platform, vanilla.currentParty.dataQuery (+12) |
| 59 | `realms_purchase_complete_v2` | `RealmsPurchaseCompleteV2` | `index.html` | `/realms-purchase-complete-v2/:realmId` | `implemented` | — | core.commandState, core.device.platform, vanilla.currentParty.dataQuery (+12) |
| 60 | `realms_join_from_backend_transient` | `RealmsJoinFromBackendTransient` | `index.html` | `/realms-join-from-backend-transient/:realmId/:realmConnectionFlow` | `implemented` | 0:PlayScreen, 1:SettingsScreen, 2:InviteLink, 3:AllowList (+13) | core.commandState, core.device.platform, vanilla.currentParty.dataQuery (+10) |
| 61 | `realms_choose_slot` | `RealmsChooseSlot` | `index.html` | `/realms-choose-slot/:id` | `implemented` | — | vanilla.RealmWorldUploaderFacet, vanilla.createNewWorld, vanilla.realmSlots (+1) |
| 62 | `realms_stories` | `RealmsStories` | `index.html` | `/realms-stories/:tab/:realmId?` | `implemented` | feed, timeline, members | core.device.network, core.screenReader, vanilla.inGame (+10) |
| 63 | `realms_stories_opted_out_members` | `RealmsStoriesOptedOutMembers` | `index.html` | `/realms-stories-opted-out-members/:realmId?` | `implemented` | — | vanilla.realmsFeatureFlags, vanilla.realmsStories.players, vanilla.realmsStories.realmData |
| 64 | `realms_story_comments` | `RealmsStoryComments` | `index.html` | `/realms-story-comments/:id/:realmId?` | `implemented` | — | core.device.network, core.screenReader, vanilla.notifications (+8) |
| 65 | `realms_story_entry_route` | `RealmsStoryEntryRoute` | `index.html` | `/realms-story-entry-route/:tab/:realmId?` | `redirect` | feed, timeline, members, new-story | core.device.platform, vanilla.privacyAndOnlineSafetyFacet, vanilla.realmsStories.actions (+6) |
| 66 | `post_to_realm_stories` | `PostToRealmStories` | `index.html` | `/post-to-realm-stories` | `implemented` | — | vanilla.privacyAndOnlineSafetyFacet, vanilla.realmsListActionsFacet, vanilla.realmsListFacet (+1) |
| 67 | `realms_story_share_link_modal` | `RealmsStoryShareLinkModal` | `index.html` | `/realms-story-share-link-modal-route/:realmId?` | `implemented` | — | core.commandState, core.device.platform, vanilla.currentParty.dataQuery (+11) |
| 68 | `hardcore_mode_world_warning_modal` | `HardcoreModeWorldWarningModal` | `index.html` | `/hardcore-mode-world-warning-modal-route/:realmId?` | `implemented` | — | core.commandState, core.device.platform, vanilla.currentParty.dataQuery (+10) |
| 69 | `realms_new_story` | `RealmsNewStory` | `index.html` | `/realms-new-story/:realmId?` | `implemented` | — | core.device.network, vanilla.notifications, vanilla.privacyAndOnlineSafetyFacet (+8) |
| 70 | `realms_new_story_screenshot_gallery` | `RealmsNewStoryScreenshotGallery` | `index.html` | `/realms-new-story/screenshot-gallery/:realmId?` | `implemented` | — | core.device.platform, vanilla.realmsStories.persistentData, vanilla.screenshotGallery (+1) |
| 71 | `timeline_opt_in_required` | `TimelineOptInRequired` | `index.html` | `/timeline-opt-in-required/:realmId?` | `implemented` | — | core.commandState, core.device.platform, core.safeZone (+13) |
| 73 | `realms_stories_report_feed_item` | `RealmsStoriesReportFeedItem` | `index.html` | `/realms-stories-report-feed-item/:postType/:realmId?` | `implemented` | story, comment, reportedItem | vanilla.realmsStories.actions, vanilla.realmsStories.comments, vanilla.realmsStories.players (+3) |
| 74 | `realms_stories_settings` | `RealmsStoriesSettings` | `index.html` | `/realms-stories-settings/:realmId?` | `implemented` | — | core.device.network, vanilla.realmsFeatureFlags, vanilla.realmsStories.actions (+4) |
| 90 | `realms_create_preview_single_subscription` | `RealmsCreatePreviewWithSingleSubscription` | `index.html` | `/realms-create-preview-with-only-one-subscription` | `implemented` | — | vanilla.createPreviewRealmFacet, vanilla.realmsListActionsFacet, vanilla.unpairedRealmsListFacet |
| 91 | `realms_purchase_subscription_v1` | `RealmsPurchaseSubscriptionV1` | `index.html` | `/realms-purchase-subscription-v1/:subscription` | `implemented` | core, plus, plus-free-trial | core.device.platform, core.screenReader, vanilla.offerRepository (+11) |
| 92 | `realms_purchase_subscription_v2` | `RealmsPurchaseSubscriptionV2` | `index.html` | `/realms-purchase-subscription-v2/:subscription` | `implemented` | core, plus, plus-free-trial | core.device.platform, core.screenReader, vanilla.menus.entitlementServicesQuery (+11) |
| 114 | `moderate_realms_feed` | `ModerateRealmsFeed` | `index.html` | `/moderate-realms-feed/:id` | `implemented` | — | core.device.network, vanilla.notificationOptions, vanilla.notifications (+5) |
| 115 | `realms_feed_notifiers` | `RealmsFeedNotifiers` | `index.html` | `/realms-feed-notifiers/:realmId/:index` | `implemented` | — | vanilla.realmsFeatureFlags, vanilla.realmsStories.players, vanilla.realmsStories.realmData (+1) |
| 127 | `redirect_realms_stories` | `RedirectRealmsStories` | `index.html` | `/realms-stories` | `redirect` | redirect_to:/realms-stories/feed | — |
| 128 | `redirect_realms_story_entry_route` | `RedirectRealmsStoryEntryRoute` | `index.html` | `/realms-story-entry-route` | `redirect` | redirect_to:/realms-story-entry-route/feed | — |

### `screenshots` — 共 6 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 97 | `screenshot_gallery` | `ScreenshotGallery` | `index.html` | `/screenshot-gallery` | `implemented` | — | core.device.platform, vanilla.inGame, vanilla.notifications (+3) |
| 98 | `screenshot_showcase` | `ScreenshotShowcase` | `index.html` | `/screenshot-showcase` | `implemented` | — | core.device.platform, vanilla.playerShowcasedGallery |
| 99 | `manage_showcase` | `ManageShowcase` | `index.html` | `/manage-showcase` | `implemented` | — | core.device.platform, vanilla.notificationOptions, vanilla.screenshotGallery (+1) |
| 100 | `screenshot_details` | `ScreenshotDetails` | `index.html` | `/screenshot-details/:id` | `implemented` | — | core.device.platform, vanilla.inGame, vanilla.notifications (+2) |
| 101 | `set_world_thumbnail` | `SetWorldThumbnail` | `index.html` | `/set-world-thumbnail/:thumbnailId` | `implemented` | — | vanilla.menus.localWorldListQuery, vanilla.menus.localWorldQuery, vanilla.notifications (+2) |
| 102 | `showcase_details` | `ShowcaseDetails` | `index.html` | `/showcase-details/:id` | `implemented` | — | core.device.platform, vanilla.inGame, vanilla.notifications (+3) |

### `settings` — 共 2 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 109 | `oreui_settings_gamma` | `SettingsGamma` | `index.html` | `/oreui-settings/gamma` | `implemented` | — | core.option.float |
| 110 | `oreui_settings` | `OreUISettings` | `index.html` | `/oreui-settings/:tab?/:sideEffect?/:id?` | `implemented` | dynamic:settings-tabs-groups, known-prefix:general, known-prefix:accessibility, known-prefix:account (+11) | core.commandState, core.device.platform, core.screenReader (+17) |

### `sign_in_and_account` — 共 8 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 10 | `msa_profile` | `MsaProfile` | `index.html` | `/msa-profile` | `implemented` | — | vanilla.menus.xblPlayerProfile, vanilla.userAccount |
| 77 | `sign_in_achievements` | `SignInAchievements` | `index.html` | `/sign-in-achievements` | `implemented` | — | core.animation, vanilla.telemetry |
| 78 | `sign_in_add_friend` | `SignInAddFriend` | `index.html` | `/sign-in-add-friend` | `implemented` | — | core.animation, vanilla.telemetry |
| 79 | `sign_in_dressing_room` | `SignInDressingRoom` | `index.html` | `/sign-in-dressing-room` | `implemented` | — | core.animation, vanilla.telemetry |
| 80 | `sign_in_marketplace` | `SignInMarketplace` | `index.html` | `/sign-in-marketplace` | `implemented` | — | core.animation, vanilla.telemetry |
| 81 | `sign_in_worlds_friends_servers` | `SignInWorldsFriendsServers` | `index.html` | `/sign-in-worlds-friends-servers` | `implemented` | — | core.animation, core.device.platform, vanilla.telemetry |
| 82 | `first_time_sign_in` | `FirstTimeSignIn` | `index.html` | `/first-time-sign-in` | `implemented` | — | core.device.platform, core.safeZone, vanilla.telemetry |
| 103 | `account_unlink` | `AccountUnlink` | `index.html` | `/account-unlink` | `implemented` | — | vanilla.playerProfile, vanilla.telemetry, vanilla.userAccount |

### `storage` — 共 4 项

| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 105 | `storage_manage_world` | `ManageWorldStorage` | `index.html` | `/storage/manage/world/:worldId?` | `implemented` | — | core.commandState, core.screenReader, vanilla.menus.worldStorageInfoQuery (+2) |
| 106 | `storage_list` | `StorageList` | `index.html` | `/storage/list/:type` | `implemented` | worlds, worldTemplates, resourcePacks, behaviorPacks (+5) | core.commandState, core.screenReader, vanilla.menus.oldWorldsQuery (+2) |
| 107 | `storage_manage_old_world` | `ManageOldWorldStorage` | `index.html` | `/storage/manage/:type?/:worldId?` | `implemented` | worlds, worldTemplates, resourcePacks, behaviorPacks (+5) | core.commandState, vanilla.menus.worldStorageInfoQuery |
| 108 | `storage_conversion_result` | `OldWorldConversionResult` | `index.html` | `/storage/conversion-result/:type?/:worldId?` | `implemented` | worlds, worldTemplates, resourcePacks, behaviorPacks (+5) | — |
