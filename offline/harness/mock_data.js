/**
 * Official Bedrock 1.26.71 hbui Offline Mock Data Store
 *
 * Verified directly against:
 *   - index-a4f182116a64afbf2657.js
 *   - gameplay-5676b62d55c3faa505e6.js
 *   - gameplay-solid-984d3ed77c6bade192ca.js
 *   - editor-menu-4634bf3632956ea939ae.js
 *   - editor-project-30210ddd4aa19215e7ad.js
 *   - docs/inventory/screens_t2.json
 *   - vanilla/script_ui minecraft:custom_form DDUI definition
 */
(function (global) {
  "use strict";

  const NOW_SEC = Math.floor(Date.now() / 1000);

  // Helper: convert "#rrggbb" to { red, green, blue, alpha } (0..1) matching editor-project tS()
  function hexColor(hex, alpha) {
    const a = alpha === undefined ? 1 : alpha;
    return {
      red: parseInt(hex.slice(1, 3), 16) / 255,
      green: parseInt(hex.slice(3, 5), 16) / 255,
      blue: parseInt(hex.slice(5, 7), 16) / 255,
      alpha: a,
    };
  }

  // Verified 49 colorProps for minecraft:editor:theme:dark from editor-project Aw
  const EDITOR_DARK_THEME = {
    id: "minecraft:editor:theme:dark",
    name: "hbui.EditorTheme.dark",
    isMutatable: false,
    colorProps: {
      TitleBarBackground: hexColor("#48494a"),
      PanelBackground: hexColor("#313233"),
      HeaderBackground: hexColor("#242425"),
      PanelBorder: hexColor("#1e1e1f"),
      ElementBorder: hexColor("#8c8d90"),
      PrimaryActive: hexColor("#ffffff"),
      PrimaryAttention: hexColor("#F0A8A8"),
      PrimaryDefault: hexColor("#d0d1d4"),
      PrimaryMute: hexColor("#8c8d90"),
      PrimaryDisable: hexColor("#58585a"),
      PrimaryBackground1: hexColor("#58585a"),
      PrimaryBackground2: hexColor("#48494a"),
      PrimaryBackground3: hexColor("#313233"),
      PrimaryBackground4: hexColor("#242425"),
      SecondaryActive: hexColor("#242425"),
      SecondaryAttention: hexColor("#570F0F"),
      SecondaryDefault: hexColor("#1e1e1f"),
      SecondaryMute: hexColor("#48494a"),
      SecondaryDisable: hexColor("#58585A"),
      SecondaryBackground1: hexColor("#e6e8eb"),
      SecondaryBackground2: hexColor("#d0d1d4"),
      SecondaryBackground3: hexColor("#b1b2b5"),
      DropDown1: hexColor("#8c8d90"),
      DropDown2: hexColor("#58585a"),
      DropDown3: hexColor("#48494a"),
      ScrollBar: hexColor("#b1b2b5"),
      FocusOutline: hexColor("#ffffff"),
      FocusErrorOutline: hexColor("#ff0000"),
      Warning: hexColor("#FFF066"),
      Error: hexColor("#FF6666"),
      HotbarOutline: hexColor("#a0e081"),
      ViewportOutline: hexColor("#db8244"),
      DisableBackground: hexColor("#48494A"),
      DisableOutline: hexColor("#58585A"),
      DisableText: hexColor("#D0D1D4"),
      DisableFill: hexColor("#8C8D90"),
      Coordinate1: hexColor("#f46d6d"),
      Coordinate2: hexColor("#85cc9c"),
      Coordinate3: hexColor("#8cb3ff"),
      ConfirmFill: hexColor("#ffffff"),
      Confirm1: hexColor("#3c8527"),
      Confirm2: hexColor("#2a641c"),
      Confirm3: hexColor("#1d4d13"),
      DestroyFill: hexColor("#ffffff"),
      Destroy1: hexColor("#ca3636"),
      Destroy2: hexColor("#c02d2d"),
      Destroy3: hexColor("#a31616"),
      InfoFill: hexColor("#ffffff"),
      Info1: hexColor("#8cb3ff"),
      Info2: hexColor("#2e6be5"),
      Info3: hexColor("#1452cc"),
      Caret: hexColor("#000000"),
    },
  };

  // Real minecraft:custom_form layout JSON extracted from Bedrock 1.26.71 script_ui
  const DDUI_CUSTOM_FORM_DEFINITION = {
    sourcePackId: "0575c61f-a5da-4b7f-9961-ffda2908861e",
    children: [
      {
        component: "minecraft:context",
        attribs: { data: { $path: "$.minecraft.custom_form_data_0" } },
        children: [
          {
            component: "minecraft:form_panel",
            attribs: { colorMode: { $relativePath: "$.style_id.getString" }, stacked: false },
            children: [
              {
                component: "minecraft:form_text",
                attribs: { type: "header", text: { $relativePath: "$.title.getString" } },
              },
              {
                component: "minecraft:visibility",
                attribs: { visible: { $relativePath: "$.top_close_button_visible.getBoolean" } },
                children: [
                  {
                    component: "minecraft:form_close_button",
                    attribs: { onClick: { $relativePath: "$.closeButton.onClick.closeAction" } },
                  },
                ],
              },
              { component: "minecraft:form_spacing" },
              {
                component: "minecraft:form_scroll_view",
                attribs: { size: "small" },
                children: [
                  {
                    component: "minecraft:context_list",
                    attribs: { data: { $relativePath: "$.layout" } },
                    children: [
                      {
                        component: "minecraft:visibility",
                        attribs: { visible: { $relativePath: "$.visible.getBoolean" } },
                        children: [
                          {
                            component: "minecraft:visibility",
                            attribs: { visible: { $relativePath: "$.button_visible.getBoolean" } },
                            children: [
                              {
                                component: "minecraft:form_button",
                                attribs: {
                                  disabled: { $relativePath: "$.disabled.getBoolean" },
                                  onClick: { $relativePath: "$.onClick.action" },
                                  label: { $relativePath: "$.label.getString" },
                                  tooltip: { $relativePath: "$.tooltip.getString" },
                                  imageSrc: { $relativePath: "$.image_src.getString" },
                                  imagePackId: { $relativePath: "$.image_pack_id.getString" },
                                  styleId: { $relativePath: "$.style_id.getString" },
                                  "data-testid": "test-CustomFormButton",
                                },
                              },
                            ],
                          },
                          {
                            component: "minecraft:visibility",
                            attribs: { visible: { $relativePath: "$.divider_visible.getBoolean" } },
                            children: [
                              {
                                component: "minecraft:form_divider",
                                attribs: { styleId: { $relativePath: "$.style_id.getString" } },
                              },
                            ],
                          },
                          {
                            component: "minecraft:visibility",
                            attribs: { visible: { $relativePath: "$.dropdown_visible.getBoolean" } },
                            children: [
                              {
                                component: "minecraft:form_dropdown",
                                attribs: {
                                  visible: { $relativePath: "$.dropdown_visible.getBoolean" },
                                  disabled: { $relativePath: "$.disabled.getBoolean" },
                                  label: { $relativePath: "$.label.getString" },
                                  onChange: { $relativePath: "$.value.setNumber" },
                                  value: { $relativePath: "$.value.getNumber" },
                                  description: { $relativePath: "$.description.getString" },
                                  tooltip: { $relativePath: "$.tooltip.getString" },
                                  styleId: { $relativePath: "$.style_id.getString" },
                                  options: { $relativePath: "$.items.getObjectArray" },
                                },
                              },
                            ],
                          },
                          {
                            component: "minecraft:visibility",
                            attribs: { visible: { $relativePath: "$.slider_visible.getBoolean" } },
                            children: [
                              {
                                component: "minecraft:form_slider",
                                attribs: {
                                  disabled: { $relativePath: "$.disabled.getBoolean" },
                                  title: { $relativePath: "$.label.getString" },
                                  onChange: { $relativePath: "$.value.setNumber" },
                                  value: { $relativePath: "$.value.getNumber" },
                                  description: { $relativePath: "$.description.getString" },
                                  minValue: { $relativePath: "$.minValue.getNumber" },
                                  maxValue: { $relativePath: "$.maxValue.getNumber" },
                                  step: { $relativePath: "$.step.getNumber" },
                                  fixedFormatDigits: { $relativePath: "$.fixedFormatDigits.getNumber" },
                                  tooltip: { $relativePath: "$.tooltip.getString" },
                                  styleId: { $relativePath: "$.style_id.getString" },
                                },
                              },
                            ],
                          },
                          {
                            component: "minecraft:visibility",
                            attribs: { visible: { $relativePath: "$.toggle_visible.getBoolean" } },
                            children: [
                              {
                                component: "minecraft:form_switch",
                                attribs: {
                                  disabled: { $relativePath: "$.disabled.getBoolean" },
                                  title: { $relativePath: "$.label.getString" },
                                  onChange: { $relativePath: "$.toggled.setBoolean" },
                                  value: { $relativePath: "$.toggled.getBoolean" },
                                  description: { $relativePath: "$.description.getString" },
                                  tooltip: { $relativePath: "$.tooltip.getString" },
                                  styleId: { $relativePath: "$.style_id.getString" },
                                },
                              },
                            ],
                          },
                          {
                            component: "minecraft:visibility",
                            attribs: { visible: { $relativePath: "$.textfield_visible.getBoolean" } },
                            children: [
                              {
                                component: "minecraft:form_textfield",
                                attribs: {
                                  disabled: { $relativePath: "$.disabled.getBoolean" },
                                  label: { $relativePath: "$.label.getString" },
                                  onChange: { $relativePath: "$.text.setString" },
                                  value: { $relativePath: "$.text.getString" },
                                  description: { $relativePath: "$.description.getString" },
                                  tooltip: { $relativePath: "$.tooltip.getString" },
                                  styleId: { $relativePath: "$.style_id.getString" },
                                },
                              },
                            ],
                          },
                          {
                            component: "minecraft:visibility",
                            attribs: { visible: { $relativePath: "$.spacer_visible.getBoolean" } },
                            children: [{ component: "minecraft:form_spacing" }],
                          },
                          {
                            component: "minecraft:visibility",
                            attribs: { visible: { $relativePath: "$.header_visible.getBoolean" } },
                            children: [
                              {
                                component: "minecraft:form_text",
                                attribs: {
                                  type: "header",
                                  multiline: true,
                                  text: { $relativePath: "$.text.getString" },
                                  styleId: { $relativePath: "$.style_id.getString" },
                                },
                              },
                            ],
                          },
                          {
                            component: "minecraft:visibility",
                            attribs: { visible: { $relativePath: "$.label_visible.getBoolean" } },
                            children: [
                              {
                                component: "minecraft:form_text",
                                attribs: {
                                  text: { $relativePath: "$.text.getString" },
                                  styleId: { $relativePath: "$.style_id.getString" },
                                  multiline: true,
                                },
                              },
                            ],
                          },
                        ],
                      },
                    ],
                  },
                ],
              },
              { component: "minecraft:form_spacing" },
              {
                component: "minecraft:visibility",
                attribs: { visible: { $relativePath: "$.closeButton.visible.getBoolean" } },
                children: [
                  {
                    component: "minecraft:form_button",
                    attribs: {
                      onClick: { $relativePath: "$.closeButton.onClick.closeAction" },
                      label: { $relativePath: "$.closeButton.label.getString" },
                      "data-testid": "test-CustomFormCloseButton",
                    },
                  },
                ],
              },
            ],
          },
        ],
      },
    ],
  };

  function makeSlotItem(opts) {
    if (!opts) {
      return {
        populated: false,
        shouldShowImage: false,
        iconUrl: "",
        shouldShowAmount: false,
        amount: "",
        shouldShowStatusBar: false,
        statusBarWidth: "0%",
        statusBarColor: "#00ff00",
        isTouchSelected: false,
        isDisabled: false,
        isGhost: false,
        isSelectedRecipeSlot: false,
        itemName: "",
      };
    }
    const count = opts.amount || 1;
    const hasDur = typeof opts.durability === "number";
    const durPct = hasDur ? Math.max(0, Math.min(100, Math.round(opts.durability * 100))) : 0;
    const durColor = durPct > 50 ? "#4ce64c" : durPct > 25 ? "#e6c34c" : "#e64c4c";
    return {
      populated: true,
      shouldShowImage: true,
      iconUrl: "geo-item://" + opts.id,
      shouldShowAmount: count > 1,
      amount: count > 1 ? String(count) : "",
      shouldShowStatusBar: hasDur,
      statusBarWidth: durPct + "%",
      statusBarColor: durColor,
      isTouchSelected: !!opts.isTouchSelected,
      isDisabled: !!opts.isDisabled,
      isGhost: !!opts.isGhost,
      isSelectedRecipeSlot: !!opts.isSelectedRecipeSlot,
      itemName: opts.name || opts.id,
    };
  }

  function makeContainerModel(containerId, size, entries) {
    const items = [];
    for (let i = 0; i < size; i++) {
      items.push(makeSlotItem(entries[i] || null));
    }
    return {
      container: containerId,
      items: items,
    };
  }

  function buildSettingsData(isZh, inGame) {
    const L = (zh, en) => (isZh ? zh : en);
    const IG = !!inGame;
    const LOCK_IG = IG ? 1 : 0; // SettingState: 0=Enabled, 1=Disabled (locked in-game), 2=Hidden
    const SHOW_IG = IG ? 0 : 2;
    // SettingType: 0=Number, 1=Boolean, 2=String, 3=Option, 4=Action, 5=Text, 6=GroupInfo, 7=Banner

    const groupInfo = {
      "settings-tabs-groups": { name: "", description: "", state: 0 },
      "section-world": { name: L("世界", "World"), description: "", state: SHOW_IG },
      "section-accessibility": { name: "", description: "", state: 0 },
      "section-controls": { name: L("控制", "Controls"), description: "", state: 0 },
      "section-social": { name: L("社交", "Social"), description: "", state: 0 },
      "section-general": { name: L("通用", "General"), description: "", state: 0 },

      // In-Game World Tabs (only in In-Game mode)
      game: { name: L("游戏", "Game"), description: L("当前世界规则、难度、偏好设置与作弊选项", "World rules, difficulty, preferences, and cheats"), state: SHOW_IG },
      multiplayer: { name: L("多人游戏", "Multiplayer"), description: L("局域网联机、好友加入权限与玩家角色", "LAN play, friend join permissions, and player roles"), state: SHOW_IG },
      level_texture_pack: { name: L("资源包", "Resource Packs"), description: L("管理此世界已激活与可用的材质和声音包", "Manage active and available texture & sound packs for this world"), state: SHOW_IG },
      addon: { name: L("行为包", "Behavior Packs"), description: L("管理此世界的附加组件与脚本行为包", "Manage add-ons and script behavior packs for this world"), state: SHOW_IG },

      // Global Tabs (Main Menu & In-Game)
      accessibility: { name: L("可访问性", "Accessibility"), description: L("《Minecraft》适合所有人，包括你", "Minecraft is for everyone, including you"), state: 0 },
      "keyboard-and-mouse": { name: L("键盘和鼠标", "Keyboard & Mouse"), description: L("灵敏度、移动方式与完整按键映射", "Sensitivity, movement behavior, and key bindings"), state: 0 },
      controller: { name: L("控制器", "Controller"), description: L("手柄灵敏度、震动反馈与按钮映射", "Gamepad sensitivity, vibration, and button layout"), state: 0 },
      touch: { name: L("轻触", "Touch"), description: L("触控控制模式、按钮大小与手势偏好", "Touch control scheme, button size, and gesture preferences"), state: 0 },
      party: { name: L("队伍", "Party"), description: L("队伍隐私、语音与多人联机邀请设置", "Party privacy, voice, and multiplayer invite preferences"), state: 0 },
      general: { name: L("通用", "General"), description: L("界面档案、档案隐私、版本与构建信息", "Interface profile, profile privacy, version, and build info"), state: 0 },
      video: { name: L("视频", "Video"), description: L("镜头视角、亮度伽马、图形模式与渲染距离", "Camera, brightness/gamma, graphics mode, and render distance"), state: 0 },
      audio: { name: L("音频", "Audio"), description: L("主音量、音乐、环境、生物与界面混音器", "Master volume, music, ambient, creature, and UI mixer"), state: 0 },
      global_resources: { name: L("全局资源", "Global Resources"), description: L("应用于主菜单和所有世界的全局材质资源包", "Global resource packs applied to menus and all worlds"), state: 0 },
      language: { name: L("语言", "Language"), description: L("选择界面和游戏文本的显示语言", "Choose display language for menus and in-game text"), state: 0 },
      storage: { name: L("存储", "Storage"), description: L("查看本地与市场存储占用，管理世界与缓存", "Inspect local & marketplace storage, manage worlds and caches"), state: 0 },
      account: { name: L("账户", "Account"), description: L("Microsoft 与 Xbox Live 玩家档案及安全设置", "Microsoft & Xbox Live player profile and safety"), state: 0 },
      view_subscriptions: { name: L("订阅", "Subscriptions"), description: L("查看与管理 Realms Plus 与 Marketplace Pass 订阅", "View and manage Realms Plus & Marketplace Pass subscriptions"), state: 0 },
      creator: { name: L("创作者", "Creator"), description: L("内容日志路径、脚本调试器与性能诊断选项", "Content log path, script debugger, and diagnostics"), state: 0 },
      preview: { name: L("预览", "Preview"), description: L("Ore UI 与 1.26.71 实验性功能预览开关", "Ore UI and 1.26.71 experimental preview toggles"), state: 0 },

      // Subgroups: In-Game World
      "game-general-group": { name: L("基本世界设置", "General World Settings"), description: L("更改当前世界名称、游戏模式与难度", "Configure world name, game mode, and difficulty"), state: SHOW_IG },
      "game-world-prefs-group": { name: L("世界偏好设置", "World Preferences"), description: L("种子、坐标显示、玩家伤害与方块交互规则", "World seed, coordinates, combat, and block rules"), state: SHOW_IG },
      "game-cheats-group": { name: L("作弊与游戏规则", "Cheats & Game Rules"), description: L("启用作弊将会永久禁用此世界的成就获取", "Activating cheats permanently disables achievements in this world"), state: SHOW_IG },
      "game.worldPreferences.worldSeed": { name: L("种子", "Seed"), description: "", state: SHOW_IG },
      "game.cheats.randomTickSpeed": { name: L("随机刻速度", "Random Tick Speed"), description: "", state: SHOW_IG },

      // Subgroups: Accessibility
      "acc-tts-group": { name: L("文字转语音输出", "Text To Speech"), description: L("调整你听到屏幕上文字的方式", "Adjust how you hear on-screen text"), state: 0 },
      "acc-visual-group": { name: L("游戏", "Gameplay"), description: L("更改游戏中的视觉效果和摄像头移动的辅助功能选项", "Accessibility options for visual effects and camera movement"), state: 0 },
      "acc-chat-group": { name: L("聊天显示", "Chat Display"), description: L("调整聊天文字颜色、大小与背景对比度", "Customize chat text color, scale, and background contrast"), state: 0 },

      // Subgroups: Controls
      "km-general-group": { name: L("常规控制", "General Controls"), description: "", state: 0 },
      "keyboardAndMouse.inputGroup.standard": { name: L("键盘布局", "Keyboard Layout"), description: L("点击任意绑定项后按下按键以重新映射", "Click any binding to capture a new key"), state: 0 },
      "ctrl-general-group": { name: L("控制器选项", "Controller Options"), description: "", state: 0 },
      "controller.inputGroup": { name: L("控制器布局", "Controller Layout"), description: L("查看与自定义手柄按键图标映射", "View and customize gamepad glyph bindings"), state: 0 },
      "touch-general-group": { name: L("触控选项", "Touch Options"), description: "", state: 0 },

      // Subgroups: General / Video / Audio / Creator
      "gen-interface-group": { name: L("界面与 HUD", "Interface & HUD"), description: "", state: 0 },
      "gen-profile-group": { name: L("玩家档案与网络", "Player Profile & Network"), description: "", state: 0 },
      "vid-camera-group": { name: L("镜头与显示", "Camera & Display"), description: "", state: 0 },
      "vid-graphics-group": { name: L("图形与渲染", "Graphics & Rendering"), description: "", state: 0 },
      "aud-volume-group": { name: L("音量混合器", "Volume Mixer"), description: "", state: 0 },
      "aud-other-group": { name: L("音乐与通知", "Music & Notifications"), description: "", state: 0 },
      "creator-content-log-group": { name: L("内容日志", "Content Log"), description: L("查看附加组件与资源包加载警告和错误", "Inspect add-on and resource pack warnings and errors"), state: 0 },
      "creator-debug-group": { name: L("脚本调试器与诊断", "Script Debugger & Diagnostics"), description: "", state: 0 },
    };

    const groups = {
      "settings-tabs-groups": {
        settings: (IG ? [{ id: "section-world", type: 6 }] : []).concat([
          { id: "section-accessibility", type: 6 },
          { id: "section-controls", type: 6 },
          { id: "section-social", type: 6 },
          { id: "section-general", type: 6 },
        ]),
      },
      "section-world": {
        settings: [
          { id: "game", type: 6 },
          { id: "multiplayer", type: 6 },
          { id: "level_texture_pack", type: 6 },
          { id: "addon", type: 6 },
        ],
      },
      "section-accessibility": {
        settings: [{ id: "accessibility", type: 6 }],
      },
      "section-controls": {
        settings: [
          { id: "keyboard-and-mouse", type: 6 },
          { id: "controller", type: 6 },
          { id: "touch", type: 6 },
        ],
      },
      "section-social": {
        settings: [{ id: "party", type: 6 }],
      },
      "section-general": {
        settings: [
          { id: "general", type: 6 },
          { id: "video", type: 6 },
          { id: "audio", type: 6 },
          { id: "global_resources", type: 6 },
          { id: "language", type: 6 },
          { id: "storage", type: 6 },
          { id: "account", type: 6 },
          { id: "view_subscriptions", type: 6 },
          { id: "creator", type: 6 },
          { id: "preview", type: 6 },
        ],
      },

      // ---- In-Game World Tabs ----
      game: {
        settings: [
          { id: "game-ingame-banner", type: 7 },
          { id: "game-general-group", type: 6 },
          { id: "game-world-prefs-group", type: 6 },
          { id: "game-cheats-group", type: 6 },
        ],
      },
      "game-general-group": {
        settings: [
          { id: "game-world-name", type: 2 },
          { id: "game-default-mode", type: 3 },
          { id: "game-personal-mode", type: 3 },
          { id: "game-difficulty", type: 3 },
          { id: "game.general.isHardcore", type: 1 },
        ],
      },
      "game-world-prefs-group": {
        settings: [
          { id: "game.worldPreferences.worldSeed", type: 6 },
          { id: "game-show-coords", type: 1 },
          { id: "game-show-days", type: 1 },
          { id: "game-recipes-unlock", type: 1 },
          { id: "game-friendly-fire", type: 1 },
          { id: "game-fire-spreads", type: 1 },
          { id: "game-tnt-explodes", type: 1 },
          { id: "game-respawn-blocks-explode", type: 1 },
          { id: "game-mob-loot", type: 1 },
          { id: "game-natural-regen", type: 1 },
          { id: "game-tile-drops", type: 1 },
          { id: "game-immediate-respawn", type: 1 },
          { id: "game-respawn-radius", type: 2 },
          { id: "game-sim-distance", type: 0 },
        ],
      },
      "game.worldPreferences.worldSeed": {
        settings: [
          { id: "game.worldPreferences.worldSeed.string", type: 2 },
          { id: "game.worldPreferences.worldSeed.action", type: 4 },
        ],
      },
      "game-cheats-group": {
        settings: [
          { id: "game-activate-cheats", type: 1 },
          { id: "game-daylight-cycle", type: 1 },
          { id: "game-keep-inventory", type: 1 },
          { id: "game-mob-spawning", type: 1 },
          { id: "game-mob-griefing", type: 1 },
          { id: "game-weather-cycle", type: 1 },
          { id: "game-command-blocks", type: 1 },
          { id: "game-edu-edition", type: 1 },
          { id: "game.cheats.randomTickSpeed", type: 6 },
        ],
      },
      "game.cheats.randomTickSpeed": {
        settings: [
          { id: "game.cheats.randomTickSpeed.string", type: 2 },
          { id: "game.cheats.randomTickSpeed.action", type: 4 },
        ],
      },

      multiplayer: {
        settings: [
          { id: "mp-ingame-banner", type: 7 },
          { id: "mp-multiplayer-game", type: 1 },
          { id: "mp-lan-visible", type: 1 },
          { id: "mp-ms-account-privacy", type: 3 },
          { id: "mp-default-perm", type: 3 },
          { id: "mp-friendly-fire", type: 1 },
        ],
      },
      level_texture_pack: {
        settings: [
          { id: "world-rp-banner", type: 7 },
          { id: "world-rp-active-text", type: 5 },
          { id: "world-rp-require", type: 1 },
          { id: "world-rp-manage", type: 4 },
        ],
      },
      addon: {
        settings: [
          { id: "world-bp-banner", type: 7 },
          { id: "world-bp-active-text", type: 5 },
          { id: "world-bp-manage", type: 4 },
        ],
      },

      // ---- Accessibility ----
      accessibility: {
        settings: [
          { id: "acc-tts-group", type: 6 },
          { id: "acc-visual-group", type: 6 },
          { id: "acc-chat-group", type: 6 },
          { id: "acc-reset-btn", type: 4 },
        ],
      },
      "acc-tts-group": {
        settings: [
          { id: "acc-ui-tts", type: 1 },
          { id: "acc-chat-tts", type: 1 },
          { id: "acc-tts-volume", type: 0 },
          { id: "acc-chat-join-msg", type: 1 },
          { id: "acc-device-tts", type: 1 },
        ],
      },
      "acc-visual-group": {
        settings: [
          { id: "acc-screen-anim", type: 1 },
          { id: "acc-camera-shake", type: 1 },
          { id: "acc-fov-altered", type: 1 },
          { id: "acc-glint-speed", type: 0 },
          { id: "acc-glint-strength", type: 0 },
          { id: "acc-darkness-pulse", type: 0 },
          { id: "acc-notif-duration", type: 3 },
        ],
      },
      "acc-chat-group": {
        settings: [
          { id: "acc-text-bg-opacity", type: 0 },
          { id: "acc-chat-font-scale", type: 0 },
          { id: "acc-chat-line-spacing", type: 0 },
          { id: "acc-chat-font", type: 3 },
          { id: "acc-chat-color", type: 3 },
          { id: "acc-mentions-color", type: 3 },
        ],
      },

      // ---- Controls: Keyboard & Mouse ----
      "keyboard-and-mouse": {
        settings: [
          { id: "km-general-group", type: 6 },
          { id: "keyboardAndMouse.inputGroup.standard", type: 6 },
          { id: "km-reset-btn", type: 4 },
        ],
      },
      "km-general-group": {
        settings: [
          { id: "km-sensitivity", type: 0 },
          { id: "km-smooth-rot", type: 0 },
          { id: "km-invert-y", type: 1 },
          { id: "km-auto-jump", type: 1 },
          { id: "km-full-keyboard", type: 1 },
          { id: "km-toggle-crouch", type: 1 },
          { id: "km-toggle-sprint", type: 1 },
          { id: "km-hide-hints", type: 1 },
        ],
      },
      "keyboardAndMouse.inputGroup.standard": {
        settings: [], // populated programmatically below
      },

      // ---- Controls: Controller ----
      controller: {
        settings: [
          { id: "ctrl-general-group", type: 6 },
          { id: "controller.inputGroup", type: 6 },
          { id: "ctrl-reset-btn", type: 4 },
        ],
      },
      "ctrl-general-group": {
        settings: [
          { id: "ctrl-sensitivity", type: 0 },
          { id: "ctrl-cursor-sens", type: 0 },
          { id: "ctrl-invert-y", type: 1 },
          { id: "ctrl-auto-jump", type: 1 },
          { id: "ctrl-vibration", type: 1 },
          { id: "ctrl-hide-hints", type: 1 },
          { id: "ctrl-swap-ab", type: 1 },
          { id: "ctrl-swap-xy", type: 1 },
        ],
      },
      "controller.inputGroup": {
        settings: [], // populated programmatically below
      },

      // ---- Controls: Touch ----
      touch: {
        settings: [
          { id: "touch.controlMode", type: 3 },
          { id: "touch-general-group", type: 6 },
          { id: "touch-reset-btn", type: 4 },
        ],
      },
      "touch-general-group": {
        settings: [
          { id: "touch-sensitivity", type: 0 },
          { id: "touch-button-size", type: 0 },
          { id: "touch-split-controls", type: 1 },
          { id: "touch-left-handed", type: 1 },
          { id: "touch-swap-jump-sneak", type: 1 },
          { id: "touch-auto-jump", type: 1 },
          { id: "touch-vibrate", type: 1 },
          { id: "touch-hotbar-only", type: 1 },
          { id: "touch-action-vis", type: 3 },
        ],
      },

      // ---- Social: Party ----
      party: {
        settings: [
          { id: "party-privacy", type: 3 },
          { id: "party-auto-join", type: 1 },
          { id: "party-friends-only", type: 1 },
          { id: "party-voice-chat", type: 1 },
          { id: "party-invite-notif", type: 1 },
        ],
      },

      // ---- General ----
      general: {
        settings: [
          { id: "gen-interface-group", type: 6 },
          { id: "gen-profile-group", type: 6 },
          { id: "general.buildInfo", type: 4 },
          { id: "gen-credits-btn", type: 4 },
        ],
      },
      "gen-interface-group": {
        settings: [
          { id: "gen-ui-profile", type: 3 },
          { id: "gen-gui-scale", type: 0 },
          { id: "gen-auto-update", type: 3 },
          { id: "gen-show-autosave", type: 1 },
          { id: "gen-controller-hints", type: 1 },
          { id: "gen-cellular-data", type: 1 },
        ],
      },
      "gen-profile-group": {
        settings: [
          { id: "gen-player-name", type: 2 },
          { id: "gen-trusted-skins", type: 1 },
          { id: "gen-ws-encrypt", type: 1 },
          { id: "gen-mobile-online", type: 1 },
        ],
      },

      // ---- Video ----
      video: {
        settings: [
          { id: "vid-ingame-banner", type: 7 },
          { id: "vid-camera-group", type: 6 },
          { id: "vid-graphics-group", type: 6 },
        ],
      },
      "vid-camera-group": {
        settings: [
          { id: "vid-brightness", type: 0 },
          { id: "vid-gamma-btn", type: 4 },
          { id: "vid-camera-persp", type: 3 },
          { id: "vid-fov", type: 0 },
          { id: "vid-hud-opacity", type: 0 },
          { id: "vid-hide-hand", type: 1 },
          { id: "vid-hide-paperdoll", type: 1 },
          { id: "vid-hide-hud", type: 1 },
          { id: "vid-screen-anim", type: 1 },
          { id: "vid-view-bobbing", type: 1 },
          { id: "vid-camera-shake", type: 1 },
          { id: "vid-outline-selection", type: 1 },
          { id: "vid-player-names", type: 1 },
        ],
      },
      "vid-graphics-group": {
        settings: [
          { id: "vid-graphics-mode", type: 3 },
          { id: "vid-render-distance", type: 0 },
          { id: "vid-max-fps", type: 0 },
          { id: "vid-anti-aliasing", type: 0 },
          { id: "vid-fancy-leaves", type: 1 },
          { id: "vid-fancy-bubbles", type: 1 },
          { id: "vid-render-clouds", type: 1 },
          { id: "vid-beautiful-skies", type: 1 },
          { id: "vid-smooth-lighting", type: 1 },
          { id: "vid-upscaling", type: 1 },
          { id: "vid-vsync", type: 1 },
          { id: "vid-fullscreen", type: 1 },
        ],
      },

      // ---- Audio ----
      audio: {
        settings: [
          { id: "aud-volume-group", type: 6 },
          { id: "aud-other-group", type: 6 },
        ],
      },
      "aud-volume-group": {
        settings: [
          { id: "aud-master", type: 0 },
          { id: "aud-music", type: 0 },
          { id: "aud-sound", type: 0 },
          { id: "aud-ambient", type: 0 },
          { id: "aud-blocks", type: 0 },
          { id: "aud-hostile", type: 0 },
          { id: "aud-friendly", type: 0 },
          { id: "aud-players", type: 0 },
          { id: "aud-jukebox", type: 0 },
          { id: "aud-weather", type: 0 },
          { id: "aud-voice", type: 0 },
          { id: "aud-ui", type: 0 },
        ],
      },
      "aud-other-group": {
        settings: [
          { id: "aud-music-freq", type: 3 },
          { id: "aud-toast-sound", type: 1 },
        ],
      },

      // ---- Global Resources ----
      global_resources: {
        settings: [
          { id: "glob-rp-ingame-banner", type: 7 },
          { id: "glob-rp-active-text", type: 5 },
          { id: "glob-rp-available-text", type: 5 },
          { id: "glob-rp-manage-btn", type: 4 },
        ],
      },

      // ---- Language (uses official $pe RadioGroup!) ----
      language: {
        settings: [
          { id: "lang-ingame-banner", type: 7 },
          { id: "language.options", type: 3 },
        ],
      },

      // ---- Storage (uses official $pe SettingsStorageIndicator!) ----
      storage: {
        settings: [
          { id: "storage-ingame-banner", type: 7 },
          { id: "storage.localStorage", type: 5 },
          { id: "storage-location", type: 3 },
          { id: "storage-manage-worlds", type: 4 },
          { id: "storage-manage-rp", type: 4 },
          { id: "storage-clear-cache", type: 4 },
        ],
      },

      // ---- Account (uses official $pe Gamertag & AccountInfo!) ----
      account: {
        settings: [
          { id: "account.gamertag", type: 5 },
          { id: "account.account_information", type: 4 },
          { id: "account-manage-btn", type: 4 },
          { id: "account-signout-btn", type: 4 },
        ],
      },

      // ---- Subscriptions ----
      view_subscriptions: {
        settings: [
          { id: "sub-status-text", type: 5 },
          { id: "sub-realms-text", type: 5 },
          { id: "sub-manage-btn", type: 4 },
          { id: "sub-mpp-btn", type: 4 },
        ],
      },

      // ---- Creator (uses official $pe DisplayAndCopy + RadioGroup!) ----
      creator: {
        settings: [
          { id: "creator-content-log-group", type: 6 },
          { id: "creator-debug-group", type: 6 },
        ],
      },
      "creator-content-log-group": {
        settings: [
          { id: "creator.contentLog.path", type: 4 },
          { id: "creator-content-log-file", type: 1 },
          { id: "creator-content-log-gui", type: 1 },
          { id: "creator-content-log-level", type: 3 },
        ],
      },
      "creator-debug-group": {
        settings: [
          { id: "creator.scriptDebugger.attach.attachMode", type: 3 },
          { id: "creator-script-debugger-port", type: 2 },
          { id: "creator-script-debugger", type: 1 },
          { id: "creator-enable-diagnostics", type: 1 },
        ],
      },

      // ---- Preview ----
      preview: {
        settings: [
          { id: "preview-info-text", type: 5 },
          { id: "preview-new-ui", type: 1 },
          { id: "preview-new-play-screen", type: 1 },
          { id: "preview-new-death-screen", type: 1 },
          { id: "preview-vibrant-visuals", type: 1 },
        ],
      },
    };

    const booleans = {
      // World / Game
      "game.general.isHardcore": { name: L("极限模式", "Hardcore"), description: L("锁定困难难度，死亡后只能以旁观者模式继续（创建世界后无法更改）", "Locked to Hard difficulty with one life (cannot be changed after world creation)"), state: 1, value: false, confirmationRequests: [] },
      "game-show-coords": { name: L("显示坐标", "Show Coordinates"), description: L("在屏幕左上角显示你当前的 XYZ 坐标", "Display your current XYZ coordinates on the HUD"), state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-show-days": { name: L("显示游玩天数", "Show Days Played"), description: L("在屏幕上显示当前世界已经度过的游戏日", "Show the number of in-game days elapsed in this world"), state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-recipes-unlock": { name: L("配方解锁", "Recipes Unlock"), description: L("收集新物品时逐步解锁对应合成配方", "Unlock crafting recipes as you collect materials"), state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-friendly-fire": { name: L("友军伤害", "Friendly Fire"), description: L("允许玩家之间互相造成伤害", "Allow players to hurt each other"), state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-fire-spreads": { name: L("火焰蔓延", "Fire Spreads"), description: "", state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-tnt-explodes": { name: L("TNT 爆炸", "TNT Explodes"), description: "", state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-respawn-blocks-explode": { name: L("重生方块爆炸", "Respawn Blocks Explode"), description: L("床和重生锚在非所属维度使用时发生爆炸", "Beds and respawn anchors explode in other dimensions"), state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-mob-loot": { name: L("生物战利品", "Mob Loot"), description: "", state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-natural-regen": { name: L("自然生命恢复", "Natural Regeneration"), description: "", state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-tile-drops": { name: L("方块掉落", "Tile Drops"), description: "", state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-immediate-respawn": { name: L("立即重生", "Immediate Respawn"), description: L("跳过死亡界面直接重生", "Respawn immediately without showing the Death screen"), state: SHOW_IG, value: false, confirmationRequests: [] },
      "game-activate-cheats": {
        name: L("激活作弊", "Activate Cheats"),
        description: L("开启控制台命令与下方作弊规则（将禁用本世界成就）", "Enable console commands and cheat game rules (disables achievements)"),
        state: SHOW_IG,
        value: false,
        confirmationRequests: [
          {
            value: true,
            title: L("要激活作弊吗？", "Activate Cheats?"),
            description: L("如果在当前世界激活作弊，即使以后关闭，也无法再在此世界解锁成就。", "If you activate cheats in this world, achievements will be permanently disabled even if you turn cheats off later."),
            acceptLabel: L("继续激活", "Continue"),
            cancelLabel: L("取消", "Cancel"),
          },
        ],
      },
      "game-daylight-cycle": { name: L("始终为白天", "Always Day"), description: "", state: SHOW_IG, value: false, confirmationRequests: [] },
      "game-keep-inventory": { name: L("保留物品栏", "Keep Inventory"), description: L("死亡时保留背包物品和经验等级", "Keep inventory items and XP after death"), state: SHOW_IG, value: false, confirmationRequests: [] },
      "game-mob-spawning": { name: L("生物生成", "Mob Spawning"), description: "", state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-mob-griefing": { name: L("生物破坏", "Mob Griefing"), description: "", state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-weather-cycle": { name: L("天气更替", "Weather Cycle"), description: "", state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-command-blocks": { name: L("启用命令方块", "Command Blocks Enabled"), description: "", state: SHOW_IG, value: true, confirmationRequests: [] },
      "game-edu-edition": { name: L("教育版功能", "Education Edition"), description: L("仅可在创建世界或主菜单编辑时启用", "Can only be toggled from Main Menu world settings"), state: 1, value: false, confirmationRequests: [] },

      // Multiplayer
      "mp-multiplayer-game": { name: L("多人游戏", "Multiplayer Game"), description: L("局内已锁定，需退出世界以更改联机模式", "Locked in-game; exit world to toggle multiplayer"), state: 1, value: true, confirmationRequests: [] },
      "mp-lan-visible": { name: L("对局域网玩家可见", "Visible to LAN Players"), description: L("允许同一局域网内的设备发现并加入", "Allow devices on your local network to join"), state: SHOW_IG, value: true, confirmationRequests: [] },
      "mp-friendly-fire": { name: L("玩家间伤害", "Player vs. Player Damage"), description: "", state: SHOW_IG, value: true, confirmationRequests: [] },
      "world-rp-require": { name: L("要求玩家接受资源包才能加入", "Require players to accept resource packs"), description: L("仅可在主菜单世界设置中修改", "Can only be modified from Main Menu"), state: 1, value: true, confirmationRequests: [] },

      // Accessibility
      "acc-ui-tts": { name: L("UI 文本转语音输出", "Text To Speech For UI"), description: L("听取菜单选项和其他 UI 元素", "Listen to menu options and other UI elements"), state: 0, value: false, confirmationRequests: [] },
      "acc-chat-tts": { name: L("聊天文本转语音输出", "Text To Speech For Chat"), description: L("使用文字转语音功能听取聊天消息", "Hear chat messages using Text To Speech"), state: 0, value: false, confirmationRequests: [] },
      "acc-chat-join-msg": { name: L("加入聊天说明", "Open Chat Message"), description: L("加入世界时获取如何开启聊天的提醒", "Get a reminder on how to open chat when joining a world"), state: 0, value: false, confirmationRequests: [] },
      "acc-device-tts": { name: L("使用设备文本转语音设置", "Text To Speech With Device Settings"), description: "", state: 0, value: true, confirmationRequests: [] },
      "acc-screen-anim": { name: L("启用界面动画", "Enable Screen Animations"), description: L("切换菜单页面时的平滑过渡效果", "Smooth transition effects between menu screens"), state: 0, value: true, confirmationRequests: [] },
      "acc-camera-shake": { name: L("镜头晃动", "Camera Shake"), description: L("受伤或爆炸时的镜头微震反馈", "Subtle camera shake on damage or explosions"), state: 0, value: true, confirmationRequests: [] },
      "acc-fov-altered": { name: L("视场角可被游戏效果改变", "FOV Can Be Altered By Gameplay"), description: L("疾跑或迅捷药水生效时动态拉宽视野", "Widen FOV when sprinting or under Swiftness"), state: 0, value: true, confirmationRequests: [] },

      // Controls
      "km-invert-y": { name: L("反转 Y 轴", "Invert Y-Axis"), description: "", state: 0, value: false, confirmationRequests: [] },
      "km-auto-jump": { name: L("自动跳跃", "Auto Jump"), description: "", state: 0, value: false, confirmationRequests: [] },
      "km-full-keyboard": { name: L("全键盘游玩", "Full Keyboard Gameplay"), description: L("仅使用键盘完成视角旋转与交互", "Play entirely with keyboard camera controls"), state: 0, value: false, confirmationRequests: [] },
      "km-toggle-crouch": { name: L("切换潜行", "Toggle Crouch"), description: L("按一次潜行键保持潜行状态", "Press once to stay crouched"), state: 0, value: false, confirmationRequests: [] },
      "km-toggle-sprint": { name: L("切换疾跑", "Toggle Sprint"), description: L("按一次疾跑键持续疾跑", "Press once to keep sprinting"), state: 0, value: false, confirmationRequests: [] },
      "km-hide-hints": { name: L("隐藏键盘提示", "Hide Keyboard Hints"), description: "", state: 0, value: false, confirmationRequests: [] },
      "ctrl-invert-y": { name: L("反转 Y 轴", "Invert Y-Axis"), description: "", state: 0, value: false, confirmationRequests: [] },
      "ctrl-auto-jump": { name: L("自动跳跃", "Auto Jump"), description: "", state: 0, value: true, confirmationRequests: [] },
      "ctrl-vibration": { name: L("震动反馈", "Vibration"), description: "", state: 0, value: true, confirmationRequests: [] },
      "ctrl-hide-hints": { name: L("隐藏控制器提示", "Hide Controller Hints"), description: "", state: 0, value: false, confirmationRequests: [] },
      "ctrl-swap-ab": { name: L("交换 A/B 键", "Swap A/B Buttons"), description: "", state: 0, value: false, confirmationRequests: [] },
      "ctrl-swap-xy": { name: L("交换 X/Y 键", "Swap X/Y Buttons"), description: "", state: 0, value: false, confirmationRequests: [] },
      "touch-split-controls": { name: L("十字准星控制", "Split Controls"), description: "", state: 0, value: false, confirmationRequests: [] },
      "touch-left-handed": { name: L("左手模式", "Left-Handed"), description: "", state: 0, value: false, confirmationRequests: [] },
      "touch-swap-jump-sneak": { name: L("交换跳跃与潜行", "Swap Jump and Sneak"), description: "", state: 0, value: false, confirmationRequests: [] },
      "touch-auto-jump": { name: L("自动跳跃", "Auto Jump"), description: "", state: 0, value: true, confirmationRequests: [] },
      "touch-vibrate": { name: L("破坏方块震动", "Destroy Block (Vibrate)"), description: "", state: 0, value: true, confirmationRequests: [] },
      "touch-hotbar-only": { name: L("仅快捷栏使用触控", "Touch Only Affects Hotbar"), description: "", state: 0, value: false, confirmationRequests: [] },

      // Party
      "party-auto-join": { name: L("允许好友加入我的队伍", "Allow Friends to Join My Party"), description: L("好友无需邀请即可直接加入当前队伍", "Friends can join your active party without an invite"), state: 0, value: true, confirmationRequests: [] },
      "party-friends-only": { name: L("仅接收好友的队伍邀请", "Only Receive Party Invites from Friends"), description: "", state: 0, value: false, confirmationRequests: [] },
      "party-voice-chat": { name: L("启用队伍语音提示", "Enable Party Voice Indicators"), description: "", state: 0, value: true, confirmationRequests: [] },
      "party-invite-notif": { name: L("显示队伍邀请横幅", "Show Party Invite Toasts"), description: "", state: 0, value: true, confirmationRequests: [] },

      // General
      "gen-show-autosave": { name: L("显示自动保存图标", "Show Auto-Save Icon"), description: L("保存世界时在右上角显示图标", "Displays an icon when the world auto-saves"), state: 0, value: true, confirmationRequests: [] },
      "gen-controller-hints": { name: L("显示控制器提示", "Show Controller Hints"), description: "", state: 0, value: true, confirmationRequests: [] },
      "gen-cellular-data": { name: L("使用蜂窝移动数据下载", "Use Cellular Data"), description: "", state: 0, value: false, confirmationRequests: [] },
      "gen-trusted-skins": { name: L("仅允许受信任的皮肤", "Only Allow Trusted Skins"), description: L("阻止来自未知来源的自定义皮肤", "Prevents custom skins from unverified sources"), state: 0, value: true, confirmationRequests: [] },
      "gen-ws-encrypt": { name: L("要求加密的 WebSocket", "Require Encrypted WebSockets"), description: "", state: 0, value: true, confirmationRequests: [] },
      "gen-mobile-online": { name: L("允许使用移动网络联机", "Allow Mobile Data for Online Play"), description: "", state: 0, value: false, confirmationRequests: [] },

      // Video
      "vid-hide-hand": { name: L("隐藏手部", "Hide Hand"), description: "", state: 0, value: false, confirmationRequests: [] },
      "vid-hide-paperdoll": { name: L("隐藏纸娃娃", "Hide Paper Doll"), description: "", state: 0, value: false, confirmationRequests: [] },
      "vid-hide-hud": { name: L("隐藏 HUD", "Hide HUD"), description: "", state: 0, value: false, confirmationRequests: [] },
      "vid-screen-anim": { name: L("界面动画", "Screen Animations"), description: "", state: 0, value: true, confirmationRequests: [] },
      "vid-view-bobbing": { name: L("视角摇晃", "View Bobbing"), description: "", state: 0, value: true, confirmationRequests: [] },
      "vid-camera-shake": { name: L("相机抖动", "Camera Shake"), description: "", state: 0, value: true, confirmationRequests: [] },
      "vid-outline-selection": { name: L("轮廓选择", "Outline Selection"), description: L("以黑色细线框高亮准星指向的方块", "Highlight targeted block with an outline"), state: 0, value: true, confirmationRequests: [] },
      "vid-player-names": { name: L("游戏内玩家名称", "In-Game Player Names"), description: "", state: 0, value: true, confirmationRequests: [] },
      "vid-fancy-leaves": { name: L("精美树叶", "Fancy Leaves"), description: "", state: 0, value: true, confirmationRequests: [] },
      "vid-fancy-bubbles": { name: L("精美气泡", "Fancy Bubbles"), description: "", state: 0, value: true, confirmationRequests: [] },
      "vid-render-clouds": { name: L("渲染云朵", "Render Clouds"), description: "", state: 0, value: true, confirmationRequests: [] },
      "vid-beautiful-skies": { name: L("美丽的天空", "Beautiful Skies"), description: "", state: 0, value: true, confirmationRequests: [] },
      "vid-smooth-lighting": { name: L("平滑光照", "Smooth Lighting"), description: "", state: 0, value: true, confirmationRequests: [] },
      "vid-upscaling": { name: L("分辨率超采样", "Upscaling"), description: L("使用动态分辨率提升高画质帧率", "Use dynamic upscaling for higher frame rates"), state: LOCK_IG, value: true, confirmationRequests: [] },
      "vid-vsync": { name: L("垂直同步 (VSync)", "VSync"), description: "", state: 0, value: true, confirmationRequests: [] },
      "vid-fullscreen": { name: L("全屏", "Fullscreen"), description: "", state: 0, value: false, confirmationRequests: [] },

      // Audio
      "aud-toast-sound": { name: L("通知提示音效", "Notification Toast Sounds"), description: "", state: 0, value: true, confirmationRequests: [] },

      // Creator & Preview
      "creator-content-log-file": { name: L("启用内容日志文件", "Enable Content Log File"), description: L("将资源包与行为包日志写入磁盘", "Write resource and behavior pack logs to disk"), state: 0, value: true, confirmationRequests: [] },
      "creator-content-log-gui": { name: L("启用内容日志界面", "Enable Content Log GUI"), description: L("在游戏内实时显示错误和警告", "Display warnings and errors live in-game"), state: 0, value: true, confirmationRequests: [] },
      "creator-script-debugger": { name: L("脚本调试器自动连接", "Script Debugger Auto-Connect"), description: "", state: 0, value: false, confirmationRequests: [] },
      "creator-enable-diagnostics": { name: L("启用内存与帧率诊断叠加层", "Enable Diagnostics Overlay"), description: "", state: 0, value: false, confirmationRequests: [] },
      "preview-new-ui": { name: L("启用新版 Ore UI 体验", "Enable New Ore UI Experience"), description: L("在所有已支持界面中使用新版 Ore UI", "Use the refreshed Ore UI across supported screens"), state: 0, value: true, confirmationRequests: [] },
      "preview-new-play-screen": { name: L("启用新版游玩界面", "New Play Screen"), description: "", state: 0, value: true, confirmationRequests: [] },
      "preview-new-death-screen": { name: L("启用新版死亡界面", "New Death Screen"), description: "", state: 0, value: true, confirmationRequests: [] },
      "preview-vibrant-visuals": { name: L("启用绚丽视觉渲染预览", "Vibrant Visuals Preview"), description: "", state: LOCK_IG, value: true, confirmationRequests: [] },
    };

    const numbers = {
      // World
      "game-sim-distance": { name: L("模拟距离", "Simulation Distance"), description: L("局内已锁定，需返回主菜单修改", "Locked while in-game; return to Main Menu to adjust"), state: 1, value: 6, min: 4, max: 12, step: 2, valueText: L("6 区块", "6 chunks") },

      // Accessibility
      "acc-tts-volume": { name: L("文本转语音", "Text To Speech"), description: L("游戏文本转语音的声音", "Volume of in-game Text To Speech"), state: 0, value: 100, min: 0, max: 100, step: null, valueText: "100%" },
      "acc-glint-speed": { name: L("附魔光效速度", "Glint Speed"), description: "", state: 0, value: 50, min: 0, max: 100, step: null, valueText: "50%" },
      "acc-glint-strength": { name: L("附魔光效强度", "Glint Strength"), description: L("调整附魔物品的闪烁强度", "Adjust shimmer strength on enchanted items"), state: 0, value: 75, min: 0, max: 100, step: null, valueText: "75%" },
      "acc-darkness-pulse": { name: L("黑暗脉冲强度", "Darkness Effect Strength"), description: "", state: 0, value: 100, min: 0, max: 100, step: null, valueText: "100%" },
      "acc-text-bg-opacity": { name: L("文本背景不透明度", "Text Background Opacity"), description: L("控制聊天和提示文字的背景透明度", "Controls opacity behind chat and tooltip text"), state: 0, value: 60, min: 0, max: 100, step: 5, valueText: "60%" },
      "acc-chat-font-scale": { name: L("聊天字体大小", "Chat Font Size"), description: "", state: 0, value: 100, min: 50, max: 200, step: 10, valueText: "100%" },
      "acc-chat-line-spacing": { name: L("聊天行距", "Chat Line Spacing"), description: "", state: 0, value: 100, min: 100, max: 200, step: 10, valueText: "100%" },

      // Controls
      "km-sensitivity": { name: L("鼠标灵敏度", "Mouse Sensitivity"), description: "", state: 0, value: 50, min: 10, max: 100, step: null, valueText: "50%" },
      "km-smooth-rot": { name: L("平滑旋转速度", "Smooth Rotation Speed"), description: "", state: 0, value: 35, min: 0, max: 100, step: null, valueText: "35%" },
      "ctrl-sensitivity": { name: L("控制器灵敏度", "Controller Sensitivity"), description: "", state: 0, value: 60, min: 10, max: 100, step: null, valueText: "60%" },
      "ctrl-cursor-sens": { name: L("控制器光标灵敏度", "Controller Cursor Sensitivity"), description: "", state: 0, value: 100, min: 25, max: 200, step: 5, valueText: "100%" },
      "touch-sensitivity": { name: L("触控灵敏度", "Touch Sensitivity"), description: "", state: 0, value: 60, min: 10, max: 100, step: null, valueText: "60%" },
      "touch-button-size": { name: L("按钮大小", "Button Size"), description: "", state: 0, value: 65, min: 30, max: 100, step: 5, valueText: "65%" },

      // General & Video
      "gen-gui-scale": { name: L("GUI 缩放修正", "GUI Scale Modifier"), description: L("调整界面元素大小", "Scale user interface elements"), state: 0, value: 0, min: -2, max: 2, step: 1, valueText: "0" },
      "vid-brightness": { name: L("亮度", "Brightness"), description: "", state: 0, value: 65, min: 0, max: 100, step: null, valueText: "65%" },
      "vid-fov": { name: L("视场角 (FOV)", "Field of View"), description: "", state: 0, value: 70, min: 30, max: 110, step: null, valueText: "70°" },
      "vid-hud-opacity": { name: L("HUD 不透明度", "HUD Opacity"), description: "", state: 0, value: 100, min: 0, max: 100, step: 5, valueText: "100%" },
      "vid-render-distance": { name: L("渲染距离", "Render Distance"), description: L("更大的渲染距离需要更高性能", "Higher render distances require more memory"), state: 0, value: 16, min: 6, max: 32, step: 2, valueText: L("16 区块", "16 chunks") },
      "vid-max-fps": { name: L("最大帧率", "Max Framerate"), description: "", state: 0, value: 120, min: 30, max: 250, step: 10, valueText: "120 FPS" },
      "vid-anti-aliasing": { name: L("抗锯齿", "Anti-Aliasing"), description: L("局内已锁定，需返回主菜单修改", "Locked in-game; change from Main Menu"), state: LOCK_IG, value: 4, min: 1, max: 16, step: 1, valueText: "4x" },

      // Audio (full 12-channel Bedrock mixer!)
      "aud-master": { name: L("主音量", "Main"), description: "", state: 0, value: 100, min: 0, max: 100, step: null, valueText: "100%" },
      "aud-music": { name: L("音乐", "Music"), description: "", state: 0, value: 70, min: 0, max: 100, step: null, valueText: "70%" },
      "aud-sound": { name: L("音效", "Sound"), description: "", state: 0, value: 85, min: 0, max: 100, step: null, valueText: "85%" },
      "aud-ambient": { name: L("环境/大气", "Ambient / Environment"), description: "", state: 0, value: 80, min: 0, max: 100, step: null, valueText: "80%" },
      "aud-blocks": { name: L("方块", "Blocks"), description: "", state: 0, value: 100, min: 0, max: 100, step: null, valueText: "100%" },
      "aud-hostile": { name: L("敌对生物", "Hostile Creatures"), description: "", state: 0, value: 100, min: 0, max: 100, step: null, valueText: "100%" },
      "aud-friendly": { name: L("友好生物", "Friendly Creatures"), description: "", state: 0, value: 100, min: 0, max: 100, step: null, valueText: "100%" },
      "aud-players": { name: L("玩家", "Players"), description: "", state: 0, value: 100, min: 0, max: 100, step: null, valueText: "100%" },
      "aud-jukebox": { name: L("唱片机/音符盒", "Jukebox / Note Blocks"), description: "", state: 0, value: 90, min: 0, max: 100, step: null, valueText: "90%" },
      "aud-weather": { name: L("天气", "Weather"), description: "", state: 0, value: 85, min: 0, max: 100, step: null, valueText: "85%" },
      "aud-voice": { name: L("文本转语音/旁白", "Text To Speech / Voice"), description: "", state: 0, value: 100, min: 0, max: 100, step: null, valueText: "100%" },
      "aud-ui": { name: L("UI 界面", "UI"), description: "", state: 0, value: 75, min: 0, max: 100, step: null, valueText: "75%" },
    };

    const options = {
      // World / Game
      "game-default-mode": {
        name: L("默认游戏模式", "Default Game Mode"),
        description: L("新加入玩家默认使用的游戏模式", "Game mode assigned to joining players"),
        state: SHOW_IG,
        value: 0,
        options: [
          { value: 0, label: L("生存", "Survival") },
          { value: 1, label: L("创造", "Creative") },
          { value: 2, label: L("冒险", "Adventure") },
        ],
        confirmationRequests: [
          {
            value: 1,
            title: L("切换到创造模式？", "Switch to Creative Mode?"),
            description: L("将默认游戏模式切换为创造模式将永久禁用本世界的成就。", "Switching to Creative permanently disables achievements for this world."),
            acceptLabel: L("继续", "Continue"),
            cancelLabel: L("取消", "Cancel"),
          },
        ],
      },
      "game-personal-mode": {
        name: L("个人游戏模式", "Personal Game Mode"),
        description: "",
        state: SHOW_IG,
        value: 0,
        options: [
          { value: 0, label: L("默认 (生存)", "Default (Survival)") },
          { value: 1, label: L("创造", "Creative") },
          { value: 2, label: L("冒险", "Adventure") },
          { value: 3, label: L("旁观", "Spectator") },
        ],
        confirmationRequests: [],
      },
      "game-difficulty": {
        name: L("难度", "Difficulty"),
        description: L("控制敌对生物生成、伤害和饥饿值消耗", "Controls hostile mob spawning, damage, and hunger"),
        state: SHOW_IG,
        value: 2,
        options: [
          { value: 0, label: L("和平", "Peaceful") },
          { value: 1, label: L("简单", "Easy") },
          { value: 2, label: L("普通", "Normal") },
          { value: 3, label: L("困难", "Hard") },
        ],
        confirmationRequests: [],
      },
      "mp-ms-account-privacy": {
        name: L("Microsoft 账户设置", "Microsoft Account Settings"),
        description: "",
        state: SHOW_IG,
        value: 1,
        options: [
          { value: 0, label: L("仅限邀请", "Invite Only") },
          { value: 1, label: L("仅限好友", "Friends Only") },
          { value: 2, label: L("好友的好友", "Friends of Friends") },
        ],
        confirmationRequests: [],
      },
      "mp-default-perm": {
        name: L("加入时的玩家权限", "Player Permission Level"),
        description: "",
        state: SHOW_IG,
        value: 1,
        options: [
          { value: 0, label: L("访客", "Visitor") },
          { value: 1, label: L("成员", "Member") },
          { value: 2, label: L("操作员", "Operator") },
        ],
        confirmationRequests: [],
      },

      // Accessibility
      "acc-notif-duration": {
        name: L("通知显示时长", "Notification Duration"),
        description: "",
        state: 0,
        value: 0,
        options: [
          { value: 0, label: L("默认 (3 秒)", "Default (3s)") },
          { value: 1, label: L("较长 (10 秒)", "Long (10s)") },
          { value: 2, label: L("极长 (30 秒)", "Extended (30s)") },
        ],
        confirmationRequests: [],
      },
      "acc-chat-font": {
        name: L("聊天字体", "Chat Font"),
        description: L("选择聊天界面字体样式", "Choose chat font family"),
        state: 0,
        value: 0,
        options: [
          { value: 0, label: L("默认像素字体 (Mojangles)", "Default (Mojangles)") },
          { value: 1, label: L("无衬线清晰字体 (Noto Sans)", "Smooth (Noto Sans)") },
        ],
        confirmationRequests: [],
      },
      "acc-chat-color": {
        name: L("聊天文字颜色", "Chat Text Color"),
        description: "",
        state: 0,
        value: 0,
        options: [
          { value: 0, label: L("白色 (默认)", "White (Default)") },
          { value: 1, label: L("亮黄色", "Yellow") },
          { value: 2, label: L("青色", "Aqua") },
          { value: 3, label: L("浅绿色", "Light Green") },
        ],
        confirmationRequests: [],
      },
      "acc-mentions-color": {
        name: L("提及高亮颜色", "Mentions Color"),
        description: "",
        state: 0,
        value: 1,
        options: [
          { value: 0, label: L("白色", "White") },
          { value: 1, label: L("金色 (默认)", "Gold (Default)") },
          { value: 2, label: L("亮青色", "Bright Aqua") },
        ],
        confirmationRequests: [],
      },

      // Touch (official $pe SettingsControlMode with live visual preview!)
      "touch.controlMode": {
        name: L("触控控制模式", "Control Mode"),
        description: L("选择移动设备上的虚拟摇杆与交互方式（带实时示意图）", "Choose virtual joystick and tap layout with live preview"),
        state: 0,
        value: 1, // ppe: 0=JoystickAndTap, 1=JoystickAndCrosshair, 2=DPadAndTap
        options: [
          { value: 0, label: L("摇杆与点按交互", "Joystick & Touch") },
          { value: 1, label: L("摇杆与瞄准十字", "Joystick & Aim Crosshair") },
          { value: 2, label: L("方向键与点按", "D-Pad & Touch") },
        ],
        confirmationRequests: [],
      },
      "touch-action-vis": {
        name: L("动作按钮可见性", "Action Button Visibility"),
        description: "",
        state: 0,
        value: 0,
        options: [
          { value: 0, label: L("始终显示", "Always Visible") },
          { value: 1, label: L("仅可用时显示", "Show When Available") },
          { value: 2, label: L("仅按下时高亮", "Highlight on Press") },
        ],
        confirmationRequests: [],
      },

      // Party
      "party-privacy": {
        name: L("队伍隐私", "Party Privacy"),
        description: "",
        state: 0,
        value: 1,
        options: [
          { value: 0, label: L("仅限邀请", "Invite Only") },
          { value: 1, label: L("仅限好友", "Friends Only") },
          { value: 2, label: L("好友的好友", "Friends of Friends") },
        ],
        confirmationRequests: [],
      },

      // General
      "gen-ui-profile": {
        name: L("UI 档案", "UI Profile"),
        description: L("切换经典桌面布局或便携布局", "Switch between Classic and Pocket layouts"),
        state: 0,
        value: 0,
        options: [
          { value: 0, label: L("经典 (Classic)", "Classic") },
          { value: 1, label: L("便携 (Pocket)", "Pocket") },
        ],
        confirmationRequests: [],
      },
      "gen-auto-update": {
        name: L("自动更新已解锁包", "Auto Update Unlocked Packs"),
        description: "",
        state: 0,
        value: 1,
        options: [
          { value: 0, label: L("关闭", "Off") },
          { value: 1, label: L("仅限 Wi-Fi", "On with Wi-Fi Only") },
          { value: 2, label: L("始终开启", "On with Wi-Fi or Cellular") },
        ],
        confirmationRequests: [],
      },

      // Video
      "vid-camera-persp": {
        name: L("摄像机视角", "Camera Perspective"),
        description: "",
        state: 0,
        value: 0,
        options: [
          { value: 0, label: L("第一人称", "First Person") },
          { value: 1, label: L("第三人称背面", "Third Person Back") },
          { value: 2, label: L("第三人称正面", "Third Person Front") },
        ],
        confirmationRequests: [],
      },
      "vid-graphics-mode": {
        name: L("图形模式", "Graphics Mode"),
        description: IG
          ? L("局内已锁定，请返回主菜单切换着色器管线", "Locked in-game; return to Main Menu to switch graphics pipeline")
          : L("调整着色器与光照质量", "Adjust shader and lighting quality"),
        state: LOCK_IG,
        value: 2,
        options: [
          { value: 0, label: L("流畅 (Simple)", "Simple") },
          { value: 1, label: L("精美 (Fancy)", "Fancy") },
          { value: 2, label: L("绚丽视觉 (Vibrant Visuals)", "Vibrant Visuals") },
        ],
        confirmationRequests: [],
      },

      // Audio
      "aud-music-freq": {
        name: L("背景音乐频率", "Music Frequency"),
        description: "",
        state: 0,
        value: 0,
        options: [
          { value: 0, label: L("默认", "Default") },
          { value: 1, label: L("频繁", "Frequent") },
          { value: 2, label: L("持续播放", "Constant") },
        ],
        confirmationRequests: [],
      },

      // Language (official $pe RadioGroup!)
      "language.options": {
        name: L("界面语言", "Interface Language"),
        description: IG
          ? L("局内已锁定（顶部工作台语言菜单仍可实时预览）", "Locked in-game (workbench topbar locale still works)")
          : L("立即切换 Ore UI 本地化语言", "Switch Ore UI display locale immediately"),
        state: LOCK_IG,
        value: isZh ? 0 : 1,
        options: [
          { value: 0, label: "简体中文 (中国)" },
          { value: 1, label: "English (United States)" },
          { value: 2, label: "English (United Kingdom)" },
          { value: 3, label: "繁體中文 (台灣)" },
          { value: 4, label: "日本語 (日本)" },
          { value: 5, label: "한국어 (대한민국)" },
          { value: 6, label: "Français (France)" },
          { value: 7, label: "Deutsch (Deutschland)" },
          { value: 8, label: "Español (España)" },
          { value: 9, label: "Português (Brasil)" },
          { value: 10, label: "Русский (Россия)" },
          { value: 11, label: "Italiano (Italia)" },
        ],
        confirmationRequests: [],
      },

      // Storage
      "storage-location": {
        name: L("文件存储位置", "File Storage Location"),
        description: IG ? L("局内已锁定", "Locked while in-game") : "",
        state: LOCK_IG,
        value: 0,
        options: [
          { value: 0, label: L("应用程序", "Application") },
          { value: 1, label: L("外部存储", "External") },
        ],
        confirmationRequests: [],
      },

      // Creator
      "creator-content-log-level": {
        name: L("内容日志级别", "Content Log Level"),
        description: "",
        state: 0,
        value: 2,
        options: [
          { value: 0, label: "Verbose" },
          { value: 1, label: "Inform" },
          { value: 2, label: "Warning" },
          { value: 3, label: "Error" },
        ],
        confirmationRequests: [],
      },
      "creator.scriptDebugger.attach.attachMode": {
        name: L("脚本调试器连接模式", "Script Debugger Attach Mode"),
        description: L("选择与 VS Code Minecraft Debugger 的连接方式", "Choose how Bedrock connects to VS Code Debugger"),
        state: 0,
        value: 1,
        options: [
          { value: 0, label: L("禁用", "Disabled") },
          { value: 1, label: L("连接 (Connect)", "Connect") },
          { value: 2, label: L("监听 (Listen)", "Listen") },
        ],
        confirmationRequests: [],
      },
    };

    const strings = {
      "game-world-name": {
        name: L("世界名称", "World Name"),
        description: "",
        state: SHOW_IG,
        value: L("翡翠山谷 · 生存冒险", "Emerald Valley Survival"),
        placeholder: L("输入世界名称...", "Enter world name..."),
        maxLength: 48,
        isValid: true,
        fallbackValue: "My World",
      },
      "game.worldPreferences.worldSeed.string": {
        name: L("种子", "Seed"),
        description: L("用于生成此世界地形的唯一数字种子", "Numeric seed used to generate this world's terrain"),
        state: 1, // Read-only in-game (Copy action button remains enabled!)
        value: "-482910472819304",
        placeholder: "",
        maxLength: 32,
        isValid: true,
        fallbackValue: "-482910472819304",
      },
      "game-respawn-radius": {
        name: L("重生半径", "Respawn Radius"),
        description: L("玩家在世界出生点周围随机重生的半径格数", "Blocks from world spawn where players respawn"),
        state: SHOW_IG,
        value: "10",
        placeholder: "10",
        maxLength: 4,
        isValid: true,
        fallbackValue: "10",
      },
      "game.cheats.randomTickSpeed.string": {
        name: L("随机刻速度", "Random Tick Speed"),
        description: L("控制农作物生长、草方块蔓延和树叶腐烂的速度（默认为 1）", "Controls crop growth, grass spread, and leaf decay speed (default 1)"),
        state: SHOW_IG,
        value: "1",
        placeholder: "1",
        maxLength: 4,
        isValid: true,
        fallbackValue: "1",
      },
      "gen-player-name": {
        name: L("玩家名称", "Player Name"),
        description: L("离线模式下显示的玩家名称", "Name shown during offline play"),
        state: 0,
        value: "SteveBuilder",
        placeholder: L("输入名称...", "Enter name..."),
        maxLength: 24,
        isValid: true,
        fallbackValue: "Steve",
      },
      "creator-script-debugger-port": {
        name: L("脚本调试端口", "Script Debugger Port"),
        description: "",
        state: 0,
        value: "19144",
        placeholder: "19144",
        maxLength: 5,
        isValid: true,
        fallbackValue: "19144",
      },
    };

    const actions = {
      "game.worldPreferences.worldSeed.action": {
        name: L("复制种子", "Copy Seed"),
        description: "",
        state: SHOW_IG,
        actionLabel: L("复制", "Copy"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "game.cheats.randomTickSpeed.action": {
        name: L("重置随机刻速度", "Reset Random Tick Speed"),
        description: "",
        state: SHOW_IG,
        actionLabel: L("重置", "Reset"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "world-rp-manage": {
        name: L("管理此世界资源包", "Manage World Resource Packs"),
        description: L("打开世界资源包激活与排序列表", "Open active & available resource pack manager"),
        state: SHOW_IG,
        actionLabel: L("打开资源包", "Open Packs"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "world-bp-manage": {
        name: L("管理此世界行为包", "Manage World Behavior Packs"),
        description: L("打开世界行为包激活与排序列表", "Open active & available behavior pack manager"),
        state: SHOW_IG,
        actionLabel: L("打开行为包", "Open Packs"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "acc-reset-btn": {
        name: L("重置可访问性设置", "Reset Accessibility Settings"),
        description: L("恢复所有可访问性选项至默认值", "Restore all accessibility options to default values"),
        state: 0,
        actionLabel: L("重置为默认", "Reset to Default"),
        actionType: 1,
        confirmationRequest: {
          value: true,
          title: L("重置可访问性设置？", "Reset Accessibility Settings?"),
          description: L("此操作会将文本转语音、字幕和视觉辅助选项恢复为默认值。", "This will restore TTS, chat, and visual accessibility options to defaults."),
          acceptLabel: L("确认重置", "Reset"),
          cancelLabel: L("取消", "Cancel"),
        },
        asyncProgressInformation: null,
      },
      "km-reset-btn": {
        name: L("重置键盘和鼠标设置", "Reset Keyboard & Mouse"),
        description: L("将灵敏度与所有按键映射恢复为默认配置", "Restore sensitivity and all key bindings to defaults"),
        state: 0,
        actionLabel: L("重置为默认", "Reset to Default"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "ctrl-reset-btn": {
        name: L("重置控制器设置", "Reset Controller Settings"),
        description: "",
        state: 0,
        actionLabel: L("重置为默认", "Reset to Default"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "touch-reset-btn": {
        name: L("重置轻触设置", "Reset Touch Settings"),
        description: "",
        state: 0,
        actionLabel: L("重置为默认", "Reset to Default"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "general.buildInfo": {
        name: L("构建信息", "Build Information"),
        description: "Minecraft: Bedrock Edition v1.26.71.1 (Protocol 786 · Ore UI Offline Harness)",
        state: 0,
        actionLabel: L("复制", "Copy"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "gen-credits-btn": {
        name: L("查看制作人员名单", "Credits"),
        description: "Mojang Studios · Bedrock Edition 1.26.71",
        state: 0,
        actionLabel: L("打开", "Open"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "vid-gamma-btn": {
        name: L("校准伽马亮度", "Calibrate Gamma"),
        description: L("打开官方伽马校准全屏界面（含参考对比图）", "Open official full-screen Gamma calibration view"),
        state: 0,
        actionLabel: L("校准", "Calibrate"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "glob-rp-manage-btn": {
        name: L("管理全局资源包", "Manage Global Resource Packs"),
        description: IG ? L("请先保存并退出世界后再修改全局资源", "Save & Quit world to modify global resource packs") : L("查看已安装的资源包列表", "Inspect installed resource packs"),
        state: LOCK_IG,
        actionLabel: L("管理资源包", "Manage Packs"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "storage-manage-worlds": {
        name: L("管理本地世界存储", "Manage Local Worlds"),
        description: L("查看和清理已保存的世界存档", "Inspect and delete saved worlds"),
        state: LOCK_IG,
        actionLabel: L("管理世界", "Manage Worlds"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "storage-manage-rp": {
        name: L("管理资源包与缓存", "Manage Resource Packs & Cache"),
        description: L("清理不再使用的市场包与缓存数据", "Clean unused marketplace packs and cached data"),
        state: LOCK_IG,
        actionLabel: L("管理资源包", "Manage Packs"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "storage-clear-cache": {
        name: L("清除市场缓存数据", "Clear Marketplace Cache"),
        description: L("清理临时缩略图与商品预览缓存（不会影响已购买内容）", "Clears temporary thumbnails and previews (owned content is safe)"),
        state: LOCK_IG,
        actionLabel: L("清除缓存", "Clear Cache"),
        actionType: 1,
        confirmationRequest: {
          value: true,
          title: L("要清除市场缓存吗？", "Clear Marketplace Cache?"),
          description: L("这会释放约 128 MB 临时缓存空间，下次打开市场时将重新拉取缩略图。", "This frees ~128 MB of cached data. Thumbnails will reload next time."),
          acceptLabel: L("确认清除", "Clear"),
          cancelLabel: L("取消", "Cancel"),
        },
        asyncProgressInformation: null,
      },
      "account.account_information": {
        name: L("账户信息", "Account Information"),
        description: "XUID: 2535412345678901 · PFID: 9F4C-8B21-OREUI · Device: Windows 11 (Win32)",
        state: 0,
        actionLabel: L("复制", "Copy"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "account-manage-btn": {
        name: L("Microsoft 账户管理", "Manage Microsoft Account"),
        description: L("在浏览器中管理隐私与在线安全设置", "Manage privacy and online safety settings"),
        state: 0,
        actionLabel: L("管理账户", "Manage Account"),
        actionType: 0, // ExternalLink
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "account-signout-btn": {
        name: L("退出 Microsoft 账户", "Sign Out of Microsoft Account"),
        description: L("退出后将无法访问 Realms、跨平台联机与云端内容", "Signing out disables Realms, cross-play, and cloud content"),
        state: LOCK_IG,
        actionLabel: L("退出登录", "Sign Out"),
        actionType: 1,
        confirmationRequest: {
          value: true,
          title: L("确定退出登录？", "Sign Out?"),
          description: L("离线工作台将模拟确认弹窗（不会清空本地模拟数据）。", "Offline workbench simulates confirmation without clearing mock data."),
          acceptLabel: L("确认", "Confirm"),
          cancelLabel: L("取消", "Cancel"),
        },
        asyncProgressInformation: null,
      },
      "sub-manage-btn": {
        name: L("管理 Realms Plus 订阅", "Manage Realms Plus"),
        description: L("10 人联机服务器 · 下次续费 2027/01/27", "10-Player Realm · Next billing 2027-01-27"),
        state: 0,
        actionLabel: L("查看 Realms", "View Realms"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "sub-mpp-btn": {
        name: L("管理 Marketplace Pass", "Manage Marketplace Pass"),
        description: L("畅玩 150+ 精选世界、材质与皮肤包", "Access 150+ curated worlds, textures, and skin packs"),
        state: 0,
        actionLabel: L("查看通行证", "View Pass"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
      "creator.contentLog.path": {
        name: L("内容日志文件路径", "Content Log File Path"),
        description: "C:\\Users\\Steve\\AppData\\Local\\Packages\\Microsoft.MinecraftUWP\\LocalState\\logs\\ContentLog__2026_12_28.txt",
        state: 0,
        actionLabel: L("复制", "Copy"),
        actionType: 1,
        confirmationRequest: null,
        asyncProgressInformation: null,
      },
    };

    const texts = {
      "world-rp-active-text": {
        name: L("当前世界已激活资源包 (2)", "Active World Resource Packs (2)"),
        description: L("1. Ore UI HD 精选材质包 (v1.4.0)\n2. 原版默认资源包 (Minecraft 1.26.71)", "1. Ore UI HD Resource Pack (v1.4.0)\n2. Vanilla Default Resources (Minecraft 1.26.71)"),
        state: SHOW_IG,
      },
      "world-bp-active-text": {
        name: L("当前世界已激活行为包 (1)", "Active World Behavior Packs (1)"),
        description: L("1. 翡翠山谷任务与自定义方块脚本包 (v1.2.0)", "1. Emerald Valley Quest & Custom Blocks Script Pack (v1.2.0)"),
        state: SHOW_IG,
      },
      "glob-rp-active-text": {
        name: L("已激活全局资源 (1)", "Active Global Packs (1)"),
        description: L("Minecraft 1.26.71 默认材质包（系统内置）", "Minecraft 1.26.71 Default Textures (Built-in)"),
        state: 0,
      },
      "glob-rp-available-text": {
        name: L("可用全局资源包 (2)", "Available Global Packs (2)"),
        description: L("· Ore UI HD 精选材质包 (18.4 MB)\n· 经典复古像素材质包 (6.2 MB)", "· Ore UI HD Resource Pack (18.4 MB)\n· Classic Retro Texture Pack (6.2 MB)"),
        state: 0,
      },
      "storage.localStorage": {
        name: L("本地存储空间", "Local Storage"),
        description: "",
        state: 0,
      },
      "account.gamertag": {
        name: L("玩家代号", "Gamertag"),
        description: "",
        state: 0,
      },
      "sub-status-text": {
        name: L("当前有效订阅：Realms Plus（10 人）", "Active Plan: Realms Plus (10 Players)"),
        description: L("包含 Marketplace Pass 150+ 内容库与云端世界备份", "Includes Marketplace Pass 150+ catalog and cloud world backups"),
        state: 0,
      },
      "sub-realms-text": {
        name: L("已绑定领域：翡翠山谷主城 (Realm #1)", "Linked Realm: Emerald Valley Citadel (Realm #1)"),
        description: L("在线成员：2 / 10 · 上次自动备份：10 分钟前", "Online: 2 / 10 · Last auto-backup: 10 minutes ago"),
        state: 0,
      },
      "preview-info-text": {
        name: L("Bedrock 1.26.71 离线预览环境", "Bedrock 1.26.71 Offline Preview"),
        description: L("完整支持 主界面 / 局内世界双模式设置、Gameplay、DDUI 与 Editor 全量入口", "Full Main Menu / In-Game dual-mode Settings, Gameplay, DDUI & Editor support"),
        state: 0,
      },
    };

    const banners = {
      "game-ingame-banner": {
        name: L("正在游玩世界：翡翠山谷 · 生存冒险（局内设置模式）。极限模式、种子与模拟距离在局内已锁定。", "Playing world: Emerald Valley Survival (In-Game Settings). Hardcore, Seed, and Simulation Distance are locked."),
        description: "",
        state: SHOW_IG,
        type: 1, // Notice
        ctaText: null,
        confirmationRequest: null,
      },
      "mp-ingame-banner": {
        name: L("联机总开关在进入世界后已锁定，请保存并退出后在“编辑世界”中修改。", "Multiplayer toggle is locked while in-game. Save & Quit to edit from Play screen."),
        description: "",
        state: SHOW_IG,
        type: 1,
        ctaText: null,
        confirmationRequest: null,
      },
      "world-rp-banner": {
        name: L("当前世界已激活 2 个资源包，局内仅支持查看或跳转至世界资源管理。", "2 Resource Packs active in this world."),
        description: "",
        state: SHOW_IG,
        type: 0, // Neutral
        ctaText: null,
        confirmationRequest: null,
      },
      "world-bp-banner": {
        name: L("当前世界已激活 1 个行为包，修改行为包将在下次重新加载世界时生效。", "1 Behavior Pack active in this world."),
        description: "",
        state: SHOW_IG,
        type: 0,
        ctaText: null,
        confirmationRequest: null,
      },
      "vid-ingame-banner": {
        name: L("部分图形管线与抗锯齿选项在局内已锁定，返回主菜单可自由更改。", "Some graphics pipeline & anti-aliasing options are locked in-game."),
        description: "",
        state: SHOW_IG,
        type: 1,
        ctaText: null,
        confirmationRequest: null,
      },
      "glob-rp-ingame-banner": {
        name: L("局内无法修改全局资源包，请先保存并退出世界。", "Global Resource Packs cannot be modified while inside a world."),
        description: "",
        state: SHOW_IG,
        type: 1,
        ctaText: null,
        confirmationRequest: null,
      },
      "lang-ingame-banner": {
        name: L("局内无法切换游戏语言，请返回主菜单更改（或使用顶部工作台语言下拉框实时切换）。", "Language cannot be changed while in-game (use Workbench topbar selector to live-switch)."),
        description: "",
        state: SHOW_IG,
        type: 1,
        ctaText: null,
        confirmationRequest: null,
      },
      "storage-ingame-banner": {
        name: L("局内无法删除世界存档或修改文件存储位置。", "Cannot delete worlds or change storage location while in-game."),
        description: "",
        state: SHOW_IG,
        type: 1,
        ctaText: null,
        confirmationRequest: null,
      },
    };

    // Populate official $pe Keyboard Keybind rows (keyboardAndMouse.inputGroup.standard)
    const kbBindings = [
      ["kb-attack", L("攻击/破坏", "Attack / Destroy"), "Button 1"],
      ["kb-pick", L("选取方块", "Pick Block"), "Button 3"],
      ["kb-use", L("使用物品/放置方块", "Use Item / Place Block"), "Button 2"],
      ["kb-forward", L("向前移动", "Walk Forward"), "W"],
      ["kb-left", L("向左扫射", "Strafe Left"), "A"],
      ["kb-back", L("向后移动", "Walk Back"), "S"],
      ["kb-right", L("向右扫射", "Strafe Right"), "D"],
      ["kb-jump", L("跳跃/向上飞", "Jump / Fly Up"), "Space"],
      ["kb-sneak", L("潜行/向下飞", "Sneak / Fly Down"), "Shift"],
      ["kb-sprint", L("疾跑", "Sprint"), "Control"],
      ["kb-inventory", L("物品栏", "Inventory"), "E"],
      ["kb-drop", L("丢弃物品", "Drop Item"), "Q"],
      ["kb-chat", L("打开聊天", "Open Chat"), "T"],
      ["kb-perspective", L("切换视角", "Toggle Perspective"), "F5"],
    ];
    const keybindDefaults = {};
    kbBindings.forEach(([id, label, keyStr]) => {
      groups["keyboardAndMouse.inputGroup.standard"].settings.push({ id: id, type: 6 });
      groupInfo[id] = { name: label, description: "", state: 0 };
      groups[id] = {
        settings: [
          { id: id + ".bind", type: 4 },
          { id: id + ".reset", type: 4 },
          { id: id + ".captureState", type: 1 },
        ],
      };
      keybindDefaults[id + ".bind"] = keyStr;
      actions[id + ".bind"] = { name: label, description: "", state: 0, actionLabel: keyStr, actionType: 1, confirmationRequest: null, asyncProgressInformation: null };
      actions[id + ".reset"] = { name: L("重置", "Reset"), description: "", state: 2, actionLabel: L("重置", "Reset"), actionType: 1, confirmationRequest: null, asyncProgressInformation: null };
      booleans[id + ".captureState"] = { name: "", description: "", state: 0, value: false, confirmationRequests: [] };
    });

    // Populate official $pe Controller Glyph Keybind rows (controller.inputGroup -> Cpe glyphs!)
    const ctrlBindings = [
      ["gp-attack", L("攻击/开采", "Attack / Mine"), "right_trigger", "RT"],
      ["gp-use", L("使用物品/放置", "Use Item / Place"), "left_trigger", "LT"],
      ["gp-jump", L("跳跃", "Jump"), "face_button_down", "A"],
      ["gp-sneak", L("潜行", "Sneak"), "face_button_right", "B"],
      ["gp-inventory", L("物品栏", "Inventory"), "face_button_up", "Y"],
      ["gp-craft", L("合成", "Crafting"), "face_button_left", "X"],
      ["gp-next", L("切换下一格物品", "Cycle Item Right"), "bumper_right", "RB"],
      ["gp-prev", L("切换上一格物品", "Cycle Item Left"), "bumper_left", "LB"],
      ["gp-drop", L("丢弃物品", "Drop Item"), "dpad_down", "D-Pad Down"],
      ["gp-chat", L("打开聊天", "Open Chat"), "dpad_right", "D-Pad Right"],
      ["gp-perspective", L("切换视角", "Toggle Perspective"), "dpad_up", "D-Pad Up"],
      ["gp-pause", L("暂停游戏", "Pause"), "start_button", "Menu"],
    ];
    ctrlBindings.forEach(([id, label, btnKey, desc]) => {
      groups["controller.inputGroup"].settings.push({ id: id, type: 6 });
      groupInfo[id] = { name: label, description: "", state: 0 };
      groups[id] = {
        settings: [
          { id: id + ".bind", type: 4 },
          { id: id + ".reset", type: 4 },
          { id: id + ".captureState", type: 1 },
        ],
      };
      keybindDefaults[id + ".bind"] = btnKey;
      actions[id + ".bind"] = { name: label, description: desc, state: 0, actionLabel: btnKey, actionType: 1, confirmationRequest: null, asyncProgressInformation: null };
      actions[id + ".reset"] = { name: L("重置", "Reset"), description: "", state: 2, actionLabel: L("重置", "Reset"), actionType: 1, confirmationRequest: null, asyncProgressInformation: null };
      booleans[id + ".captureState"] = { name: "", description: "", state: 0, value: false, confirmationRequests: [] };
    });

    return { groupInfo, groups, booleans, numbers, options, strings, actions, texts, banners, keybindDefaults };
  }

  function buildDduiStore(isZh) {
    const L = (zh, en) => (isZh ? zh : en);
    const base = "minecraft.custom_form_data_0";
    const layoutItems = [
      {
        visible: true,
        header_visible: true,
        text: L("服务器快捷配置表单 (DDUI)", "Server Quick Config Form (DDUI)"),
        style_id: "default",
      },
      {
        visible: true,
        spacer_visible: true,
        style_id: "default",
      },
      {
        visible: true,
        label_visible: true,
        text: L("此界面由官方 minecraft:custom_form 数据驱动 JSON 实时渲染。", "Rendered live from official Bedrock 1.26.71 minecraft:custom_form JSON."),
        style_id: "default",
      },
      {
        visible: true,
        divider_visible: true,
        style_id: "default",
      },
      {
        visible: true,
        textfield_visible: true,
        disabled: false,
        label: L("领地名称", "Region Name"),
        text: L("翡翠山谷主城", "Emerald Valley Citadel"),
        description: L("用于地图标记与进入提示", "Shown on map markers and entry banners"),
        tooltip: "",
        style_id: "default",
      },
      {
        visible: true,
        toggle_visible: true,
        disabled: false,
        label: L("允许访客开启箱子", "Allow Visitor Chest Access"),
        toggled: true,
        description: L("开启后非成员玩家也可打开公共容器", "Allows non-members to open public chests"),
        tooltip: "",
        style_id: "default",
      },
      {
        visible: true,
        slider_visible: true,
        disabled: false,
        label: L("保护半径 (格)", "Protection Radius (Blocks)"),
        value: 64,
        minValue: 16,
        maxValue: 256,
        step: 8,
        fixedFormatDigits: 0,
        description: L("拖动滑块调整领地保护范围", "Drag to adjust protection radius"),
        tooltip: "",
        style_id: "default",
      },
      {
        visible: true,
        dropdown_visible: true,
        disabled: false,
        label: L("天气锁定", "Weather Lock"),
        value: 0,
        description: L("设定当前领地默认天气", "Choose default weather inside region"),
        tooltip: "",
        style_id: "default",
        items: [
          { label: L("晴朗", "Clear"), value: 0 },
          { label: L("细雨", "Rain"), value: 1 },
          { label: L("雷暴", "Thunderstorm"), value: 2 },
        ],
      },
      {
        visible: true,
        button_visible: true,
        disabled: false,
        label: L("保存并应用设置", "Save & Apply Settings"),
        tooltip: L("立即同步到服务器", "Sync immediately to server"),
        image_src: "",
        image_pack_id: "",
        style_id: "default",
      },
    ];

    const strings = {};
    const bools = {};
    const numbers = {};
    const objects = {};
    const objectArrays = {};

    strings[base + ".title"] = L("自定义表单演示", "Custom Form Demo");
    strings[base + ".style_id"] = "minecraft:default";
    bools[base + ".top_close_button_visible"] = true;
    bools[base + ".closeButton.visible"] = true;
    strings[base + ".closeButton.label"] = L("关闭", "Close");
    numbers[base + ".layout.length"] = layoutItems.length;

    const visFlags = [
      "button_visible",
      "divider_visible",
      "dropdown_visible",
      "slider_visible",
      "toggle_visible",
      "textfield_visible",
      "spacer_visible",
      "header_visible",
      "label_visible",
      "image_visible",
      "row_visible",
    ];

    layoutItems.forEach((item, idx) => {
      const p = base + ".layout[" + idx + "]";
      bools[p + ".visible"] = item.visible !== false;
      bools[p + ".disabled"] = !!item.disabled;
      visFlags.forEach((flag) => {
        bools[p + "." + flag] = !!item[flag];
      });
      strings[p + ".style_id"] = item.style_id || "default";
      if (item.text !== undefined) strings[p + ".text"] = item.text;
      if (item.label !== undefined) strings[p + ".label"] = item.label;
      if (item.description !== undefined) strings[p + ".description"] = item.description;
      if (item.tooltip !== undefined) strings[p + ".tooltip"] = item.tooltip;
      if (item.image_src !== undefined) strings[p + ".image_src"] = item.image_src;
      if (item.image_pack_id !== undefined) strings[p + ".image_pack_id"] = item.image_pack_id;
      if (item.toggled !== undefined) bools[p + ".toggled"] = item.toggled;
      if (item.value !== undefined) numbers[p + ".value"] = item.value;
      if (item.minValue !== undefined) numbers[p + ".minValue"] = item.minValue;
      if (item.maxValue !== undefined) numbers[p + ".maxValue"] = item.maxValue;
      if (item.step !== undefined) numbers[p + ".step"] = item.step;
      if (item.fixedFormatDigits !== undefined) numbers[p + ".fixedFormatDigits"] = item.fixedFormatDigits;
      if (item.items !== undefined) objectArrays[p + ".items"] = item.items;
    });

    return { strings, bools, numbers, objects, objectArrays };
  }

  function buildEditorUXEvents(isZh) {
    const L = (zh, en) => (isZh ? zh : en);
    // EC enum: UpdatePropertyPane=1, UpdateMenu=3, UpdateStatusBarItem=5, UpdateModalToolOption=7, UpdatePropertyItem=13
    return [
      // Top Menu Bar root items (label + sortIndex; requires >=1 submenu child to display in editor-project)
      { type: 3, id: "editor:menu:file", label: L("文件", "File"), enabled: true, visible: true, sortIndex: 0 },
      { type: 3, id: "editor:menu:file:save", parentId: "editor:menu:file", label: L("保存并退出", "Save & Exit"), enabled: true, visible: true, sortIndex: 0 },
      { type: 3, id: "editor:menu:file:export", parentId: "editor:menu:file", label: L("导出世界", "Export World"), enabled: true, visible: true, sortIndex: 1 },
      { type: 3, id: "editor:menu:edit", label: L("编辑", "Edit"), enabled: true, visible: true, sortIndex: 1 },
      { type: 3, id: "editor:menu:edit:undo", parentId: "editor:menu:edit", label: L("撤销", "Undo"), enabled: true, visible: true, sortIndex: 0 },
      { type: 3, id: "editor:menu:edit:redo", parentId: "editor:menu:edit", label: L("重做", "Redo"), enabled: true, visible: true, sortIndex: 1 },
      { type: 3, id: "editor:menu:view", label: L("视图", "View"), enabled: true, visible: true, sortIndex: 2 },
      { type: 3, id: "editor:menu:view:log", parentId: "editor:menu:view", label: L("日志面板", "Log Panel"), enabled: true, visible: true, sortIndex: 0 },
      { type: 3, id: "editor:menu:world", label: L("世界", "World"), enabled: true, visible: true, sortIndex: 3 },
      { type: 3, id: "editor:menu:world:settings", parentId: "editor:menu:world", label: L("世界设置", "World Settings"), enabled: true, visible: true, sortIndex: 0 },
      { type: 3, id: "editor:menu:help", label: L("帮助", "Help"), enabled: true, visible: true, sortIndex: 4 },
      { type: 3, id: "editor:menu:help:docs", parentId: "editor:menu:help", label: L("编辑器文档", "Documentation"), enabled: true, visible: true, sortIndex: 0 },
      // Modal Tool Rail options (built-in DI icon keys avoid pack:// CORS)
      {
        type: 7, // UpdateModalToolOption
        id: "editor:modalTool:selection",
        title: L("选区工具", "Selection Tool"),
        tooltip: { description: L("创建和调整方块选区 (Ctrl+S)", "Create and resize block selection (Ctrl+S)") },
        icon: "objectSelectIcon",
        toolGroupId: "group:core",
        paneId: "editor:pane:settings",
        enabled: true,
        visible: true,
        selected: true,
        order: 0,
      },
      {
        type: 7,
        id: "editor:modalTool:brushPainter",
        title: L("画笔绘制", "Brush Painter"),
        tooltip: { description: L("使用笔刷绘制地形与方块 (Ctrl+B)", "Paint terrain and blocks with brush (Ctrl+B)") },
        icon: "brushIcon",
        toolGroupId: "group:core",
        paneId: "editor:pane:settings",
        enabled: true,
        visible: true,
        selected: false,
        order: 1,
      },
      {
        type: 7,
        id: "editor:modalTool:pastePreview",
        title: L("结构粘贴", "Paste Preview"),
        tooltip: { description: L("预览并放置剪贴板结构", "Preview and place clipboard structures") },
        icon: "pasteIcon",
        toolGroupId: "group:core",
        paneId: "editor:pane:settings",
        enabled: true,
        visible: true,
        selected: false,
        order: 2,
      },
      // Bottom Status Bar items (barAlignment: 0=Left, 1=Right; size in rem)
      {
        type: 5, // UpdateStatusBarItem
        id: "editor:status:coords",
        barAlignment: 0,
        size: 16,
        text: "XYZ: 128, 72, -64",
        visible: true,
      },
      {
        type: 5,
        id: "editor:status:mode",
        barAlignment: 1,
        size: 18,
        text: L("工具模式 · 60 FPS", "Tool Mode · 60 FPS"),
        visible: true,
      },
      // Left/Right Inspector Property Pane
      {
        type: 1, // UpdatePropertyPane
        id: "editor:pane:settings",
        paneType: 1, // Root
        boundToolId: "editor:modalTool:selection",
        title: L("选区属性", "Selection Properties"),
        visible: true,
        collapsed: false,
        infoTooltip: null,
        items: [],
        order: 0,
      },
    ];
  }

  // Verified 347-schema additive fallback registry extracted from Bedrock 1.26.71 bundles
  // (133 modern queries, 125 legacy facets, 53 command groups, 36 SolidJS models)
  const COMMAND_GROUP_METHODS = {
    "ClientUpdatesCommandGroup": ["launchStoreForClientUpdates"],
    "coreApplicationCommandGroup": ["exit","notifyStartupScreenReady"],
    "coreCommandStateCommandGroup": ["acknowledge"],
    "coreHapticsCommandGroup": ["vibrate"],
    "coreOptionsCommandGroup": ["resetOption","setBoolOption","setFloatOption","setIntOption","setStringOption"],
    "corePaperDollCommandGroup": ["setScreenBounds"],
    "coreScreenReaderCommandGroup": ["clear","read"],
    "coreTranslateCommandGroup": ["formatDate","getHowLongAgoAsString","translate"],
    "dynamicComponentTelemetryCommandGroup": ["recordDynamicComponentClosed","recordDynamicComponentOpened","recordDynamicElementHoveredOrFocused","recordDynamicElementInView","recordDynamicElementOutOfView","recordDynamicElementPressed","recordScrollDepth"],
    "editorContentBadgeCommandGroup": ["clearAllBadges","clearBadge","restoreAllBadges","setSuppressNewBadges"],
    "editorTelemetryCommandGroup": ["fireScriptAction"],
    "newPlayerPathLandingTelemetryCommandGroup": ["recordGetStartedPressed","recordMoreOptionsPressed"],
    "personaCommands": ["equipDefaultSkin"],
    "playerProfileCommandGroup": ["refetch"],
    "realmsServerSettingsCommandGroup": ["fetchRealmsServerSettings","setRealmsServerMaxPlayerCount","setRealmsServerMode","setRealmsServerRenderDist","setRealmsServerSimDist"],
    "soundCommandGroup": ["fadeOut","isPlaying","play"],
    "staticComponentTelemetryCommandGroup": ["recordStaticElementHoveredOrFocused","recordStaticElementPressed"],
    "thirdPartyServerCommandGroup": ["forceRefresh"],
    "vanillaAdminLogCommandGroup": ["fetchAdminLogs"],
    "vanillaCloudSyncFlowCommandGroup": ["acknowledge","cancel"],
    "vanillaConfirmRedeemCommand": ["confirmRedeem"],
    "vanillaCoreDduiContentLogCommandGroup": ["log"],
    "vanillaDduiDataStoreSetCommandGroup": ["dataStoreButtonPress","dataStoreCloseButtonPress","setDataStoreBool","setDataStoreNumber","setDataStoreString"],
    "vanillaExtraLargeUICommandGroup": ["setExtraLargeUIEnabled"],
    "vanillaGameInviteCommandGroup": ["acceptInvite","ignoreInvite","invitePlatformPlayers","inviteXboxPlayers"],
    "vanillaGameplayContainerAPICommands": ["closeContainer","handleBackgroundMouseRelease","handleBackgroundTouchTap","handleBundleGamepadRightStick","handleBundleSlotTouchTap","handleCustomSplitGamepadPress","handleFocusedSlotChanged","handleFocusedSlotNone","handleGamepadRelease","handlePanelMouseRelease","handleSlotGamepadDrag","handleSlotGamepadLongPress","handleSlotGamepadPress","handleSlotMouseDrag","handleSlotMousePress","handleSlotMouseRelease","handleSlotTouchDrag","handleSlotTouchLongPressMove","handleSlotTouchLongPressStart","handleSlotTouchRelease","handleTouchEnd","performAutoTrade","pullInIngredientsForSelectedTrade","selectLoomPattern","selectTrade","setPreviewItemName","setRecipeBookFiltering","setRecipeBookSearchString","setRecipeBookTab","setRecipeBookViewport","setRecipeBookVisibility"],
    "vanillaGameplayLeaveGameCommandGroup": ["leaveGame","leaveGameThenJoinFriendsWorld"],
    "vanillaGameplayLocalPlayerRespawnCommand": ["respawn"],
    "vanillaGameplayLocalPlayerWakeUpCommand": ["wakeUp"],
    "vanillaMatchmakingCommandGroup": ["exitQueue"],
    "vanillaMenusExternalServerFormCommandGroup": ["setPendingServer"],
    "vanillaMenusMarketplaceSearchTextCommandGroup": ["cancelSearch","clearSearchText","submitSearchText"],
    "vanillaMenusRealmsPurchaseCommandGroup": ["prepareAppStoreForPurchases","purchase","reconcile","reset"],
    "vanillaRealmsDeleteCommandGroup": ["deleteRealm"],
    "vanillaRealmsInviteCommandGroup": ["fetchInvitedPlayers"],
    "vanillaRealmsMembersCommandGroup": ["addRealmMembers"],
    "vanillaRealmsPlayerListCommandGroup": ["blockPlayer","fetchBlockedPlayers","fetchMembersList","fetchOnlinePlayerProfiles","removeAllRealmMembers","removePlayer","resetBlocklistState","resetManageState","resetState","setDefaultPermissionLevel","unblockPlayer"],
    "vanillaRealmsRolesAndPermissionsCommandGroup": ["initRealmsPlayerRoleAndPermission","initRolesAndActions","refreshUserRolesAndActions","resetState","savePlayerPermission","savePlayerRole","setPlayerPermission","setPlayerRole"],
    "vanillaRealmsSavesCommandGroup": ["cancelBackupDownload","deleteBackup","downloadBackup","downloadRealmsBackup","fetchActiveWorldSize","fetchBackupList","renameBackup","resetDownload","restoreBackup","saveAutoBackup","saveBackup"],
    "vanillaRealmsWorldUploadCommandGroup": ["cancelUpload","uploadWorldToRealm"],
    "vanillaStorageManagerCommandGroup": ["convertWorld","deleteSelectedItems","refreshPacks","setAllSelected","setSelected"],
    "vanillaTtsCommandGroup": ["setTtsEnabled"],
    "vanillaUpdateInventoryCommand": ["updateInventory"],
    "vanillaWorldCloudSyncCommandGroup": ["setCloudSaved","setLocalOnly"],
    "vanillaWorldStorageCommandGroup": ["deleteWorld"],
    "vanilla_animatedButtonCommandGroup": ["reportRendered"],
    "vanilla_friendsListCommandGroup": ["userControlledUpdateGameList"],
    "vanilla_giftingFriendsSystemCommandGroup": ["clearGiftRecipientError","exitGiftFlow","purchaseWithCash","purchaseWithVirtualCurrency","returnToGiftRecipientSelection","selectGiftRecipient"],
    "vanilla_inboxCommandGroup": ["refreshInbox","reportClick","reportSubmit"],
    "vanilla_layoutCommandGroup": ["retryLayout"],
    "vanilla_partyChatCommandGroup": ["sendComposedMessage","setComposedMessage","setIsOpen"],
    "vanilla_receivedGiftCommandGroup": ["acceptGift","declineGift"],
    "vanilla_socialSystemCommandGroup": ["reportIsDrawerVisible","setPollingForReceivedRequests"],
    "vanilla_menus_account": ["signIn","signOut","cancelQrSignIn","openAccountManagement"],
    "vanilla_menus_invoke_action_settings": ["invokeAction"],
    "vanilla_menus_update_settings": ["updateBoolean","updateNumber","updateOption","updateString","resetToDefaults"],
    "vanilla_menus_xal_environment": ["setTargetSandbox","applySandbox"],
  };

  const VERIFIED_347_SCHEMA_DEFAULTS = {
    modern_query: {
      "core.animation": {"p":{"screenAnimationEnabled":false},"m":[]},
      "core.commandState": {"p":{"state":0},"m":[]},
      "core.device.display": {"p":{"displayWidth":0,"guiScaleBase":"","displayHeight":0,"guiScaleModifier":"","pixelsPerMillimeter":"","guiAccessibilityScaling":""},"m":[]},
      "core.device.network": {"p":{"isOnline":true,"isLANAllowed":false,"isAdHocModeActive":false,"showCellularDataFee":false,"onlyCellularAvailable":"","defaultNetworkMaxPlayers":[],"supportsManualAddedServers":""},"m":[]},
      "core.device.platform": {"p":{"type":""},"m":[]},
      "core.device.storage": {"p":{"storageSize":0,"storageUsed":0,"isStorageLow":false,"isStorageFull":false,"supportsSizeQuery":0,"storageAvailableSize":0,"isUsingAppDataStorage":false,"isUsingExternalStorage":false,"marketplaceStorageSize":0,"marketplaceStorageUsed":0,"isMarketplaceStorageLow":false,"isMarketplaceStorageFull":false,"isUsingMarketplaceStorage":false,"marketplaceStorageAvailableSize":0},"m":[]},
      "core.editorFeatureFlag": {"p":{"enabled":true,"available":""},"m":[]},
      "core.input": {"p":{"keyboardType":0,"swapABButtons":"","swapXYButtons":"","lastInputMethod":"","focusInputMethod":"","pointerInputMethod":"","enableControllerHints":false,"supportedInputMethods":"","interactionModelLocked":""},"m":[]},
      "core.isPaperDollSkinReady": {"p":{"isReady":true,"areAnimationsReady":0},"m":[]},
      "core.locale": {"p":{},"m":[]},
      "core.option.bool": {"p":{"value":""},"m":[]},
      "core.option.float": {"p":{},"m":[]},
      "core.option.int": {"p":{"value":0},"m":[]},
      "core.safeZone": {"p":{"safeAreaX":0,"safeAreaY":0,"screenPositionX":0,"screenPositionY":0},"m":[]},
      "core.screenReader": {"p":{"isIdle":false,"isUITextToSpeechEnabled":false,"isChatTextToSpeechEnabled":false},"m":[]},
      "editor.annotations.eraseSelectionQuery": {"p":{"x":0,"y":0,"width":0,"height":0,"visible":false},"m":[]},
      "editor.contentBadge.settingsQuery": {"p":{"suppressBadges":false},"m":[]},
      "editor.contentBadge.visibleBadgesQuery": {"p":{"visibleBadges":[]},"m":[]},
      "editor.minimap.markersQuery": {"p":{"markers":[]},"m":[]},
      "editor.projectInfo.playerQuery": {"p":{"position":{"x":0,"y":0,"z":0},"cursorPos":{"x":0,"y":0,"z":0},"cursorDeltaPos":{"x":0,"y":0,"z":0},"cursorTargetBiome":"","cursorTargetBlock":""},"m":[]},
      "editor.projectInfo.systemQuery": {"p":{"fps":"","gpuTime":"","frameTime":0,"memoryFree":"","memoryUsed":"","serverTime":0},"m":[]},
      "editor.sessionStateQuery": {"p":{"isStarted":true},"m":[]},
      "parties.partyEligibilityQuery": {"p":{"outcome":3,"failureCode":null,"ineligibleXuids":[]},"m":[]},
      "realmsServerSettingsQuery": {"p":{"tier":0,"qrLink":"","playerCount":{"max":0,"min":0,"current":""},"simDistance":{"max":0,"min":0,"current":""},"renderDistance":{"max":0,"min":0,"current":""},"realmsServerMode":0,"fetchingRealmsServerSettingsState":0},"m":[]},
      "vanilla.CoreDataDrivenUIDefinitionQuery": {"p":{"sourcePackId":""},"m":[]},
      "vanilla.CoreDataDrivenUIStyleVersionQuery": {"p":{},"m":[]},
      "vanilla.currentParty.dataQuery": {"p":{"partyId":"","privacy":0,"isInParty":false,"restrictInvitesToLeader":false},"m":[]},
      "vanilla.currentParty.destinationQuery": {"p":{"destinationName":"","shouldShowJoinDestination":false},"m":[]},
      "vanilla.currentParty.membersQuery": {"p":{"members":[],"leaderXuid":"","maxMemberCount":0,"pendingInvitees":[]},"m":[]},
      "vanilla.ddui.screenId": {"p":{"screenId":""},"m":[]},
      "vanilla.giftingFriends.membersQuery": {"p":{"members":[]},"m":[]},
      "vanilla.giftingFriends.purchaseConfirmationQuery": {"p":{"gamerTag":"","cashPrice":"","gamerIcon":false,"isPersona":false,"offerTitle":"","minecoinPrice":"","offerImagePath":"","currencyDisclaimer":"","purchaseInProgress":0},"m":[]},
      "vanilla.giftingFriends.recipientErrorQuery": {"p":{"message":"","errorState":0},"m":[]},
      "vanilla.matchmaking": {"p":{"isQueued":false,"queueTitle":"","elapsedSeconds":""},"m":[]},
      "vanilla.menus.accessibilityScreen": {"p":{"isCurrentLanguageSupported":0},"m":[]},
      "vanilla.menus.account": {"p":{"qrCode":"","platformConnectionState":3},"m":[]},
      "vanilla.menus.activeSubscriptionQuery": {"p":{"storeId":"","hasActiveSubscription":true,"localizedMarketplaceDisplayString":""},"m":[]},
      "vanilla.menus.animatedButton": {"p":{"resource":{"focusedBackgroundUrl":"","focusedForegroundUrl":"","unfocusedBackgroundUrl":"","unfocusedForegroundUrl":""},"available":true},"m":[]},
      "vanilla.menus.buildInfoQuery": {"p":{"treatments":[],"canCopyToClipboard":false},"m":[]},
      "vanilla.menus.clientUpdatesSupportQuery": {"p":{"isLaunchStoreForClientUpdatesSupported":false},"m":[]},
      "vanilla.menus.cloudSyncFlow": {"p":{"status":3,"isBlocking":false,"showCancelButton":false},"m":[]},
      "vanilla.menus.entitlementServicesQuery": {"p":{"hasAvailableRealmsTrial":0,"nextAvailableRealmsCoreOffer":"","nextAvailableRealmsPlusOffer":"","hasAvailableMarketplacePassTrial":false},"m":[]},
      "vanilla.menus.externalServerForm": {"p":{"name":"","port":"","address":""},"m":[]},
      "vanilla.menus.extraLargeUI": {"p":{"enabled":true},"m":[]},
      "vanilla.menus.fabQuery": {"p":{"fab":{"news":[],"type":"","motds":[],"title":{"value":""},"banner":{"url":""},"logoImage":"","activities":[],"creatorName":"","description":{"value":""},"creatorImage":"","backgroundImage":""},"fetchStatus":0},"m":[]},
      "vanilla.menus.imageBackgroundColorQuery": {"p":{"color":""},"m":[]},
      "vanilla.menus.imageQuery": {"p":{"localPath":"","fetchStatus":0},"m":[]},
      "vanilla.menus.layoutQuery": {"p":{"fabIds":[],"fetchStatus":0},"m":[]},
      "vanilla.menus.licenseQuery": {"p":{"fontLicense":""},"m":[]},
      "vanilla.menus.localWorldListQuery": {"p":{"worlds":[],"otherStorageTypeHasWorlds":[]},"m":[]},
      "vanilla.menus.localWorldQuery": {"p":{"id":"","name":"","gameMode":"","lastSaved":0,"daysPlayed":0,"isHardcore":false,"playerHasDied":"","cloudSyncState":0,"isExperimental":false,"previewImgPath":"","showDaysPlayed":false,"allContentOwned":"","requiresCloudSync":"","isMultiplayerEnabled":false},"m":[]},
      "vanilla.menus.mainMenuGate": {"p":{"isOpen":true},"m":[]},
      "vanilla.menus.mainMenuScreenQuery": {"p":{"isRealmsLoading":false,"showRealmsPromo":false,"isMarketplaceDisabled":false,"isMarketplaceUnavailable":false},"m":[]},
      "vanilla.menus.marketplaceOfferInstallStateQuery": {"p":{"isInstalled":false},"m":[]},
      "vanilla.menus.offerPriceQuery": {"p":{"displayPrice":"","priceDisclaimer":"","automaticRenewalNotice":""},"m":[]},
      "vanilla.menus.oldWorldsQuery": {"p":{"contentItems":[],"numberOfSelectedItems":0},"m":[]},
      "vanilla.menus.playerCountsQuery": {"p":{"playerCounts":[]},"m":[]},
      "vanilla.menus.preStartFlow": {"p":{"isPrimaryUserReady":true,"shouldShowBrandMoment":false,"shouldShowAutoSaveWarning":false,"shouldShowSafeAreaWarning":false,"shouldShowNewPlayerPathLanding":false,"shouldShowPlatformSignInScreen":false,"shouldShowXblFirstLaunchScreen":false,"shouldShowAccessibilitySettings":false},"m":[]},
      "vanilla.menus.prepareRedeemQuery": {"p":{"error":null,"products":[],"fetchStatus":0},"m":[]},
      "vanilla.menus.realms.adminLogQuery": {"p":{"logs":""},"m":[]},
      "vanilla.menus.realms.realmsAvailableEntitlementQuery": {"p":{"nextUnusedRealmsEntitlement":"","hasAvailableRealmsProEntitlement":false,"hasAvailableRealmsCoreEntitlement":false,"hasAvailableRealmsPlusEntitlement":false},"m":[]},
      "vanilla.menus.realms.realmsBackupDownloadQuery": {"p":{"state":0,"progress":0,"downloadState":0,"downloadProgress":0,"downloadFailureReason":null},"m":[]},
      "vanilla.menus.realms.realmsSavesQuery": {"p":{"manualBackups":[],"automaticBackups":[],"storageBytesUsed":0,"storageBytesTotal":0,"activeWorldSizeBytes":0},"m":[]},
      "vanilla.menus.realmsPurchase.realmsPurchaseQuery": {"p":{"state":0,"failureReason":0,"purchaseDisabledDueToStoreVersion":""},"m":[]},
      "vanilla.menus.redeemResultQuery": {"p":{"redeemedItems":[],"localizedMessage":null},"m":[]},
      "vanilla.menus.settingsActionQuery": {"p":{"name":"","state":0,"actionType":0,"actionLabel":"","description":"","confirmationRequest":"","asyncProgressInformation":""},"m":[]},
      "vanilla.menus.settingsBannerQuery": {"p":{"name":"","type":0,"state":0,"ctaText":"","description":"","confirmationRequest":""},"m":[]},
      "vanilla.menus.settingsBooleanQuery": {"p":{"name":"","state":0,"value":false,"description":"","confirmationRequests":[]},"m":[]},
      "vanilla.menus.settingsGroupInfoQuery": {"p":{"name":"","state":0,"description":""},"m":[]},
      "vanilla.menus.settingsGroupQuery": {"p":{"settings":[]},"m":[]},
      "vanilla.menus.settingsNumberQuery": {"p":{"max":0,"min":0,"name":"","step":0,"state":0,"value":"","valueText":"","description":""},"m":[]},
      "vanilla.menus.settingsOptionQuery": {"p":{"name":"","state":0,"value":"","options":[],"description":"","extraInformation":"","confirmationRequests":[]},"m":[]},
      "vanilla.menus.settingsStringQuery": {"p":{"name":"","state":0,"value":"","isValid":true,"maxLength":"","description":"","placeholder":"","fallbackValue":""},"m":[]},
      "vanilla.menus.settingsTextQuery": {"p":{"name":"","state":0,"description":""},"m":[]},
      "vanilla.menus.settingsUiDebugQuery": {"p":{"isUiDebugModeEnabled":false},"m":[]},
      "vanilla.menus.splashText": {"p":{"splashText":""},"m":[]},
      "vanilla.menus.storageContentDependencyQuery": {"p":{"affectedWorlds":[]},"m":[]},
      "vanilla.menus.storageContentQuery": {"p":{"contentItems":[],"numberOfSelectedItems":0},"m":[]},
      "vanilla.menus.worldStorageInfoQuery": {"p":{"name":0,"size":0,"worldId":{},"gameType":"","imagePath":"","lastSaveDate":0,"cloudSyncState":0,"storageLocations":[]},"m":[]},
      "vanilla.menus.xalEnvironment": {"p":{"targetSandbox":0,"currentSandbox":0,"isRetailSandbox":false},"m":[]},
      "vanilla.menus.xblPlayerProfile": {"p":{"name":"","gamerscore":0,"xboxAvatarUrl":""},"m":[]},
      "vanilla.menus.xboxLiveUserQuery": {"p":{"gamertag":""},"m":[]},
      "vanilla.partyChat.composedMessageQuery": {"p":{"composedMessage":""},"m":[]},
      "vanilla.partyChat.enabledQuery": {"p":{"isEnabled":true},"m":[]},
      "vanilla.partyChat.firstMessageOrderQuery": {"p":{"firstOrder":0},"m":[]},
      "vanilla.partyChat.lastMessageOrderQuery": {"p":{"lastOrder":0},"m":[]},
      "vanilla.partyChat.memberQuery": {"p":{"gamerTag":null,"gamerIcon":""},"m":[]},
      "vanilla.partyChat.messageByOrderQuery": {"p":{"ChatMessageObject":{"type":0,"message":"","senderXuid":null}},"m":[]},
      "vanilla.partyChat.messagesFromRangeQuery": {"p":{"messages":[]},"m":[]},
      "vanilla.partyChat.totalMessagesQuery": {"p":{"totalMessages":[]},"m":[]},
      "vanilla.partyChat.unreadMessagesQuery": {"p":{"hasUnreadMessages":false},"m":[]},
      "vanilla.playerFriendList": {"p":{"isLoading":false,"playerList":[]},"m":[]},
      "vanilla.playerReportOptions.query": {"p":{"status":1,"reportAreaOptions":[],"reportReasonOptionsByArea":[]},"m":[]},
      "vanilla.realms.currentRealm": {"p":{"realmID":"","isRealmOwner":false},"m":[]},
      "vanilla.realms.inviteList": {"p":{"inviteStatuses":[]},"m":[]},
      "vanilla.receivedFriendRequests": {"p":{"isLoading":false,"playerList":[]},"m":[]},
      "vanilla.receivedGiftQuery": {"p":{"giftStatus":0},"m":[]},
      "vanilla.recentlyPlayedWithList.query": {"p":{"isLoading":false,"playerList":[],"recentlyPlayedWith":""},"m":[]},
      "vanilla.social.followersList": {"p":{"isLoading":false,"playerList":[]},"m":[]},
      "vanilla.social.friendsList": {"p":{"xblFriends":[],"platformFriends":[],"xblLoadingState":2,"friendsOfFriends":[],"platformLoadingState":2},"m":[]},
      "vanilla.social.friendsOfFriendsList": {"p":{"friendsOfFriends":[]},"m":[]},
      "vanilla.social.invitesQuery": {"p":{"topInvite":{"inviter":{"xuid":""},"partyId":"","xblSessionHandleId":""}},"m":[]},
      "vanilla.social.recommendedFriendsList": {"p":{"isLoading":false,"playerList":[]},"m":[]},
      "vanilla.worldPlayersListQuery": {"p":{"players":[],"isInRealm":false,"localPlayerID":"","playersInMyWorld":[],"isLocalPlayerHosting":false,"enableInviteToPlayButton":false},"m":[]},
      "vanillaGameplayActiveLevelHardcoreModeQuery": {"p":{"isHardcoreMode":0},"m":[]},
      "vanillaGameplayAnvilQuery": {"p":{"costText":"","hasInputItem":false,"costSentiment":"","previewItemName":"","shouldCrossOutIconBeVisible":false},"m":[]},
      "vanillaGameplayBedtimeQuery": {"p":{"isAbleToSleep":false,"chatAvailability":2,"remotePlayersCount":0,"sleepingPlayerCount":0,"canChangeSleepSettings":false,"requiredSleepingPlayerCount":0},"m":[]},
      "vanillaGameplayBundleContentQuery": {"p":{"items":[]},"m":[]},
      "vanillaGameplayBundleTooltipQuery": {"p":{"name":"","items":[],"isFull":false,"isEmpty":false,"colorMode":"","fillLabel":"","fillWidth":0,"isVisible":false,"hiddenAmount":0,"selectedSlot":0},"m":[]},
      "vanillaGameplayContainerColorModeQuery": {"p":{"colorMode":""},"m":[]},
      "vanillaGameplayContainerInputLegendQuery": {"p":{"entries":[]},"m":[]},
      "vanillaGameplayContainerInteractionStateQuery": {"p":{"splitMax":0,"splitAmount":0,"splitIsActive":"","touchSelectionSlot":0,"touchSelectionContainer":""},"m":[]},
      "vanillaGameplayContainerItemQuery": {"p":{"name":"","amount":0,"details":"","bundleID":"","statusMax":0,"bundleColor":"","statusValue":0,"containerItemType":0,"isSelectedRecipeSlot":false},"m":[]},
      "vanillaGameplayContainerNameQuery": {"p":{"name":"","colorMode":""},"m":[]},
      "vanillaGameplayContainerSizeQuery": {"p":{"size":0},"m":[]},
      "vanillaGameplayContainerTooltipQuery": {"p":{"text":""},"m":[]},
      "vanillaGameplayCustomSplitQuery": {"p":{"amount":0,"visible":false,"fillWidth":0},"m":[]},
      "vanillaGameplayImmediateRespawnQuery": {"p":{"immediateRespawn":0},"m":[]},
      "vanillaGameplayIsLocalPlayerAliveQuery": {"p":{"isAlive":false},"m":[]},
      "vanillaGameplayLocalPlayerWeatherLightningQuery": {"p":{"isLightning":0},"m":[]},
      "vanillaGameplayPlayerDeathInfoQuery": {"p":{"deathInfo":{}},"m":[]},
      "vanillaGameplayRecipeBookFilteringQuery": {"p":{"filtering":false},"m":[]},
      "vanillaGameplayRecipeBookQuery": {"p":{"open":false,"tabs":[],"filtering":false,"selectedTab":"","searchString":"","selectedTabLabel":""},"m":[]},
      "vanillaGameplayRecipeBookSearchStringQuery": {"p":{"searchString":""},"m":[]},
      "vanillaGameplayRecipeBookSelectedTabQuery": {"p":{"selectedTab":0,"selectedTabLabel":""},"m":[]},
      "vanillaGameplayRecipeBookTabsQuery": {"p":{"tabs":[]},"m":[]},
      "vanillaGameplaySelectedBundleItemQuery": {"p":{"id":""},"m":[]},
      "vanillaGameplayTradeOfferQuery": {"p":{"buyAItemId":"","buyBItemId":"","sellItemId":"","isOutOfUses":false,"buyAItemName":"","buyBItemName":"","sellItemName":"","buyAItemAmount":0,"buyBItemAmount":0,"sellItemAmount":0,"isSelectedTrade":false,"hasSecondaryBuyItem":false,"playerHasItemsForTrade":false},"m":[]},
      "vanillaGameplayTradeOverviewQuery": {"p":{"tradeTiers":0,"traderName":"","experienceProgress":0,"isExperienceBarVisible":false,"experiencePossibleProgress":0},"m":[]},
      "vanillaGameplayTradeTierQuery": {"p":{"tierName":"","tradeOffers":0,"isTierVisible":true,"isTierUnlocked":0},"m":[]},
      "vanillaRealmsPlayerListQuery": {"p":{"state":0,"players":[],"blockedPlayers":[],"blocklistState":0,"manageMembersState":{"action":0,"status":0},"onlinePlayerProfiles":[]},"m":[]},
      "vanillaRealmsRolesAndPermissionsQuery": {"p":{"state":0,"selectedPlayerRole":0,"selectedPlayerActions":[],"selectedPlayerPermission":0,"currentUserRolesAndActionsForAllRealms":[],"fetchAllRealmsRolesAndActionsForCurrentUserState":0},"m":[]},
      "vanillaRealmsWorldUploadQuery": {"p":{"progress":0,"uploadState":0},"m":[]},
    },
    legacy_facet: {
      "debug.worldTransfer": {"p":{"importWorld":{"state":0,"result":null,"progress":0}},"m":["importWorld.clear","importWorld.run"]},
      "dev.realmsCommitCommandsFacet": {"p":{},"m":["clearSelectError","loadCommitsSlice","loadRealmsConfigInfo","searchCommits","selectCommit","setFilterOption"]},
      "dev.realmsCommitQueriesFacet": {"p":{"commits":[],"commitsStatus":0,"configInfo":null,"selectError":null,"selectedCommitId":"","filterOption":0,"pageLength":0,"totalCommits":0},"m":[]},
      "vanilla.RealmWorldUploaderFacet": {"p":{"uploadWorldToRealmError":null,"uploadWorldToRealmTaskState":0},"m":["clearUploadWorldToRealmTaskState","setPreviewRealmForUpload"]},
      "vanilla.RealmsPDPFacet": {"p":{"isRealmsTrialAvailable":false},"m":[]},
      "vanilla.achievementCategories": {"p":{"releaseCategoryData":{},"standardCategoryData":{}},"m":[]},
      "vanilla.achievements": {"p":{"data":{"achievements":[],"maxGamerScore":0,"maxAchievements":0,"currentGamerScore":0,"achievementsUnlocked":0},"status":1},"m":["setTrackedStatus"]},
      "vanilla.blockInformation": {"p":{"blockDisplayName":{}},"m":[]},
      "vanilla.clipboard": {"p":{"isClipboardCopySupported":false},"m":["copyToClipboard"]},
      "vanilla.connectionErrorInfoFacet": {"p":{},"m":["getConnectionErrorInfo","openLearnMoreLink","tryReconnect"]},
      "vanilla.createNewWorld": {"p":{"worldData":{"general":{"members":[],"gameMode":"","worldName":"","difficulty":0,"isHardcore":false},"advanced":{"worldSeed":""},"multiplayer":{"general":{"isHardcore":false},"multiplayer":{"playerAccess":"","multiplayerGame":"","generalWarningState":0},"multiplayerGame":false,"achievementsDisabled":""},"isUsingTemplate":false},"isEditorWorld":false,"inWorldCreation":false,"isCreatingWorld":false,"consumeResetFlag":false,"createWorldError":null,"createOnRealmsError":null,"isRandomSeedAllowed":false,"achievementsDisabled":"","worldPreviewImagePath":"","applyTemplateTaskState":0,"confirmedPlatformLockedContent":false,"showTouchControlSelectionScreen":false},"m":["applyTemplate","checkIfUserHasChangedSettings","clearErrors","createOnRealms","createWorld","createWorldOnPreviewRealm","selectRealmToCreateOn","unlockTemplateSettings"]},
      "vanilla.createPreviewRealmFacet": {"p":{"createPreviewRealmFromSubscriptionResult":null,"createPreviewRealmFromSubscriptionTaskState":0},"m":["activateNewPreviewRealm","createPreviewRealmFromSubscriptionId","getCreatedPreviewRealmId","reset"]},
      "vanilla.ddui.bool": {"p":{"value":""},"m":[]},
      "vanilla.ddui.object": {"p":{"value":""},"m":[]},
      "vanilla.ddui.objectArray": {"p":{"value":""},"m":[]},
      "vanilla.ddui.string": {"p":{"value":""},"m":[]},
      "vanilla.debugSettings": {"p":{"allBiomes":[],"flatNether":"","spawnBiomeId":"","biomeOverrideId":"","spawnDimensionId":"","defaultSpawnBiome":"","gameVersionOverride":"","isBiomeOverrideActive":false,"enableGameVersionOverride":false},"m":[]},
      "vanilla.developerOptionsFacet": {"p":{"isRealmsPreproductionEnvironment":false},"m":[]},
      "vanilla.editor": {"p":{"editorMode":0,"canShowModeShortcutToast":false},"m":["getCursorBlockName","navigateUri","onViewportFocusAreaResized","openConsole","openPauseMenu","openRealmsHub"]},
      "vanilla.editor.paneCollapseAPI": {"p":{},"m":[]},
      "vanilla.editorBlockPalette": {"p":{"paletteList":[],"activePalette":{"id":"","itemList":[]},"activePaletteSelectedItemIndex":0},"m":["addOrReplaceBlockPalette","removeBlockPalette","setActivePalette","updateBlockPaletteItem"]},
      "vanilla.editorInputBinding": {"p":{"keyBindings":[],"mouseBindings":[],"bindingCategories":""},"m":["get","has","invokeActionCallback","resetKeyBinding","resetModifiedKeyBindings","set","updateKeyBinding"]},
      "vanilla.editorInputState": {"p":{"cursorIconStates":[],"keyBindingStates":[],"isViewportFocused":false},"m":["onViewportMouseButtonDown","onViewportMouseButtonUp","onViewportMouseDelta","onViewportMouseWheel","setCursorReleased","setViewportFocus"]},
      "vanilla.editorLogging": {"p":{"tagList":[],"tagFilter":"","messageList":[],"logLevelFilter":"","acquireNotification":null,"notificationsEnabled":false,"notificationQueueCount":0},"m":["flush"]},
      "vanilla.editorMinimap": {"p":{"minimaps":{},"globalMarkers":[]},"m":["queryMinimapPosition","registerMinimapUI","unregisterMinimapUI"]},
      "vanilla.editorProjectConstants": {"p":{"blockInfoMap":{},"entityIdList":[],"blockNameList":[],"entityInfoMap":{},"isBlockAtlasAvailable":false},"m":[]},
      "vanilla.editorScripting": {"p":{},"m":["attachDebugger","dispatchDataStoreEvent","getMouseRayCastActionPayload","reload","sendLifecycleEvent","sendMessage"]},
      "vanilla.editorSettings": {"p":{"fontZoom":0,"themesMap":{},"isEditorMode":false,"selectedTool":"","currentThemeId":"minecraft:editor:theme:dark"},"m":["getKey","hasKey","setKey","setKeys"]},
      "vanilla.editorStructure": {"p":{"structureList":[],"structureDataMap":[],"hasSelectionForStructureCreation":false,"hasClipboardItemForStructureCreation":false},"m":["copyToClipboard","createStructureFromClipboard","createStructureFromSelection","deleteStructures","duplicateStructure","generateStructureId","queryStructures","updateFromClipboard","updateStructure"]},
      "vanilla.editorTutorial": {"p":{"currentStageId":{},"isTutorialActive":false,"isTutorialStarted":false,"currentStageConditions":[],"isTutorialActivatedOnLaunch":false},"m":["activateTutorial","endTutorial","reportStageCondition","skipToNextStage","skipToNextStageGroup"]},
      "vanilla.externalServerWorldList": {"p":{"addedServerId":"","externalServerWorlds":[]},"m":["addExternalServerWorld","editExternalServerWorld","removeExternalServerWorld"]},
      "vanilla.featuredWorldTemplateList": {"p":{"refreshTaskState":0,"featuredWorldTemplates":[],"seeMoreFeaturedRouteData":{"title":"","pageId":""}},"m":["clearRefreshTaskState","refreshOffers"]},
      "vanilla.flatWorldPresets": {"p":{"presets":{"ClassicFlat":{"layers":[]}}},"m":[]},
      "vanilla.friendsDrawerPlayersInMyWorld": {"p":{},"m":[]},
      "vanilla.friendworldlist": {"p":{"friendWorlds":[]},"m":[]},
      "vanilla.gamertagSearch": {"p":{"isLoading":false,"searchResults":[],"xboxAPICallResult":0,"searchResultsOverride":""},"m":["search"]},
      "vanilla.hidePingAndPlayerCount": {"p":{},"m":[]},
      "vanilla.inGame": {"p":{"state":0,"result":0,"isInGame":false,"isHosting":false,"isInMultiplayerSession":false},"m":["queueSnackbar"]},
      "vanilla.inbox": {"p":{"settings":{"showInvitesBadges":0,"showMessageBadges":false,"showOnlyFriendInvites":false},"categoryData":[],"inboxMessages":[],"realmsSubscriber":false,"messagingServiceFailed":"","marketplacePassSubscriber":""},"m":["acceptInvitation","deleteAllRead","deleteNotification","markAllRead","rejectInvitation","reloadInvites","reportClick","requestMessages","saveSettings","setNotificationRead","settings.toggleInvitesBadges","settings.toggleMessageBadges","settings.toggleOnlyFriendInvites"]},
      "vanilla.joinablePartyList": {"p":{"joinablePartyFriends":[]},"m":[]},
      "vanilla.lanWorldList": {"p":{"lanWorlds":[]},"m":[]},
      "vanilla.levelInfo": {"p":{"worldName":"","isInitialized":true},"m":[]},
      "vanilla.marketplace.discovery.prod": {"p":{},"m":[]},
      "vanilla.marketplacePassWorldTemplateList": {"p":{"refreshTaskState":0,"marketplacePassWorldTemplates":[]},"m":["clearRefreshTaskState","refreshOffers"]},
      "vanilla.marketplaceSuggestions": {"p":{"getMorePacks":{"title":"","pageId":""}},"m":[]},
      "vanilla.networkWorldDetails": {"p":{"networkDetails":{"id":"","name":"","port":0,"type":0,"address":"","capacity":0,"imagePath":"id://world-1","newsTitle":null,"activities":"","pingStatus":0,"description":"","playerCount":0,"newsDescription":"","isSupportedForPartyTravel":true},"hasLoadedDetails":false},"m":["loadNetworkWorldDetails"]},
      "vanilla.networkWorldJoiner": {"p":{"joinRealmResult":null,"joinRealmTaskState":0,"joinRealmFailureData":{},"joinFriendServerState":"","joinFriendServerResult":null,"joinLANServerTaskState":"","joinExternalServerResult":null,"joinThirdPartyServerResult":null,"joinExternalServerTaskState":"","joinThirdPartyServerTaskState":{"networkDetails":{"name":""}}},"m":["abortPendingGameJoin","clearJoinExternalServerTaskState","clearJoinFriendServerTaskState","clearJoinLANServerTaskState","clearJoinRealmTaskState","clearJoinThirdPartyServerTaskState","joinExternalServer","joinFriendServer","joinLanServer","joinRealmThroughWorldTransfer","joinRealmWorld","joinThirdPartyServer","setEditorConnectionJoinIntent"]},
      "vanilla.newPlayerChoices": {"p":{"selectedCharacterId":"","selectableCharacters":[]},"m":["applySelectedCharacterSkin","setIsCreative","setSelectedCharacter"]},
      "vanilla.newPlayerPath.tutorialMode": {"p":{},"m":[]},
      "vanilla.notificationOptions": {"p":{"doNotShowPartyTabFTUE":false,"doNotShowFriendsListFTUE":false,"doNotShowOldWorldsWarning":false,"doNotShowStorageLowWarning":false,"doNotShowMarioMashUpWarning":false,"doNotShowRealmsTabLearnMore":false,"doNotShowEntitlementsWarning":false,"doNotShowHardcoreModeWarning":false,"doNotShowAddonStackingWarning":false,"doNotShowNonPublicServerWarning":false,"doNotShowManageFeedDeleteWarning":"","doNotShowHiddenLocalWorldsWarning":false,"doNotShowNotFollowingPartyWarning":"","doNotShowManageShowcaseClearWarning":"","doNotShowMultiplayerIpSafetyWarning":false,"doNotShowPartiesNotSupportedWarning":false,"doNotShowAlternativeStorageHasWorlds":false,"doNotShowHardcoreModeWarningThisJoin":false,"doNotShowPartyAddMembersToRealmModal":false,"doNotShowUnavailableDependenciesBeta":false,"doNotShowUsingExternalStorageWarning":false,"doNotShowManageShowcaseReplaceWarning":"","doNotShowMultiplayerOnlineSafetyWarning":false,"doNotShowPartyWorldCapacityRealmsWarning":false,"doNotShowPartyPermissionRequiredRealmsWarning":false,"doNotShowHiddenAlternativeStorageWorldsWarning":false},"m":["resetPartyJoinRealmsWarnings"]},
      "vanilla.notifications": {"p":{},"m":["queueSnackbar"]},
      "vanilla.offerRepository": {"p":{"storeId":"","coreSubscriptionPrice":"","coreSubscriptionTerms":"","plusSubscriptionPrice":"","plusSubscriptionTerms":"","coreSubscriptionTermsExtra":"","isFinishedQueryingProducts":false,"isRealmsCoreOfferAvailable":false,"isRealmsPlusOfferAvailable":false,"plusSubscriptionTermsExtra":"","isRealmsTrialOfferAvailable":false,"isFinishedQueryingProductsAndPurchases":false},"m":[]},
      "vanilla.openAndCloseRealmCommandsFacet": {"p":{"status":0},"m":["closeRealm","openRealm"]},
      "vanilla.options": {"p":{"renderDistance":"","useMobileDataOnce":false,"touchControlScheme":0,"defaultRenderDistance":12,"showRenderDistanceWarningModal":false,"showTouchControlSelectionScreen":false,"doNotShowSkinMissingMarioMashUpWarning":"","playVideoInTouchControlSelectionScreen":""},"m":[]},
      "vanilla.ownedWorldTemplateList": {"p":{"ownedTemplateWorldList":[]},"m":[]},
      "vanilla.parties": {"p":{},"m":[]},
      "vanilla.partiesTravelToRealms": {"p":{},"m":["joinRealmWorld"]},
      "vanilla.partyCommands": {"p":{"joinPartyState":{"loading":""},"createPartyState":{"loading":false,"hasError":false},"acceptInviteState":{"loading":""}},"m":["acceptInvite","createParty","createPartyState.clearError","ignoreInvite","joinParty","leaveParty","removeMember","sendInvite","setLeader","setPrivacy","travelToDestination"]},
      "vanilla.playerAchievements": {"p":{"data":{"achievements":[],"maxGamerScore":0,"maxAchievements":0,"currentGamerScore":0,"achievementsUnlocked":0},"status":1},"m":[]},
      "vanilla.playerBanned": {"p":{},"m":["openBannedInfoPage","openXboxLiveBannedInfoPage"]},
      "vanilla.playerPermissions": {"p":{"canKickPlayer":false,"areCheatsEnabled":"","kickCommandState":2,"canEditPermissions":false,"playerIdInvalidFlag":"","playerPermissionList":[],"playerPermissionLevel":0,"selectedPlayerLeftFlag":0,"operatorCommandsRevokedFlag":"","isWorldTemplateOptionsLocked":false,"playerPermissionsMissingFlag":"","selectedPlayerPermissionsChangedFlag":""},"m":["clearErrorFlag","enableCheats","kickPlayer","loadPlayerPermissions","requestSavePermissions","setPlayerPermission","setPlayerPermissionLevel"]},
      "vanilla.playerPrivacy": {"p":{"data":{"viewTargetProfile":true},"loaded":true},"m":[]},
      "vanilla.playerProfile": {"p":{"playerProfiles":[]},"m":["refetchProfile","subscribeToOrRefetchProfile","subscribeToProfile"]},
      "vanilla.playerReport": {"p":{"xuid":"","partyId":"","platformId":"","reportArea":"","screenshot":"","reportReason":"","reportMessage":"","shouldMutePlayer":false,"isPartyChatReport":false,"reportAreaOptions":[],"reportReasonOptions":[],"selectedChatMessages":[],"reportableChatMessages":[],"hasReachedWarningThreshold":false},"m":["decideReportReasonOptions","finishReport","isWorldChatAvailable","startReport"]},
      "vanilla.playerShowcasedGallery": {"p":{"count":0,"screenshots":[],"isLoadingCount":false,"maxScreenshots":[],"isLoadingScreenshots":false,"isLoadingFeaturedScreenshot":false},"m":["loadCount","loadFeaturedScreenshot","loadGallery","loadShowcasedScreenshot"]},
      "vanilla.playerSocialManager": {"p":{},"m":["addFriend","block","favorite","mute","removeFriend","showXboxProfileCard","unblock","unfavorite","unmute"]},
      "vanilla.playerStatistics": {"p":{"data":[],"loaded":true},"m":["load"]},
      "vanilla.playermessagingservice": {"p":{"status":2,"reportDismiss":""},"m":["reportClick"]},
      "vanilla.privacyAndOnlineSafetyFacet": {"p":{"getClubCheckResult":false,"getAllowCapturesResult":false},"m":["checkClubAndMultiplayerPermissions"]},
      "vanilla.profanityFilter": {"p":{},"m":["isProfanityInString"]},
      "vanilla.realmBackupsCommands": {"p":{},"m":["clearRealmBackupsState","clearRealmsBackupsDownloadState","downloadRealmWorld","fetchRealmsBackups"]},
      "vanilla.realmBackupsQueries": {"p":{"realmBackupsState":0,"realmWorldSummary":{"fileSize":0,"lastSaved":null,"worldIconPath":"id://realm-1"},"realmsBackupsDownloadState":0},"m":[]},
      "vanilla.realmSlots": {"p":{"status":0,"isLoading":false,"realmSlots":[],"isSlotSelected":false,"activeSlotIndex":0,"selectedRealmName":"","didFailToActivateSlot":false,"isShowingConfirmationModal":false,"didFailToQuerySelectedRealmDetails":false},"m":["activateSlot","confirm","getSelectedRealmDetails","reset","selectSlot"]},
      "vanilla.realmsFeatureFlags": {"p":{"flags":[],"commerceV2PlatformFeatureName":""},"m":[]},
      "vanilla.realmsListActionsFacet": {"p":{},"m":[]},
      "vanilla.realmsListFacet": {"p":{"error":0,"state":2,"realms":[],"compatibility":0},"m":["forceFetchRealmsList"]},
      "vanilla.realmsMembership": {"p":{"joinedRealmId":"","joinRealmError":null,"fetchRealmError":null,"joinedRealmName":"","fetchRealmResult":"","leaveRealmResult":null,"joinRealmProgress":{},"fetchRealmProgress":{},"leaveRealmProgress":0},"m":["clearFetchRealm","clearJoinRealm","clearLeaveRealm","fetchRealm","joinRealm","leaveRealm"]},
      "vanilla.realmsPurchaseCommands": {"p":{},"m":["checkUnfulfilledPurchase","fulfillPriorRealmsPurchase","prepareAppStoreForPurchases","prepareAppStoreForReconciliation","prepareAppStoreForTrialPurchases","purchase","purchaseTrial","resetPurchase","resetReconciler"]},
      "vanilla.realmsPurchaseQueries": {"p":{"state":0,"failureReason":null},"m":[]},
      "vanilla.realmsPurchaseReconcilerQueries": {"p":{"state":0,"failureReason":null},"m":[]},
      "vanilla.realmsRegionSettingsCommands": {"p":{},"m":["fetchRegions","resetLowPingWarning","resetRegionStatus","saveSelectedServerRegion","setDoNotShowPingWarning","setSelectedServerRegionIndex"]},
      "vanilla.realmsRegionSettingsQueries": {"p":{"state":0,"status":0,"regionList":[],"selectedIndex":0,"doNotShowLowPingWarning":false,"lowPingWarningTriggered":""},"m":[]},
      "vanilla.realmsStories.actions": {"p":{},"m":["clearDeleteStatus","clearEventsStatus","clearFetchMembersStatus","clearFetchSessionsStatus","clearPostCommentStatus","clearPostStoryStatus","clearReportToClubOwnerStatus","clearReportToXboxStatus","clearSettingsStatus","clearStoryFeedStatus","clearToggleLikeStatus","delete","fetchEvents","fetchMembers","fetchSessions","fetchSettings","fetchStories","fetchStoryComments","fetchStoryImage","init","joinRealmFromInvite","loadStoriesSlice","postComment","postSettings","postSettingsOnExit","postStory","reportFeedItemToXbox","reportGamertagToXbox","reportToClubOwner","reset","setPlayerOptInStatusAndPostWithOptInTelemetry","setRealmCoordinatesStatus","setRealmEventsStatus","setRealmNotificationStatus","setRealmTimelineRequirementStatus","setRealmTimelineStatus","setViewed","toggleLike"]},
      "vanilla.realmsStories.comments": {"p":{"comments":[],"postCommentStatus":0},"m":[]},
      "vanilla.realmsStories.persistentData": {"p":{"currentStoryId":"","postStoryStatus":0,"newPostAvailable":false,"postInProgressBody":"","commentInProgressBody":"","currentMemberSearchText":[],"currentMemberSortOption":0,"currentMemberFilterOption":0,"storyScreenshotSelectionFilePath":[]},"m":[]},
      "vanilla.realmsStories.players": {"p":{"players":[],"fetchMembersStatus":0,"fetchOnlineMembersStatus":0},"m":[]},
      "vanilla.realmsStories.realmData": {"p":{"name":"","userXuid":{"leaveRealmResult":null,"leaveRealmProgress":0},"ownerXuid":"","isHardcore":false,"isRealmWorldValid":false,"isFetchingRealmWorld":false},"m":["userXuid.clearLeaveRealm","userXuid.leaveRealm"]},
      "vanilla.realmsStories.reportCommands": {"p":{},"m":["clearDeletionStatuses","clearReportFeedStatus","clearReportStatuses","dismiss","fetchReportImage","fetchReportPaths","loadReportsSlice","reportFeedItemToXbox","reportGamertagToXbox","reset","retryLoad"]},
      "vanilla.realmsStories.reports": {"p":{"reports":[],"hasDeleted":0,"pageLength":0,"totalStories":"","storiesStatus":0},"m":[]},
      "vanilla.realmsStories.sessions": {"p":{"sessions":[],"fetchSessionStatus":0},"m":[]},
      "vanilla.realmsStories.settings": {"p":{"playerOptIn":2,"currentPostState":0,"currentFetchState":0,"realmEventsStatus":false,"realmTimelineStatus":false,"realmCoordinatesStatus":false,"timelineRequiredStatus":0,"realmNotificationsStatus":false},"m":[]},
      "vanilla.realmsStories.stories": {"p":{"name":"","state":0,"stories":[],"pageLength":"","eventsStatus":0,"totalStories":0,"storiesStatus":0,"postStoryStatus":0,"unreadStoryCount":"","storiesFirstPageReady":false,"mostRecentStoriesViewed":false},"m":[]},
      "vanilla.realmsSubscriptions": {"p":{},"m":[]},
      "vanilla.realmsSubscriptionsData": {"p":{"state":0,"subscriptions":[],"canBuyCoreRealm":false,"canBuyPlusRealm":false},"m":[]},
      "vanilla.realmsSubscriptionsMethods": {"p":{},"m":["initialize"]},
      "vanilla.realmsWorldContextCommands": {"p":{},"m":["fetchRealmsWorld","reset"]},
      "vanilla.realmsWorldContextQueries": {"p":{"full":false,"state":0,"closed":false,"result":0,"expired":false,"realmId":"","daysLeft":0,"realmName":"","friendlyId":"","realmOwnerId":"","activeSlotIndex":"","defaultPermission":"","onlinePlayerCount":0},"m":["fetchRealmsWorld"]},
      "vanilla.realmsWorldEditorGameRulesCommands": {"p":{},"m":["setCommandBlocksEnabled","setEntityDrop","setFireSpreads","setFriendlyFireEnabled","setImmediateRespawn","setInvisibleArmor","setKeepInventory","setMobGriefing","setMobSpawn","setMobsDropLoot","setNaturalRegeneration","setPlayerWaypointsMode","setRandomTickSpeed","setRecipesUnlock","setRespawnBlocksExplode","setRespawnRadius","setShowCoordinates","setShowDaysPlayed","setSleepSkipNight","setSleepSkipNightPercent","setTNTExplodes","setTileDrops","setWeatherCycle"]},
      "vanilla.realmsWorldEditorGameRulesQueries": {"p":{"mobLoot":"","mobSpawn":"","tileDrops":"","fireSpreads":"","mobGriefing":"","tntExplodes":"","weatherCycle":"","commandBlocks":"","keepInventory":0,"recipesUnlock":"","respawnRadius":"","invisibleArmor":"","showDaysPlayed":false,"sleepSkipNight":true,"randomTickSpeed":"","showCoordinates":false,"entitiesDropLoot":"","immediateRespawn":"","friendlyFireEnabled":"","naturalRegeneration":"","playerWaypointsMode":"","respawnBlocksExplode":"","sleepSkipNightPercent":100},"m":[]},
      "vanilla.realmsWorldEditorWorldDetailsCommands": {"p":{},"m":["saveRealmDetails","setRealmAreTexturesRequired","setRealmCheatsEnabled","setRealmDaylightCycle","setRealmDescription","setRealmName","setRealmWorldDifficulty","setRealmWorldGameType","setRealmWorldIsHardcore","setRealmWorldName"]},
      "vanilla.realmsWorldEditorWorldDetailsQueries": {"p":{"status":0,"realmName":"","bonusChest":"","startWithMap":{},"useFlatWorld":false,"flatWorldPreset":null,"realmDescription":"","realmCheatsEnabled":false,"realmDaylightCycle":"","realmAreTexturesRequired":0,"realmWorldGeneralSettings":{"gameMode":-1,"worldName":"","difficulty":0,"isHardcore":false}},"m":[]},
      "vanilla.realmsWorldPackEditorCommands": {"p":{},"m":["activatePack","changePackPriority","clearPackApplicationError","clearSavePackSettingsState","continuePendingPackAction","deactivatePack","reloadPacks","savePackSettings","setEditorEnabled"]},
      "vanilla.realmsWorldPackEditorQueries": {"p":{"packProfanityInfo":[],"pendingPackAction":{"packName":"","packActionType":"","packActionError":null},"packEditorSaveError":null,"packEditorSaveState":0,"packApplicationError":null,"packEditorFetchState":0,"selectedBehaviorPacks":[],"isPackEditorContentChanged":false,"marketplacePackDownloadStatus":"","packEditorFailedUploadPackName":""},"m":[]},
      "vanilla.resourcePackOverrides": {"p":{},"m":[]},
      "vanilla.resourcePacks": {"p":{"prompt":{"body":0,"title":"","active":"","actions":[]},"status":0,"importProgress":0,"downloadProgress":0,"activeTexturePacks":[],"globalTexturePacks":[],"realmsTexturePacks":[],"activeBehaviorPacks":[],"lastActivatedPackId":"","unownedTexturePacks":[],"availableTexturePacks":[],"availableBehaviorPacks":[],"resourcePackToDownload":{"title":""}},"m":["activate","cancelDownload","changePackPriority","clearLastActivatedPackId","deactivate","prompt.handleAction","showSettings"]},
      "vanilla.screenSpecificOptions": {"p":{"isTemplateScreenAvailable":true,"playScreenWorldLayoutMode":0,"devPlayScreenHideLanWorlds":false},"m":[]},
      "vanilla.screenTechStack": {"p":{},"m":["getTechStackForScreen","selectTechStackForScreen"]},
      "vanilla.screenshotGallery": {"p":{"count":0,"screenshots":[],"isLoadingCount":false,"maxScreenshots":"","loadGalleryError":0,"undownloadedCount":0,"deleteScreenshotsError":0,"isLoadGalleryInProgress":false,"modifyShowcaseGalleryError":0,"isAddFeaturedImageInProgress":false,"isAddShowcasedImageInProgress":false},"m":["addScreenshotToShowcase","clearDeleteScreenshotsError","clearLoadGalleryError","clearModifyShowcaseGalleryError","deleteScreenshots","removeShowcasedScreenshot","retryLoadGallery"]},
      "vanilla.seedTemplates": {"p":{"templates":[],"failedToFetch":false},"m":[]},
      "vanilla.share": {"p":{"isShareSupported":true},"m":["share","shareFile"]},
      "vanilla.simulationDistanceOptions": {"p":{"simulationDistanceOptions":[]},"m":[]},
      "vanilla.telemetry": {"p":{"confirmedPlatformLockedContent":false,"showTouchControlSelectionScreen":false},"m":["createWorld","discardTrackedOptions","fireEvent","fireEventButtonPressed","fireEventModalShown","fireEventOptionsChanged","fireEventRealmsStoriesOptIn","fireEventStoreOfferClicked","trackOptionChanged"]},
      "vanilla.thirdPartyWorldList": {"p":{"creatorExperiences":null,"featuredExperiences":null,"thirdPartyServersStatus":0,"fetchThirdPartyWorldsTaskState":0},"m":[]},
      "vanilla.trialMode": {"p":{},"m":["purchaseGame"]},
      "vanilla.unpairedRealmsListFacet": {"p":{"state":2,"realms":[]},"m":["forceFetchUnpairedRealmsList"]},
      "vanilla.userAccount": {"p":{"isBanned":false,"banReason":"","currentXuid":"","banExpiration":{"data":{"xuid":"","xblName":""},"state":{"xblState":1},"purchaseDisabledDueToStoreVersion":""},"isTrialAccount":0,"isRetailSandbox":false,"permissionLevel":"","userPermissions":{"addFriends":{"allowed":true,"denyReasons":""},"multiplayer":{"allowed":true,"denyReasons":""},"viewProfiles":{"allowed":true,"denyReasons":""}},"currentPlatformId":null,"accountUnlinkState":0,"isSignInInProgress":false,"isMarketplaceDisabled":false,"hasPremiumNetworkAccess":false,"hasValidCrossPlatformSkin":false,"isSignedInPlatformNetwork":false,"isLoggedInWithMicrosoftAccount":0,"isRealmsPlusSubscriptionActive":false,"signInPlatformNetworkTaskState":0,"signInPlatformNetworkTaskResult":2,"isMarketplacePassSubscriptionActive":false},"m":["clearAccountUnlinkState","resetSignInPlatformNetwork","showPremiumNetworkUpsellModal","signInToPlatformNetwork","signOutOfMicrosoftAccount","unlinkMicrosoftAccount","updateMultiplayerPrivilegeUsingSystemModal"]},
      "vanilla.webBrowserFacet": {"p":{"useBetaFeedbackQr":false},"m":["openBetaFeedbackQr","openLink","openLinkWithParams","openManageSubscriptionsStoreLink"]},
      "vanilla.worldCloudSyncFacet": {"p":{"syncWorldTaskState":0},"m":["clearSyncWorldTaskState","syncWorld"]},
      "vanilla.worldEditor": {"p":{"worldData":{"general":{"gameMode":"","difficulty":0},"multiplayer":"","achievementsDisabled":"","achievementsPermanentlyDisabled":false},"worldSummary":0,"isEditorWorld":false,"currentWorldId":"","loadWorldError":null,"loadWorldTaskState":"","worldIsInitialized":false,"saveLocalWorldError":null,"worldHasBeenModified":"","saveLocalWorldTaskState":{"worldData":{"general":{"gameMode":"","difficulty":0}},"currentWorldId":"","saveLocalWorldTaskState":0}},"m":["addWorld","clearSaveLocalWorldTaskState","loadWorld","reloadWorld","saveLocalWorld"]},
      "vanilla.worldOperations": {"p":{"exportWorldResult":null,"exportWorldStatus":0,"duplicateWorldError":null,"makeWorldInfiniteState":0,"duplicateWorldTaskState":0,"clearPlayerDataTaskState":0,"makeWorldInfiniteProgress":0},"m":["clearDuplicateWorldTaskState","clearExportWorldResult","deleteWorld","exportWorld","exportWorldAsTemplate","resetClearPlayerData","resetWorldIconToDefault","saveScreenshotAsWorldIcon"]},
      "vanilla.worldPackages": {"p":{"isInitialized":true,"worldPacksData":{"activeTexturePacks":[],"activeBehaviorPacks":[],"availableTexturePacks":[],"availableBehaviorPacks":[]},"packDownloadName":"","packDownloadError":null,"isReadyForDownload":true,"packDownloadStatus":0,"packDownloadProgress":0,"packDownloadErrorData":{"packTitles":[],"storageSpaceNeeded":""},"packDownloadTaskState":{"isInitialized":true,"packDownloadTaskState":0},"lastConsultedPackSizesError":null},"m":["activatePack","cancelPackDownload","continuePackDeactivation","downloadPacks","getPackSizes","getPackSizesReset","loadPacksData"]},
      "vanilla.worldRealmEditorCommands": {"p":{},"m":["clearRealmWorldEditorState","resetRealmWorld","saveRealmWorld","setUseRealmWorldBackend"]},
      "vanilla.worldRealmEditorQueries": {"p":{"realmWorldData":{"cheats":{"weather":"","tickSpeed":"","mobGriefing":"","mobSpawning":"","cheatsEnabled":false,"commandBlocks":"","daylightCycle":"","keepInventory":0,"entitiesDropLoot":""},"general":{"gameMode":-1,"worldName":"","difficulty":0,"isHardcore":false},"advanced":{"mobLoot":"","tileDrops":"","worldSeed":"","bonusChest":"","tntExplodes":"","firesSpreads":"","startWithMap":{},"useFlatWorld":false,"generatorType":0,"recipesUnlock":"","respawnRadius":"","invisibleArmor":"","showDaysPlayed":false,"sleepSkipNight":"","flatWorldPreset":null,"showCoordinates":false,"immediateRespawn":"","naturalRegeneration":"","respawnBlocksExplode":"","sleepSkipNightPercent":""},"multiplayer":{"friendlyFire":"","playerWaypointsMode":""},"betaFeatures":[],"resourcePacks":{"sharedPacksEnabled":""},"isUsingTemplate":false,"isLockedTemplate":false,"achievementsDisabled":"","achievementsPermanentlyDisabled":false},"realmWorldEditorState":0,"useRealmsWorldBackend":false,"realmWorldHasBeenModified":"","realmWorldEditorFetchState":1,"realmWorldEditorStateError":null,"realmWorldEditorStateStatus":0,"realmWorldEditorFetchStateStatus":0},"m":[]},
      "vanilla.worldStartup": {"p":{"brokenPacksToStart":[],"missingPacksToStart":[],"startLocalWorldResult":null,"missingTemplateToStart":"","startLocalWorldTaskState":{"startLocalWorldResult":null},"backupThenStartLocalWorld":{"state":0,"result":""}},"m":["backupThenStartLocalWorld.clear","backupThenStartLocalWorld.run","clearStartLocalWorldResult","hasConfirmedPlatformLockedContentForWorld","setConfirmedPlatformLockedContentForWorld","startLocalWorld"]},
      "vanilla.worldTemplateList": {"p":{},"m":[]},
      "vanilla.worldTemplateOperations": {"p":{"downloadingStatus":3,"downloadTotalBytes":"","importingTaskState":0,"importingTaskResult":null,"downloadingTaskState":0,"downloadingTaskResult":null,"canDownloadBeCancelled":false,"downloadingProgressBytes":"","isTemplateScreenAvailable":true,"downloadingProgressPercent":0},"m":["cancelDownload","downloadWorldTemplate","importWorldTemplate","resetDownloadTask","resetImportTask"]},
      "vanilla.worldTransfer": {"p":{"importWorld":{"state":0,"result":null,"progress":0}},"m":["importWorld.clear","importWorld.run"]},
    },
    solid_model: {
      "solid.ContainerItem": {"p":{"amount":0,"iconUrl":"","populated":false,"shouldShowImage":false,"shouldShowAmount":false},"m":[]},
      "solid.DeviceLayoutModel": {"p":{"hints":{"hasLargeSlots":false,"isNarrowScreen":false,"isRecipeBookToggleDetached":false,"isInventoryReplacedByRecipeBook":false,"blockActorAndInventoryAreaColumns":0},"safeZone":{"top":0,"left":0,"width":0,"height":0},"containerGrid":{"columns":0,"thumbHeight":0,"isScrollable":false,"visibleWidth":0,"contentHeight":0,"visibleHeight":0},"inventoryGrid":{"columns":0,"thumbHeight":0,"isScrollable":false,"visibleWidth":0,"contentHeight":0,"visibleHeight":0},"recipeBookGrid":{"columns":0,"visibleHeight":0,"lastColumnIndex":0}},"m":[]},
      "solid.anvilInputContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.anvilMaterialContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.anvilModel": {"p":{"costText":"","hasInputItem":false,"costSentiment":"","previewItemName":"","shouldCrossOutIconBeVisible":false},"m":[]},
      "solid.anvilResultPreviewContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.armorContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.barrelContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.bundleModel": {"p":{"name":"","items":[],"isFull":false,"isEmpty":false,"colorMode":"","fillLabel":"","fillWidth":0,"hiddenAmount":0,"selectedSlot":0},"m":[]},
      "solid.containerModel": {"p":{"name":"","colorMode":""},"m":[]},
      "solid.craftingInputContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.craftingOutputPreviewContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.cursorContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.customSplitModel": {"p":{"amount":0,"fillWidth":0},"m":[]},
      "solid.furnaceFuelContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.furnaceIngredientContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.furnaceModel": {"p":{"litProgress":0,"burnProgress":0},"m":[]},
      "solid.furnaceResultContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.grindstoneAdditionalContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.grindstoneInputContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.grindstoneResultPreviewContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.hotbarContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.inputLegendModel": {"p":{"entries":[]},"m":[]},
      "solid.inputModel": {"p":{"isLastInputFocus":false,"isFocusInputGamepad":false,"enableControllerHints":false},"m":[]},
      "solid.inventoryContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.inventoryModel": {"p":{"info":{"shouldBootsIconBeVisible":false,"shouldHelmetIconBeVisible":false,"shouldShieldIconBeVisible":false,"shouldLeggingsIconBeVisible":false,"shouldChestplateIconBeVisible":false}},"m":[]},
      "solid.levelEntityContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.loomDyeContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.loomInputContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.loomMaterialContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.loomModel": {"p":{"patterns":[]},"m":[]},
      "solid.loomResultPreviewContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.offhandContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.recipeBookContainerItemsModel": {"p":{"items":[]},"m":[]},
      "solid.recipeBookModel": {"p":{"open":false,"tabs":[],"filtering":false,"selectedTab":"","searchString":"","selectedTabLabel":""},"m":[]},
      "solid.shulkerBoxContainerItemsModel": {"p":{"items":[]},"m":[]},
    },
  };

  function deepCloneSimple(val) {
    if (Array.isArray(val)) return val.map(deepCloneSimple);
    if (val && typeof val === "object") {
      const out = {};
      const keys = Object.keys(val);
      for (let i = 0; i < keys.length; i++) {
        out[keys[i]] = deepCloneSimple(val[keys[i]]);
      }
      return out;
    }
    return val;
  }

  function mergeMissingProps(target, defaults) {
    if (!target || typeof target !== "object" || Array.isArray(target)) return;
    if (!defaults || typeof defaults !== "object" || Array.isArray(defaults)) return;
    const keys = Object.keys(defaults);
    for (let i = 0; i < keys.length; i++) {
      const k = keys[i];
      const dv = defaults[k];
      if (!(k in target)) {
        target[k] = deepCloneSimple(dv);
      } else if (
        dv && typeof dv === "object" && !Array.isArray(dv) &&
        target[k] && typeof target[k] === "object" && !Array.isArray(target[k])
      ) {
        mergeMissingProps(target[k], dv);
      }
    }
  }

  function attachMissingMethods(target, methods) {
    if (!target || typeof target !== "object" || !Array.isArray(methods)) return;
    for (let i = 0; i < methods.length; i++) {
      const m = methods[i];
      if (m.indexOf(".") === -1) {
        if (typeof target[m] !== "function" && !(m in target)) {
          target[m] = function () {};
        }
      } else {
        const parts = m.split(".");
        let cur = target;
        for (let j = 0; j < parts.length - 1; j++) {
          if (!cur || typeof cur[parts[j]] !== "object" || cur[parts[j]] === null || Array.isArray(cur[parts[j]])) {
            cur = null;
            break;
          }
          cur = cur[parts[j]];
        }
        const leaf = parts[parts.length - 1];
        if (cur && typeof cur[leaf] !== "function" && !(leaf in cur)) {
          cur[leaf] = function () {};
        }
      }
    }
  }

  function instantiateSchemaTemplate(tpl) {
    const obj = deepCloneSimple((tpl && tpl.p) || {});
    attachMissingMethods(obj, (tpl && tpl.m) || []);
    return obj;
  }

  function applyVerified347SchemaFallbacks(core, facets, queries, solidModels) {
    // 1. All 36 SolidJS models
    const solidSpecs = VERIFIED_347_SCHEMA_DEFAULTS.solid_model || {};
    Object.keys(solidSpecs).forEach(function (fullKey) {
      const bare = fullKey.startsWith("solid.") ? fullKey.slice(6) : fullKey;
      const tpl = solidSpecs[fullKey];
      if (!(bare in solidModels)) {
        solidModels[bare] = instantiateSchemaTemplate(tpl);
      } else {
        mergeMissingProps(solidModels[bare], tpl.p);
        attachMissingMethods(solidModels[bare], tpl.m);
      }
    });

    // 2. All 125 Legacy Facets (preserve core/queries like vanilla.ddui.* without shadowing)
    const facetSpecs = VERIFIED_347_SCHEMA_DEFAULTS.legacy_facet || {};
    Object.keys(facetSpecs).forEach(function (key) {
      if (key.startsWith("vanilla.ddui.")) return;
      const tpl = facetSpecs[key];
      if (key in core) {
        mergeMissingProps(core[key], tpl.p);
        attachMissingMethods(core[key], tpl.m);
      } else if (key in facets) {
        mergeMissingProps(facets[key], tpl.p);
        attachMissingMethods(facets[key], tpl.m);
      } else {
        facets[key] = instantiateSchemaTemplate(tpl);
      }
    });

    // 3. All 133 Modern Queries (preserve hand-crafted query functions & core entries)
    const querySpecs = VERIFIED_347_SCHEMA_DEFAULTS.modern_query || {};
    Object.keys(querySpecs).forEach(function (key) {
      const tpl = querySpecs[key];
      if (key in core) {
        mergeMissingProps(core[key], tpl.p);
        attachMissingMethods(core[key], tpl.m);
      } else if (key in queries) {
        const origFn = queries[key];
        queries[key] = function () {
          const res = origFn.apply(null, arguments);
          if (res && typeof res === "object" && !Array.isArray(res)) {
            mergeMissingProps(res, tpl.p);
            attachMissingMethods(res, tpl.m);
          }
          return res;
        };
      } else {
        queries[key] = function () {
          return instantiateSchemaTemplate(tpl);
        };
      }
    });
  }

  function createMockState(config) {
    const cfg = Object.assign(
      {
        entry: "index.html",
        route: null,
        locale: "zh_CN",
        guiScale: 2,
        inputMethod: 2, // Mouse
        animations: true,
        inGame: false,
        preset: "default",
      },
      config || {}
    );

    const isZh = String(cfg.locale || "").toLowerCase().startsWith("zh");
    const L = (zh, en) => (isZh ? zh : en);
    const displayWidth = global.innerWidth || 1280;
    const displayHeight = global.innerHeight || 720;

    // Local Worlds (used by /play/all, /edit-world/:id, /editor-menu/play/projects)
    const worldsList = [
      {
        id: "world-1",
        name: L("翡翠山谷 · 生存冒险", "Emerald Valley Survival"),
        gameMode: 0, // SURVIVAL
        difficulty: 2, // NORMAL
        isHardcore: false,
        isExperimental: false,
        showDaysPlayed: true,
        daysPlayed: 42,
        isMultiplayerEnabled: true,
        previewImgPath: "id://world-1",
        lastSaved: NOW_SEC - 180, // 3 minutes ago
        allContentOwned: true,
        cloudSyncState: 4, // LocalOnly
        requiresCloudSync: false,
        fileSize: "48.6 MB",
        size: 50960793,
        isEditorWorld: cfg.entry === "editor-menu.html",
        version: "1.26.71",
      },
      {
        id: "world-2",
        name: L("红石机械工坊", "Redstone Mechanism Lab"),
        gameMode: 1, // CREATIVE
        difficulty: 0, // PEACEFUL
        isHardcore: false,
        isExperimental: false,
        showDaysPlayed: false,
        daysPlayed: 12,
        isMultiplayerEnabled: true,
        previewImgPath: "id://world-2",
        lastSaved: NOW_SEC - 5400, // 1.5 hours ago
        allContentOwned: true,
        cloudSyncState: 0, // CloudSynced
        requiresCloudSync: false,
        fileSize: "112.3 MB",
        size: 117755084,
        isEditorWorld: cfg.entry === "editor-menu.html",
        version: "1.26.71",
      },
      {
        id: "world-3",
        name: L("霜刃绝境 · 极限挑战", "Frostpeak Hardcore"),
        gameMode: 0, // SURVIVAL
        difficulty: 3, // HARD
        isHardcore: true,
        isExperimental: false,
        showDaysPlayed: true,
        daysPlayed: 18,
        isMultiplayerEnabled: false,
        previewImgPath: "id://world-3",
        lastSaved: NOW_SEC - 86400 * 2, // 2 days ago
        allContentOwned: true,
        cloudSyncState: 4,
        requiresCloudSync: false,
        fileSize: "34.1 MB",
        size: 35756441,
        isEditorWorld: cfg.entry === "editor-menu.html",
        version: "1.26.71",
      },
      {
        id: "world-4",
        name: L("失落神殿 · 实验性剧本", "Lost Temple Experimental"),
        gameMode: 2, // ADVENTURE
        difficulty: 2,
        isHardcore: false,
        isExperimental: true,
        showDaysPlayed: false,
        daysPlayed: 5,
        isMultiplayerEnabled: true,
        previewImgPath: "id://world-4",
        lastSaved: NOW_SEC - 86400 * 12,
        allContentOwned: true,
        cloudSyncState: 4,
        requiresCloudSync: false,
        fileSize: "19.8 MB",
        size: 20761804,
        isEditorWorld: cfg.entry === "editor-menu.html",
        version: "1.26.71",
      },
    ];

    const worldsById = {};
    worldsList.forEach((w) => {
      if (w.playerHasDied === undefined) w.playerHasDied = false;
      if (!w.gameVersion) w.gameVersion = { major: 1, minor: 26, patch: 71, revision: 0 };
      if (!w.templateVersion) w.templateVersion = { major: 1, minor: 26, patch: 71, revision: 0 };
      if (w.isTemplateCompatibleWithAnyVersion === undefined) w.isTemplateCompatibleWithAnyVersion = true;
      worldsById[w.id] = w;
    });

    const settings = buildSettingsData(isZh, !!cfg.inGame);
    const dduiStore = buildDduiStore(isZh);

    // Core facets / queries
    const core = {
      "core.device.display": {
        displayWidth: displayWidth,
        displayHeight: displayHeight,
        pixelsPerMillimeter: 3.78,
        guiScaleBase: cfg.guiScale,
        guiScaleModifier: 0,
        guiAccessibilityScaling: false,
      },
      "core.safeZone": {
        safeAreaX: 1,
        safeAreaY: 1,
        screenPositionX: 0,
        screenPositionY: 0,
      },
      "core.input": {
        lastInputMethod: cfg.inputMethod,
        pointerInputMethod: cfg.inputMethod === 1 ? 1 : 2,
        focusInputMethod: cfg.inputMethod === 0 ? 0 : 3,
        supportedInputMethods: [0, 1, 2, 3, 4],
        swapABButtons: false,
        swapXYButtons: false,
        enableControllerHints: cfg.inputMethod === 0,
        interactionModelLocked: false,
        keyboardType: 0,
        gamepadType: 0,
      },
      "core.locale": {
        locale: cfg.locale,
      },
      "core.animation": {
        screenAnimationEnabled: !!cfg.animations,
      },
      "core.screenReader": {
        isChatTextToSpeechEnabled: false,
        isUITextToSpeechEnabled: false,
        isIdle: true,
      },
      "core.device.platform": {
        type: 7, // Win32
      },
      "core.device.network": {
        isOnline: true,
        showCellularDataFee: false,
        onlyCellularAvailable: false,
        supportsManualAddedServers: true,
        isLANAllowed: true,
        defaultNetworkMaxPlayers: 8,
        isAdHocModeActive: false,
      },
      "core.device.storage": {
        isUsingExternalStorage: false,
        isUsingAppDataStorage: true,
        supportsSizeQuery: true,
        storageAvailableSize: "11.8 GB",
        storageSize: 17179869184,
        storageUsed: 4509715660,
        isStorageFull: false,
        isStorageLow: false,
        marketplaceStorageSize: 8589934592,
        marketplaceStorageUsed: 671088640,
        marketplaceStorageAvailableSize: "7.38 GB",
        isMarketplaceStorageFull: false,
        isMarketplaceStorageLow: false,
        isUsingMarketplaceStorage: true,
      },
      "core.splitScreen": {
        isPrimaryUser: true,
        numActivePlayers: 1,
        splitScreenDirection: 0,
        splitScreenPosition: 0,
      },
      "core.hasRealmsEnabled": { enabled: true, value: true },
      "core.mixBlendMode": { enabled: true, value: true },
      "core.commandState": { isExecuting: false, state: 0 },
      "core.isPaperDollSkinReady": { isReady: true, ready: true },
      "core.cloudStorage": {
        cloudStorageSupported: true,
        isStorageFull: false,
        isStorageLow: false,
      },
    };

    // Static feature flags (core.staticFeatureFlag)
    const staticFeatureFlags = {
      "vanilla.editor.enableUI": true,
      "vanilla.editor.paneCollapseAPI": true,
      "vanilla.editor.experimentalFeature": true,
      "vanilla.friendsDrawerOnMultipleScreens": true,
      "vanilla.friendsDrawerPlayersInMyWorld": true,
      "vanilla.parties": true,
      "vanilla.partiesChat": true,
      "vanilla.partiesTravelToRealms": true,
      "vanilla.surfaceProfileReportButton": true,
      "vanilla.settings.unlockRecipes": true,
      "vanilla.realmsOreUIPurchaseEnabled": true,
      "vanilla.achievementsReward": true,
      "vanilla.debugDrawer": true,
      "vanilla.ab.newPlayerPathV3.B.noSignInScreen": false,
      "vanilla.ab.newPlayerPathV3.C.allScreens": false,
      "vanilla.ab.newPlayerPathV3.D.noControlScreen": false,
    };

    // Editor feature flags (core.editorFeatureFlag)
    const editorFeatureFlags = {
      "editor.panelDocking": { available: true, enabled: true },
      "editor.panelStacking": { available: true, enabled: true },
      "editor.realms": { available: true, enabled: true },
      "editor.dedicatedServer": { available: true, enabled: true },
    };

    // Legacy Facets (window.engine facet:request)
    const activeWorld = worldsList[0];
    const worldDataObj = {
      isLockedTemplate: false,
      isUsingTemplate: false,
      achievementsDisabled: false,
      achievementsPermanentlyDisabled: false,
      general: {
        worldName: activeWorld.name,
        gameMode: activeWorld.gameMode,
        difficulty: activeWorld.difficulty,
        isHardcore: activeWorld.isHardcore,
        playerHasDied: false,
      },
      multiplayer: {
        multiplayerGame: true,
        playerAccess: 2, // FRIENDS
        lanBroadcast: true,
        multiplayerSupported: true,
        platformPlayerAccessSupported: true,
        platformPlayerInviteAccessSupported: true,
        playerPermissions: 1, // MEMBER
        friendlyFire: true,
        generalWarningState: 0,
      },
      advanced: {
        worldSeed: "-142857963",
        generatorType: 1, // Overworld
        useFlatWorld: false,
        flatWorld: false,
        flatWorldPreset: "ClassicFlat",
        invisibleArmor: false,
        simulationDistance: 8,
        startWithMap: false,
        startingMap: false,
        bonusChest: false,
        showCoordinates: true,
        showDaysPlayed: true,
        firesSpreads: true,
        tntExplodes: true,
        respawnBlocksExplode: true,
        mobLoot: true,
        naturalRegeneration: true,
        tileDrops: true,
        immediateRespawn: false,
        respawnRadius: "5",
        recipesUnlock: true,
        sleepSkipNight: true,
        sleepSkipNightPercent: 100,
      },
      cheats: {
        cheatsEnabled: false,
        daylightCycle: 0,
        keepInventory: false,
        mobSpawning: true,
        mobGriefing: true,
        entitiesDropLoot: true,
        weather: true,
        weatherCycle: true,
        commandBlocks: true,
        commandBlocksEnabled: true,
        educationEdition: false,
        tickSpeed: "1",
        randomTickSpeed: "1",
      },
      resourcePacks: {
        sharedPacksEnabled: false,
      },
      behaviorPacks: {},
      betaFeatures: [
        {
          id: "exp-villager-trade",
          title: L("村民交易平衡调整", "Villager Trade Rebalance"),
          description: L("调整村民交易路线与附魔书获取方式。", "Rebalances villager trade progression and enchanted books."),
          isEnabled: false,
          isTogglePermanentlyDisabled: false,
          category: 0,
        },
        {
          id: "exp-beta-apis",
          title: L("测试版 API (Beta APIs)", "Beta APIs"),
          description: L("在附加包中启用最新脚本模块 API。", "Enable upcoming Script API modules for add-ons."),
          isEnabled: false,
          isTogglePermanentlyDisabled: false,
          category: 1,
        },
      ],
      debug: {},
    };

    function createSamplePacks() {
      return {
        activeTexturePacks: [
          {
            id: "rp-ore-hd",
            contentId: "rp-ore-hd",
            name: L("Ore UI 高清界面包", "Ore UI Crisp Interface Pack"),
            description: L("Bedrock 1.26.71 官方 Ore UI 资源包示例。", "Sample Bedrock 1.26.71 Ore UI resource pack."),
            size: "12.4 MB",
            image: "id://rp-1",
            imagePath: "id://rp-1",
            isMarketplaceItem: false,
            isPlatformLocked: false,
            hasSettings: false,
            isAddon: false,
            isDownloadable: false,
            error: null,
          },
        ],
        availableTexturePacks: [
          {
            id: "rp-vibrant",
            contentId: "rp-vibrant",
            name: L("绚丽视觉光影包", "Vibrant Visuals Pack"),
            description: L("增强天空、水面反射与柔和阴影效果。", "Enhances sky, water reflections, and soft shadows."),
            size: "24.8 MB",
            image: "id://rp-2",
            imagePath: "id://rp-2",
            isMarketplaceItem: true,
            isPlatformLocked: false,
            hasSettings: false,
            isAddon: false,
            isDownloadable: false,
            error: null,
          },
          {
            id: "rp-classic",
            contentId: "rp-classic",
            name: L("经典开发者材质包", "Classic Programmer Art"),
            description: L("怀旧版经典 Minecraft 方块与物品纹理。", "Classic nostalgic Minecraft block and item textures."),
            size: "8.2 MB",
            image: "id://rp-3",
            imagePath: "id://rp-3",
            isMarketplaceItem: false,
            isPlatformLocked: false,
            hasSettings: false,
            isAddon: false,
            isDownloadable: false,
            error: null,
          },
        ],
        globalTexturePacks: [
          {
            id: "rp-global-vanilla",
            contentId: "rp-global-vanilla",
            name: L("原版基础材质 (全局)", "Minecraft Vanilla (Global)"),
            description: L("默认内置基础资源包。", "Default built-in base resource pack."),
            size: "18.0 MB",
            image: "id://rp-global",
            imagePath: "id://rp-global",
            isMarketplaceItem: false,
            isPlatformLocked: false,
            hasSettings: false,
            isAddon: false,
            isDownloadable: false,
            error: null,
          },
        ],
        realmsTexturePacks: [],
        unownedTexturePacks: [],
        activeBehaviorPacks: [],
        availableBehaviorPacks: [
          {
            id: "bp-emerald-scripts",
            contentId: "bp-emerald-scripts",
            name: L("翡翠山谷脚本行为包", "Emerald Valley Script BP"),
            description: L("提供领地保护与自定义 DDUI 表单功能。", "Adds region protection and custom DDUI forms."),
            size: "1.4 MB",
            image: "id://bp-1",
            imagePath: "id://bp-1",
            isMarketplaceItem: false,
            isPlatformLocked: false,
            hasSettings: false,
            isAddon: true,
            isDownloadable: false,
            error: null,
          },
        ],
        realmsPlusSupported: true,
        realmsSubscriber: true,
      };
    }

    const sharedPacksData = createSamplePacks();

    function movePack(packsObj, packId, packType, activate) {
      const isBehavior = packType === 1;
      const activeKey = isBehavior ? "activeBehaviorPacks" : "activeTexturePacks";
      const availKey = isBehavior ? "availableBehaviorPacks" : "availableTexturePacks";
      const fromArr = activate ? packsObj[availKey] : packsObj[activeKey];
      const toArr = activate ? packsObj[activeKey] : packsObj[availKey];
      if (!Array.isArray(fromArr) || !Array.isArray(toArr)) return null;
      const idx = fromArr.findIndex((p) => p.id === packId || p.contentId === packId);
      if (idx !== -1) {
        const [item] = fromArr.splice(idx, 1);
        toArr.unshift(item);
        if (global.__OREUI_MOCK_ENGINE__ && global.__OREUI_MOCK_ENGINE__.pushFacet) {
          global.__OREUI_MOCK_ENGINE__.pushFacet("vanilla.worldPackages");
          global.__OREUI_MOCK_ENGINE__.pushFacet("vanilla.resourcePacks");
        }
      }
      return null;
    }

    function reorderPack(packsObj, packId, packType, fromIndex, toIndex) {
      const isBehavior = packType === 1;
      const activeKey = isBehavior ? "activeBehaviorPacks" : "activeTexturePacks";
      const arr = packsObj[activeKey];
      if (!Array.isArray(arr)) return;
      let idx = typeof fromIndex === "number" ? fromIndex : arr.findIndex((p) => p.id === packId);
      if (idx < 0 || idx >= arr.length) return;
      const targetIdx = Math.max(0, Math.min(arr.length - 1, Number(toIndex || 0)));
      const [item] = arr.splice(idx, 1);
      arr.splice(targetIdx, 0, item);
      if (global.__OREUI_MOCK_ENGINE__ && global.__OREUI_MOCK_ENGINE__.pushFacet) {
        global.__OREUI_MOCK_ENGINE__.pushFacet("vanilla.worldPackages");
        global.__OREUI_MOCK_ENGINE__.pushFacet("vanilla.resourcePacks");
      }
    }

    const coreOptions = {
      bool: {},
      int: {
        "safe_zone_x": { value: 100, default: 100, min: 80, max: 100 },
        "safe_zone_y": { value: 100, default: 100, min: 80, max: 100 },
      },
      float: {
        "gfx_gamma": { value: 0.5, default: 0.5, min: 0, max: 1 },
        "safe_zone_x": { value: 1.0, default: 1.0, min: 0.8, max: 1.0 },
        "safe_zone_y": { value: 1.0, default: 1.0, min: 0.8, max: 1.0 },
        "screen_position_x": { value: 0.0, default: 0.0, min: -0.1, max: 0.1 },
        "screen_position_y": { value: 0.0, default: 0.0, min: -0.1, max: 0.1 },
      },
      string: {},
    };

    const extraLargeUIState = { enabled: false };
    const realmsServerSettings = {
      fetchingRealmsServerSettingsState: 2,
      playerCount: { current: "10", min: 2, max: 10 },
      renderDistance: { current: "12", min: 6, max: 16 },
      simDistance: { current: "8", min: 4, max: 10 },
      realmsServerMode: 0,
      tier: 1,
      qrLink: "qr://realm-1",
    };

    const facets = {
      "vanilla.userAccount": {
        isLoggedInWithMicrosoftAccount: true,
        isSignedInPlatformNetwork: true,
        hasPremiumNetworkAccess: true,
        hasValidCrossPlatformSkin: true,
        isRealmsPlusSubscriptionActive: true,
        isMarketplacePassSubscriptionActive: true,
        isSignInInProgress: false,
        isTrialAccount: false,
        isBanned: false,
        isMarketplaceDisabled: false,
        isRetailSandbox: true,
        accountUnlinkState: 0,
        signInPlatformNetworkTaskState: 0,
        signInPlatformNetworkTaskResult: 2,
        signInState: 2, // Connected
        xuid: "2535412345678901",
        currentXuid: "2535412345678901",
        currentPlatformId: null,
        gamertag: "SteveBuilder",
        gamerpic: "profile-img://SteveBuilder",
        userPermissions: {
          multiplayer: { allowed: true, denyReasons: [] },
          addFriends: { allowed: true, denyReasons: [] },
          clubs: { allowed: true, denyReasons: [] },
          viewProfiles: { allowed: true, denyReasons: [] },
          chat: { allowed: true, denyReasons: [] },
        },
        showSignInModal() {},
        showPremiumNetworkUpsellModal() {},
        signInToPlatformNetwork() {},
        signOutOfMicrosoftAccount() {},
        clearAccountUnlinkState() {},
        resetSignInPlatformNetwork() {},
        unlinkMicrosoftAccount() {},
        updateMultiplayerPrivilegeUsingSystemModal() {},
      },
      "vanilla.inGame": {
        isInGame: cfg.entry.startsWith("gameplay") || cfg.entry === "editor-project.html",
      },
      "vanilla.trialMode": {
        isTrialMode: false,
        isTrial: false,
      },
      "vanilla.options": {
        devPlayScreenHideLanWorlds: false,
        doNotShowEntitlementsWarning: true,
        doNotShowHardcoreModeWarning: true,
        doNotShowPartiesNotSupportedWarning: true,
        doNotShowUnavailableDependenciesBeta: true,
        doNotShowMarioMashUpWarning: true,
        onlinePlayWarningDismissed: true,
        renderDragon: true,
        touchControlScheme: 0,
        storageLocation: 2,
      },
      "vanilla.screenSpecificOptions": {
        playScreenLayout: 2, // Grid
      },
      "vanilla.screenTechStack": {
        getTechStack: () => 1, // OreUI
      },
      "vanilla.realmsFeatureFlags": {
        flags: ["unified_join_realm_flow", "realms_user_roles", "hub_members_oreui", "replace_world_v2"],
      },
      "vanilla.realmsListFacet": {
        state: 2, // Idle
        compatibility: 0, // Compatible
        error: 0, // None
        realms: [
          {
            isOwner: true,
            areStoriesNotificationsEnabled: true,
            unreadStoryCount: 2,
            world: {
              id: "realm-1",
              realmName: L("星辉筑梦领域", "Starlight Builders Realm"),
              name: L("星辉筑梦领域", "Starlight Builders Realm"),
              slotName: L("翡翠山谷主城", "Emerald Valley Citadel"),
              description: L("10人协作生存与红石工程常驻领域", "10-player survival & redstone engineering realm"),
              friendlyId: "STAR-1001",
              remoteSubscriptionId: "sub-realm-1",
              ownerName: "SteveBuilder",
              ownerXuid: "2535412345678901",
              isInitialized: true,
              expired: false,
              closed: false,
              full: false,
              daysLeft: 24,
              maxPlayers: 10,
              onlinePlayers: [
                { xuid: "2535412345678901", isOnline: true },
                { xuid: "2535498765432100", isOnline: true },
                { xuid: "2535498765432101", isOnline: true },
              ],
              activePlayers: 3,
              gameMode: 0,
              isHardcore: false,
              lastSaved: String(NOW_SEC - 300),
              state: 1, // Open
              tier: 1, // Plus
              previewImgPath: "id://realm-1",
            },
          },
          {
            isOwner: false,
            areStoriesNotificationsEnabled: true,
            unreadStoryCount: 1,
            world: {
              id: "realm-2",
              realmName: L("好友生存联机服", "Friends Survival Realm"),
              name: L("好友生存联机服", "Friends Survival Realm"),
              slotName: L("下界冒险第三季", "Nether Adventure S3"),
              description: L("周末联机探险与村庄建造", "Weekend co-op exploration and village building"),
              friendlyId: "FRND-2048",
              remoteSubscriptionId: "sub-realm-2",
              ownerName: "AlexCrafter",
              ownerXuid: "2535498765432100",
              isInitialized: true,
              expired: false,
              closed: false,
              full: false,
              daysLeft: 14,
              maxPlayers: 10,
              onlinePlayers: [
                { xuid: "2535498765432100", isOnline: true },
                { xuid: "2535498765432101", isOnline: true },
              ],
              activePlayers: 2,
              gameMode: 0,
              isHardcore: false,
              lastSaved: String(NOW_SEC - 1800),
              state: 1,
              tier: 1, // Plus
              previewImgPath: "id://realm-2",
            },
          },
        ],
        fetchRealms() {},
        forceFetchRealmsList() {},
      },
      "vanilla.unpairedRealmsListFacet": {
        state: 2,
        realms: [],
      },
      "vanilla.thirdPartyWorldList": {
        status: 0, // ServersSupported
        thirdPartyWorlds: [
          {
            id: "hive",
            name: "The Hive",
            description: L("热门小游戏：起床战争、躲猫猫、死亡跑酷", "Popular minigames: BedWars, Hide & Seek, DeathRun"),
            address: "geo.hivebedrock.network",
            port: 19132,
            currentPlayers: 18420,
            maxPlayers: 50000,
            pingStatus: 3, // High
            imageUrl: "id://server-hive",
            isFeatured: true,
          },
          {
            id: "cubecraft",
            name: "CubeCraft Games",
            description: L("空岛战争、蛋战、幸运方块大乱斗", "SkyWars, EggWars, Lucky Islands & Parkour"),
            address: "play.cubecraft.net",
            port: 19132,
            currentPlayers: 9640,
            maxPlayers: 30000,
            pingStatus: 3,
            imageUrl: "id://server-cubecraft",
            isFeatured: true,
          },
          {
            id: "lifeboat",
            name: "Lifeboat Network",
            description: L("生存模式、饥饿游戏与创意建筑", "Survival Mode, Hunger Games & Creative"),
            address: "play.lbsg.net",
            port: 19132,
            currentPlayers: 6215,
            maxPlayers: 25000,
            pingStatus: 2, // Medium
            imageUrl: "id://server-lifeboat",
            isFeatured: true,
          },
        ],
      },
      "vanilla.externalServerWorldList": {
        addedServerId: null,
        externalServerWorlds: [
          {
            id: "ext-1",
            name: L("本地测试基岩服", "Local Bedrock Dev Server"),
            msgOfTheDay: L("基岩版 1.26.71 本地联机测试服务器", "Bedrock 1.26.71 Local Dev Server"),
            address: "127.0.0.1",
            port: 19132,
            currentPlayers: 2,
            maxPlayers: 20,
            pingStatus: 3,
          },
        ],
      },
      "vanilla.lanWorldList": {
        lanWorlds: [
          {
            id: "lan-1",
            name: L("局域网 · 建筑联机世界", "LAN · Builders Co-op"),
            ownerName: "AlexCrafter",
            currentPlayers: 2,
            maxPlayers: 8,
            gameMode: 1,
            isEditorWorld: cfg.entry === "editor-menu.html",
            pingStatus: 3,
          },
        ],
      },
      "vanilla.friendworldlist": {
        friendWorlds: [
          {
            id: "fw-1",
            name: L("Alex 的下界要塞探险", "Alex's Nether Fortress"),
            ownerName: "AlexCrafter",
            ownerXuid: "2535498765432100",
            currentPlayers: 3,
            maxPlayers: 8,
            gameMode: 0,
            isEditorWorld: false,
            pingStatus: 3,
          },
        ],
      },
      "vanilla.worldEditor": {
        worldIsInitialized: true,
        currentWorldId: activeWorld.id,
        isEditorWorld: false,
        get isAchievementsDisabled() {
          const wd = this.worldData;
          if (!wd) return false;
          return (
            wd.general.gameMode === 1 ||
            !!(wd.cheats && wd.cheats.cheatsEnabled) ||
            (Array.isArray(wd.betaFeatures) && wd.betaFeatures.some((f) => !!f.isEnabled))
          );
        },
        get achievementsDisabled() {
          return this.isAchievementsDisabled;
        },
        worldHasBeenLoadedBefore: true,
        loadWorldTaskState: 0, // IDLE
        saveLocalWorldTaskState: 0,
        loadWorldError: null,
        saveLocalWorldError: null,
        worldPreviewImagePath: "id://world-1",
        worldSummary: {
          fileSize: activeWorld.fileSize,
          lastPlayed: activeWorld.lastSaved,
          worldIconPath: "id://world-1",
        },
        worldData: worldDataObj,
        loadWorld(id) {
          const found = worldsById[id] || worldsList[0];
          this.currentWorldId = found.id;
          this.worldIsInitialized = true;
          this.worldHasBeenModified = false;
          this.worldData.general.worldName = found.name;
          this.worldData.general.gameMode = found.gameMode;
          this.worldData.general.difficulty = found.difficulty;
          this.worldData.general.isHardcore = found.isHardcore;
          this.worldPreviewImagePath = found.previewImgPath;
          this.worldSummary.fileSize = found.fileSize;
          this.worldSummary.lastPlayed = found.lastSaved;
          this.worldSummary.worldIconPath = found.previewImgPath;
          this.loadWorldTaskState = 2; // ND.DONE
        },
        closeWorld() {
          this.worldHasBeenModified = false;
        },
        saveLocalWorld() {
          this.worldHasBeenModified = false;
          this.saveLocalWorldError = null;
          this.saveLocalWorldTaskState = 2; // ND.DONE
        },
        clearSaveLocalWorldTaskState() {
          this.saveLocalWorldError = null;
          this.saveLocalWorldTaskState = 0; // ND.IDLE
        },
        addWorld() {},
        reloadWorld() {},
        deleteWorld() {},
      },
      "vanilla.createNewWorld": {
        isEditorWorld: false,
        isCreatingWorld: false,
        consumeResetFlag: false,
        createOnRealmsError: null,
        isRandomSeedAllowed: true,
        worldPreviewImagePath: "id://cnw-preview",
        applyTemplateTaskState: 0,
        inWorldCreation: false,
        worldData: JSON.parse(JSON.stringify(worldDataObj)),
        createWorld() {},
        createOnRealms() {},
        applyTemplate() {
          this.applyTemplateTaskState = 2; // ND.DONE
        },
        resetWorldData() {},
      },
      "vanilla.worldPackages": {
        isInitialized: true,
        isReadyForDownload: true,
        packDownloadTaskState: 0, // ND.IDLE
        packDownloadError: null,
        lastConsultedPackSizesError: null,
        lastConsultedPackSizes: "12.4 MB",
        packDownloadName: "",
        packDownloadProgress: 0,
        packDownloadStatus: 0, // UR.Idle
        worldPacksData: sharedPacksData,
        loadPacksData() {
          this.isInitialized = true;
        },
        saveDirtyWorldPacks() {},
        continuePackActivation() {
          return null;
        },
        continuePackDeactivation() {
          return null;
        },
        getPackSizes() {},
        activatePack(_worldId, packId, packType) {
          return movePack(sharedPacksData, packId, packType, true);
        },
        deactivatePack(_worldId, packId, packType) {
          return movePack(sharedPacksData, packId, packType, false);
        },
        changePackPriority(_worldId, packId, packType, fromIdx, toIdx) {
          reorderPack(sharedPacksData, packId, packType, fromIdx, toIdx);
        },
        getPackSizesReset() {},
        cancelPackDownload() {},
      },
      "vanilla.resourcePacks": {
        status: 0, // Idle
        isReadyForDownload: true,
        get activeTexturePacks() { return sharedPacksData.activeTexturePacks; },
        get availableTexturePacks() { return sharedPacksData.availableTexturePacks; },
        get globalTexturePacks() { return sharedPacksData.globalTexturePacks; },
        get realmsTexturePacks() { return sharedPacksData.realmsTexturePacks; },
        get unownedTexturePacks() { return sharedPacksData.unownedTexturePacks; },
        get activeBehaviorPacks() { return sharedPacksData.activeBehaviorPacks; },
        get availableBehaviorPacks() { return sharedPacksData.availableBehaviorPacks; },
        realmsPlusSupported: true,
        realmsSubscriber: true,
        saveDirtyWorldPacks() {},
        activatePack(packId, packType) {
          return movePack(sharedPacksData, packId, packType, true);
        },
        deactivatePack(packId, packType) {
          return movePack(sharedPacksData, packId, packType, false);
        },
        changePackPriority(packId, packType, fromIdx, toIdx) {
          reorderPack(sharedPacksData, packId, packType, fromIdx, toIdx);
        },
      },
      "vanilla.worldOperations": {
        duplicateWorldTaskState: 0, // ND.IDLE
        duplicateWorldError: null,
        exportWorldTaskState: 0,
        exportWorldStatus: 0, // _R.Idle
        exportWorldResult: null,
        makeWorldInfiniteState: 0, // ND.IDLE
        clearPlayerDataTaskState: 0, // ND.IDLE
        importWorld: { result: null, run() {}, clear() {} },
        startDuplicateWorld() {
          this.duplicateWorldTaskState = 2; // ND.DONE
        },
        clearDuplicateWorldTaskState() {
          this.duplicateWorldTaskState = 0;
          this.duplicateWorldError = null;
        },
        makeWorldInfinite() {
          this.makeWorldInfiniteState = 2;
        },
        clearMakeWorldInfiniteState() {
          this.makeWorldInfiniteState = 0;
        },
        exportWorld() {
          this.exportWorldTaskState = 2;
          this.exportWorldStatus = 2;
        },
        clearExportWorldResult() {
          this.exportWorldResult = null;
          this.exportWorldStatus = 0;
          this.exportWorldTaskState = 0;
        },
        clearPlayerData() {
          this.clearPlayerDataTaskState = 2;
        },
        deleteWorld() {},
        resetClearPlayerData() {
          this.clearPlayerDataTaskState = 0;
        },
        saveScreenshotAsWorldIcon() {},
      },
      "vanilla.RealmWorldUploaderFacet": {
        uploadWorldToRealmTaskState: 0, // ND.IDLE
        uploadWorldToRealmError: null,
        uploadedRealmWorldId: "",
        choosePreviewRealm: false,
        uploadWorldToRealm() {
          this.uploadWorldToRealmTaskState = 2;
        },
        clearUploadWorldToRealmTaskState() {
          this.uploadWorldToRealmTaskState = 0;
          this.uploadWorldToRealmError = null;
        },
      },
      "vanilla.networkWorldJoiner": {
        joinRealmTaskState: 0, // ND.IDLE
        joinRealmResult: null,
        joinWorldResult: null,
        joinRealmFailureData: null,
        joinRealm() {},
        joinWorld() {},
      },
      "vanilla.worldStartup": {
        startLocalWorldResult: null,
        missingPacksToStart: [],
        missingTemplateToStart: "",
        backupThenStartLocalWorld: {
          state: 0, // Idle
          result: null,
        },
        startLocalWorld() {},
        clearStartLocalWorldResult() {},
      },
      "vanilla.worldTransfer": {
        importWorld: {
          state: 0, // Idle
          progress: 0,
          result: null,
          run() {},
          clear() {},
        },
      },
      "vanilla.worldTemplateOperations": {
        downloadingTaskState: 0,
        downloadWorldTemplate() {},
      },
      "vanilla.worldCloudSyncFacet": {
        syncState: 0,
        syncWorldTaskState: 0,
        isCloudSyncEnabled: false,
        syncWorld() {
          this.syncWorldTaskState = 2; // ND.DONE
        },
        clearSyncWorldTaskState() {
          this.syncWorldTaskState = 0;
        },
      },
      "vanilla.simulationDistanceOptions": {
        simulationDistanceOptions: [4, 6, 8, 10, 12],
      },
      "vanilla.seedTemplates": {
        templates: [
          { id: "seed-1", title: L("樱花山谷村庄", "Cherry Blossom Village"), seedValue: "169425801", image: "id://seed-1" },
          { id: "seed-2", title: L("孤岛遗迹海岸", "Survival Island Coast"), seedValue: "-739281642", image: "id://seed-2" },
          { id: "seed-3", title: L("繁茂洞穴峡谷", "Lush Cave Canyon"), seedValue: "884120953", image: "id://seed-3" },
        ],
      },
      "vanilla.flatWorldPresets": {
        presets: {
          ClassicFlat: { layers: [{ material: "grass", height: 1 }, { material: "dirt", height: 2 }, { material: "bedrock", height: 1 }] },
          TunnelersDream: { layers: [{ material: "grass", height: 1 }, { material: "dirt", height: 5 }, { material: "stone", height: 230 }, { material: "bedrock", height: 1 }] },
          WaterWorld: { layers: [{ material: "water", height: 90 }, { material: "sand", height: 5 }, { material: "dirt", height: 5 }, { material: "stone", height: 5 }, { material: "bedrock", height: 1 }] },
          Overworld: { layers: [{ material: "grass", height: 1 }, { material: "dirt", height: 3 }, { material: "stone", height: 59 }, { material: "bedrock", height: 1 }] },
          SnowyKingdom: { layers: [{ material: "snow_layer", height: 1 }, { material: "grass", height: 1 }, { material: "dirt", height: 3 }, { material: "stone", height: 59 }, { material: "bedrock", height: 1 }] },
          BottomlessPit: { layers: [{ material: "grass", height: 1 }, { material: "dirt", height: 3 }, { material: "cobblestone", height: 2 }] },
          Desert: { layers: [{ material: "sand", height: 8 }, { material: "sandstone", height: 52 }, { material: "stone", height: 3 }, { material: "bedrock", height: 1 }] },
          RedstoneReady: { layers: [{ material: "sandstone", height: 116 }, { material: "stone", height: 3 }, { material: "bedrock", height: 1 }] },
          TheVoid: { layers: [{ material: "air", height: 1 }] },
        },
      },
      "vanilla.blockInformation": {
        blockDisplayName: {
          grass: L("草方块", "Grass Block"),
          dirt: L("泥土", "Dirt"),
          bedrock: L("基岩", "Bedrock"),
          stone: L("石头", "Stone"),
          water: L("水", "Water"),
          sand: L("沙子", "Sand"),
          sandstone: L("砂岩", "Sandstone"),
          snow_layer: L("顶层雪", "Snow"),
          cobblestone: L("圆石", "Cobblestone"),
          air: L("空气", "Air"),
        },
      },
      "vanilla.debugSettings": {
        flatNether: false,
        enableGameVersionOverride: false,
        gameVersionOverride: "1.26.71",
        defaultSpawnBiome: true,
        spawnDimensionId: 0,
        spawnBiomeId: 1,
        isBiomeOverrideActive: false,
        biomeOverrideId: 1,
        allBiomes: [
          { id: 1, label: L("平原 (Plains)", "Plains"), dimension: 0 },
          { id: 4, label: L("森林 (Forest)", "Forest"), dimension: 0 },
          { id: 2, label: L("沙漠 (Desert)", "Desert"), dimension: 0 },
          { id: 192, label: L("樱花树林 (Cherry Grove)", "Cherry Grove"), dimension: 0 },
          { id: 8, label: L("下界荒地 (Nether Wastes)", "Nether Wastes"), dimension: 1 },
          { id: 179, label: L("绯红森林 (Crimson Forest)", "Crimson Forest"), dimension: 1 },
          { id: 180, label: L("诡异森林 (Warped Forest)", "Warped Forest"), dimension: 1 },
        ],
      },
      "vanilla.playermessagingservice": {
        status: 2, // LOADED
        data: {
          messages: [
            {
              id: "world-1",
              template: "ImageText",
              header: L("Minecraft 1.26.71 更新公告", "Minecraft 1.26.71 Release Notes"),
              body: L("欢迎体验新版 Ore UI 界面与世界管理功能。", "Welcome to the latest Ore UI interface and world tools."),
              content: L("欢迎体验新版 Ore UI 界面与世界管理功能。", "Welcome to the latest Ore UI interface and world tools."),
              imageUrl: "id://world-1",
              images: [{ id: "Primary", url: "id://world-1", nonAnimatedUrl: "id://world-1", animatedUrl: "", isLoaded: true }],
              buttons: [],
            },
          ],
        },
        reportClick() {},
        reportDismiss() {},
      },
      "vanilla.inbox": {
        unreadCount: 3,
        realmsSubscriber: true,
        marketplacePassSubscriber: true,
        messagingServiceFailed: false,
        settings: {
          showInvitesBadges: true,
          showMessageBadges: true,
          showOnlyFriendInvites: false,
          toggleInvitesBadges() { this.showInvitesBadges = !this.showInvitesBadges; },
          toggleMessageBadges() { this.showMessageBadges = !this.showMessageBadges; },
          toggleOnlyFriendInvites() { this.showOnlyFriendInvites = !this.showOnlyFriendInvites; },
        },
        categoryData: [
          { categoryName: "news", localizedName: L("消息", "News"), imageUrl: "", unreadMessages: 4, canDeleteMessages: true },
          { categoryName: "realms", localizedName: "Realms", imageUrl: "", unreadMessages: 1, canDeleteMessages: true },
          { categoryName: "invites", localizedName: L("邀请", "Invites"), imageUrl: "", unreadMessages: 1, canDeleteMessages: true },
          { categoryName: "marketplacepass", localizedName: "Marketplace Pass", imageUrl: "", unreadMessages: 0, canDeleteMessages: true },
          { categoryName: "feedback", localizedName: L("反馈", "Feedback"), imageUrl: "", unreadMessages: 1, canDeleteMessages: true },
        ],
        inboxMessages: [
          {
            id: "msg-news-1",
            instanceId: "inst-news-1",
            inboxCategory: "news",
            template: "ImageText",
            style: 0,
            invType: 0,
            invStatus: 0,
            giftId: null,
            read: false,
            dateReceived: NOW_SEC - 86400,
            dateString: "2026/12/26",
            sender: "Minecraft",
            senderXuid: "",
            senderProfileImage: null,
            header: L("农场，我甜蜜的农场", "Farm, Sweet Farm"),
            title: L("农场，我甜蜜的农场", "Farm, Sweet Farm"),
            subtitle: L("Minecraft 基岩版 1.26.71 内容精选", "Minecraft Bedrock 1.26.71 Highlights"),
            body: L("探索全新农场装饰、Ore UI 世界管理、设置中心、局内方块容器界面与 DDUI 表单。", "Explore fresh farm content, refreshed Ore UI world management, settings, block actor containers, and DDUI forms."),
            content: L("探索全新农场装饰、Ore UI 世界管理、设置中心、局内方块容器界面与 DDUI 表单。", "Explore fresh farm content, refreshed Ore UI world management, settings, block actor containers, and DDUI forms."),
            imageUrl: "id://world-1",
            images: [{ id: "Primary", url: "id://world-1", nonAnimatedUrl: "id://world-1", animatedUrl: "", isLoaded: true }],
            buttons: [],
          },
          {
            id: "msg-news-2",
            instanceId: "inst-news-2",
            inboxCategory: "news",
            template: "ImageText",
            style: 0,
            invType: 0,
            invStatus: 0,
            giftId: null,
            read: false,
            dateReceived: NOW_SEC - 86400 * 34,
            dateString: "2026/11/23",
            sender: "Minecraft",
            senderXuid: "",
            senderProfileImage: null,
            header: L("听到了吗？音效包已经上线啦！", "Hear That? Sound Packs Are Live!"),
            title: L("听到了吗？音效包已经上线啦！", "Hear That? Sound Packs Are Live!"),
            subtitle: L("Minecraft 市场精选", "Minecraft Marketplace Featured"),
            body: L("立即试听全新的环境与交互音效包，打造更具沉浸感的冒险世界。", "Listen to brand-new ambience and UI sound packs for your worlds."),
            content: L("立即试听全新的环境与交互音效包，打造更具沉浸感的冒险世界。", "Listen to brand-new ambience and UI sound packs for your worlds."),
            imageUrl: "id://world-2",
            images: [{ id: "Primary", url: "id://world-2", nonAnimatedUrl: "id://world-2", animatedUrl: "", isLoaded: true }],
            buttons: [],
          },
          {
            id: "msg-news-2b",
            instanceId: "inst-news-2b",
            inboxCategory: "news",
            template: "ImageText",
            style: 0,
            invType: 0,
            invStatus: 0,
            giftId: null,
            read: false,
            dateReceived: NOW_SEC - 86400 * 34,
            dateString: "2026/11/23",
            sender: "Minecraft",
            senderXuid: "",
            senderProfileImage: null,
            header: L("XBOX 周年快乐!", "Happy XBOX Anniversary!"),
            title: L("XBOX 周年快乐!", "Happy XBOX Anniversary!"),
            subtitle: L("周年特别活动", "Anniversary Celebration"),
            body: L("领取限定角色创建器物品与周年纪念奖励。", "Claim limited Character Creator items and anniversary rewards."),
            content: L("领取限定角色创建器物品与周年纪念奖励。", "Claim limited Character Creator items and anniversary rewards."),
            imageUrl: "id://world-3",
            images: [{ id: "Primary", url: "id://world-3", nonAnimatedUrl: "id://world-3", animatedUrl: "", isLoaded: true }],
            buttons: [],
          },
          {
            id: "msg-news-3",
            instanceId: "inst-news-3",
            inboxCategory: "news",
            template: "ImageText",
            style: 0,
            invType: 0,
            invStatus: 0,
            giftId: null,
            read: false,
            dateReceived: NOW_SEC - 86400 * 60,
            dateString: "2026/10/28",
            sender: "Minecraft",
            senderXuid: "",
            senderProfileImage: null,
            header: L("新内容，新修复", "New Content, New Fixes"),
            title: L("新内容，新修复", "New Content, New Fixes"),
            subtitle: L("版本更新日志", "Release Changelog"),
            body: L("包含多项性能改进、渲染优化与稳定性修复。", "Includes performance improvements, rendering upgrades, and stability fixes."),
            content: L("包含多项性能改进、渲染优化与稳定性修复。", "Includes performance improvements, rendering upgrades, and stability fixes."),
            imageUrl: "id://world-3",
            images: [{ id: "Primary", url: "id://world-3", nonAnimatedUrl: "id://world-3", animatedUrl: "", isLoaded: true }],
            buttons: [],
          },
          {
            id: "msg-news-4",
            instanceId: "inst-news-4",
            inboxCategory: "news",
            template: "ImageText",
            style: 0,
            invType: 0,
            invStatus: 0,
            giftId: null,
            read: true,
            dateReceived: NOW_SEC - 86400 * 63,
            dateString: "2026/10/25",
            sender: "Minecraft",
            senderXuid: "",
            senderProfileImage: null,
            header: L("够胆就来市场逛逛吧", "Dare to Visit the Marketplace"),
            title: L("够胆就来市场逛逛吧", "Dare to Visit the Marketplace"),
            subtitle: L("万圣节精选特辑", "Spooky Marketplace Collection"),
            body: L("发现全新万圣节主题冒险地图、皮肤包与材质包。", "Discover spooky adventure maps, skin packs, and texture packs."),
            content: L("发现全新万圣节主题冒险地图、皮肤包与材质包。", "Discover spooky adventure maps, skin packs, and texture packs."),
            imageUrl: "id://world-4",
            images: [{ id: "Primary", url: "id://world-4", nonAnimatedUrl: "id://world-4", animatedUrl: "", isLoaded: true }],
            buttons: [],
          },
          {
            id: "msg-realms-1",
            instanceId: "inst-realms-1",
            inboxCategory: "realms",
            template: "ImageText",
            style: 0,
            invType: 0,
            invStatus: 0,
            giftId: null,
            read: false,
            dateReceived: NOW_SEC - 3600,
            dateString: "2026/12/27",
            sender: "Minecraft",
            senderXuid: "",
            senderProfileImage: null,
            header: L("星辉筑梦领域有 2 条新故事", "2 New Stories in Starlight Builders Realm"),
            title: L("星辉筑梦领域有 2 条新故事", "2 New Stories in Starlight Builders Realm"),
            subtitle: L("Realms Stories 社区更新", "Realms Stories Community Update"),
            body: L("AlexCrafter 和 NoorArchitect 刚刚在领域故事源中分享了新截图。", "AlexCrafter and NoorArchitect shared new screenshots in Realms Stories."),
            content: L("AlexCrafter 和 NoorArchitect 刚刚在领域故事源中分享了新截图。", "AlexCrafter and NoorArchitect shared new screenshots in Realms Stories."),
            imageUrl: "id://realm-1",
            images: [{ id: "Primary", url: "id://realm-1", nonAnimatedUrl: "id://realm-1", animatedUrl: "", isLoaded: true }],
            buttons: [],
          },
          {
            id: "msg-invite-1",
            instanceId: "inst-invite-1",
            inboxCategory: "invites",
            template: "ImageText",
            style: 0,
            invType: 1, // REALM
            invStatus: 0,
            invitationStatus: 0,
            giftId: null,
            read: false,
            dateReceived: NOW_SEC - 1200,
            dateString: "2026/12/27",
            sender: "AlexCrafter",
            senderXuid: "2535498765432100",
            senderProfileImage: "profile-img://AlexCrafter",
            header: L("来自 AlexCrafter 的领域邀请", "Realm Invite from AlexCrafter"),
            title: L("来自 AlexCrafter 的领域邀请", "Realm Invite from AlexCrafter"),
            subtitle: L("好友生存联机服 · 10 人领域", "Friends Survival Realm · 10-player Realm"),
            body: L("AlexCrafter 邀请你加入「好友生存联机服」，一起来建造下界冰道枢纽吧！", "AlexCrafter invited you to join Friends Survival Realm!"),
            content: L("AlexCrafter 邀请你加入「好友生存联机服」，一起来建造下界冰道枢纽吧！", "AlexCrafter invited you to join Friends Survival Realm!"),
            imageUrl: "id://realm-2",
            images: [{ id: "Primary", url: "id://realm-2", nonAnimatedUrl: "id://realm-2", animatedUrl: "", isLoaded: true }],
            buttons: [],
          },
          {
            id: "msg-feedback-1",
            instanceId: "inst-feedback-1",
            inboxCategory: "feedback",
            template: "ImageText",
            style: 0,
            invType: 0,
            invStatus: 0,
            giftId: null,
            read: false,
            dateReceived: NOW_SEC - 86400 * 2,
            dateString: "2026/12/25",
            sender: "Minecraft",
            senderXuid: "",
            senderProfileImage: null,
            header: L("分享你对新版界面的看法", "Share Feedback on the New UI"),
            title: L("分享你对新版界面的看法", "Share Feedback on the New UI"),
            subtitle: L("Mojang 用户体验调研", "Mojang UX Survey"),
            body: L("感谢体验新版 Ore UI，欢迎随时向我们提供你的使用反馈。", "Thank you for trying the refreshed Ore UI. Let us know what you think!"),
            content: L("感谢体验新版 Ore UI，欢迎随时向我们提供你的使用反馈。", "Thank you for trying the refreshed Ore UI. Let us know what you think!"),
            imageUrl: "id://world-4",
            images: [{ id: "Primary", url: "id://world-4", nonAnimatedUrl: "id://world-4", animatedUrl: "", isLoaded: true }],
            buttons: [],
          },
        ],
        messages: [],
        acceptInvitation() {},
        rejectInvitation() {},
        deleteAllRead() {},
        deleteNotification() {},
        markAllRead() {},
        reloadInvites() {},
        reportClick() {},
        requestMessages() {},
        saveSettings() {},
        setNotificationRead() {},
      },
      "vanilla.notifications": {
        queueSnackbar() {},
      },
      "vanilla.notificationOptions": {
        toastEnabled: true,
        doNotShowEntitlementsWarning: true,
        doNotShowHardcoreModeWarning: true,
        doNotShowPartiesNotSupportedWarning: true,
        doNotShowUnavailableDependenciesBeta: true,
        doNotShowMarioMashUpWarning: true,
      },
      "vanilla.telemetry": {
        fireEventButtonPressed() {},
        fireEventOptionsChanged() {},
        discardTrackedOptions() {},
      },
      "vanilla.connectionErrorInfoFacet": {
        getConnectionErrorInfo() {
          return {
            title: L("连接已断开", "Disconnected from Server"),
            message: L("无法连接到多人游戏世界，请检查网络连接后重试。", "Unable to connect to world. Please check your network and try again."),
            hasLearnMoreLink: true,
            showReconnectButton: true,
          };
        },
        openLearnMoreLink() {},
        tryReconnect() {},
      },
      "vanilla.playerProfile": {
        playerProfiles: [
          {
            data: {
              xuid: "2535412345678901",
              platformId: "",
              xblName: "SteveBuilder",
              platformName: "SteveBuilder",
              offlineName: "SteveBuilder",
              gamertag: "SteveBuilder",
              gamerTag: "SteveBuilder",
              realName: "",
              qrCode: "qr://player-SteveBuilder",
              avatar: "paperdoll://SteveBuilder?width=222&height=294",
              avatarState: 2,
              favoriteStatus: 0,
              playingOnRealmId: "",
              playingOnServerId: "",
              xblProfilePic: "profile-img://SteveBuilder",
              platformProfilePic: "profile-img://SteveBuilder",
              gamerScore: "1,850",
              presence: 1, // Online
              presenceMessage: L("正在游玩 Minecraft", "Playing Minecraft"),
              partyPresence: 0, // NotInParty
              titleName: "Minecraft",
              isCurrentlyPlaying: true,
              isFriend: false,
              isBlocked: false,
              isMuted: false,
              relation: 0, // Self
            },
            state: {
              xblState: 1, // Loaded
              platformState: 1, // Loaded
              xblError: 0, // None
            },
          },
          {
            data: {
              xuid: "2535498765432100",
              platformId: "",
              xblName: "AlexCrafter",
              platformName: "AlexCrafter",
              offlineName: "AlexCrafter",
              gamertag: "AlexCrafter",
              gamerTag: "AlexCrafter",
              realName: "",
              qrCode: "qr://player-AlexCrafter",
              avatar: "paperdoll://AlexCrafter?width=222&height=294",
              avatarState: 2,
              favoriteStatus: 1,
              playingOnRealmId: "realm-1",
              playingOnServerId: "",
              xblProfilePic: "profile-img://AlexCrafter",
              platformProfilePic: "profile-img://AlexCrafter",
              gamerScore: "2,420",
              presence: 1,
              presenceMessage: L("正在玩 翡翠山谷生存", "Playing Emerald Valley Survival"),
              partyPresence: 0,
              titleName: "Minecraft",
              isCurrentlyPlaying: true,
              isFriend: true,
              isBlocked: false,
              isMuted: false,
              relation: 1, // TwoWayFriend
            },
            state: { xblState: 1, platformState: 1, xblError: 0 },
          },
          {
            data: {
              xuid: "2535498765432101",
              platformId: "",
              xblName: "NoorArchitect",
              platformName: "NoorArchitect",
              offlineName: "NoorArchitect",
              gamertag: "NoorArchitect",
              gamerTag: "NoorArchitect",
              realName: "",
              qrCode: "qr://player-NoorArchitect",
              avatar: "paperdoll://NoorArchitect?width=222&height=294",
              avatarState: 2,
              favoriteStatus: 2,
              playingOnRealmId: "",
              playingOnServerId: "",
              xblProfilePic: "profile-img://NoorArchitect",
              platformProfilePic: "profile-img://NoorArchitect",
              gamerScore: "1,610",
              presence: 1,
              presenceMessage: L("正在建造红石城堡", "Building Redstone Castle"),
              partyPresence: 0,
              titleName: "Minecraft",
              isCurrentlyPlaying: true,
              isFriend: true,
              isBlocked: false,
              isMuted: false,
              relation: 1,
            },
            state: { xblState: 1, platformState: 1, xblError: 0 },
          },
          {
            data: {
              xuid: "2535498765432102",
              platformId: "",
              xblName: "KaiExplorer",
              platformName: "KaiExplorer",
              offlineName: "KaiExplorer",
              gamertag: "KaiExplorer",
              gamerTag: "KaiExplorer",
              realName: "",
              qrCode: "qr://player-KaiExplorer",
              avatar: "paperdoll://KaiExplorer?width=222&height=294",
              avatarState: 2,
              favoriteStatus: 2,
              playingOnRealmId: "",
              playingOnServerId: "",
              xblProfilePic: "profile-img://KaiExplorer",
              platformProfilePic: "profile-img://KaiExplorer",
              gamerScore: "980",
              presence: 3, // Offline
              presenceMessage: L("离线", "Offline"),
              partyPresence: 0,
              titleName: "Minecraft",
              isCurrentlyPlaying: false,
              isFriend: true,
              isBlocked: false,
              isMuted: false,
              relation: 1,
            },
            state: { xblState: 1, platformState: 1, xblError: 0 },
          },
        ],
        subscribeToProfile(xuid, platformId) {
          if (!xuid && !platformId) return;
          const exists = this.playerProfiles.some(
            (p) => (xuid && p.data.xuid === xuid) || (platformId && p.data.platformId === platformId)
          );
          if (!exists) {
            const name = "Player_" + String(xuid || platformId).slice(-4);
            this.playerProfiles.push({
              data: {
                xuid: xuid || "",
                platformId: platformId || "",
                xblName: name,
                platformName: name,
                gamertag: name,
                qrCode: "qr://player-" + name,
                xblProfilePic: "profile-img://" + name,
                platformProfilePic: "profile-img://" + name,
                presence: 1,
                presenceMessage: L("在线", "Online"),
                partyPresence: 0,
                titleName: "Minecraft",
                relation: 3,
              },
              state: { xblState: 1, platformState: 1, xblError: 0 },
            });
          }
        },
        refetchProfile() {},
        subscribeToOrRefetchProfile(xuid, platformId) {
          this.subscribeToProfile(xuid, platformId);
        },
      },
      "vanilla.playerPrivacy": {
        loaded: true,
        data: { viewTargetProfile: true },
        load() {},
      },
      "vanilla.playerStatistics": {
        loaded: true,
        status: 1,
        data: [
          {
            name: "MinutesPlayed",
            icon: "clock",
            label: L("游玩时长", "Time Played"),
            valueRaw: 238,
            valueDisplay: L("238 小时", "238 hrs"),
            valueNarration: L("238 小时", "238 hours"),
            currentUserValueRaw: 238,
            currentUserValueDisplay: L("238 小时", "238 hrs"),
            currentUserValueNarration: L("238 小时", "238 hours"),
          },
          {
            name: "BlocksBrokenTotal",
            icon: "pickaxe",
            label: L("破坏方块", "Blocks Broken"),
            valueRaw: 86420,
            valueDisplay: "86,420",
            valueNarration: "86,420",
            currentUserValueRaw: 86420,
            currentUserValueDisplay: "86,420",
            currentUserValueNarration: "86,420",
          },
          {
            name: "MobKilled.IsMonster.1",
            icon: "sword",
            label: L("击杀怪物", "Monsters Defeated"),
            valueRaw: 3145,
            valueDisplay: "3,145",
            valueNarration: "3,145",
            currentUserValueRaw: 3145,
            currentUserValueDisplay: "3,145",
            currentUserValueNarration: "3,145",
          },
          {
            name: "DistanceTravelled",
            icon: "boots",
            label: L("探索距离", "Distance Travelled"),
            valueRaw: 412900,
            valueDisplay: "412.9 km",
            valueNarration: "412.9 km",
            currentUserValueRaw: 412900,
            currentUserValueDisplay: "412.9 km",
            currentUserValueNarration: "412.9 km",
          },
        ],
        load() {},
      },
      "vanilla.achievements": {
        status: 1, // LOADED
        data: {
          achievementsUnlocked: 3,
          maxAchievements: 6,
          currentGamerScore: 80,
          maxGamerScore: 180,
          achievements: [
            {
              id: "ach-1",
              platformIndependentId: "ach-1",
              name: L("打开物品栏", "Taking Inventory"),
              description: L("打开你的物品栏。", "Open your inventory."),
              gamerScore: 10,
              isLocked: false,
              progress: 100,
              hasReward: true,
              isRewardOwned: true,
              rewardName: L("冒险家披风", "Adventurer Cape"),
              rewardImage: "geo-item://chest",
              dateUnlocked: NOW_SEC - 86400 * 30,
              trackedByUser: 0,
              suggestedOrder: 1,
              category: "gettingstarted",
              image: "id://world-1",
              imageUrl: "id://world-1",
            },
            {
              id: "ach-2",
              platformIndependentId: "ach-2",
              name: L("钻石！", "DIAMONDS!"),
              description: L("用你的铁镐获取钻石。", "Acquire diamonds with your iron tools."),
              gamerScore: 20,
              isLocked: false,
              progress: 100,
              hasReward: false,
              isRewardOwned: false,
              dateUnlocked: NOW_SEC - 86400 * 7,
              trackedByUser: 0,
              suggestedOrder: 2,
              category: "mining",
              image: "id://ach-item-diamond",
              imageUrl: "id://ach-item-diamond",
            },
            {
              id: "ach-5",
              platformIndependentId: "ach-5",
              name: L("整装待发", "Cover Me With Diamonds"),
              description: L("装备全套钻石盔甲。", "Equip a full set of diamond armor."),
              gamerScore: 50,
              isLocked: false,
              progress: 100,
              hasReward: true,
              isRewardOwned: true,
              rewardName: L("钻石胸甲饰品", "Diamond Chestplate Charm"),
              rewardImage: "geo-item://diamond_chestplate",
              dateUnlocked: NOW_SEC - 86400 * 3,
              trackedByUser: 0,
              suggestedOrder: 3,
              category: "gearup",
              image: "id://ach-item-diamond_chestplate",
              imageUrl: "id://ach-item-diamond_chestplate",
            },
            {
              id: "ach-3",
              platformIndependentId: "ach-3",
              name: L("狙击手对决", "Sniper Duel"),
              description: L("在 50 米外用箭杀死一只骷髅。", "Kill a skeleton with an arrow from more than 50 meters."),
              gamerScore: 30,
              isLocked: true,
              progress: 60,
              hasReward: true,
              isRewardOwned: false,
              rewardName: L("神射手徽章", "Sharpshooter Emblem"),
              rewardImage: "geo-item://bow_standby",
              dateUnlocked: 0,
              trackedByUser: 1,
              suggestedOrder: 4,
              category: "combat",
              image: "id://ach-item-bow_standby",
              imageUrl: "id://ach-item-bow_standby",
            },
            {
              id: "ach-6",
              platformIndependentId: "ach-6",
              name: L("铁道大亨", "On A Rail"),
              description: L("乘矿车沿直线行驶至少 500 米。", "Travel by minecart at least 500m in a single direction."),
              gamerScore: 20,
              isLocked: true,
              progress: 40,
              hasReward: false,
              isRewardOwned: false,
              dateUnlocked: 0,
              trackedByUser: 1,
              suggestedOrder: 5,
              category: "redstone",
              image: "id://ach-item-redstone_dust",
              imageUrl: "id://ach-item-redstone_dust",
            },
            {
              id: "ach-4",
              platformIndependentId: "ach-4",
              name: L("解放末地", "Free the End"),
              description: L("祝你好运。", "Good luck."),
              gamerScore: 50,
              isLocked: true,
              progress: 0,
              hasReward: true,
              isRewardOwned: false,
              rewardName: L("末影龙面具", "Ender Dragon Mask"),
              rewardImage: "geo-item://ender_pearl",
              dateUnlocked: 0,
              trackedByUser: 0,
              suggestedOrder: 6,
              category: "theend",
              image: "id://ach-item-ender_pearl",
              imageUrl: "id://ach-item-ender_pearl",
            },
          ],
        },
        setTrackedStatus(id, status) {
          const item = this.data.achievements.find((a) => a.id === id);
          if (item) item.trackedByUser = status;
        },
      },
      "vanilla.playerAchievements": {
        status: 1, // LOADED
        data: {
          achievementsUnlocked: 3,
          maxAchievements: 6,
          currentGamerScore: 80,
          maxGamerScore: 180,
          achievements: [
            {
              id: "ach-1",
              platformIndependentId: "ach-1",
              name: L("打开物品栏", "Taking Inventory"),
              description: L("打开你的物品栏。", "Open your inventory."),
              gamerScore: 10,
              isLocked: false,
              progress: 100,
              hasReward: true,
              isRewardOwned: true,
              rewardName: L("冒险家披风", "Adventurer Cape"),
              rewardImage: "geo-item://chest",
              dateUnlocked: NOW_SEC - 86400 * 30,
              trackedByUser: 0,
              suggestedOrder: 1,
              image: "id://world-1",
              imageUrl: "id://world-1",
            },
            {
              id: "ach-2",
              platformIndependentId: "ach-2",
              name: L("钻石！", "DIAMONDS!"),
              description: L("用你的铁镐获取钻石。", "Acquire diamonds with your iron tools."),
              gamerScore: 20,
              isLocked: false,
              progress: 100,
              hasReward: false,
              isRewardOwned: false,
              dateUnlocked: NOW_SEC - 86400 * 7,
              trackedByUser: 0,
              suggestedOrder: 2,
              image: "id://ach-item-diamond",
              imageUrl: "id://ach-item-diamond",
            },
            {
              id: "ach-5",
              platformIndependentId: "ach-5",
              name: L("整装待发", "Cover Me With Diamonds"),
              description: L("装备全套钻石盔甲。", "Equip a full set of diamond armor."),
              gamerScore: 50,
              isLocked: false,
              progress: 100,
              hasReward: true,
              isRewardOwned: true,
              rewardName: L("钻石胸甲饰品", "Diamond Chestplate Charm"),
              rewardImage: "geo-item://diamond_chestplate",
              dateUnlocked: NOW_SEC - 86400 * 3,
              trackedByUser: 0,
              suggestedOrder: 3,
              image: "id://ach-item-diamond_chestplate",
              imageUrl: "id://ach-item-diamond_chestplate",
            },
          ],
        },
        load() {},
      },
      "vanilla.achievementCategories": {
        standardCategoryData: [
          { id: "gettingstarted", name: L("入门指南", "Getting Started"), achievements: ["ach-1"] },
          { id: "mining", name: L("采矿探险", "Mining"), achievements: ["ach-2"] },
          { id: "gearup", name: L("装备升级", "Gear Up"), achievements: ["ach-5"] },
          { id: "combat", name: L("战斗挑战", "Combat"), achievements: ["ach-3"] },
          { id: "redstone", name: L("红石工程", "Redstone"), achievements: ["ach-6"] },
          { id: "theend", name: L("末地征途", "The End"), achievements: ["ach-4"] },
        ],
        releaseCategoryData: [],
      },
      "vanilla.screenshotGallery": {
        count: 4,
        maxScreenshots: 100,
        undownloadedCount: 0,
        isLoadGalleryInProgress: false,
        isLoadingCount: false,
        isLoadingFeaturedScreenshot: false,
        isAddFeaturedImageInProgress: false,
        isAddShowcasedImageInProgress: false,
        loadGalleryError: 0, // None
        deleteScreenshotsError: 0, // None
        modifyShowcaseGalleryError: 0, // None
        featuredScreenshot: "id://world-1",
        screenshots: [
          { id: "shot-1", thumbnail: "id://world-1", filePath: "id://world-1", imagePath: "id://world-1", captureTime: NOW_SEC - 3600, lastModifiedTime: NOW_SEC - 3600, captureTimeLabel: "2026-12-27", featured: true, showcased: true, isFeatured: true, loadingImage: false },
          { id: "shot-2", thumbnail: "id://world-2", filePath: "id://world-2", imagePath: "id://world-2", captureTime: NOW_SEC - 86400, lastModifiedTime: NOW_SEC - 86400, captureTimeLabel: "2026-12-26", featured: false, showcased: true, isFeatured: false, loadingImage: false },
          { id: "shot-3", thumbnail: "id://world-3", filePath: "id://world-3", imagePath: "id://world-3", captureTime: NOW_SEC - 86400 * 3, lastModifiedTime: NOW_SEC - 86400 * 3, captureTimeLabel: "2026-12-24", featured: false, showcased: false, isFeatured: false, loadingImage: false },
          { id: "shot-4", thumbnail: "id://world-4", filePath: "id://world-4", imagePath: "id://world-4", captureTime: NOW_SEC - 86400 * 6, lastModifiedTime: NOW_SEC - 86400 * 6, captureTimeLabel: "2026-12-21", featured: false, showcased: false, isFeatured: false, loadingImage: false },
        ],
        addScreenshotToShowcase() {},
        removeShowcasedScreenshot() {},
        deleteScreenshots() {},
        clearDeleteScreenshotsError() {},
        clearLoadGalleryError() {},
        clearModifyShowcaseGalleryError() {},
        retryLoadGallery() {},
      },
      "vanilla.playerShowcasedGallery": {
        count: 2,
        maxScreenshots: 5,
        isLoadingCount: false,
        isLoadingFeaturedScreenshot: false,
        isLoadingScreenshots: false,
        featuredScreenshot: "id://world-1",
        screenshots: [
          { id: "shot-1", image: "id://world-1", thumbnail: "id://world-1", filePath: "id://world-1", imagePath: "id://world-1", captureTime: NOW_SEC - 3600, lastModifiedTime: NOW_SEC - 3600, captureTimeLabel: "2026-12-27", featured: true, showcased: true, loadingImage: false },
          { id: "shot-2", image: "id://world-2", thumbnail: "id://world-2", filePath: "id://world-2", imagePath: "id://world-2", captureTime: NOW_SEC - 86400, lastModifiedTime: NOW_SEC - 86400, captureTimeLabel: "2026-12-26", featured: false, showcased: true, loadingImage: false },
        ],
        loadCount() {},
        loadFeaturedScreenshot() {},
        loadGallery() {},
        loadShowcasedScreenshot() {},
      },
      "vanilla.playerSocialManager": {
        addFriend() {},
        removeFriend() {},
        block() {},
        unblock() {},
        favorite() {},
        unfavorite() {},
        mute() {},
        unmute() {},
        showXboxProfileCard() {},
      },
      "vanilla.realmsWorldContextQueries": {
        realmId: "realm-1",
        realmName: L("星辉筑梦领域", "Starlight Builders Realm"),
        realmOwnerId: "2535412345678901",
        activeSlotIndex: "0",
        closed: false,
        daysLeft: 24,
        defaultPermission: "1",
        expired: false,
        friendlyId: "STAR-1001",
        full: false,
        onlinePlayerCount: 3,
        result: 0, // Success
        state: 3, // WORLD_AVAILABLE
        fetchRealmsWorld() {},
      },
      "vanilla.realmsWorldContextCommands": {
        fetchRealmsWorld() {},
        reset() {},
      },
      "vanilla.realmSlots": {
        activeSlotIndex: 0,
        selectedRealmName: L("星辉筑梦领域", "Starlight Builders Realm"),
        isLoading: false,
        isSlotSelected: true,
        isShowingConfirmationModal: false,
        didFailToActivateSlot: false,
        didFailToQuerySelectedRealmDetails: false,
        status: 0, // Idle
        realmSlots: [
          { id: 0, name: L("槽位 1 · 翡翠山谷主城", "Slot 1 · Emerald Valley"), worldName: L("翡翠山谷主城", "Emerald Valley Citadel"), slotImage: "id://world-1", previewImgPath: "id://world-1", gameMode: 0, difficulty: 2, isActive: true, isEmpty: false, empty: false, hardcore: false },
          { id: 1, name: L("槽位 2 · 红石工坊", "Slot 2 · Redstone Lab"), worldName: L("红石工坊", "Redstone Lab"), slotImage: "id://world-2", previewImgPath: "id://world-2", gameMode: 1, difficulty: 0, isActive: false, isEmpty: false, empty: false, hardcore: false },
          { id: 2, name: L("槽位 3 · 冒险剧本", "Slot 3 · Adventure Map"), worldName: L("冒险剧本", "Adventure Map"), slotImage: "id://world-4", previewImgPath: "id://world-4", gameMode: 2, difficulty: 2, isActive: false, isEmpty: false, empty: false, hardcore: false },
        ],
        activateSlot() {},
        confirm() {},
        getSelectedRealmDetails() {},
        reset() {},
        selectSlot() {},
      },
      "vanilla.realmsStories.realmData": {
        name: L("星辉筑梦领域", "Starlight Builders Realm"),
        ownerXuid: "2535412345678901",
        isFetchingRealmWorld: false,
        isRealmWorldValid: true,
        isHardcore: false,
        userXuid: "2535412345678901",
      },
      "vanilla.realmsStories.stories": {
        name: L("星辉筑梦领域", "Starlight Builders Realm"),
        state: 3, // WORLD_AVAILABLE
        storiesFirstPageReady: true,
        storiesStatus: 2, // gR.Success
        eventsStatus: 2, // gR.Success
        postStoryStatus: 0, // ER.Idle
        mostRecentStoriesViewed: false,
        pageLength: 10,
        totalStories: 3,
        unreadStoryCount: 2,
        events: [
          {
            id: "evt-1",
            type: 0,
            title: L("击败末影龙", "Defeated the Ender Dragon"),
            body: L("SteveBuilder 与 AlexCrafter 共同解放了末地！", "SteveBuilder & AlexCrafter freed the End!"),
            creationTime: NOW_SEC - 3600 * 6,
            authorXuid: "2535412345678901",
            players: ["2535412345678901", "2535498765432100"],
            hasViewed: true,
          },
        ],
        stories: [
          {
            id: "story-1",
            body: L("今天和 Alex 一起完成了翡翠山谷主城钟楼和自动村民交易所！", "Finished the Emerald Valley Citadel bell tower and villager trading hall with Alex today!"),
            authorXuid: "2535412345678901",
            image: "id://shot-1",
            imageStatus: 2,
            isEvent: false,
            isEventLoaded: true,
            creationTime: NOW_SEC - 1800,
            timePosted: "2026/12/27",
            totalLikes: 6,
            totalComments: 2,
            hasLiked: true,
            hasViewed: false,
            isNew: true,
            type: 0,
            reportToXboxStatus: 0, // ER.Idle
            reportToClubOwnerStatus: 0, // ER.Idle
            deleteStatus: 0,
            toggleLikeStatus: 0,
            setViewedStatus() {},
          },
          {
            id: "story-2",
            body: L("下界冰道枢纽已全线贯通，去末地要塞只要 45 秒！", "Nether ice-boat highway hub is complete — 45 seconds to the End Stronghold!"),
            authorXuid: "2535498765432100",
            image: "id://shot-2",
            imageStatus: 2,
            isEvent: false,
            isEventLoaded: true,
            creationTime: NOW_SEC - 14400,
            timePosted: "2026/12/27",
            totalLikes: 4,
            totalComments: 1,
            hasLiked: false,
            hasViewed: false,
            isNew: true,
            type: 0,
            reportToXboxStatus: 0,
            reportToClubOwnerStatus: 0,
            deleteStatus: 0,
            toggleLikeStatus: 0,
            setViewedStatus() {},
          },
          {
            id: "story-3",
            body: L("Noor 搭建了全自动甘蔗与骨粉农场，欢迎大家来领资源。", "Noor built an automatic sugarcane & bonemeal farm — help yourselves!"),
            authorXuid: "2535498765432101",
            image: "id://shot-3",
            imageStatus: 2,
            isEvent: false,
            isEventLoaded: true,
            creationTime: NOW_SEC - 86400,
            timePosted: "2026/12/26",
            totalLikes: 5,
            totalComments: 0,
            hasLiked: true,
            hasViewed: true,
            isNew: false,
            type: 0,
            reportToXboxStatus: 0,
            reportToClubOwnerStatus: 0,
            deleteStatus: 0,
            toggleLikeStatus: 0,
            setViewedStatus() {},
          },
        ],
      },
      "vanilla.realmsStories.players": {
        fetchMembersStatus: 2, // gR.Success
        fetchOnlineMembersStatus: 2, // gR.Success
        players: [
          { xuid: "2535412345678901", gamertag: "SteveBuilder", gamerTag: "SteveBuilder", gamerIcon: "profile-img://SteveBuilder", isOnline: true, isInRealm: true, isOwner: true, permission: 3, role: 2, realmStoriesRole: 3, realmsRole: 2, fetchProfileStatus: 2, hasOptedIn: true, hasAccepted: true, lastSeenTime: NOW_SEC },
          { xuid: "2535498765432100", gamertag: "AlexCrafter", gamerTag: "AlexCrafter", gamerIcon: "profile-img://AlexCrafter", isOnline: true, isInRealm: true, isOwner: false, permission: 2, role: 1, realmStoriesRole: 2, realmsRole: 1, fetchProfileStatus: 2, hasOptedIn: true, hasAccepted: true, lastSeenTime: NOW_SEC - 60 },
          { xuid: "2535498765432101", gamertag: "NoorArchitect", gamerTag: "NoorArchitect", gamerIcon: "profile-img://NoorArchitect", isOnline: true, isInRealm: false, isOwner: false, permission: 2, role: 0, realmStoriesRole: 1, realmsRole: 0, fetchProfileStatus: 2, hasOptedIn: true, hasAccepted: true, lastSeenTime: NOW_SEC - 1200 },
          { xuid: "2535498765432102", gamertag: "KaiExplorer", gamerTag: "KaiExplorer", gamerIcon: "profile-img://KaiExplorer", isOnline: false, isInRealm: false, isOwner: false, permission: 1, role: 0, realmStoriesRole: 1, realmsRole: 0, fetchProfileStatus: 2, hasOptedIn: true, hasAccepted: true, lastSeenTime: NOW_SEC - 43200 },
        ],
      },
      "vanilla.realmsStories.comments": {
        postCommentStatus: 0,
        comments: [
          { id: "cmt-1", parentId: "story-1", authorXuid: "2535498765432100", body: L("钟楼夜景太棒了！", "The bell tower looks awesome at night!"), creationTime: NOW_SEC - 900 },
          { id: "cmt-2", parentId: "story-1", authorXuid: "2535498765432101", body: L("今晚来接上红石报时电路！", "Adding a redstone chime circuit tonight!"), creationTime: NOW_SEC - 300 },
        ],
      },
      "vanilla.realmsStories.sessions": {
        fetchSessionStatus: 2,
        sessions: [
          { xuid: "2535412345678901", startTime: NOW_SEC - 7200, endTime: NOW_SEC - 1800, isActive: true },
          { xuid: "2535498765432100", startTime: NOW_SEC - 6000, endTime: NOW_SEC - 1200, isActive: true },
        ],
      },
      "vanilla.realmsStories.settings": {
        currentFetchState: 2, // Success
        currentPostState: 0, // Idle
        playerOptIn: 0, // OptedIn
        realmCoordinatesStatus: true,
        realmEventsStatus: true,
        realmNotificationsStatus: true,
        realmTimelineStatus: true,
        timelineRequiredStatus: 0,
      },
      "vanilla.realmsStories.persistentData": {
        commentInProgressBody: "",
        currentMemberFilterOption: 0,
        currentMemberSearchText: "",
        currentMemberSortOption: 0,
        currentStoryId: "story-1",
        newPostAvailable: false,
        postInProgressBody: "",
        postStoryStatus: 0,
        storyScreenshotSelectionFilePath: "",
      },
      "vanilla.realmsStories.reports": {
        hasDeleted: 0,
        pageLength: 10,
        reports: [
          {
            id: "report-1",
            feedItemId: "story-1",
            reportCount: 1,
            reporterXuids: ["2535498765432100"],
            authorXuid: "2535498765432101",
            body: L("示例举报审核记录", "Sample moderation report entry"),
            image: "id://shot-1",
            imageStatus: 2,
            isEvent: false,
            isComment: false,
            deleteStatus: 0,
            reportStatus: 2,
            reportToXboxStatus: 0,
            creationTime: NOW_SEC - 3600,
            timePosted: "2026/12/27",
            timePostedNarration: "2026/12/27",
          },
        ],
        storiesStatus: 2,
        totalStories: 1,
      },
      "vanilla.realmsWorldPackEditorQueries": {
        availableBehaviorPacks: [],
        availableResourcePacks: [],
        globalResourcePacks: [],
        marketplacePassResourcePacks: [],
        selectedResourcePacks: [],
        marketplacePackDownloadStatus: null,
        isLoading: false,
      },
      "vanilla.marketplacePassWorldTemplateList": {
        refreshTaskState: 0,
        marketplacePassWorldTemplates: [
          {
            id: "mpp-tpl-1",
            packId: "mpp-tpl-1",
            name: L("天空岛屿生存", "Skyblock Oasis"),
            title: L("天空岛屿生存", "Skyblock Oasis"),
            creatorName: "Mojang Studios",
            description: L("Marketplace Pass 精选空岛挑战模板", "Curated Marketplace Pass Skyblock world template"),
            imageUrl: "id://tpl-skyblock",
            thumbnailPath: "id://tpl-skyblock",
            storeCatalogCategory: 0,
          },
          {
            id: "mpp-tpl-2",
            packId: "mpp-tpl-2",
            name: L("机械蒸汽之城", "Steampunk Metropolis"),
            title: L("机械蒸汽之城", "Steampunk Metropolis"),
            creatorName: "Noxcrew",
            description: L("探索齿轮飞艇与蒸汽铁路大都市", "Explore airships and steam railways in a sprawling city"),
            imageUrl: "id://tpl-steampunk",
            thumbnailPath: "id://tpl-steampunk",
            storeCatalogCategory: 0,
          },
          {
            id: "mpp-tpl-3",
            packId: "mpp-tpl-3",
            name: L("恐龙生态保护区", "Jurassic Reserve"),
            title: L("恐龙生态保护区", "Jurassic Reserve"),
            creatorName: "PixelHeads",
            description: L("建造并管理你的史前生物公园", "Build and manage your prehistoric wildlife park"),
            imageUrl: "id://tpl-dino",
            thumbnailPath: "id://tpl-dino",
            storeCatalogCategory: 0,
          },
        ],
        clearRefreshTaskState() {},
        refreshOffers() {},
      },
      "vanilla.featuredWorldTemplateList": {
        refreshTaskState: 0,
        seeMoreFeaturedRouteData: { pageId: "featured-templates", title: L("精选模板", "Featured Templates") },
        featuredWorldTemplates: [
          {
            id: "feat-tpl-1",
            packId: "feat-tpl-1",
            name: L("樱花温泉小镇", "Sakura Onsen Village"),
            title: L("樱花温泉小镇", "Sakura Onsen Village"),
            creatorName: "KuroBuild",
            imageUrl: "id://tpl-sakura",
            thumbnailPath: "id://tpl-sakura",
          },
          {
            id: "feat-tpl-2",
            packId: "feat-tpl-2",
            name: L("海盗群岛奇航", "Pirate Archipelago"),
            title: L("海盗群岛奇航", "Pirate Archipelago"),
            creatorName: "BlockWorks",
            imageUrl: "id://tpl-pirate",
            thumbnailPath: "id://tpl-pirate",
          },
        ],
        clearRefreshTaskState() {},
        refreshOffers() {},
      },
      "vanilla.ownedWorldTemplateList": {
        ownedTemplateWorldList: [
          {
            id: "owned-tpl-1",
            name: L("经典红石测试场", "Classic Redstone Arena"),
            description: L("已拥有的超平坦红石实验模板", "Owned flat redstone testing template"),
            imageUrl: "id://world-2",
            ownedWorldTemplateData: { isLocked: false, packId: "owned-tpl-1" },
          },
        ],
      },
      "vanilla.offerRepository": {
        isFinishedQueryingProducts: true,
        isFinishedQueryingProductsAndPurchases: true,
        isRealmsCoreOfferAvailable: true,
        isRealmsPlusOfferAvailable: true,
        isRealmsTrialOfferAvailable: true,
        coreSubscriptionPrice: "$3.99/mo",
        coreSubscriptionTerms: L("最多 2 名玩家同时在线", "Up to 2 simultaneous players"),
        coreSubscriptionTermsExtra: "",
        plusSubscriptionPrice: "$7.99/mo",
        plusSubscriptionTerms: L("最多 10 名玩家同时在线 + 150+ 内容库", "Up to 10 players + 150+ Marketplace Pass packs"),
        plusSubscriptionTermsExtra: "",
        storeId: "windows-store",
      },
      "vanilla.RealmsPDPFacet": {
        isRealmsTrialAvailable: true,
      },
      "vanilla.realmsSubscriptionsData": {
        canBuyCoreRealm: true,
        canBuyPlusRealm: true,
        state: 3, // DONE
        subscriptions: [
          { productVariantId: "realms-plus-10", realmId: "realm-1" },
        ],
      },
      "vanilla.share": {
        isShareSupported: true,
        share() {},
        shareFile() {},
      },
      "vanilla.clipboard": {
        isClipboardCopySupported: true,
        copyToClipboard(text) {
          if (global.navigator && global.navigator.clipboard && typeof global.navigator.clipboard.writeText === "function") {
            try { global.navigator.clipboard.writeText(String(text || "")).catch(function () {}); } catch (_e) {}
          }
        },
      },
      "vanilla.profanityFilter": {
        isProfanityInString() { return false; },
      },
      "vanilla.webBrowserFacet": {
        useBetaFeedbackQr: false,
        openBetaFeedbackQr() {},
        openLink() {},
        openLinkWithParams() {},
        openManageSubscriptionsStoreLink() {},
      },
      "vanilla.resourcePackOverrides": {
        lastUpdated: 1,
        definitions: [],
        overrides: {},
      },

      // Editor-Project Legacy Facets
      "vanilla.editor": {
        editorMode: 1, // KC.Tool
        canShowModeShortcutToast: false,
        getCursorBlockName: () => "minecraft:grass_block",
        navigateUri() {},
        openPauseMenu() {},
        openRealmsHub() {},
        setEditorMode(m) {
          this.editorMode = m;
        },
      },
      "vanilla.editorSettings": {
        fontZoom: 100,
        currentThemeId: "minecraft:editor:theme:dark",
        themesMap: {
          "minecraft:editor:theme:dark": EDITOR_DARK_THEME,
        },
        isEditorMode: true,
        selectedTool: "editor:modalTool:selection",
        selectedOperator: 1, // Create
        addNewTheme() {},
        updateThemeColor() {},
        deleteTheme() {},
        getKey: () => "",
        setKey() {},
        setKeys() {},
        hasKey: () => false,
      },
      "vanilla.editorInputBinding": {
        keyBindings: {
          "global.editor": {
            "editor:keyBinding:toggleMode": { key: 9, modifier: 0, inputType: 0, actionId: "editor:keyBinding:toggleMode" },
            "editor:keyBinding:openConsole": { key: 192, modifier: 0, inputType: 0, actionId: "editor:keyBinding:openConsole" },
          },
        },
        mouseBindings: {},
        registerKeyBinding() {},
      },
      "vanilla.editorInputState": {
        isViewportFocused: false,
        keyBindingStates: {},
        cursorIconStates: {
          "editor:modalTool:selection": 0,
          "global.blocking.client": 0,
          "global.blocking.server": 0,
          "global.toolMode": 0,
          "local.toolMode.viewport": 0,
        },
        setViewportFocus(v) {
          this.isViewportFocused = !!v;
        },
      },
      "vanilla.editorBlockPalette": {
        activePaletteSelectedItemIndex: 0,
        activePalette: {
          id: "default-palette",
          name: L("默认方块调色板", "Default Palette"),
          displayName: L("默认方块调色板", "Default Palette"),
          itemList: [
            { type: 0, blockName: "minecraft:grass_block", displayName: L("草方块", "Grass Block") },
            { type: 0, blockName: "minecraft:stone", displayName: L("石头", "Stone") },
            { type: 0, blockName: "minecraft:oak_planks", displayName: L("橡木木板", "Oak Planks") },
            { type: 0, blockName: "minecraft:glass", displayName: L("玻璃", "Glass") },
            { type: 0, blockName: "minecraft:brick_block", displayName: L("红砖块", "Bricks") },
            { type: 0, blockName: "minecraft:glowstone", displayName: L("荧石", "Glowstone") },
            { type: 0, blockName: "minecraft:quartz_block", displayName: L("石英块", "Block of Quartz") },
            { type: 0, blockName: "minecraft:iron_block", displayName: L("铁块", "Block of Iron") },
            { type: 0, blockName: "minecraft:redstone_lamp", displayName: L("红石灯", "Redstone Lamp") },
          ],
        },
        paletteList: [
          {
            id: "default-palette",
            name: L("默认方块调色板", "Default Palette"),
            displayName: L("默认方块调色板", "Default Palette"),
            itemList: [
              { type: 0, blockName: "minecraft:grass_block", displayName: L("草方块", "Grass Block") },
              { type: 0, blockName: "minecraft:stone", displayName: L("石头", "Stone") },
              { type: 0, blockName: "minecraft:oak_planks", displayName: L("橡木木板", "Oak Planks") },
              { type: 0, blockName: "minecraft:glass", displayName: L("玻璃", "Glass") },
              { type: 0, blockName: "minecraft:brick_block", displayName: L("红砖块", "Bricks") },
              { type: 0, blockName: "minecraft:glowstone", displayName: L("荧石", "Glowstone") },
              { type: 0, blockName: "minecraft:quartz_block", displayName: L("石英块", "Block of Quartz") },
              { type: 0, blockName: "minecraft:iron_block", displayName: L("铁块", "Block of Iron") },
              { type: 0, blockName: "minecraft:redstone_lamp", displayName: L("红石灯", "Redstone Lamp") },
            ],
          },
        ],
        selectPaletteItem(idx) {
          this.activePaletteSelectedItemIndex = idx;
        },
      },
      "vanilla.editorLogging": {
        messageList: [
          {
            id: "log-1",
            message: L("编辑器会话已启动 (Bedrock 1.26.71)", "Editor session started (Bedrock 1.26.71)"),
            level: 0,
            tags: ["Core"],
            timeStamp: NOW_SEC - 30,
            getTagsString: function () { return "Core"; },
          },
          {
            id: "log-2",
            message: L("已加载 9 格方块调色板与选区工具", "Loaded 9-slot block palette and Selection tool"),
            level: 0,
            tags: ["Tools"],
            timeStamp: NOW_SEC - 10,
            getTagsString: function () { return "Tools"; },
          },
        ],
        tagList: ["Core", "Tools", "Scripting"],
        logLevelFilter: -1,
        tagFilter: [],
        notificationQueueCount: 0,
        notificationsEnabled: true,
        clearMessages() {
          this.messageList = [];
        },
      },
      "vanilla.editorStructure": {
        structures: [
          {
            id: "struct-house",
            displayName: L("橡木小屋", "Oak Cottage"),
            namespace: "mystruct",
            fileName: "oak_cottage.mcstructure",
            source: 0,
            isReadOnly: false,
            tags: ["Building", "Oak"],
          },
        ],
        hasClipboardItemForStructureCreation: false,
      },
      "vanilla.editorTutorial": {
        currentStageId: "tutorial.idle",
        isTutorialActive: false,
        isTutorialStarted: false,
        isTutorialActivatedOnLaunch: false,
      },
      "vanilla.editorProjectConstants": {
        isBlockAtlasAvailable: false,
        blockNameList: [
          "minecraft:grass_block",
          "minecraft:stone",
          "minecraft:oak_planks",
          "minecraft:glass",
          "minecraft:brick_block",
          "minecraft:glowstone",
          "minecraft:quartz_block",
          "minecraft:iron_block",
          "minecraft:redstone_lamp",
        ],
        blockInfoMap: {
          "minecraft:grass_block": { label: L("草方块", "Grass Block"), averageColor: hexColor("#5d9b37") },
          "minecraft:stone": { label: L("石头", "Stone"), averageColor: hexColor("#7f7f7f") },
          "minecraft:oak_planks": { label: L("橡木木板", "Oak Planks"), averageColor: hexColor("#a2824e") },
          "minecraft:glass": { label: L("玻璃", "Glass"), averageColor: hexColor("#c8e4ea") },
          "minecraft:brick_block": { label: L("红砖块", "Bricks"), averageColor: hexColor("#966153") },
          "minecraft:glowstone": { label: L("荧石", "Glowstone"), averageColor: hexColor("#e5c372") },
          "minecraft:quartz_block": { label: L("石英块", "Quartz Block"), averageColor: hexColor("#ece7df") },
          "minecraft:iron_block": { label: L("铁块", "Iron Block"), averageColor: hexColor("#dcdcdc") },
          "minecraft:redstone_lamp": { label: L("红石灯", "Redstone Lamp"), averageColor: hexColor("#8b5a2b") },
        },
        entityIdList: ["minecraft:villager_v2", "minecraft:iron_golem", "minecraft:creeper"],
        entityInfoMap: {
          "minecraft:villager_v2": { label: L("村民", "Villager") },
          "minecraft:iron_golem": { label: L("铁傀儡", "Iron Golem") },
          "minecraft:creeper": { label: L("苦力怕", "Creeper") },
        },
      },
      "vanilla.editorMinimap": {
        minimaps: [],
        globalMarkers: [
          { iconIdentifier: "me", x: 128, z: -64, rotation: 45 },
        ],
      },
      "vanilla.editorScripting": {
        sendLifecycleEvent() {
          if (typeof global.__OREUI_EMIT_EDITOR_UX__ === "function") {
            global.__OREUI_EMIT_EDITOR_UX__();
          }
        },
        sendMessage() {},
        dispatchDataStoreEvent() {},
        reload() {},
      },
    };

    // Mutable Storage Manager state (powers /storage/list/:type checkboxes & Select All)
    const storageState = {
      worlds: worldsList.map((w) => ({
        id: w.id,
        contentId: w.id,
        name: w.name,
        description: w.gameMode === 1 ? L("创造模式", "Creative") : w.gameMode === 2 ? L("冒险模式", "Adventure") : L("生存模式", "Survival"),
        gameType: w.gameMode === 1 ? L("创造", "Creative") : w.gameMode === 2 ? L("冒险", "Adventure") : L("生存", "Survival"),
        version: w.version || "1.26.71",
        date: L("今天", "Today"),
        size: w.fileSize,
        sizeBytes: w.size,
        imagePath: w.previewImgPath,
        iconPath: w.previewImgPath,
        isSelected: false,
        selected: false,
        cloudSyncState: w.cloudSyncState,
        hasErrors: false,
        contentType: 0, // World
      })),
      worldTemplates: [
        {
          id: "tpl-store-1",
          contentId: "tpl-store-1",
          name: L("天空岛屿生存", "Skyblock Oasis"),
          description: "Mojang Studios",
          version: "1.26.71",
          date: "2026-03-15",
          size: "24.2 MB",
          sizeBytes: 25375539,
          imagePath: "id://tpl-skyblock",
          isSelected: false,
          hasErrors: false,
          contentType: 1, // WorldTemplate
        },
      ],
      resourcePacks: [
        {
          id: "rp-store-1",
          contentId: "rp-store-1",
          name: L("官方 Ore UI 材质增强包", "Official Ore UI Texture Pack"),
          description: "Mojang",
          version: "1.26.71",
          date: "2026-04-01",
          size: "12.8 MB",
          sizeBytes: 13421772,
          imagePath: "id://rp-1",
          isSelected: false,
          hasErrors: false,
          contentType: 2, // Pack
        },
      ],
      behaviorPacks: [
        {
          id: "bp-store-1",
          contentId: "bp-store-1",
          name: L("翡翠山谷脚本行为包", "Emerald Valley Script BP"),
          description: "SteveBuilder",
          version: "1.0.0",
          date: "2026-04-10",
          size: "1.4 MB",
          sizeBytes: 1468006,
          imagePath: "id://bp-1",
          isSelected: false,
          hasErrors: false,
          contentType: 2,
        },
      ],
      cachedData: [],
      music: [],
    };

    // Mutable Trade state (powers /gameplay/trade live offer selection)
    const tradeState = {
      selectedTier: 0,
      selectedOffer: 1,
    };

    const tradeCatalog = [
      [
        { buyAItemId: "paper", buyAItemName: L("纸", "Paper"), buyAItemAmount: 24, hasSecondaryBuyItem: false, buyBItemId: "", buyBItemName: "", buyBItemAmount: 0, sellItemId: "emerald", sellItemName: L("绿宝石", "Emerald"), sellItemAmount: 1, isOutOfUses: false, playerHasItemsForTrade: true },
        { buyAItemId: "emerald", buyAItemName: L("绿宝石", "Emerald"), buyAItemAmount: 18, hasSecondaryBuyItem: true, buyBItemId: "book_normal", buyBItemName: L("书", "Book"), buyBItemAmount: 1, sellItemId: "book_enchanted", sellItemName: L("经验修补附魔书", "Enchanted Book (Mending)"), sellItemAmount: 1, isOutOfUses: false, playerHasItemsForTrade: true },
      ],
      [
        { buyAItemId: "emerald", buyAItemName: L("绿宝石", "Emerald"), buyAItemAmount: 9, hasSecondaryBuyItem: false, buyBItemId: "", buyBItemName: "", buyBItemAmount: 0, sellItemId: "bookshelf", sellItemName: L("书架", "Bookshelf"), sellItemAmount: 1, isOutOfUses: false, playerHasItemsForTrade: true },
        { buyAItemId: "emerald", buyAItemName: L("绿宝石", "Emerald"), buyAItemAmount: 1, hasSecondaryBuyItem: false, buyBItemId: "", buyBItemName: "", buyBItemAmount: 0, sellItemId: "lantern", sellItemName: L("灯笼", "Lantern"), sellItemAmount: 1, isOutOfUses: false, playerHasItemsForTrade: true },
      ],
      [
        { buyAItemId: "emerald", buyAItemName: L("绿宝石", "Emerald"), buyAItemAmount: 4, hasSecondaryBuyItem: false, buyBItemId: "", buyBItemName: "", buyBItemAmount: 0, sellItemId: "glass", sellItemName: L("玻璃", "Glass"), sellItemAmount: 16, isOutOfUses: false, playerHasItemsForTrade: false },
        { buyAItemId: "emerald", buyAItemName: L("绿宝石", "Emerald"), buyAItemAmount: 5, hasSecondaryBuyItem: false, buyBItemId: "", buyBItemName: "", buyBItemAmount: 0, sellItemId: "clock_item", sellItemName: L("时钟", "Clock"), sellItemAmount: 1, isOutOfUses: false, playerHasItemsForTrade: false },
      ],
    ];

    function makeQueryContainerItem(id, name, amount, details, statusValue, statusMax) {
      return {
        id: id || "",
        itemId: id || "",
        name: name || "",
        itemName: name || "",
        amount: amount || 0,
        iconUrl: id ? "geo-item://" + id : "",
        isPopulated: !!id && (amount || 0) > 0,
        containerItemType: 0, // Normal
        details: details || "",
        statusType: statusMax ? 0 : 0,
        statusValue: statusValue || 0,
        statusMax: statusMax || 0,
        bundleColor: "",
        bundleID: null,
        isSelectedRecipeSlot: false,
      };
    }

    const gameplayContainerMap = {
      31: { 0: makeQueryContainerItem("emerald", L("绿宝石", "Emerald"), 18) }, // TradeIngredient1Container
      32: { 0: makeQueryContainerItem("book_normal", L("书", "Book"), 1) }, // TradeIngredient2Container
      33: { 0: makeQueryContainerItem("book_enchanted", L("附魔书", "Enchanted Book"), 1, L("经验修补 I", "Mending I")) }, // TradeResultPreviewContainer
      28: {
        0: makeQueryContainerItem("emerald", L("绿宝石", "Emerald"), 42),
        1: makeQueryContainerItem("paper", L("纸", "Paper"), 64),
        2: makeQueryContainerItem("book_normal", L("书", "Book"), 12),
        3: makeQueryContainerItem("diamond_sword", L("钻石剑", "Diamond Sword"), 1, "", 120, 1561),
        4: makeQueryContainerItem("diamond_pickaxe", L("钻石镐", "Diamond Pickaxe"), 1, "", 380, 1561),
        5: makeQueryContainerItem("torch", L("火把", "Torch"), 48),
        6: makeQueryContainerItem("apple_golden", L("金苹果", "Golden Apple"), 8),
        7: makeQueryContainerItem("compass_item", L("指南针", "Compass"), 1),
        8: makeQueryContainerItem("lantern", L("灯笼", "Lantern"), 16),
      },
      29: {
        0: makeQueryContainerItem("emerald", L("绿宝石", "Emerald"), 64),
        1: makeQueryContainerItem("paper", L("纸", "Paper"), 64),
        2: makeQueryContainerItem("book_normal", L("书", "Book"), 16),
        3: makeQueryContainerItem("bookshelf", L("书架", "Bookshelf"), 12),
        4: makeQueryContainerItem("glass", L("玻璃", "Glass"), 32),
        5: makeQueryContainerItem("experience_bottle", L("附魔之瓶", "Bottle o' Enchanting"), 24),
      },
    };

    // Modern Queries (query:subscribe/<name>)
    const queries = {
      "vanilla.menus.localWorldListQuery": () => ({
        worlds: worldsList.map((w) => ({
          id: w.id,
          name: w.name,
          allContentOwned: w.allContentOwned,
          isMarioMashUp: false,
          gameVersion: w.gameVersion,
          templateVersion: w.templateVersion,
          isTemplateCompatibleWithAnyVersion: w.isTemplateCompatibleWithAnyVersion,
        })),
        otherStorageTypeHasWorlds: false,
      }),
      "vanilla.menus.localWorldQuery": (worldId) => {
        return worldsById[worldId] || worldsList[0];
      },
      "vanilla.menus.mainMenuScreenQuery": () => ({
        isMarketplaceUnavailable: false,
        isMarketplaceDisabled: false,
        isRealmsLoading: false,
        showRealmsPromo: true,
        isSignedIn: true,
      }),
      "vanilla.menus.mainMenuGate": () => ({
        isOpen: true,
      }),
      "vanilla.menus.splashText": () => ({
        splashText: L("离线 Ore UI 1.26.71!", "Offline Ore UI 1.26.71!"),
      }),
      "vanilla.menus.layoutQuery": (layoutId) => {
        if (layoutId === "wishlist") {
          return {
            fabIds: ["wishlist-fab-1"],
            fetchStatus: 2, // Succeeded
          };
        }
        if (layoutId === "ServerTab") {
          return {
            fabIds: ["server-hero-1", "server-shelf-winter"],
            fetchStatus: 2,
          };
        }
        if (layoutId === "MppPdp") {
          return {
            fabIds: ["mpp-hero", "mpp-new-content", "mpp-faq"],
            fetchStatus: 2,
          };
        }
        return {
          fabIds: [],
          fetchStatus: 2, // Succeeded
        };
      },
      "vanilla.menus.fabQuery": (fabId) => {
        if (fabId === "server-hero-1") {
          return {
            fetchStatus: 2,
            fabType: "ExperienceFab",
            fab: {
              id: "server-hero-1",
              type: "ExperienceFab",
              variant: "feature-play",
              experience: {
                experienceId: "00000000-0000-4000-8000-000000000001",
                title: { value: "SNOWBALL SHOWDOWN" },
                creatorName: "Minecraft Live Event",
                description: { value: L("加入雪球大战！在极寒深渊中使用雪球发射器争夺披风与每日奖励！", "Join the snowball fight! Compete with snowball blasters to win capes and daily rewards!") },
                logoImage: { url: "" },
                backgroundImage: { url: "id://server-snowball-hero" },
                featuredDisplayImage: { url: "id://server-snowball-hero" },
                listing: {
                  motd: { value: L("❄ 冰封对决！4 款可解锁奖励 ❄", "❄ FACE OFF IN THE DEEP FREEZE! 4 UNLOCKABLE REWARDS ❄") },
                  displayImage: { url: "id://server-snowball-hero" },
                  playerCount: 14820,
                },
                activities: [],
                badge: { type: 1 },
              },
            },
          };
        }
        if (fabId === "server-shelf-winter") {
          const mkExp = (id, title, creator, motd, img) => ({
            experienceId: id,
            title: { value: title },
            creatorName: creator,
            featuredDisplayImage: { url: img },
            listing: {
              motd: { value: motd },
              displayImage: { url: img },
              playerCount: 8420,
            },
            activities: [],
            badge: null,
          });
          return {
            fetchStatus: 2,
            fabType: "ExperienceListFab",
            fab: {
              id: "server-shelf-winter",
              type: "ExperienceListFab",
              variant: "tile-grid",
              title: { value: L("冬日仙境", "Winter Wonderland") },
              pagedExperiences: {
                experiences: [
                  mkExp("00000000-0000-4000-8000-000000000011", "MEGA SMP · Season 4", "Lifeboat Network", L("全新冬日赛季生存多人服", "All-new Winter Season Survival SMP"), "id://world-1"),
                  mkExp("00000000-0000-4000-8000-000000000012", "OP SMP", "Galaxite", L("史诗装备与自定义附魔空岛", "Epic gear & custom enchanted realms"), "id://world-2"),
                  mkExp("00000000-0000-4000-8000-000000000013", "WINTER WARS", "CubeCraft Games", L("冬季限时雪球与冰雪战区", "Limited-time Winter snowball battles"), "id://world-3"),
                  mkExp("00000000-0000-4000-8000-000000000014", "BEDWARS · Season 5", "The Hive", L("起床战争、捉迷藏、死亡跑酷", "BedWars, Hide & Seek, DeathRun"), "id://world-4"),
                ],
              },
            },
          };
        }
        if (fabId === "mpp-hero") {
          return {
            fetchStatus: 2,
            fabType: "MarketplacePassHeroFab",
            fab: {
              id: "mpp-hero",
              type: "MarketplacePassHeroFab",
              variant: "default",
              unlinkedAccountSigninButton: null,
              title: { value: "MARKETPLACE PASS" },
              staticImage: { url: "/hbui/assets/marketplace-pass-promotion-static-b15b818c59e505d43eb9.png" },
              titleImage: { url: "/hbui/assets/marketplace_pass_logo-d95cc3a36910a7cb4f5b.png" },
              subtitle: { value: "" },
              description: { value: "" },
              subscriptionStatusText: { value: "" },
              bullets: [
                { value: L("创作者制作的优质精选内容，包括玩家的最爱", "Curated creator-made worlds, add-ons, and skins") },
                { value: L("专属角色编辑器套装，即使订阅结束也可永久保留", "Exclusive Character Creator items you keep even after cancellation") },
                { value: L("Marketplace Pass 目录 33% 折扣", "33% off Marketplace Pass catalog packs") },
              ],
              buttons: [
                { text: { value: L("查看目录", "View Catalog") }, action: { type: "Internal", id: "/oreui-marketplace/search" } },
                { text: { value: L("免费试用", "Start Free Trial") }, action: { type: "Internal", id: "/realms-pdp" } },
              ],
              offer: { sku: "mpp-monthly", bigId: "mpp-monthly", subSku: "mpp-monthly" },
            },
          };
        }
        if (fabId === "mpp-new-content") {
          const mkTile = (id, title, creator, img) => ({
            id: id,
            type: "MarketplaceTile",
            variant: "ContentCard",
            title: { value: title },
            creatorName: creator,
            image: { url: img },
            thumbnail: { url: img },
            contentType: "Add-On",
            rating: { average: 4.8, count: 1520 },
            price: { displayPrice: L("包含", "Included"), currencyType: "minecoin" },
          });
          return {
            fetchStatus: 2,
            fabType: "TileListFab",
            fab: {
              id: "mpp-new-content",
              type: "TileListFab",
              variant: "marketplace-row-carousel",
              title: { value: L("新增内容", "New Additions") },
              pageableTiles: {
                continuationToken: null,
                tiles: [
                  mkTile("mpp-item-1", L("村民新闻 1.1 Add-On", "Villager News 1.1 Add-On"), "Element Animation", "id://world-1"),
                  mkTile("mpp-item-2", L("Craftee 伙伴插件", "Craftee Companion Add-On"), "Craftee", "id://world-2"),
                  mkTile("mpp-item-3", L("变体！Add-On 2.0", "Mutants! Add-On 2.0"), "Spark Universe", "id://world-3"),
                  mkTile("mpp-item-4", L("洞穴：火与冰", "Caves: Fire & Ice"), "Oreville Studios", "id://world-4"),
                ],
              },
            },
          };
        }
        if (fabId === "mpp-faq") {
          return {
            fetchStatus: 2,
            fabType: "FaqFab",
            fab: {
              id: "mpp-faq",
              type: "FaqFab",
              variant: "default",
              title: { value: L("常见问题", "FAQ") },
              entries: [
                {
                  question: { value: L("什么是 Marketplace Pass?", "What is Marketplace Pass?") },
                  answer: { value: L("Marketplace Pass 是一项按月订阅服务，让您畅玩超过 150 款由创作者打造的精选世界、插件、材质包与皮肤包。", "Marketplace Pass is a monthly subscription giving you access to 150+ creator-made worlds, add-ons, textures, and skin packs.") },
                },
                {
                  question: { value: L("取消 Marketplace Pass 后，我的内容会发生什么?", "What happens to my content if I cancel Marketplace Pass?") },
                  answer: { value: L("每月领取的专属角色创建器物品将永久保留，您也可以以 33% 折扣永久购买目录中的任意内容包。", "Monthly Character Creator items are yours to keep forever, and you can buy any catalog pack permanently at 33% off.") },
                },
                {
                  question: { value: L("我的订阅结束后会发生什么?", "What happens when my subscription ends?") },
                  answer: { value: L("订阅到期后，您在本地保存的世界仍可保留 18 个月以便续订或单独购买所需内容包。", "Your worlds remain safely stored so you can resubscribe or purchase individual packs anytime.") },
                },
                {
                  question: { value: L("我可以同时订阅 Marketplace Pass 与 Realms Plus 吗?", "Can I subscribe to both Marketplace Pass and Realms Plus?") },
                  answer: { value: L("Realms Plus 已完整包含 Marketplace Pass 的全部目录内容，无需重复订阅。", "Realms Plus already includes the entire Marketplace Pass catalog—no need to subscribe twice.") },
                },
                {
                  question: { value: L("Marketplace Pass 和 Realms Plus 有什么不同?", "How do Marketplace Pass and Realms Plus differ?") },
                  answer: { value: L("Realms Plus 除了包含全部 Marketplace Pass 内容目录外，还附带专属 10 人在线云端服务器和 Realms Stories 社区功能。", "Realms Plus includes everything in Marketplace Pass plus a private 10-player server and Realms Stories.") },
                },
                {
                  question: { value: L("我可以在任何设备上使用 Marketplace Pass 内容吗?", "Can I use Marketplace Pass content on any device?") },
                  answer: { value: L("只要登录同一个 Microsoft 账户，即可在所有支持 Minecraft 市场的跨平台设备上同步使用。", "Sign in with the same Microsoft account to access your catalog across supported Bedrock devices.") },
                },
              ],
            },
          };
        }
        if (fabId === "wishlist-fab-1") {
          const wishItems = [
            {
              id: "wish-1",
              title: { value: L("奇幻龙裔冒险", "Dragonborn Fantasy Pack") },
              creatorName: "Noxcrew",
              image: { url: "id://wish-1" },
              thumbnail: { url: "id://wish-1" },
              price: { displayPrice: "830", listPrice: 830, saleInfo: null, currencyType: "minecoin" },
              rating: { average: 4.8, count: 1240 },
            },
            {
              id: "wish-2",
              title: { value: L("星际空间站扩展", "Orbital Station Add-On") },
              creatorName: "BlockWorks",
              image: { url: "id://wish-2" },
              thumbnail: { url: "id://wish-2" },
              price: { displayPrice: "660", listPrice: 660, saleInfo: null, currencyType: "minecoin" },
              rating: { average: 4.7, count: 890 },
            },
            {
              id: "wish-3",
              title: { value: L("中世纪城堡材质包", "Medieval Citadel Textures") },
              creatorName: "PixelHeads",
              image: { url: "id://wish-3" },
              thumbnail: { url: "id://wish-3" },
              price: { displayPrice: "490", listPrice: 490, saleInfo: null, currencyType: "minecoin" },
              rating: { average: 4.9, count: 2150 },
            },
          ];
          return {
            fetchStatus: 2,
            fabType: "StandardMarketplaceItemListFab",
            items: wishItems,
            fab: {
              id: "wishlist-fab-1",
              type: "StandardMarketplaceItemListFab",
              variant: "default",
              experiencePdp: null,
              title: { value: L("愿望单", "Wishlist") },
              description: { value: L("你收藏的市集内容", "Your saved Marketplace items") },
              banner: { url: "id://wishlist-banner" },
              backgroundImage: "id://wishlist-bg",
              creatorImage: "profile-img://Mojang",
              creatorName: "Mojang Studios",
              logoImage: "id://wishlist-logo",
              activities: [],
              motds: [],
              news: [],
              items: wishItems,
              pageableTiles: { continuationToken: null, tiles: wishItems },
              pagedItems: { continuationToken: null, items: wishItems },
            },
          };
        }
        return {
          fetchStatus: 2,
          fabType: "",
          items: [],
          fab: {
            title: { value: "" },
            description: { value: "" },
            banner: { url: "" },
            backgroundImage: "",
            creatorImage: "",
            creatorName: "",
            logoImage: "",
            type: "",
            variant: "default",
            experiencePdp: null,
            unlinkedAccountSigninButton: null,
            pageableTiles: { continuationToken: null, tiles: [] },
            pagedItems: { continuationToken: null, items: [] },
            activities: [],
            motds: [],
            news: [],
          },
        };
      },
      "vanilla.menus.imageQuery": (imgId) => {
        const s = String(imgId || "").trim();
        const passthrough = s.startsWith("/hbui/") || s.startsWith("id://") || s.startsWith("pack://") || s.startsWith("geo-item://") || s.startsWith("profile-img://");
        return {
          fetchStatus: 2,
          localPath: passthrough ? s : s ? "id://" + s.replace(/[^a-zA-Z0-9_-]/g, "") : "id://menu-banner",
        };
      },
      "vanilla.menus.imageBackgroundColorQuery": () => ({
        color: "#2b2c2e",
      }),
      "vanilla.menus.animatedButton": () => ({
        available: false,
        resource: {
          unfocusedBackgroundUrl: "",
          focusedBackgroundUrl: "",
          unfocusedForegroundUrl: "",
          focusedForegroundUrl: "",
        },
      }),
      "vanilla.menus.buildInfoQuery": () => ({
        version: "1.26.71.1",
        protocolVersion: 786,
        buildId: "1.26.7101.0-offline",
        canCopyToClipboard: true,
        treatments: "",
      }),
      "vanilla.menus.licenseQuery": () => ({
        licenses: [],
        fontLicense: "Mojangles & Noto Sans",
      }),
      "vanilla.menus.clientUpdatesSupportQuery": () => ({
        isSupported: false,
        isLaunchStoreForClientUpdatesSupported: false,
      }),
      "vanilla.menus.entitlementServicesQuery": () => ({
        isMarketplacePassAvailable: true,
        isRealmsAvailable: true,
        hasAvailableMarketplacePassTrial: true,
        hasAvailableRealmsTrial: 1,
        nextAvailableRealmsCoreOffer: "realms-core-2",
        nextAvailableRealmsPlusOffer: "realms-plus-10",
      }),
      "vanilla.menus.account": () => ({
        platformConnectionState: 3, // Connected
        qrCode: "qr://minecraft-account",
      }),
      "vanilla.menus.xblPlayerProfile": () => ({
        name: "SteveBuilder",
        gamerscore: 1850,
        xboxAvatarUrl: "profile-img://SteveBuilder",
      }),
      "vanilla.menus.xboxLiveUserQuery": () => ({
        gamertag: "SteveBuilder",
      }),
      "vanilla.menus.activeSubscriptionQuery": () => ({
        hasActiveSubscription: true,
        localizedMarketplaceDisplayString: "Realms Plus",
        storeId: "windows-store",
      }),
      "vanilla.menus.realms.adminLogQuery": () => ({
        logs: JSON.stringify([
          { timestamp: NOW_SEC - 3600, actor: "SteveBuilder", action: "Opened Realm" },
          { timestamp: NOW_SEC - 1800, actor: "AlexCrafter", action: "Joined World" },
        ]),
      }),
      "vanilla.menus.realms.realmsAvailableEntitlementQuery": () => ({
        hasAvailableRealmsCoreEntitlement: true,
        hasAvailableRealmsPlusEntitlement: true,
        hasAvailableRealmsProEntitlement: false,
        nextUnusedRealmsEntitlement: "realms-plus-10",
      }),
      "vanilla.menus.realms.realmsBackupDownloadQuery": () => ({
        downloadFailureReason: null,
        downloadProgress: 0,
        downloadState: 0,
        progress: 0,
        state: 0,
      }),
      "vanilla.menus.realms.realmsSavesQuery": () => ({
        activeWorldSizeBytes: 50960793,
        storageBytesTotal: 1073741824,
        storageBytesUsed: 182452224,
        automaticBackups: [
          { id: "auto-bk-1", name: L("自动备份 · 10分钟前", "Auto Backup · 10m ago"), backupName: L("自动备份 · 10分钟前", "Auto Backup · 10m ago"), worldName: L("翡翠山谷主城", "Emerald Valley Citadel"), sizeBytes: 50960793, compressedSizeBytes: 50960793, sizeInBytes: 50960793, lastModified: NOW_SEC - 600, timestamp: NOW_SEC - 600, date: NOW_SEC - 600, datePosted: "2026/12/27", timePosted: "21:15" },
          { id: "auto-bk-2", name: L("自动备份 · 2小时前", "Auto Backup · 2h ago"), backupName: L("自动备份 · 2小时前", "Auto Backup · 2h ago"), worldName: L("翡翠山谷主城", "Emerald Valley Citadel"), sizeBytes: 49812000, compressedSizeBytes: 49812000, sizeInBytes: 49812000, lastModified: NOW_SEC - 7200, timestamp: NOW_SEC - 7200, date: NOW_SEC - 7200, datePosted: "2026/12/27", timePosted: "19:25" },
        ],
        manualBackups: [
          { id: "man-bk-1", name: L("主城完工存档点", "Citadel Milestone Save"), backupName: L("主城完工存档点", "Citadel Milestone Save"), worldName: L("翡翠山谷主城", "Emerald Valley Citadel"), sizeBytes: 50120400, compressedSizeBytes: 50120400, sizeInBytes: 50120400, lastModified: NOW_SEC - 86400, timestamp: NOW_SEC - 86400, date: NOW_SEC - 86400, datePosted: "2026/12/26", timePosted: "20:00" },
        ],
      }),
      "vanilla.giftingFriends.purchaseConfirmationQuery": () => ({
        offerTitle: L("奇幻龙裔冒险", "Dragonborn Fantasy Pack"),
        offerImagePath: "id://wish-1",
        isPersona: false,
        gamerTag: "AlexCrafter",
        gamerIcon: "profile-img://AlexCrafter",
        minecoinPrice: 830,
        cashPrice: "$4.99",
        currencyDisclaimer: L("购买礼物将从账户余额扣除对应 Minecoin。", "Gift purchases are final and deducted from your Minecoin balance."),
        purchaseInProgress: false,
      }),
      "vanilla.realms.currentRealm": () => ({
        realmID: "realm-1",
        isRealmOwner: true,
      }),
      "vanilla.realms.inviteList": () => ({
        inviteStatuses: [
          { xuid: "2535498765432100", status: 1 },
          { xuid: "2535498765432101", status: 1 },
        ],
      }),
      realmsServerSettingsQuery: () => Object.assign({}, realmsServerSettings, {
        playerCount: Object.assign({}, realmsServerSettings.playerCount),
        renderDistance: Object.assign({}, realmsServerSettings.renderDistance),
        simDistance: Object.assign({}, realmsServerSettings.simDistance),
      }),
      "vanilla.menus.extraLargeUI": () => ({ enabled: extraLargeUIState.enabled }),
      vanillaRealmsPlayerListQuery: () => ({
        state: 3, // Done
        blocklistState: 3,
        manageMembersState: { action: 0, status: 0 },
        blockedPlayers: [],
        onlinePlayerProfiles: [
          { xuid: "2535412345678901", gamerIcon: "profile-img://SteveBuilder", fetchProfileStatus: 2 },
          { xuid: "2535498765432100", gamerIcon: "profile-img://AlexCrafter", fetchProfileStatus: 2 },
        ],
        players: [
          { xuid: "2535412345678901", role: 2, fetchProfileStatus: 2 }, // Owner
          { xuid: "2535498765432100", role: 1, fetchProfileStatus: 2 }, // Admin
          { xuid: "2535498765432101", role: 0, fetchProfileStatus: 2 }, // Player
          { xuid: "2535498765432102", role: 0, fetchProfileStatus: 2 }, // Player
        ],
      }),
      vanillaRealmsRolesAndPermissionsQuery: () => ({
        state: 0,
        fetchAllRealmsRolesAndActionsForCurrentUserState: 0,
        currentUserRolesAndActionsForAllRealms: [
          { realmId: "realm-1", role: 2, actions: [0, 1, 2, 3, 4, 5, 6] },
        ],
        selectedPlayerActions: [0, 1, 2],
        selectedPlayerPermission: 4, // Owner
        selectedPlayerRole: 2, // Owner
      }),
      vanillaRealmsWorldUploadQuery: () => ({
        progress: 0,
        uploadState: 0,
      }),
      "vanilla.menus.settingsGroupQuery": (groupId) => {
        return settings.groups[groupId] || { settings: [] };
      },
      "vanilla.menus.settingsGroupInfoQuery": (groupId) => {
        return settings.groupInfo[groupId] || { name: String(groupId || ""), description: "", state: 0 };
      },
      "vanilla.menus.settingsBooleanQuery": (id) => {
        return settings.booleans[id] || { name: String(id || ""), description: "", state: 0, value: false, confirmationRequests: [] };
      },
      "vanilla.menus.settingsNumberQuery": (id) => {
        return settings.numbers[id] || { name: String(id || ""), description: "", state: 0, value: 50, min: 0, max: 100, step: 1, valueText: "50" };
      },
      "vanilla.menus.settingsOptionQuery": (id) => {
        const base = settings.options[id] || { name: String(id || ""), description: "", state: 0, value: 0, options: [{ value: 0, label: "Default" }], confirmationRequests: [] };
        const normOpts = Array.isArray(base.options)
          ? base.options.map((opt) => Object.assign({ Icon: null, disabled: false }, opt))
          : [];
        return Object.assign({ extraInformation: null }, base, { options: normOpts });
      },
      "vanilla.menus.settingsStringQuery": (id) => {
        return settings.strings[id] || { name: String(id || ""), description: "", state: 0, value: "", placeholder: "", maxLength: 64, isValid: true, fallbackValue: "" };
      },
      "vanilla.menus.settingsActionQuery": (id) => {
        return settings.actions[id] || { name: String(id || ""), description: "", state: 0, actionLabel: L("执行", "Run"), actionType: 1, confirmationRequest: null, asyncProgressInformation: null };
      },
      "vanilla.menus.settingsTextQuery": (id) => {
        return settings.texts[id] || { name: String(id || ""), description: "", state: 0 };
      },
      "vanilla.menus.settingsBannerQuery": (id) => {
        return settings.banners[id] || { name: "", description: "", state: 2, type: 0, ctaText: null, confirmationRequest: null };
      },
      "vanilla.menus.settingsUiDebugQuery": () => ({
        enabled: false,
      }),
      "vanilla.social.friendsList": () => ({
        xblLoadingState: 2, // Ready
        platformLoadingState: 2, // Ready
        xblFriends: [
          { xuid: "2535498765432100", gamerTag: "AlexCrafter", gamertag: "AlexCrafter", gamerIcon: "profile-img://AlexCrafter", gamerpic: "profile-img://AlexCrafter", favoriteStatus: 1, presence: 1, partyPresence: 0, titleHistory: 2, titleName: "Minecraft", presenceMessage: L("正在玩 翡翠山谷生存", "Playing Emerald Valley Survival") },
          { xuid: "2535498765432101", gamerTag: "NoorArchitect", gamertag: "NoorArchitect", gamerIcon: "profile-img://NoorArchitect", gamerpic: "profile-img://NoorArchitect", favoriteStatus: 2, presence: 1, partyPresence: 0, titleHistory: 2, titleName: "Minecraft", presenceMessage: L("正在建造红石城堡", "Building Redstone Castle") },
          { xuid: "2535498765432102", gamerTag: "KaiExplorer", gamertag: "KaiExplorer", gamerIcon: "profile-img://KaiExplorer", gamerpic: "profile-img://KaiExplorer", favoriteStatus: 2, presence: 3, partyPresence: 0, titleHistory: 2, titleName: "Minecraft", presenceMessage: L("离线", "Offline") },
        ],
        platformFriends: [],
        friendsOfFriends: [],
      }),
      "vanilla.social.friendsOfFriendsList": () => ({
        friendsOfFriends: [],
      }),
      "vanilla.playerFriendList": () => ({
        isLoading: false,
        playerList: [
          { xuid: "2535498765432100", gamertag: "AlexCrafter", gamerTag: "AlexCrafter", gamerIcon: "profile-img://AlexCrafter", isFriend: true, isFollowedByMe: true, isFollowingMe: true, isFriendRequestReceived: false, isFriendRequestSent: false },
          { xuid: "2535498765432101", gamertag: "NoorArchitect", gamerTag: "NoorArchitect", gamerIcon: "profile-img://NoorArchitect", isFriend: true, isFollowedByMe: true, isFollowingMe: true, isFriendRequestReceived: false, isFriendRequestSent: false },
          { xuid: "2535498765432102", gamertag: "KaiExplorer", gamerTag: "KaiExplorer", gamerIcon: "profile-img://KaiExplorer", isFriend: true, isFollowedByMe: true, isFollowingMe: true, isFriendRequestReceived: false, isFriendRequestSent: false },
        ],
      }),
      "vanilla.social.followersList": () => ({
        isLoading: false,
        playerList: [
          { xuid: "2535498765432100", gamertag: "AlexCrafter", gamerTag: "AlexCrafter", gamerIcon: "profile-img://AlexCrafter", isFriend: true, isFollowedByMe: true, isFollowingMe: true, isFriendRequestReceived: false, isFriendRequestSent: false },
        ],
      }),
      "vanilla.social.recommendedFriendsList": () => ({
        isLoading: false,
        playerList: [
          { xuid: "2535498765432103", gamerTag: "SunnyMiner", gamertag: "SunnyMiner", gamerIcon: "profile-img://SunnyMiner", isFriend: false, isFollowedByMe: false, isFollowingMe: false, isFriendRequestReceived: false, isFriendRequestSent: false },
        ],
      }),
      "vanilla.social.invitesQuery": () => ({
        topInvite: null,
      }),
      "vanilla.receivedFriendRequests": () => ({
        isLoading: false,
        playerList: [],
      }),
      "vanilla.recentlyPlayedWithList.query": () => ({
        isLoading: false,
        recentlyPlayedWith: "",
        playerList: [
          { xuid: "2535498765432100", gamertag: "AlexCrafter", gamerTag: "AlexCrafter", gamerIcon: "profile-img://AlexCrafter", isFriend: true, isFollowedByMe: true, isFollowingMe: true, isFriendRequestReceived: false, isFriendRequestSent: false },
        ],
      }),
      "vanilla.worldPlayersListQuery": () => ({
        enableInviteToPlayButton: true,
        isInRealm: false,
        isLocalPlayerHosting: true,
        localPlayerID: "2535412345678901",
        players: [
          { id: "2535412345678901", name: "SteveBuilder", isHosting: true, permissionLevel: 2, platform: "Windows", connectionType: "local", profileImage: "profile-img://SteveBuilder" },
          { id: "2535498765432100", name: "AlexCrafter", isHosting: false, permissionLevel: 1, platform: "Windows", connectionType: "xbl", profileImage: "profile-img://AlexCrafter" },
        ],
        playersInMyWorld: [],
      }),
      "vanilla.currentParty.dataQuery": () => ({
        partyId: "",
        isInParty: false,
        leaderXuid: "",
        privacy: 1, // InviteOnly
        restrictInvitesToLeader: false,
      }),
      "vanilla.currentParty.destinationQuery": () => ({
        destinationName: "",
        shouldShowJoinDestination: false,
      }),
      "vanilla.currentParty.membersQuery": () => ({
        leaderXuid: "",
        maxMemberCount: 8,
        members: [],
        pendingInvitees: [],
      }),
      "vanilla.menus.storageContentQuery": (storageType) => {
        const key = String(storageType || "worlds");
        const items = storageState[key] || storageState.worlds;
        const selectedCount = items.filter((it) => it.isSelected).length;
        return {
          numberOfSelectedItems: selectedCount,
          contentItems: items.map((it) => Object.assign({}, it)),
        };
      },
      "vanilla.menus.storageContentDependencyQuery": () => ({
        affectedWorlds: [],
      }),
      "vanilla.menus.oldWorldsQuery": () => ({
        numberOfSelectedItems: 0,
        contentItems: [],
      }),
      "vanilla.menus.worldStorageInfoQuery": (_type, worldId) => {
        const w = worldsById[worldId] || activeWorld;
        return {
          worldId: w.id,
          worldName: w.name,
          name: w.name,
          gameType: w.gameMode === 1 ? L("创造", "Creative") : L("生存", "Survival"),
          imagePath: w.previewImgPath,
          lastSaveDate: w.lastSaved,
          size: w.fileSize,
          cloudSyncState: w.cloudSyncState,
          storageLocations: [],
        };
      },

      // Gameplay Queries (gameplay.html)
      vanillaGameplayIsLocalPlayerAliveQuery: () => ({ isAlive: false }),
      vanillaGameplayActiveLevelHardcoreModeQuery: () => ({ isHardcoreMode: false }),
      vanillaGameplayImmediateRespawnQuery: () => ({ immediateRespawn: false }),
      vanillaGameplayPlayerDeathInfoQuery: () => ({
        deathInfo: L("SteveBuilder 被苦力怕炸死了", "SteveBuilder was blown up by Creeper"),
      }),
      vanillaGameplayBedtimeQuery: () => ({
        chatAvailability: 1,
        requiredSleepingPlayerCount: 1,
        sleepingPlayerCount: 1,
        remotePlayersCount: 0,
        isAbleToSleep: true,
        canChangeSleepSettings: true,
      }),
      vanillaGameplayLocalPlayerWeatherLightningQuery: () => ({ isLightning: false }),

      // Trade Queries (gameplay.html /gameplay/trade)
      vanillaGameplayTradeOverviewQuery: () => ({
        traderName: L("图书管理员 · 老手", "Librarian · Journeyman"),
        isExperienceBarVisible: true,
        experienceProgress: 0.65,
        experiencePossibleProgress: 0.85,
        tradeTiers: tradeCatalog.length,
        traderLevel: 3,
        maxTraderLevel: 5,
        currentExp: 165,
        nextLevelExp: 250,
        tierCount: tradeCatalog.length,
      }),
      vanillaGameplayTradeTierQuery: (tierIndex) => {
        const idx = Number(tierIndex || 0);
        const names = [L("新手", "Novice"), L("学徒", "Apprentice"), L("老手", "Journeyman")];
        const tier = tradeCatalog[idx] || [];
        return {
          tierIndex: idx,
          tierName: names[idx] || ("Tier " + (idx + 1)),
          isTierVisible: true,
          isTierUnlocked: idx <= 1,
          tradeOffers: tier.length,
          offerCount: tier.length,
        };
      },
      vanillaGameplayTradeOfferQuery: (tierIndex, offerIndex) => {
        const tIdx = Number(tierIndex || 0);
        const oIdx = Number(offerIndex || 0);
        const tier = tradeCatalog[tIdx] || tradeCatalog[0];
        const offer = tier[oIdx] || tier[0];
        return Object.assign({}, offer, {
          isSelectedTrade: tradeState.selectedTier === tIdx && tradeState.selectedOffer === oIdx,
        });
      },
      vanillaGameplayContainerSizeQuery: (containerEnum) => {
        const c = Number(containerEnum);
        if (c === 28) return { size: 9 };
        if (c === 29 || c === 7 || c === 30 || c === 58) return { size: 27 };
        if (c === 6) return { size: 4 };
        if (c === 13) return { size: 9 };
        if (c === 31 || c === 32 || c === 33 || c === 47 || c === 48 || c === 49 || c === 34 || c === 59) return { size: 1 };
        return { size: 27 };
      },
      vanillaGameplayContainerItemQuery: (containerEnum, slotIndex) => {
        const c = Number(containerEnum);
        const s = Number(slotIndex || 0);
        if (c === 31 || c === 32 || c === 33 || c === 47 || c === 48 || c === 49) {
          const tier = tradeCatalog[tradeState.selectedTier] || tradeCatalog[0];
          const offer = tier[tradeState.selectedOffer] || tier[0];
          if (c === 31 || c === 47) return makeQueryContainerItem(offer.buyAItemId, offer.buyAItemName, offer.buyAItemAmount);
          if (c === 32 || c === 48) return offer.hasSecondaryBuyItem ? makeQueryContainerItem(offer.buyBItemId, offer.buyBItemName, offer.buyBItemAmount) : makeQueryContainerItem("", "", 0);
          if (c === 33 || c === 49) return makeQueryContainerItem(offer.sellItemId, offer.sellItemName, offer.sellItemAmount);
        }
        const bucket = gameplayContainerMap[c];
        if (bucket && bucket[s]) return Object.assign({}, bucket[s]);
        return makeQueryContainerItem("", "", 0);
      },
      vanillaGameplayContainerNameQuery: () => ({
        name: solidModels.containerModel.name,
        colorMode: solidModels.containerModel.colorMode,
      }),
      vanillaGameplayContainerColorModeQuery: () => ({
        colorMode: solidModels.containerModel.colorMode,
      }),
      vanillaGameplayContainerInteractionStateQuery: () => ({
        isDragging: false,
        hoveredSlot: -1,
        splitAmount: 0,
        splitIsActive: false,
        splitMax: 64,
        touchSelectionContainer: -1,
        touchSelectionSlot: -1,
      }),
      vanillaGameplayContainerInputLegendQuery: () => ({
        entries: [
          { button: 0, glyphButton: "0", label: L("拿取", "Take"), locKey: "controller.buttonTip.select", onPress: () => {} },
          { button: 1, glyphButton: "1", label: L("返回", "Close"), locKey: "controller.buttonTip.back", onPress: () => {} },
        ],
      }),
      vanillaGameplayContainerTooltipQuery: () => ({ text: "" }),
      vanillaGameplayBundleContentQuery: () => ({ items: [] }),
      vanillaGameplaySelectedBundleItemQuery: () => ({ id: "" }),
      vanillaGameplayBundleTooltipQuery: () => ({
        visible: false,
        isVisible: false,
        colorMode: "dark",
        fillLabel: "0 / 64",
        fillWidth: 0,
        hiddenAmount: 0,
        isEmpty: true,
        isFull: false,
        items: [],
        name: L("收纳袋", "Bundle"),
        selectedSlot: -1,
      }),
      vanillaGameplayCustomSplitQuery: () => ({ visible: false, amount: 0, fillWidth: 0 }),
      vanillaGameplayAnvilQuery: () => Object.assign({}, solidModels.anvilModel),
      vanillaGameplayRecipeBookQuery: () => Object.assign({}, solidModels.recipeBookModel),
      vanillaGameplayRecipeBookFilteringQuery: () => ({ filtering: !!solidModels.recipeBookModel.filtering }),
      vanillaGameplayRecipeBookSearchStringQuery: () => ({ searchString: solidModels.recipeBookModel.searchString || "" }),
      vanillaGameplayRecipeBookSelectedTabQuery: () => ({
        selectedTab: solidModels.recipeBookModel.selectedTab || 0,
        selectedTabLabel: solidModels.recipeBookModel.selectedTabLabel || L("全部", "All"),
      }),
      vanillaGameplayRecipeBookTabsQuery: () => ({ tabs: solidModels.recipeBookModel.tabs }),

      // DDUI Queries (gameplay.html /gameplay/data-driven)
      "vanilla.ddui.screenId": () => ({ screenId: "minecraft:custom_form" }),
      "vanilla.CoreDataDrivenUIStyleVersionQuery": () => ({ versionId: 1 }),
      "vanilla.CoreDataDrivenUIDefinitionQuery": () => DDUI_CUSTOM_FORM_DEFINITION,
      "vanilla.ddui.string": (varName) => ({ value: dduiStore.strings[varName] !== undefined ? dduiStore.strings[varName] : "" }),
      "vanilla.ddui.bool": (varName) => ({ value: dduiStore.bools[varName] !== undefined ? dduiStore.bools[varName] : false }),
      "vanilla.ddui.number": (varName) => ({ value: dduiStore.numbers[varName] !== undefined ? dduiStore.numbers[varName] : 0 }),
      "vanilla.ddui.object": (varName) => ({ value: JSON.stringify(dduiStore.objects[varName] || {}) }),
      "vanilla.ddui.objectArray": (varName) => ({ value: JSON.stringify(dduiStore.objectArrays[varName] || []) }),

      // Editor Queries
      "editor.sessionStateQuery": () => ({ isStarted: true }),
      "editor.projectInfo.systemQuery": () => ({
        fps: 60,
        frameTime: 16.67,
        serverTime: 4.18,
        gpuTime: 6.42,
        memoryUsed: 1420,
        memoryFree: 6772,
      }),
      "editor.projectInfo.playerQuery": () => ({
        position: { x: 128, y: 72, z: -64 },
        cursorPos: { x: 132, y: 71, z: -60 },
        cursorTargetBlock: "minecraft:grass_block",
        cursorTargetBiome: "minecraft:plains",
        cursorDeltaPos: { x: 4, y: -1, z: 4 },
      }),
      "editor.contentBadge.visibleBadgesQuery": () => ({ visibleBadges: [] }),
      "editor.contentBadge.settingsQuery": () => ({ suppressNewBadges: false }),
      "editor.minimap.markersQuery": () => ({ markers: [] }),
      "editor.annotations.eraseSelectionQuery": () => ({ active: false, visible: false, x: 0, y: 0, width: 0, height: 0 }),

      // Core parameterized queries
      "core.staticFeatureFlag": (flagName) => ({
        enabled: flagName in staticFeatureFlags ? staticFeatureFlags[flagName] : false,
      }),
      "core.featureToggle": (flagName) => ({
        enabled: flagName in staticFeatureFlags ? staticFeatureFlags[flagName] : false,
      }),
      "core.flightingToggle": (flagName) => ({
        enabled:
          flagName === "mc-oreui-main-menu-realms-promo" ||
          flagName === "mc-servers-tab-v2",
      }),
      FlightingToggleQuery: () => ({ enabled: false }),
      "core.flightingConfig.bool": () => ({ value: false }),
      "core.flightingConfig.string": () => ({ value: "" }),
      "core.flightingConfig.number": () => ({ value: 0 }),
      "core.editorFeatureFlag": (flagName) => {
        return editorFeatureFlags[flagName] || { available: true, enabled: true };
      },
      "core.option.bool": (optName) => {
        const entry = coreOptions.bool[optName] || { value: false, default: false };
        return Object.assign({}, entry);
      },
      "core.option.int": (optName) => {
        const entry = coreOptions.int[optName] || { value: 0, default: 0, min: 0, max: 10 };
        return Object.assign({}, entry);
      },
      "core.option.float": (optName) => {
        const entry = coreOptions.float[optName] || { value: 0.5, default: 0.5, min: 0, max: 1 };
        return Object.assign({}, entry);
      },
      "core.option.string": (optName) => {
        const entry = coreOptions.string[optName] || { value: "", default: "" };
        return Object.assign({}, entry);
      },
    };

    // Coherent Gameface DataModels for gameplay-solid.html (/gameplay/block-actors/* & /gameplay/inventory)
    const solidModels = {
      containerModel: {
        name: L("大箱子", "Chest"),
        colorMode: "chest",
      },
      DeviceLayoutModel: {
        safeZone: { left: "0px", top: "0px", width: "100%", height: "100%" },
        containerGrid: {
          columns: 9,
          visibleWidth: "calc(var(--containerItemWidth) * 9)",
          visibleHeight: "calc(var(--containerItemHeight) * 3)",
          contentHeight: "calc(var(--containerItemHeight) * 3)",
          thumbHeight: "100%",
          isScrollable: false,
        },
        inventoryGrid: {
          columns: 9,
          visibleWidth: "calc(var(--containerItemWidth) * 9)",
          visibleHeight: "calc(var(--containerItemHeight) * 3)",
          contentHeight: "calc(var(--containerItemHeight) * 3)",
          thumbHeight: "100%",
          isScrollable: false,
        },
        recipeBookGrid: {
          columns: 5,
          lastColumnIndex: 4,
          visibleHeight: "10.8rem",
        },
        hints: {
          blockActorAndInventoryAreaColumns: 9,
          hasLargeSlots: false,
          isInventoryReplacedByRecipeBook: false,
          isNarrowScreen: false,
          isRecipeBookToggleDetached: false,
        },
      },
      inputModel: {
        lastInputMethod: cfg.inputMethod,
        enableControllerHints: cfg.inputMethod === 0,
        isFocusInputGamepad: cfg.inputMethod === 0,
        isLastInputFocus: cfg.inputMethod === 0 || cfg.inputMethod === 3,
      },
      inputLegendModel: {
        entries: [
          { button: 0, glyphButton: 0, label: L("拿取", "Take") },
          { button: 1, glyphButton: 1, label: L("关闭", "Close") },
        ],
      },
      levelEntityContainerItemsModel: makeContainerModel(7, 27, {
        0: { id: "diamond_sword", amount: 1, durability: 0.88, name: L("钻石剑", "Diamond Sword") },
        1: { id: "diamond_pickaxe", amount: 1, durability: 0.64, name: L("钻石镐", "Diamond Pickaxe") },
        2: { id: "apple_golden", amount: 16, name: L("金苹果", "Golden Apple") },
        3: { id: "ender_pearl", amount: 12, name: L("末影珍珠", "Ender Pearl") },
        4: { id: "diamond", amount: 32, name: L("钻石", "Diamond") },
        5: { id: "iron_ingot", amount: 64, name: L("铁锭", "Iron Ingot") },
        6: { id: "gold_ingot", amount: 48, name: L("金锭", "Gold Ingot") },
        7: { id: "emerald", amount: 24, name: L("绿宝石", "Emerald") },
        8: { id: "redstone_dust", amount: 64, name: L("红石粉", "Redstone") },
        10: { id: "book_enchanted", amount: 1, name: L("附魔书", "Enchanted Book") },
        11: { id: "bow_standby", amount: 1, durability: 0.45, name: L("弓", "Bow") },
        12: { id: "arrow", amount: 64, name: L("箭", "Arrow") },
        14: { id: "coal", amount: 64, name: L("煤炭", "Coal") },
        15: { id: "torch", amount: 48, name: L("火把", "Torch") },
        19: { id: "bucket_water", amount: 1, name: L("水桶", "Water Bucket") },
        20: { id: "compass_item", amount: 1, name: L("指南针", "Compass") },
        22: { id: "netherite_ingot", amount: 4, name: L("下界合金锭", "Netherite Ingot") },
      }),
      barrelContainerItemsModel: makeContainerModel(58, 27, {
        0: { id: "bread", amount: 32 },
        1: { id: "beef_cooked", amount: 24 },
        2: { id: "carrot_golden", amount: 16 },
        4: { id: "apple", amount: 18 },
      }),
      shulkerBoxContainerItemsModel: makeContainerModel(30, 27, {
        0: { id: "elytra", amount: 1, durability: 0.72, name: L("鞘翅", "Elytra") },
        1: { id: "fireworks", amount: 64, name: L("烟花火箭", "Firework Rocket") },
        2: { id: "totem", amount: 1, name: L("不死图腾", "Totem of Undying") },
        3: { id: "apple_golden", amount: 32, name: L("金苹果", "Golden Apple") },
        4: { id: "ender_pearl", amount: 16, name: L("末影珍珠", "Ender Pearl") },
        5: { id: "shulker_shell", amount: 12, name: L("潜影壳", "Shulker Shell") },
        6: { id: "experience_bottle", amount: 64, name: L("附魔之瓶", "Bottle o' Enchanting") },
        7: { id: "chorus_fruit", amount: 32, name: L("紫颂果", "Chorus Fruit") },
        8: { id: "diamond_pickaxe", amount: 1, durability: 0.94, name: L("精准采集钻石镐", "Silk Touch Pickaxe") },
        10: { id: "obsidian", amount: 64, name: L("黑曜石", "Obsidian") },
        11: { id: "beacon", amount: 1, name: L("信标", "Beacon") },
        12: { id: "lantern", amount: 32, name: L("灯笼", "Lantern") },
      }),
      inventoryContainerItemsModel: makeContainerModel(29, 27, {
        0: { id: "planks_oak", amount: 64 },
        1: { id: "cobblestone", amount: 64 },
        2: { id: "stick", amount: 32 },
        3: { id: "coal", amount: 40 },
        4: { id: "iron_ingot", amount: 28 },
        5: { id: "redstone_dust", amount: 32 },
        9: { id: "arrow", amount: 48 },
        10: { id: "bucket_lava", amount: 1 },
        12: { id: "ender_pearl", amount: 8 },
        18: { id: "bread", amount: 16 },
        19: { id: "apple_golden", amount: 6 },
      }),
      hotbarContainerItemsModel: makeContainerModel(28, 9, {
        0: { id: "diamond_sword", amount: 1, durability: 0.92 },
        1: { id: "diamond_pickaxe", amount: 1, durability: 0.76 },
        2: { id: "diamond_axe", amount: 1, durability: 0.85 },
        3: { id: "torch", amount: 64 },
        4: { id: "cobblestone", amount: 64 },
        5: { id: "beef_cooked", amount: 32 },
        6: { id: "bucket_water", amount: 1 },
        7: { id: "bow_standby", amount: 1, durability: 0.52 },
        8: { id: "carrot_golden", amount: 16 },
      }),
      cursorContainerItemsModel: makeContainerModel(59, 1, {}),
      furnaceModel: {
        burnProgress: 0.62,
        litProgress: 0.78,
      },
      furnaceIngredientContainerItemsModel: makeContainerModel(25, 1, {
        0: { id: "raw_iron", amount: 16 },
      }),
      furnaceFuelContainerItemsModel: makeContainerModel(24, 1, {
        0: { id: "coal", amount: 32 },
      }),
      furnaceResultContainerItemsModel: makeContainerModel(26, 1, {
        0: { id: "iron_ingot", amount: 12 },
      }),
      anvilModel: {
        previewItemName: L("王者之剑", "Excalibur"),
        hasInputItem: true,
        shouldCrossOutIconBeVisible: false,
        costText: L("附魔花费: 5", "Enchantment Cost: 5"),
        costSentiment: "positive",
      },
      anvilInputContainerItemsModel: makeContainerModel(0, 1, {
        0: { id: "diamond_sword", amount: 1, durability: 0.65 },
      }),
      anvilMaterialContainerItemsModel: makeContainerModel(1, 1, {
        0: { id: "book_enchanted", amount: 1 },
      }),
      anvilResultPreviewContainerItemsModel: makeContainerModel(2, 1, {
        0: { id: "diamond_sword", amount: 1, durability: 1.0 },
      }),
      armorContainerItemsModel: makeContainerModel(6, 4, {
        0: { id: "diamond_helmet", amount: 1, durability: 0.9 },
        1: { id: "diamond_chestplate", amount: 1, durability: 0.82 },
        2: { id: "diamond_leggings", amount: 1, durability: 0.78 },
        3: { id: "diamond_boots", amount: 1, durability: 0.85 },
      }),
      offhandContainerItemsModel: makeContainerModel(34, 1, {
        0: { id: "totem", amount: 1 },
      }),
      craftingInputContainerItemsModel: makeContainerModel(13, 9, {
        0: { id: "planks_oak", amount: 4 },
        1: { id: "planks_oak", amount: 4 },
        2: { id: "planks_oak", amount: 4 },
        3: { id: "planks_oak", amount: 4 },
      }),
      craftingOutputPreviewContainerItemsModel: makeContainerModel(14, 1, {
        0: { id: "crafting_table_top", amount: 1 },
      }),
      inventoryModel: {
        info: {
          shouldHelmetIconBeVisible: false,
          shouldChestplateIconBeVisible: false,
          shouldLeggingsIconBeVisible: false,
          shouldBootsIconBeVisible: false,
          shouldShieldIconBeVisible: false,
        },
      },
      recipeBookModel: {
        open: false,
        filtering: false,
        searchString: "",
        selectedTab: 0,
        selectedTabLabel: L("全部", "All"),
        tabs: [
          { id: "all", index: 0 },
          { id: "construction", index: 1 },
          { id: "equipment", index: 2 },
          { id: "items", index: 3 },
          { id: "nature", index: 4 },
        ],
      },
      recipeBookContainerItemsModel: makeContainerModel(21, 20, {
        0: { id: "torch", amount: 4, name: L("火把", "Torch") },
        1: { id: "stick", amount: 4, name: L("木棍", "Stick") },
        2: { id: "diamond_pickaxe", amount: 1, name: L("钻石镐", "Diamond Pickaxe") },
        3: { id: "diamond_sword", amount: 1, name: L("钻石剑", "Diamond Sword") },
        4: { id: "bread", amount: 1, name: L("面包", "Bread") },
        5: { id: "bookshelf", amount: 1, name: L("书架", "Bookshelf") },
        6: { id: "lantern", amount: 1, name: L("灯笼", "Lantern") },
        7: { id: "compass_item", amount: 1, name: L("指南针", "Compass") },
        8: { id: "clock_item", amount: 1, name: L("时钟", "Clock") },
        9: { id: "paper", amount: 3, name: L("纸", "Paper") },
        10: { id: "book_normal", amount: 1, name: L("书", "Book") },
        11: { id: "arrow", amount: 4, name: L("箭", "Arrow") },
      }),
      grindstoneInputContainerItemsModel: makeContainerModel(50, 1, {
        0: { id: "diamond_sword", amount: 1, durability: 0.45 },
      }),
      grindstoneAdditionalContainerItemsModel: makeContainerModel(51, 1, {
        0: { id: "diamond_sword", amount: 1, durability: 0.35 },
      }),
      grindstoneResultPreviewContainerItemsModel: makeContainerModel(52, 1, {
        0: { id: "diamond_sword", amount: 1, durability: 0.85 },
      }),
      loomInputContainerItemsModel: makeContainerModel(41, 1, {
        0: { id: "banner_pattern", amount: 1, name: L("白色旗帜", "White Banner") },
      }),
      loomDyeContainerItemsModel: makeContainerModel(42, 1, {
        0: { id: "dye_powder_blue", amount: 16, name: L("蓝色染料", "Blue Dye") },
      }),
      loomMaterialContainerItemsModel: makeContainerModel(43, 1, {
        0: { id: "banner_pattern", amount: 1, name: L("旗帜图案", "Banner Pattern") },
      }),
      loomResultPreviewContainerItemsModel: makeContainerModel(44, 1, {
        0: { id: "banner_pattern", amount: 1, name: L("蓝纹旗帜", "Patterned Banner") },
      }),
      loomModel: {
        patterns: [
          { iconUrl: "geo-item://banner_pattern", isSelected: true },
          { iconUrl: "geo-item://dye_powder_blue", isSelected: false },
          { iconUrl: "geo-item://dye_powder_red", isSelected: false },
          { iconUrl: "geo-item://dye_powder_green", isSelected: false },
          { iconUrl: "geo-item://dye_powder_yellow", isSelected: false },
          { iconUrl: "geo-item://dye_powder_purple", isSelected: false },
          { iconUrl: "geo-item://dye_powder_orange", isSelected: false },
          { iconUrl: "geo-item://dye_powder_cyan", isSelected: false },
          { iconUrl: "geo-item://dye_powder_magenta", isSelected: false },
          { iconUrl: "geo-item://dye_powder_lime", isSelected: false },
          { iconUrl: "geo-item://dye_powder_pink", isSelected: false },
          { iconUrl: "geo-item://dye_powder_white", isSelected: false },
        ],
      },
      ContainerItem: makeSlotItem(null),
      bundleModel: {
        colorMode: "dark",
        fillLabel: "0 / 64",
        fillWidth: "0%",
        hiddenAmount: 0,
        isEmpty: true,
        isFull: false,
        items: [],
        name: L("收纳袋", "Bundle"),
        selectedSlot: -1,
      },
      customSplitModel: {
        amount: 0,
        fillWidth: "0%",
      },
    };

    function applySolidRouteContext(routePath) {
      const p = String(routePath || "");
      const m = solidModels.containerModel;
      if (p.includes("furnace")) {
        m.name = p.includes("blast") ? L("高炉", "Blast Furnace") : L("熔炉", "Furnace");
        m.colorMode = p.includes("blast") ? "blastFurnace" : "furnace";
      } else if (p.includes("smoker")) {
        m.name = L("烟熏炉", "Smoker");
        m.colorMode = "smoker";
      } else if (p.includes("anvil")) {
        m.name = L("铁砧 · 修复与命名", "Anvil · Repair & Name");
        m.colorMode = "anvil";
      } else if (p.includes("barrel")) {
        m.name = L("木桶", "Barrel");
        m.colorMode = "barrel";
      } else if (p.includes("shulker")) {
        m.name = L("潜影盒", "Shulker Box");
        m.colorMode = "purple";
      } else if (p.includes("loom")) {
        m.name = L("织布机", "Loom");
        m.colorMode = "dark";
      } else if (p.includes("workbench")) {
        m.name = L("工作台", "Crafting Table");
        m.colorMode = "dark";
      } else if (p.includes("grindstone")) {
        m.name = L("砂轮", "Grindstone");
        m.colorMode = "dark";
      } else if (p.includes("ender-chest")) {
        m.name = L("末影箱", "Ender Chest");
        m.colorMode = "enderChest";
      } else if (p.includes("copper-chest")) {
        m.name = L("铜箱子", "Copper Chest");
        m.colorMode = "copper";
      } else if (p.includes("dispenser")) {
        m.name = L("发射器", "Dispenser");
        m.colorMode = "dark";
      } else if (p.includes("dropper")) {
        m.name = L("投掷器", "Dropper");
        m.colorMode = "dark";
      } else if (p.includes("inventory")) {
        m.name = L("合成与装备", "Crafting & Inventory");
        m.colorMode = "inventory";
      } else {
        m.name = L("大箱子", "Chest");
        m.colorMode = "chest";
      }
    }

    // Apply all 347 verified schema defaults as non-destructive additive fallbacks
    // (NEVER overwrites any hand-crafted field, array, or interactive method!)
    applyVerified347SchemaFallbacks(core, facets, queries, solidModels);

    return {
      config: cfg,
      core: core,
      facets: facets,
      queries: queries,
      settings: settings,
      dduiStore: dduiStore,
      storageState: storageState,
      tradeState: tradeState,
      coreOptions: coreOptions,
      extraLargeUIState: extraLargeUIState,
      realmsServerSettings: realmsServerSettings,
      syncActiveWorldToList: function () {
        const we = facets["vanilla.worldEditor"];
        if (!we || !we.worldData || !we.worldData.general) return;
        const found = worldsById[we.currentWorldId] || worldsList[0];
        if (!found) return;
        found.name = we.worldData.general.worldName;
        found.gameMode = we.worldData.general.gameMode;
        found.difficulty = we.worldData.general.difficulty;
        found.isHardcore = we.worldData.general.isHardcore;
        if (we.worldData.multiplayer) {
          found.isMultiplayerEnabled = !!we.worldData.multiplayer.multiplayerGame;
        }
        if (we.worldData.advanced) {
          found.showDaysPlayed = !!we.worldData.advanced.showDaysPlayed;
        }
        if (Array.isArray(we.worldData.betaFeatures)) {
          found.isExperimental = we.worldData.betaFeatures.some((f) => !!f.isEnabled);
        }
      },
      commandGroupSpecs: COMMAND_GROUP_METHODS,
      worldsList: worldsList,
      worldsById: worldsById,
      solidModels: solidModels,
      applySolidRouteContext: applySolidRouteContext,
      editorUXEvents: buildEditorUXEvents(isZh),
      rebuildSettings: function (newLocale, nextInGame) {
        const zh = String(newLocale || cfg.locale || "").toLowerCase().startsWith("zh");
        if (nextInGame !== undefined) cfg.inGame = !!nextInGame;
        const freshSettings = buildSettingsData(zh, !!cfg.inGame);
        ["groupInfo", "groups", "booleans", "numbers", "options", "strings", "actions", "texts", "banners", "keybindDefaults"].forEach(function (bucket) {
          if (!settings[bucket]) settings[bucket] = {};
          Object.keys(settings[bucket]).forEach(function (k) { delete settings[bucket][k]; });
          Object.assign(settings[bucket], freshSettings[bucket] || {});
        });
      },
      rebuildLocaleStrings: function (newLocale) {
        const zh = String(newLocale || "").toLowerCase().startsWith("zh");
        const freshSettings = buildSettingsData(zh, !!cfg.inGame);
        ["groupInfo", "groups", "booleans", "numbers", "options", "strings", "actions", "texts", "banners", "keybindDefaults"].forEach(function (bucket) {
          if (!settings[bucket]) settings[bucket] = {};
          Object.keys(settings[bucket]).forEach(function (k) { delete settings[bucket][k]; });
          Object.assign(settings[bucket], freshSettings[bucket] || {});
        });
        applySolidRouteContext(cfg.route);
      },
    };
  }

  global.__OREUI_MOCK_DATA__ = {
    createMockState: createMockState,
    EDITOR_DARK_THEME: EDITOR_DARK_THEME,
    DDUI_CUSTOM_FORM_DEFINITION: DDUI_CUSTOM_FORM_DEFINITION,
    COMMAND_GROUP_METHODS: COMMAND_GROUP_METHODS,
    VERIFIED_347_SCHEMA_DEFAULTS: VERIFIED_347_SCHEMA_DEFAULTS,
  };
})(window);
