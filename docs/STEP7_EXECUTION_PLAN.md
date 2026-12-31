# 步骤 7：基于 MCDK 与 PyreactMC 的逐像素一致完整实施方案（权威执行规范）

> **状态**：步骤 7 开发与验收规范。自本地基线 `4471f47` 起，按 [全量重新审计方案](STEP7_REAUDIT_PLAN.md) 复核已有实现和每一波次的验收证据。[当前进度](STEP7_PROGRESS.md)
> **上位红线文档**：[AGENTS.md](../AGENTS.md) · **总体阶段规划**：[ENGINEERING_PLAN.md](ENGINEERING_PLAN.md) · **步骤 1～6 冻结基线报告**：[PRE_STEP7_AUDIT.md](PRE_STEP7_AUDIT.md)

---

## 一、最高目标、平台边界与唯一真值铁律

### 1.1 终极交付目标
在 `pyreact-ore-ui`（`v2` 分支）中，面向**网易《我的世界》基岩版（3.11+）ModSDK + PyreactMC（Python 2.7 / JsonUI）**完成一套**与国际基岩版 `1.26.7101.0` 官方渲染逐像素一致**的声明式 Ore UI 组件底座与全量界面模板库：
- **集合 T1 全覆盖（272 / 272 项）**：与 [`docs/inventory/elements_t1.json`](inventory/elements_t1.json) 1:1 机器映射对齐（`menus` 106 + `gameplay_react` 36 + `ddui` 34 + `gameplay_solid` 42 + `editor` 54）；
- **集合 T2 全覆盖（216 / 216 项）**：与 [`docs/inventory/screens_t2.json`](inventory/screens_t2.json) 1:1 机器映射对齐（跨全部 6 套入口 HTML：188 个完整实装界面 + 5 个模式变体 + 18 个重定向/别名路由 + 5 个原版编译期空桩显式登记）；
- **确定性资源包（`resource_pack/`）**：全量贴图、预合成九宫格状态皮肤、分级双字重双档活字印刷图集、原版 UI 音效包与作用域原生模板 `ui/OreUI.json`；
- **可运行示例与双层回归门禁（`examples/`、`tests/`、`tools/`）**：开箱即跑，Layer A 离线契约测试 + `minecraft_py review`（`0 warning / 0 risk`）+ Layer B 纯后台实机 3-Up 逐像素回归全绿。

### 1.2 平台与输入设备范围（明确边界）
- **当前必须 100% 适配并逐像素验收**：
  1. **PC 键鼠模式**（网页 Harness `inputMethod=2`，实机桌面键鼠分支：含鼠标 `default / hover / pressed / disabled / selected` 全状态、常驻 3D 立体 `scroll_mouse` 滚动条、`scroll_speed=40`、滚轮与光标编辑、PC 键位图例与紧凑间距）；
  2. **触屏模式**（网页 Harness `inputMethod=1`，实机移动端 / 触屏分支：含 `scroll_touch` 手势滚动与无常驻轨道槽、触屏关闭按钮与大热区布局、窄屏/移动端响应式断点）。
- **当前明确不纳入范围**：
  - **暂不考虑手柄（Gamepad）适配**（不做手柄十字键焦点导航树、手柄专属焦点外发光环与 ABXY/肩键手柄图例切换；所有原生按钮显式关闭 `$focus_enabled` 以杜绝首按钮自动聚焦假悬停）。

### 1.3 唯一视觉真值源铁律（严禁抄错基准）
- **唯一视觉、几何、字重、配色与状态真值**：本地冻结运行的**步骤 4 官方原版渲染 Harness**（`http://127.0.0.1:4173/harness/<entry>?route=...`，直接运行国际版 `1.26.71` 官方 JS/CSS Bundle + 31 条 Cohtml/Renoir 兼容规则）。
- **严禁将步骤 6 离线 TS 模板（`offline/src/templates/*.tsx`）当作视觉或布局参考**：
  - 如 [`PRE_STEP7_AUDIT.md`](PRE_STEP7_AUDIT.md) Gate 8 所记录，步骤 6 的离线 TS 模板相对官方原版 Harness 仍存在平均 `MAE = 21.64` 的简化偏差；
  - `offline/src/templates/*.tsx` **仅允许参考其解耦 `props` 参数命名**；Python 端所有盒模型尺寸、内边距、切片、颜色、字号、字重与子控件层级**必须 100% 提取自 `/harness/` 官方原版渲染实时 DOM**。
- **深层子状态真值提取规则**：对于无法通过单条静态 URL 直达的确认弹窗、下拉展开菜单、侧边抽屉、Tooltip、`hover` / `pressed` 态，一律通过 **Playwright 交互剧本**驱动 `/harness/` 进入对应真实状态后提取计算样式并截取官方参考图。
- **只读保护红线**：严禁修改 `D:\Program\Minecraft`、冻结的 `offline/`、上游 `PyreactMC`、`better-building-editor` 或 `main` 分支；未经用户明确指令严禁执行 `git push`。

### 1.4 100% 纯后台无侵入实机调试铁律
- 网易 `3.11.0.499929` 受管实例必须全程通过 `tools/keep_mcdk_daemon.py` 注入 `native_focus_guard.dll`（强制 `WS_EX_NOACTIVATE`）与隔离补丁版 `mcdk.exe` 驻留后台运行；
- **严禁**把游戏窗口弹到前台、**严禁**抢占用户窗口焦点、**严禁**移动或模拟操作系统的真实物理鼠标与键盘（禁止 Win32 `SendInput` / `SetForegroundWindow` / `_activate_window`）；
- 所有截图统一走 `native_wgc_capture.exe`（`Windows.Graphics.Capture` 纯后台合成器直采，强制校验 `background_safe == True` 与前后焦点未变）；
- 所有窗口改尺寸统一走纯后台 `SetWindowPos(..., SWP_NOACTIVATE | SWP_NOZORDER)`；所有 UI 点击、输入、滑块与滚动注入统一走 MCDK 进程内 IPC（`simulate.py` / `mcdk.py exec`）。

---

### 1.5 源码等价移植与离线优先开发流程

先从最终 UI 的路由和状态向下查清模板、基础组件及直接引用，再从基础组件向上移植和回归。AI 在编码前依据官方源码确定资产、变体、适用状态和依赖。离线验证机自动采集官方真值，回放并检查状态覆盖，实机集中裁决引擎差异。三层职责、增量命令和证据状态见 [Step 7 日常开发流程](STEP7_DEVELOPMENT_WORKFLOW.md)。

1. **编码前追踪真值。** 从冻结的国际版 `hbui` Bundle 定位目标组件及其样式、主题、资产和依赖，记录 Props、默认值、布局公式、所有条件分支、状态、事件、焦点、动画、音效和生命周期。通过官方源码可确定的边界条件，必须在实现时覆盖。下拉框包括展开方向及可用空间、视口约束、滚动/裁剪、外点关闭、焦点恢复和父级滚动或窗口变化。涉及宿主行为时查 IDA、ModSDK 文档及 PyreactMC 源码，禁止以猜测填补差异。
2. **完整映射到 PyreactMC。** 将官方行为转写到现有组件、Hooks、布局和 JsonUI 适配层。保留官方分支的语义；平台差异集中在公共适配层并记录来源与理由，避免用页面专属位置补偿掩盖公共组件错误。
3. **先跑离线真值回归。** 复用 `tests/pyreact_harness.py` 的真实 PyreactMC reconciler、layout、hooks 和离线宿主记录器。对网页真值与离线输出建立语义节点映射，比较组件树、布局盒、样式/资源、裁剪与滚动、状态转换、输入序列、回调、动画时间轴、声音调用及卸载清理。日常按改动影响范围运行离线回归；工具只为已证实的缺口扩展，不重复建设已有能力。
4. **集中验证引擎边界。** 实机用于离线模型无法证明的行为，包括原生节点绘制与合成、物理像素取整、实际鼠标命中和遮挡、焦点/输入投递、触屏/拖拽/滚动、动画播放和声音。按公共原语或组件批次运行受管后台实例。确认的引擎行为回填到适配层及离线回归。
5. **最终门禁仍按原标准执行。** 离线全绿不能代替规定的实机像素、字体排印、真实交互、动态播放与场景证据。每份进度记录分开列出源码已追踪、离线已通过、实机已通过和未验证项；通过结论不得超出证据覆盖范围。

执行顺序为官方源码/文档分析 → 等价实现 → 离线增量回归 → 分批实机裁决 → 修复公共根因 → 全量最终回归。开发效率目标是将绝大多数迭代放在离线阶段。不得为追求固定比例而省略实机最终门禁或重复开发验证工具。

## 二、目标目录架构与模块职责

```text
pyreact-ore-ui/ (branch: v2)
├── resource_pack/
│   ├── manifest.json
│   ├── sounds/
│   │   ├── sound_definitions.json          # 原版 UI 音效注册（统一 volume=1.0，防双重衰减）
│   │   └── pyreact_ore/*.ogg|*.wav         # 从 sounds.brarchive 解码导出的原版 Ore UI 音效
│   ├── textures/
│   │   ├── ui/white_bg.png
│   │   └── pyreact_ore/
│   │       ├── hbui/ editor/ vanilla/      # 全量 PNG + JPG/SVG 转 PNG + GIF/WebM 序列帧精灵图
│   │       ├── gradients/                  # 预烘焙 CSS 线性/径向渐变与阴影条带
│   │       ├── protocol_fallbacks/         # 9 大自定义协议离线对拍同源静态贴图
│   │       ├── skin/                       # build_skin.py 预合成 0 误差九宫格状态皮肤
│   │       └── type/                       # Tier-1 双字重双档(32/64) + Tier-2 单档(32) + 8px 倍数像素字库
│   └── ui/
│       ├── _ui_defs.json
│       ├── PyreactBase.json                # 静音 button、清空默认 placeholder、透明 slider
│       └── OreUI.json                      # 作用域原生模板（pressable/nav/slider/input/readonly/scroll/glyph）
├── oreui/
│   ├── tokens/                             # 颜色/语义集合/间距/字体度量(_font_atlas + 懒加载生僻字)/资产与序列帧目录
│   ├── core/
│   │   ├── pyreact_bridge.py               # 宿主 PyreactMC 零侵入桥接（保留归属声明）
│   │   ├── metrics.py                      # 物理像素吸附 snap_physical_px、ScreenSize vs SafeArea 响应式 Hook
│   │   ├── input_mode.py                   # PC / Touch 双模同步与受控覆写
│   │   ├── sound.py                        # 单次增益标定、有效提交发声矩阵、-3 同名音效重置重播、levelId 绑定
│   │   ├── _skins.py                       # 九宫格状态皮肤绑定与 L+R<w, T+B<h 数学门禁
│   │   ├── _text.py                        # 活字印刷排版（__name__='LabelPrimitive'、量测/绘制统一、half-leading、ellipsis、空白零克隆、§ 码）
│   │   ├── _button.py                      # NativeOrePressable（__name__='ButtonPrimitive' 兼容 simulate.py、60fps 三态 + 真子节点 visualState）
│   │   ├── _slider.py                      # NativeOreSlider（内缩有效行程、拖拽锁防打架、离散刻度池）
│   │   ├── _input.py                       # 单行/多行 NativeOreInput / SearchInput / MultilineInput / ReadOnlyInput（活字↔编辑态零跳变）
│   │   ├── _scroll.py                      # 均保持 __name__='ScrollViewPrimitive' 的 Auto/Mouse/Touch 独立类 + 切页重置 + 视口虚拟化
│   │   ├── _clip.py                        # NativeOreClipPanel（ore_clip_panel_tmpl，clips_children:true 补齐 Pyreact Style 缺失的 overflow:hidden）
│   │   ├── _image.py                       # 等比 contain、frameDurations 独立帧时长 UV 动画、?animations=0 静帧锁
│   │   ├── _joined.py                      # NativeOreJoinedRow 物理像素栅格共边对齐 + 纵向共享 1px 边框
│   │   ├── _shield.py                      # 矩形差集挖洞防穿透层（自动绕开 Input 焦点区）
│   │   ├── _portal.py                      # 挂载至 /root 的跨滚动裁剪浮层（遵循全局 Layer 预算表）+ PaperDoll 压制 + Esc/Back 五级返回栈
│   │   ├── _page_cache.py                  # 8 页 LRU OrePageCache（隐藏页跳过布局、ore_cached_page_ 安全前缀）
│   │   └── _protocol_visuals.py            # geo-item / paperdoll / qr / minimap 等“实机原生 vs 对拍同源贴图”适配器
│   ├── components/                         # 272 项 T1 基础元素全量实现 + t1_registry.py (1:1 对应 elements_t1.json)
│   └── templates/                          # 216 项 T2 界面模板全量实现 + t2_registry.py (1:1 对应 screens_t2.json)
├── tools/
│   ├── extract_harness_specs.py            # Playwright 从 :4173/harness/ 提取五态 DOM 规格与参考裁切图
│   ├── sync_harness_fixtures.py            # 从 offline/harness/mock_data.js 同步中文文案、默认状态与缩略图映射
│   ├── build_skin.py                       # 预合成九宫格状态皮肤（含 Renoir 中线裁剪 + 四角混合色 0 误差校验）
│   ├── build_typography.py                 # Tier-1/Tier-2 双字重双档平滑字库 + 8px 整数倍全家族像素字库烘焙
│   ├── build_resource_pack.py              # 一键构建贴图/GIF序列帧/协议贴图/FSB5音效/皮肤/字库/JsonUI
│   ├── keep_mcdk_daemon.py                 # 后台无焦点守护实例管理器（SHA256 强校验）
│   └── verify_pyreact_pixel.py             # 纯后台无激活改尺寸 + WGC 实拍 + 严格同分辨率 3-Up tol=0 对拍器
├── examples/                               # 网易 ModSDK 完整演示包（T1 全态矩阵 + T2 路由浏览 + 独立业务接入示例）
└── tests/                                  # Layer A 离线契约单测 + 272/216 覆盖门禁 + Layer B 实机像素与 50 轮防泄漏回归
```

---

## 三、十大核心技术子系统精确设计规范

### 3.1 实时 DOM 真值提取与同源数据同步（`extract_harness_specs.py` & `sync_harness_fixtures.py`）
1. **五态 × 双输入模式 × 多倍率自动提取**：
   - 使用无头 Playwright 访问 `http://127.0.0.1:4173/harness/<entry>?route=...&locale=zh_CN&animations=0`，分别在 `inputMethod=2`（PC）与 `inputMethod=1`（Touch）、`guiScale=2 / 3 / 4` 下提取全部核心控件在 `default / hover / pressed / disabled / selected` 下的精确盒模型（`width/height/padding/gap/margin`）、计算配色、阴影/斜面厚度、`border-image-slice`、字体族/字号/字重/行高/字距，并保存 `1:1` 物理像素参考裁切图至 `.runtime/harness_specs/`。
2. **严禁手拍魔法数字**：组件与模板代码中禁止出现任何未经 `extract_harness_specs.py` 或 `elements_t1.json` 证实的猜测色值、臆造绿竖条、臆造全宽绿底线或随意缩放系数。
3. **同源 Mock 数据与底板同步**：
   - `tools/sync_harness_fixtures.py` 直接从 `offline/harness/mock_data.js` 导出完全一致的中文存档名、种子号（如 `-142857963`）、默认开关状态、资源包列表与缩略图映射供 Python 模板默认 `props` 使用；
   - 对非全屏界面（如 `EditWorld`、模态弹窗、局内容器）进行整页 3-Up 对拍时，网页 Harness 与网易实机测试宿主支持切换统一的纯色基准底板（同时单独保留半透明遮罩层 alpha 校验），消除动态樱花全景与实机随机云朵造成的背景噪音。

### 3.2 预合成 9-Slice 状态皮肤与纹理硬门禁（`build_skin.py`）
1. **彻底取代多层碎条拼接**：废除用 10+ 个 `pr.Image` 拼四边与内高光的做法；每个交互控件状态由 `build_skin.py` 生成完整的预合成九宫格 PNG：
   - `OreButton`（6 大语义角色 × 4 态，精确还原顶部亮边、左右内边、底部 `2` 逻辑 px 3D 立体暗唇及 `pressed` 压平下沉态）；
   - `OreSwitch` / `HardcoreSwitch`（精确还原**上下凸出轨道边界的 3D 立体大方块滑块**、`I` / `O` 指示标与 `on/off × default/hover/pressed/disabled` 全 8 态）；
   - `OreCheckbox` & `OreRadio`（原版复选框与**菱形**单选指示器全 5 态）；
   - `OreSlider`（粗实绿色填充条、深灰凹陷轨道、凸出 3D 立体滑块、离散刻度竖线与端点内缩）；
   - `OreDropdown`（带底部立体唇边的凸起按钮皮肤 + 左对齐文本 + 右侧整数像素箭头）；
   - `OreTextField` / `OreSearchBar` / `EditorVector3Input`（顶部内凹阴影框 + `hover/focused` 亮边 + 只读禁用态）；
   - `OreSideMenu`（无臆造绿竖条；选中/悬停整行凸起 + 分组标题留白与分隔线）与 `OreTabBar`（选中态居中短白底条 + 未选态 3D 标签）；
   - `OreOptionPanel`（连续无缝 `#48494a` 行面板 + 上暗 `#333334` 下亮 `#5a5b5c` 双色分隔槽）；
   - `OreScrollView` 轨道与滑块（含滑块底部覆盖全宽的 `20%` 黑色投影与内容区顶边 `12.5%` 半透明渐变阴影）；
   - 局内与编辑器专属皮肤：经典浅灰 `#c6c6c6` `McPanel` 容器面板 vs 深色 `(4,4,4,6)` DDUI 面板、安全切片 `ItemSlot` / `InventoryHotbar` 全态、原版熔炉燃烧火焰与灰变白进度箭头、交易槽位皮肤。
2. **Cohtml/Renoir 5 处半边框中线裁剪与四角交汇像素保真**：
   - 严格按 [`offline/harness/cohtml_compat.css`](../offline/harness/cohtml_compat.css) 已验证的 **5 处 Renoir 半边框中线合成公式**（外 `0.1rem` 与父底色混合、内 `0.1rem` 与自身不透明底色混合：覆盖 `SideMenu.ListItem`、`ServerForm` 底栏、`ScreenshotShowcase` 分页栏、`RealmsFeedModeration` 底栏、`EditorProject` 面板顶栏）预合成材质，彻底杜绝双像素凹槽伪影；
   - 按钮与滑块四角两条半透明反光边交汇的 `1×1` 角点像素按两次 alpha 叠加精确计算（如 `#d0d1d4` 按钮右上角 `#f4f4f5`），生成后直接与网页 Harness 对应控件像素做 **`0` 容差核对**。
3. **半逻辑像素（`0.1rem = 0.5` 逻辑 px）细边处理**：
   - 鉴于网易 `originNineSlice` 最小切片步进为 `1` 个整逻辑像素，凡含 `0.1rem`（`guiScale=4` 下 `2` 物理 px、`guiScale=2` 下 `1` 物理 px）上下双色细边的控件（如侧栏选中/悬停项），采用高度锁为 `1.0` 逻辑 px（承载 2 行纹素）的上下边栏子图 + 中间纯色拉伸结构，禁止用粗九宫格把细边放大一倍。
4. **规避 JsonUI 非离屏组透明度（Group Opacity）**：
   - 网易 JsonUI 父节点 `opacity` 会逐子控件分别乘算导致叠层露底；所有 `disabled` 态一律预合成为单层不透明/预混合贴图，严禁对多图叠层设父容器 `opacity`。
5. **纹理与图标四道硬门禁**：
   - **九宫格数学门禁**：所有状态的九宫格参数 `(L, R, T, B)` 必须严格满足 `L + R < png_w` 且 `T + B < png_h`（`tests/` 静态全量断言，彻底消灭 `ItemSlot` 悬停越界畸变块）；
   - **透明边缘防黑晕（Alpha Bleed）**：所有带透明通道的生成贴图、美白遮罩图标与字形图集，透明像素统一填充邻近前景色 `(R, G, B, 0)`（严禁留 `(0, 0, 0, 0)` 导致双线性采样渗出黑灰脏边）；
   - **色彩元数据剥离**：所有导出 PNG 强制剥离 `gAMA`、`iCCP`、`sRGB`、`cHRM` chunk，确保 DirectX 原始纹素读取与 Chromium sRGB 零色偏；
   - **像素图标整数尺寸门禁**：所有非九宫格像素画图标与按键图例严禁乘小数系数（如 `size * 0.55`），必须按整数逻辑像素（或当前 `guiScale` 物理像素整数）1:1 居中放置，防止最近邻采样随机吞行吞列。

### 3.3 分级双字重双档活字印刷系统（`build_typography.py` & `oreui/core/_text.py`）
1. **全量官方字体家族对齐与双采样模板分离**：
   - **像素字体模板 `ore_pixel_glyph_tmpl`（`"bilinear": false` 最近邻锐利采样）**：严格按 **8px 整数倍字号（`16px / 32px / 48px / 64px`，废除会撕裂笔画的 `54px`）** 烘焙 `hbui/fonts/` 中的 `Minecraft-Seven-v4`、`Minecraft Seven Pixel Perfect`（Regular / Bold / Italic）、`Minecraft Five v2`（Regular / Bold）、`Minecraft Five v3`、`Minecraft Ten v2`（立体块体大标题）及 `Minecraft Legacy Emoji`（`U+E000..U+E1FF` 矿币、心形、护甲、饥饿、星级与输入符文）；
   - **平滑字体模板 `ore_smooth_glyph_tmpl`（`"bilinear": true` 双线性平滑采样）**：烘焙 `NotoSansSC-Regular`、`Noto Sans`（Regular / Bold / Italic / BoldItalic）与 `NotoSansMerged-Regular`。
2. **中文 `Regular (400)` + `Synthetic Bold (700)` 双字重**：
   - 国际版仅内置静态 `NotoSansSC-Regular.otf`，网页端在 `font-weight: 700`（如 `EditWorld` / `Settings` 所有行标题、弹窗标题、粗体按钮）下触发浏览器合成加粗；
   - `build_typography.py` 通过与 Playwright 渲染字形逐字标定等效描边膨胀参数，烘焙独立的中文 **Bold** 字形，彻底解决标题粗细失配。
3. **Tier-1 / Tier-2 显存与内存预算分级（防止 `2.4 GiB` 显存爆炸）**：
   - **Tier-1 核心高频集**（GB2312 常用汉字 ~6,763 字 + 官方 `zh_CN.lang` 6,287 条词条及 `offline/` 全量出现字符 + 全套中文标点符号）：烘焙 **Regular + Bold 双字重** × **`32px` + `64px` 双档图集**；运行时根据 `目标物理字高 = 逻辑字号 × 实机倍率 S` 自动选档（`≤ 32px` 用 `32px` 图集，`> 32px` 用 `64px` 图集），在 `2× / 3× / 4×` 下始终落在 `[1×, 2×]` 最佳下采样甜点区；
   - **Tier-2 生僻字兜底集**（其余 ~24,000 个生僻 CJK 汉字，供玩家输入生僻存档名/聊天兜底）：仅保留紧凑单档 `32px` 常规体，且字形坐标字典拆为独立懒加载模块，首屏 `import oreui` 零内存负担。
4. **根治 `_text.py` 四大排版误差 + 单行省略号截断（`ellipsis`）+ 空白零克隆 + `§` 格式化码 + 零全局污染**：
   - **量测与绘制参数 100% 同一**：`_intrinsic_width`、测量钩子与 `paint()` 统一传入完全相同的 `font_family`、`font_weight` 与 `letter_spacing`（杜绝量测漏算字距导致单行按钮折行或居中标题偏右）；
   - **CSS `half-leading` 垂直居中对齐**：按 `y = row * line_height + (line_height - ascent - descent) * 0.5` 计算字形纵坐标，消除不同 `lineHeight` 下的 `1~4px` 垂直漂移；
   - **单行超长省略号截断（`ellipsis=True`）**：对齐网页 CSS `white-space: nowrap; overflow: hidden; text-overflow: ellipsis`（用于存档卡、商城卡、玩家列表、页签、下拉框、面包屑）——当 `singleLine=True` 且实际字宽超出容器可用 `max_width` 时，精确扣除 `…` 字形宽度后截断尾部并补齐省略号，杜绝长文本刺穿卡片右边框；
   - **整数网格像素阴影**：像素字体 `shadow=True`（如物品堆叠数量 `64`、死亡标题）严格采用整数逻辑偏移（`0.2rem = 1.0` 逻辑 px）与主题精确阴影色；
   - **单轮布局可用宽度缓存**：消除 `_available_width` 在 200+ 标签页上的 `O(N²)` 向上爬根与兄弟递归重算；
   - **空白字符零节点克隆**：空格、全角空格、制表符仅推进排版 X 坐标，**绝不克隆 `Image` 控件**；
   - **原生支持 `§` 格式化码（`Typography.FormattingCodes`）**：解析 `§0`～`§f`（16 色）、`§l`（切 Bold 字重）、`§o`、`§r`（复位）分段渲染；
   - **宿主隔离与类名契约**：仅在活字标签 Primitive 实例上生效，绝不改变宿主模组普通 `pr.Label` 的测量与排版行为；同时子类类名保持 `__name__ == "LabelPrimitive"` 以匹配 `PyreactMC/pyreact/layout.py` 的 `_needs_post_measure` 快速路径。

### 3.4 作用域原生 JsonUI 模板（`OreUI.json`）与六大核心 Primitive
所有自定义模板统一置于 `OreUI` 命名空间，零修改上游 `PyreactMC`。
> **上游 `PyreactMC` 类名硬契约（必守）**：`PyreactMC/pyreact/layout.py` 通过 `comp_type.__class__.__name__ == "ScrollViewPrimitive"` 字符串判等识别无界滚动轴、通过 `in ("PanelPrimitive", "LabelPrimitive")` 跳过二次后测，且 `debug.py` + `simulate.py` 通过类名去掉 `Primitive` 识别 `"Button"` / `"Input"` / `"Slider"` / `"ScrollView"`！因此所有自定义 Primitive 子类**必须保持与上游一致的 `__class__.__name__`**（同一基类需派生多个模板变体时，用 `type("ScrollViewPrimitive", (BaseScrollViewPrimitive,), {...})` 构造不同类对象——既满足 `reconciler._same_type` 的 `type(a) is not type(b)` 触发重克隆，又保持 `__name__ == "ScrollViewPrimitive"` 不断裂布局与 IPC 调试器！）。

1. **全局聚焦与原生音效净化**：
   - `OreUI.json` 所有按钮模板显式设置 **`"$focus_enabled": false`**（消除进入页面首按钮 `<` 自动亮起 `hover` 白框的假悬停）；
   - `PyreactBase.json` 中 `button@common.button` 保持 `"sound_name": "random.click", "sound_volume": 0.0`（以 **0 条 `[UI][error]`** 彻底静默原生点击音，避免双重音效）。
2. **`NativeOrePressable` / `NativeOreNavigationButton`（`_button.py`，类 `__name__ = "ButtonPrimitive"`）**：
   - 由 C++ 原生 `button` 以 60fps 驱动 `/default`、`/hover`、`/pressed` 三张九宫格状态贴图显隐；
   - 注册 `TouchDown / TouchUp / TouchCancel / TouchMoveOut / TouchMoveIn` 类方法回调，在按住且指针位于按钮内时将 `/content` 子面板下移 `pressOffset`（如 `2.0` 逻辑 px），移出或松手立即复位后再派发 `onClick`；
   - **真实子节点受控预览（杜绝假测）**：当传入 `visualState="hover"|"pressed"` 时，**直接切换原生 `/default`、`/hover`、`/pressed` 三个真实子节点的可见性并同步触发 `_move_content(pressOffset)`**，严禁走“把 hover 贴图绑到 `/default` 上”的旁路，确保后台静态矩阵测到的与真鼠标悬停渲染的是同一棵原生节点。
3. **`NativeOreSlider`（`_slider.py`，类 `__name__ = "SliderPrimitive"`）**：
   - 轨道背景与进度条使用 `OreUI.empty_image`（`type: image` + `skin/transparent`，避免 `common.empty_panel` 引发 `clip_direction` UI 报错）及预烘焙 Ore 轨道/进度九宫格；
   - **端点内缩有效行程**：手柄中心与离散刻度线统一分布在 `[thumb_w / 2, width - thumb_w / 2]` 内缩区间（`0%` 与 `100%` 时手柄外缘齐平轨道两端，绝不外溢半截）；
   - **拖拽受控锁**：在 `BF_SliderChanged` 拖动期间挂起外部受控 `value` 回写（防止滑块与鼠标打架跳动），待 `BF_SliderFinished` 松手时一次性吸附提交并触发 `onChangeEnd`；
   - 滑块与刻度层级写死在 `OreUI.json` 模板内，严禁在每次布局时调 `SetLayer` 打断拖拽。
4. **单行与多行 `NativeOreInput` 家族（`_input.py`，编辑类 `__name__ = "InputPrimitive"`）**：
   - **只读与禁用彻底隔离**：禁用或只读输入框（如 `EditWorld` 里的只读世界种子 `-142857963`）必须挂载**不含 `text_edit_box` 行为的 `NativeOreReadOnlyInput` / `NativeOreReadOnlyMultiline` 模板**（规避网易 `SetTouchEnable(False)` 仍可被点击聚焦并吞掉占位符的引擎缺陷）；
   - **单行 vs 多行（`<textarea>`）独立模板**：单行 `ore_input_tmpl` / `ore_search_input_tmpl` 采用垂直居中 `enabled_newline: false`；针对 `OreTextArea`（Realms 故事发帖、举报说明、命令方块、DDUI 长文本）提供独立的 **`ore_multiline_input_tmpl`（基于 `common.multiline_text_edit_box`，`"enabled_newline": true`，左上 `top_left` 锚点多行排版）**，防止多行文本被压在正中一行或无法回车换行；
   - **失焦活字 ↔ 聚焦原生编辑框零跳变对齐**：可编辑框在未聚焦时渲染活字 `NativeOreFieldText`（`clipper_panel` 预留首字左轴承余量防裁边），点击聚焦时由 `#text_edit_selected` 无缝切换至已校准锚点与 `SetTextFontSize` 的原生 `display_text`，并向返回栈协调器登记当前聚焦状态；
   - **严禁将任何 `Input` 嵌套在 `Button` 祖先节点下**，防止点击被按钮截获无法弹出输入光标。
5. **`NativeOreScrollView` 及 PC / Touch 独立类（`_scroll.py`，全部保持 `__name__ = "ScrollViewPrimitive"`）**：
   - **严格遵循 `PyreactMC` Reconciler、Layout 与路径三重契约**：
     - 上游 `ScrollViewPrimitive._real_scroll_view_path()` 优先查 `scroll_mouse` 并缓存至 `_scroll_path_cache[native_path]`，`_sync_scroll_branches()` 会强制将存在的分支 `SetVisible(True)`，`reconciler._same_type()` 按 `type(ft) is type(et)` 判定是否重克隆，且 `layout._is_scroll_node()` 检查 `__class__.__name__ == "ScrollViewPrimitive"`；
     - 因此：**严禁**在单模板内同时去掉两个分支的 `'ignored': '$touch'`；受控指定 PC 或触屏模式时，通过 `type("ScrollViewPrimitive", (OreScrollBase,), {"template_path": ...})` 构造两个独立类对象 `NativeOreMouseScrollView`（仅含 `scroll_mouse` 子树，`scroll_speed: 40`）与 `NativeOreTouchScrollView`（仅含 `scroll_touch` 子树），其 `fill_children` 仅返回各自存在的分支路径，并在 `unmount` 时清理 `_scroll_path_cache.pop(native_path, None)`；
   - **切页滚动复位**：分类设置页、好友/队伍页签等切换视图的滚动容器强制绑定包含当前页签标识的 ASCII `key`，切换时直接创建干净滚动实例，杜绝上一页偏移与惯性串台；
   - **全宽分隔线 + `scrollbarGutter` 避让 + 嵌套高度修正**：视口铺满全宽以便 PC 3D 滚动条浮于贯通分隔线之上，行内右侧交互控件按模式预留 `scrollbarGutter` 防遮挡；覆盖 `_scroll_content_size` 防止嵌套滚动容器撑爆外层滚动范围。
6. **`NativeOreClipPanel`（`_clip.py`，类 `__name__ = "PanelPrimitive"`）**：
   - 上游 `PyreactMC` 的 `Style` 未内置 `overflow: "hidden"` 且 `PyreactBase.panel` 默认不裁剪子项；
   - 在 `OreUI.json` 中注册 `ore_clip_panel_tmpl`（`"type": "panel", "clips_children": true`），封装为 `NativeOreClipPanel`，专供进度条/血条/经验条裁切、世界与商城卡片封面框、轮播图视口、手风琴折叠区与小地图视口使用，彻底杜绝子元素越界溢出。

### 3.5 顶层 `Portal`、全局分层预算（Layering Budget）、挖洞 `Shield`、`PaperDoll` 压制与五级返回栈（`_portal.py` & `_shield.py`）
1. **`NativeOrePortal` 跨裁剪挂载与全局 JsonUI 层级预算表**：
   - 鉴于 `ScrollView` 的 `scrolling_view_port` 开启了 `clips_children: true`，所有 `OreDropdown` 下拉菜单、`OreTooltip`、列表项“更多操作”浮层、`OreModal`、`OreDrawer`、`OreToast` 统一通过 `NativeOrePortal` 将原生子节点挂载至 `/root`，利用锚点 `GetGlobalPosition()` 精确对齐触发器屏幕坐标，并在外层滚动、窗口缩放或点击外部遮罩时自动同步或收起；
   - **全局 `zIndex` / `SetLayer` 分层预算（严防 `layer: 100` 滚动条刺穿浮层）**：由于 Bedrock JsonUI 子控件 `layer` 在父链路累加，且 `ScrollView` 滚动条 `bar_and_track` 占用 `+100` 层，全库强制执行统一层级区间：
     - 普通流式内容与控件内部子层：`1 ~ 20`；
     - 容器内局部角标 / 滚动顶边渐变阴影：`30 ~ 50`；
     - 滚动条轨道与滑块（`bar_and_track`）：`100`；
     - 页面粘性顶栏 / 底栏（`OreNavigationBar` / Footer）：`200`；
     - `Portal` 下拉菜单、操作浮层与 `OreTooltip`：`500`；
     - `Portal` 侧边抽屉（`OreDrawer`）：`800`；
     - `Portal` 模态弹窗与 `Shield` 遮罩（`OreModal`，嵌套每层 `+200`）：`1000+`；
     - 顶层 `OreToast` 通知：`2000`。
2. **`NativeOreShield` 矩形差集挖洞拦截**：
   - 模态框表面与全屏遮罩使用 `subtract_rectangles(bounds, input_holes)` 自动绕开启用态 `InputPrimitive` 的矩形区域生成透明吞点击 `Button` 守卫——既 100% 阻断底层 `Slider` / `Button` 点击穿透，又保证模态框内的 `Input` 可直接点击聚焦输入。
3. **`PaperDoll` 3D 穿模压制**：
   - 网易 `netease_paper_doll_renderer` 走独立 3D 渲染通道；当任何 `OreModal` / `OreDrawer` 打开时，通过全局模态计数上下文自动将底层 `PaperDoll` 临时隐藏或推远 `renderDepth`，关闭弹窗后立即恢复。
4. **`OreNavigationStack` 双端五级返回键协调器**：
   - 经查 `PyreactBase.navigatorScreenBase` 为纯 `type: "screen"`（未绑定 `common.base_screen` 的强制退出映射）；统一监听 **PC 端 `OnKeyPressInGame`（`key == "27"` `KEY_ESCAPE` 释放边沿，校验匹配当前活跃 `screenName`）** 与 **安卓端 `OnBackButtonReleaseClientEvent`**，并同步兼容 `PopScreenAfterClientEvent` 被动同步；
   - 严格按五级优先级逐级消费返回动作：**`① 正在聚焦输入的 NativeOreInput 先失焦（不误关弹窗） → ② 已展开的 Dropdown / 操作菜单收起 → ③ 顶层 Modal / Drawer 关闭 → ④ 页面内多级子路由后退 → ⑤ 调用 navigator.pop() / close() 退出顶层 Screen`**。

### 3.6 物理像素栅格吸附、接缝共边与响应式视口（`metrics.py` & `_joined.py`）
1. **物理像素栅格对齐（废除整逻辑像素粗暴取整）**：
   - `1.0 rem` 恒等于 `5.0` 个网易逻辑像素；当实机物理倍率 `S = GetScreenViewInfo()[0] / GetScreenSize()[0]`（如 `2 / 3 / 4`）时，`1` 物理像素 = `1.0 / S` 逻辑像素；
   - 废除旧版 `int(round(v))`（会在 `4×` 下抹杀 `0.1rem = 0.5` 逻辑 px 细边），统一使用 `snap_physical_px(v, scale) = floor(v * scale + 0.5) / scale`。
2. **横向与纵向零台阶共边（`_joined.py`）**：
   - 横向相接组（`OreTabBar` 三等分、分段选择器、“世界种子输入框 + 复制种子按钮”）统一包入 `NativeOreJoinedRow`，在 `apply_children` 中将相邻控件的左右物理像素边界锁定到同一物理列，消除小数 Flex 宽度造成的 1px 高低突起；
   - 纵向堆叠列表（`OreOptionPanel`、`PlayerRow`、`PackRow`）与 `WorldCard`（缩略图 + 左下信息框 + 右下编辑铅笔按钮）采用 `marginTop=-1` / 共享单条黑边契约，消除双层粗黑线。
3. **全屏视口与安全区分离 + 响应式重绘**：
   - 全屏遮罩、背景与模态防穿透层一律读取 **`GetScreenSize()`**（铺满整个客户区）；`get_safe_area_insets()` 仅用于顶栏/内容区的安全区内边距；
   - 提供订阅 `ScreenSizeChangedClientEvent` 的响应式 `use_viewport()` Hook，确保后台改窗口尺寸时所有响应式断点（`mobile / tablet / desktop`）立即重算重绘。
4. **Cohtml CSS Flexbox 与 `PyreactMC` RN 风格 `flex` 简写的精确映射铁律**：
   - 经查 `PyreactMC/pyreact/layout.py`，RN 风格简写 `Style(flex=1)` 会同时隐式设置 **`flexGrow=1, flexShrink=1, flexBasis=0`**；而在 Cohtml（见 `cohtml_compat.css`）中所有节点默认 **`flex-shrink: 0`、`flex-basis: auto`**！
   - 因此，转换网页 CSS `flex-grow: 1` 时**严禁随手写成 `Style(flex=1)`**（否则窄空间下按 `basis=0` 强行压缩子控件引发多像素宽度漂移），必须按网页真实计算属性显式分别写出 `flexGrow`、`flexShrink`（默认 `0`）与 `flexBasis`。

### 3.7 全量非 PNG 资产、9 大自定义协议双模适配与原版音效包（`build_resource_pack.py` & `sound.py`）
1. **非 PNG 视觉资产 100% 转换入库**：
   - 将原版 `hbui/assets/`、`editor`、`vanilla` 中的 **28 张 `.jpg/.jpeg`** 与 **2 个 `.svg`** 无损栅格化为去色彩块 PNG；
   - 将 **16+ 个 `.gif`**（含加载动图、Editor `Workbench.gif`、商城错误动图）及 **3 个 `.webm`** 提取为序列帧 PNG 精灵图，连同每帧精确毫秒时长 `frameDurations` 一并写入 `oreui/tokens/assets_catalog.py`，由 `NativeOreImage` 原地切 UV 播放。
2. **9 大 C++ 自定义协议（`geo-item://`, `paperdoll://`, `qr://`, `minimap://`, `structure://`, `profile-img://`, `pack://`, `id://`, `ui://`）双模落地**：
   - 封装 `OreItemVisual`、`OrePaperDollVisual`、`OreAssetImage`：
     - **实机业务模式**：传入 ModSDK `itemDict` / `identifier` 或 `entityId` 时，直接渲染网易原生 `pr.Item`（`ItemRenderer`）与 `pr.PaperDoll`（`netease_paper_doll_renderer`）；
     - **协议 URI / 基准对拍模式**：传入国际版协议 URI 或开启 `oracle_mode=True` 时，自动映射至从 `offline/server/server.py` 同源导出的确定性静态贴图（`textures/pyreact_ore/protocol_fallbacks/...`），兼顾真实模组 3D 表现力与离线基准逐像素可比性。
3. **原版 FSB5 音效包独立命名空间导出、单次响度标定与 4 通道轮转防 `-3` 吞音**：
   - `build_resource_pack.py` 复用 `offline/server/server.py` 的 `sounds.brarchive` FSB5 解码管线，并调用本机已验证的 `ffmpeg`（`C:\Sharing\ffmpeg\bin\ffmpeg.EXE`）无损转码为标准 Vorbis `.ogg` 输出至 `resource_pack/sounds/pyreact_ore/*.ogg`，生成 `resource_pack/sounds/sound_definitions.json`；
   - **严禁污染原版全局音效键名**：鉴于 MC `sound_definitions.json` 全局无隔离，**绝不覆写 `"random.click"`、`"ui.reject"` 等原版键名**（否则会把原版拉杆/箱子及其他 Mod 音效放大 5 倍！），全部注册在独立前缀 **`pyreact_ore.<sound_key>`** 下（全部显式设置 `"stream": false`）；
   - **严禁双重乘算衰减**：根据 ModSDK `PlayCustomUIMusic` 文档（传入 `volume` 与 JSON `volume` 相乘），`pyreact_ore.*` 在 JSON 内统一设 `"volume": 1.0`，仅在 `sound.py` 中按原版 `sound_definitions.json` 精确增益（如 `click = 0.20`、`drawer_* = 0.40`、`hardcore_toggle_press = 0.50`）乘算一次；
   - **4 路轮转别名彻底根除快速连点 `-3` 同名互斥锁**：鉴于 `PlayCustomUIMusic` 在上一声同名音效未播完时返回 `"-3"` 拒播（且 `StopCustomMusic` 仅面向场景/背景音乐），在 `sound_definitions.json` 中为每个高频瞬态 UI 音效预注册 **4 个共享同一 `.ogg` 文件的零体积轮转别名**（`pyreact_ore.click_0` ～ `pyreact_ore.click_3`），`sound.py` 每次触发递增轮转索引 `(idx + 1) % 4`，100% 支持任意手速的清脆连点叠加，且仅在返回 `"-2"`（资源不存在）时才降级至原版内置音效；
   - **精准触发矩阵**：从 `offline/` 提取全控件发声时机——仅在用户有效交互提交时发声（按下后移出取消不响、禁用态点击不响、组件挂载与受控 `value` 同步不响、连续滑块拖动过程不每帧连响）；音频组件实例按当前 `levelId` 绑定缓存，跨存档自动刷新。

### 3.8 长页面性能、Python 2.7 机审合规与宿主共存生命周期
1. **Python 2.7 & 网易机审铁律**：
   - 游戏侧所有 `.py` 文件首行 `# -*- coding: utf-8 -*-`；**除底层字形度量表外，所有组件与模板文件严禁 `from __future__ import unicode_literals`**；
   - 所有挂载节点的 `key` 与生成的 `native_path` 必须为纯 ASCII `str`（Layer A 硬断言，杜绝 Py2 `unicode` 路径导致 C++ 按钮点击回调静默失灵）；
   - 循环事件绑定一律使用 `functools.partial`；含 `key=` / `ref=` 文件声明 `# pylint: disable=unexpected-keyword-arg,E1123`；每次改动后运行 `minecraft_py review` 确保 **`0 warning / 0 risk`**。
2. **`OrePageCache` 与超长列表首开虚拟化**：
   - 多页签重型界面（如 19 页双模式 `Settings`）内置 8 页 LRU `OrePageCache`：非激活缓存页隐藏且跳过 Flex 布局计算；**内部 Fiber 键强制加 `'ore_cached_page_'` 安全前缀**（规避网易客户端对裸 `accessibility` 等容器前缀吞点击的底层怪癖）；已缓存分类切换响应中位数门禁 **`< 30ms`**；
   - 超长列表（“键盘和鼠标”键位绑定表、“游玩方法”图文百科、百项存档/好友网格）支持视口虚拟化：首屏可视区域首帧 100% 同步挂载（确保静态截屏完整无缺），视口外重复项按滚动窗口复用或分帧补齐。
3. **干净卸载与 50 轮防泄漏门禁**：
   - `_ore_press_states`、`_ore_slider_records`、`_scroll_path_cache`、动画时钟与门户守卫在 `unmount` / `Destroy` 时 100% 注销回收；
   - 实机回归强制执行 **50 轮高频切页 + 开关弹窗压测**，要求按钮注册表、活跃定时器、缓存项与原生子节点数稳态增长为 **`+0`**。

### 3.9 `272 T1 × 216 T2` 无差别全覆盖机器门禁
- 覆盖率分列登记、挂载、语义、逐像素、交互与组合结果。以清单 ID 为分母，逐项核实变体和适用状态。复用一个实现的多个 ID 各自提供行为证据。
- 新增 `tests/test_inventory_coverage.py`：
  1. 读取 [`docs/inventory/elements_t1.json`](inventory/elements_t1.json) 全部 **272** 个条目 ID，逐一校验 `oreui.components.t1_registry` 中存在可实例化并无错挂载的对应组件（覆盖 `menus` 106、`gameplay_react` 36、`ddui` 34、`gameplay_solid` 42［含全部 35 个 `mc-*` 元素对应的容器/切石机/织布机/锻造台/酿造台/附魔台/铁砧/信标/马栏等组件］、`editor` 54）；
  2. 读取 [`docs/inventory/screens_t2.json`](inventory/screens_t2.json) 全部 **216** 个条目 ID，逐一校验 `oreui.templates.t2_registry` 完整覆盖全部 188 个实装界面、5 个模式变体、18 个重定向/别名解析（5 个原版确认空桩显式标记 `STUB`），少一项直接判定构建失败。

### 3.10 纯后台不可作弊的 Layer B 逐像素 3-Up 验收管线（`verify_pyreact_pixel.py`）
每次实机对拍必须依次通过以下 **7 道硬关卡**：
1. **无激活精确改尺寸与 Win11 直角窗口校准**：在进程入口启用 `PER_MONITOR_AWARE_V2` DPI 感知，在显示器工作区范围内通过 `SWP_NOACTIVATE | SWP_NOZORDER` 设置目标客户区物理宽高 `(W, H)`（优先采用可被目标 `guiScale` 整除的宽度，如 `2×` 用 `1280×720`、`3×` 用 `1284×720` 并加测 `1280×720`、`4×` 用 `1600×900`），并调用 `DwmSetWindowAttribute(hwnd, DWMWA_WINDOW_CORNER_PREFERENCE=33, DWMWCP_DONOTROUND=1)` 关闭受管后台窗口的 Win11 DWM 四角系统圆角遮罩（消除四角 6~8px 圆角阴影造成的伪 diff），前后校验焦点未变；
2. **就绪与比例硬校验**：轮询至 `safe_size is not None`，调用 `clientApi.HideHudGUI(True)` 屏蔽原版十字准星/快捷栏 HUD，校验 Windows 客户区物理尺寸 `== GetScreenViewInfo()` 且实测整数缩放倍率 `S = view_w / screen_w` 精确等于预期整数，过滤网易 `petSysClient` 等瞬态系统 Toast；
3. **日志零报错门禁**：扫描客户端最新日志，新增 `[UI][error]` 与 Python Traceback 数量必须为 **`0`**；
4. **WGC 后台无损直采与缺图门禁**：`native_wgc_capture.exe` 采集原尺寸 PNG，校验 `missing_magenta_pixels == 0`（若新增了 PNG/音效文件，必须先冷重启后台 3.11 实例完成资源索引）；
5. **同源完整参数抓取 `/harness/` 基准图**：以实测完全相同的 `(W, H)` 与 `guiScale=S`、`inputMethod=2|1`、`animations=0`、`inGame=0|1`（及可选交互剧本/统一纯色底板）实时截取 `/harness/` 官方原版渲染参考 PNG；
6. **零作弊 3-Up 差分与 `tol=0` 报告**：原尺寸拼合 **左：官方 `/harness/` 真值 ｜ 中：网易 3.11 实拍 ｜ 右：4×放大差异热力图**（严禁缩放、裁边、遮字、搜偏移），同时输出：
   - **`exact_tol0_pct`（严格 0 误差像素占比）**、`tol2_pct`、`mae`、`rmse`、`edge_f1` 及最大误差像素坐标；
   - **字体栅格化不要求逐像素一致**。原始整图差异仍完整报告。背景、控件几何、图标、透明边距、九宫格、边框与阴影在对应 UI 绘制区域内按原尺寸精确比较。字体须单独核对家族、字号、字重、advance/bearing、基线、字距、行高、换行、省略和裁剪。双端分别采集无文字绘制帧，覆盖底层背景以定位非字体绘制差异。逐元素排印记录和差异区域均从官方 DOM 文本节点及实测字形边界得到，禁止以整块控件框排除背景或控件内容。无文字帧的比较坐标与 UI origin 必须记录。严格按[验收规则](STEP7_REAUDIT_PLAN.md)处理差异、缺证和漏跑；
7. **动态动画与进程内真实交互验收**：开启 `animations=1`，通过 `simulate.py` + 连续多帧 WGC 录屏验证侧栏图标选中闪光（`zIndex=2` 实际像素推进）、按钮按压下沉与移出取消、开关/分段/下拉切换、滑块吸附、输入框聚焦编辑与 PC/Touch 双模切换。

---

## 四、四波次深度优先推进计划与检查点（Waves 0 → 4）

> **推进纪律**：彻底摒弃“基础控件还没逐像素对齐就铺开写几十个页面”的做法；严格按波次顺序推进，前一波次门禁未全绿绝不进入下一波次。

### Wave 0：工作区清场与基线健康确认
- 清理或隔离上一轮被叫停的 T2 子代理遗留的未验证半成品草稿（检查 `git status` 下 `oreui/templates/` 中的临时文件）；
- 确认 `:4173` 官方离线服务器守护进程与 `WS_EX_NOACTIVATE` 后台网易 3.11 守护实例在线且 `background_safe == True`。

### Wave 1：底层资产管线、分级字库与核心原生 Primitive 重铸
1. 实现 `tools/extract_harness_specs.py` 与 `tools/sync_harness_fixtures.py`，从 `:4173/harness/` 落盘核心控件五态 × PC/Touch × 多倍率精确规格与参考裁切图；
2. 实现 `tools/build_skin.py`（预合成全套状态九宫格皮肤 + Renoir 5 处半边框中线合成 + 四角 `1×1` 混合色 `0` 容差核对 + RGB 溢边 + 剥离 `gAMA/iCCP`）与完整 `resource_pack/ui/OreUI.json`（含 `"$focus_enabled": false`）；
3. 升级 `tools/build_typography.py` 与 `oreui/core/_text.py`（Tier-1 `32px+64px` Regular/Bold 双字重 + Tier-2 `32px` 懒加载生僻字 + 8px 整数倍全家族像素字体与 Emoji + 量测/绘制统一 + CSS `half-leading` + `ellipsis` 省略号截断 + 空白零克隆 + `§` 格式化码 + `__name__='LabelPrimitive'`）；
4. 升级 `tools/build_resource_pack.py`（补齐 JPG/SVG 转 PNG、GIF/WebM 带帧时长精灵图、9 大协议同源回退贴图、FSB5→`ffmpeg` `.ogg` 独立 `pyreact_ore.*` 命名空间 + 4 路轮转别名 `sound_definitions.json`）；
5. 实现/重构 `oreui/core/` 全部 16 个底座模块（`metrics.py`、`input_mode.py`、`sound.py`、`_skins.py`、`_button.py`、`_slider.py`、`_input.py`［单行+多行+只读］、`_scroll.py`［保持 `ScrollViewPrimitive` 类名契约的独立类］、`_clip.py`、`_image.py`、`_joined.py`、`_shield.py`、`_portal.py`［含全局 Layer 预算与五级返回栈］、`_page_cache.py`、`_protocol_visuals.py`）；
6. 升级 `tools/verify_pyreact_pixel.py`（后台 `SWP_NOACTIVATE` + Win11 `DWMWCP_DONOTROUND` 直角校准、真实 `S` 倍率锁定、`inputMethod`/`animations=0` 完整透传、`[UI][error] == 0`、`tol=0` 3-Up 报告），并**冷重启后台网易 3.11 实例**完成全部新增贴图、双档字库与音效索引。
- **Wave 1 门禁**：Layer A 核心底座契约测试全绿 + `minecraft_py review` `0 warning / 0 risk` + 冷重启后 `0` UI 报错、`0` 紫黑缺图。

### Wave 2：菜单与表单 T1（106 项）全态像素重铸 + `Settings` & `EditWorld` 旗舰样板通关（**Checkpoint A**）
1. 基于 Wave 1 原生底座与抽取的 DOM 真值，逐像素重铸 `menus` 层全部 **106 项 T1 元素**（按钮、凸出立体开关、复选框、菱形单选、滑块、Portal 下拉框、凹陷输入框/搜索栏、无假绿条侧栏、居中短白线页签、连续设置面板、PC/Touch 滚动容器、卡片、玩家/资源包共边行、横幅、徽标、Modal/Drawer/Tooltip/Toast 等）；
2. 搭建 **T1 全控件五态（`default / hover / pressed / disabled / selected`）实机对拍矩阵**，逐项与 `/harness/` 参考裁切图做 `1:1` 像素核对并清零结构误差；
3. 完整装配两套最复杂的旗舰页面进行整页实机检验：
   - **`EditWorld`（高级页及通用/多人/无敌/资源包/行为包/实验性全子页）**；
   - **双模式全量 `SettingsTemplate`（主界面 15 分类 + 局内存档 4 分类 + Gamma 校准页 + 确认弹窗，接入 8 页 LRU `OrePageCache`）**；
4. 在 **`2×`、`3×`、`4×`** 及 **PC / Touch 双模式**下跑通整页 3-Up 对拍、进程内交互与切页性能测试（已缓存切页 `< 30ms`）。
- **Checkpoint A（必须暂停汇报用户审阅）**：向用户直接交付 **T1 五态矩阵 + `EditWorld 高级页` + `Settings` 核心页**的同分辨率 3-Up 实拍对比图，经用户确认视觉品质达标后再进入 Wave 3。

### Wave 3：局内容器（`gameplay_react` + `gameplay_solid`）、`ddui` 与 `editor` T1（166 项）重铸（**Checkpoint B**）
1. 严格对照 `:4173/harness/gameplay*.html` 与 `editor-*.html` 实时 DOM 真值，重铸剩余 **166 项 T1 元素**：
   - `gameplay_react`（36 项）与 `gameplay_solid`（42 项，含 35 个 `mc-*` 元素）：经典 `#c6c6c6` 立体容器面板、全态安全切片 `ItemSlot` 与 `InventoryHotbar`、带整数像素阴影的堆叠数字与耐久条、原版熔炉火焰与灰变白进度箭头、村民交易行、合成/切石/织布/锻造/铁砧/附魔/酿造/信标槽位原语、红心/护甲/饥饿/经验条、死亡与睡觉组件；
   - `ddui`（34 项）：深色 `(4,4,4,6)` 数据驱动表单面板、`custom_form` / `mc_custom_form` / `message_box` 全套控件；
   - `editor`（54 项）：Editor 深色主题令牌、工具栏轨、可折叠检视器面板、基于 `NativeOreInput` 的 `EditorVector3Input`（X/Y/Z 彩标凹陷输入框）、树视图、属性表、小地图与状态栏原语；
2. 完成 `tests/test_inventory_coverage.py` 中 **T1 `272 / 272` 100% 映射门禁**与全态 3-Up 对拍。
- **Checkpoint B**：局内容器（Chest / Furnace / Anvil / Inventory / Trade / Death）、DDUI 表单与 Editor 工作台 3-Up 对比图全部验收通过。

### Wave 4：全量 216 项 T2 界面模板、示例工程、文档与 50 轮耐力总验收
1. 基于通过 Checkpoint A & B 逐像素验证的 272 项 T1 底座，严格按 `/harness/` 官方原版渲染 DOM 结构落地全部 **216 项 T2 界面/路由模板**（主菜单与游玩世界流、创建/编辑世界全子页、双模式 19 页设置、存储/收件箱/个人资料/成就/聊天报错、好友社交抽屉与截图展柜、商城与通行证、Realms 详情/故事/管理、新手引导与杂项弹窗、全部局内方块容器与界面、Editor 菜单与 37 个工作区面板）；
2. 通过 `tests/test_inventory_coverage.py` **T2 `216 / 216` 100% 路由与变体覆盖门禁**；
3. 完善 `examples/` 可运行示例包、`README.md` 与 API/集成文档（完整保留 `本项目使用 PyreactMC 客户端 UI 框架` 归属声明及 `docs/vendor/` 许可文件）；
4. 执行最终大闭环回归：
   - 全量 Layer A Python 2.7 契约与资产门禁测试；
   - `minecraft_py review` 全代码库 `0 warning / 0 risk`；
   - 跨 6 大入口逐项验收实装界面和模式变体，PC + Touch、多 `guiScale` 下的全套 Layer B 3-Up 逐像素报告，另验重定向、别名目标和原版空桩；
   - 动态动画录帧验证 + **50 轮高频切页与弹窗开关零内存/节点泄漏压测**。

---

## 五、历史踩坑与强制防呆速查表（主代理与子代理开工必读）

| 领域 | 严禁出现的错误写法（❌ 必翻车） | 强制执行的正确方案（✅ 已验证） |
| :--- | :--- | :--- |
| **真值来源** | 照抄 `offline/src/templates/*.tsx` 或凭肉眼猜颜色/绿竖条/间距 | 唯一视觉真值为 `:4173/harness/` 官方原版渲染实时 DOM（含 Playwright 前置交互剧本） |
| **控件皮肤** | 用 10+ 个 `pr.Image` 碎条拼边框，或对多图叠层设父容器 `opacity` | `build_skin.py` 预合成为单层状态九宫格 PNG（含 Renoir 中线合成、四角混合色、剥离 `gAMA/iCCP`） |
| **九宫格切片** | 套用错误的 `nineSliceData` 导致 `L + R >= png_w`（物品格悬停畸变） | 全状态贴图静态硬断言 `L + R < png_w` 且 `T + B < png_h`；`0.1rem` 细边用 `1.0` 逻辑 px 专高边栏 |
| **图标尺寸** | 像素图标乘小数比例（如 `size * 0.55 = 9.17`）导致最近邻吞像素 | 所有非九宫格像素图标强制整数逻辑像素尺寸居中，透明区填前景色 `(R,G,B,0)` |
| **字体与字重** | 像素字烘 `54px` 非 8 倍数、共用 `bilinear:true`、缺中文 Bold、全量 3 万字翻倍爆 `2.4GiB` 显存 | 像素字 8px 整数倍 + `bilinear:false`；Tier-1 常用字 `32/64px` 双档 + Regular/Bold 双字重；Tier-2 生僻字 `32px` 单档懒加载 |
| **文本排版** | 量测漏传 `spacing`/`font_family`、缺 `half-leading`、超长单行不截断刺穿卡片、空格也克隆 `Image` | 量测与 `paint()` 参数完全同一、实现 CSS `half-leading`、`ellipsis=True` 省略号截断、空格零克隆、支持 `§` 颜色码 |
| **裁剪与 Flex** | 假定 `PyreactMC` 有 `Style(overflow='hidden')`；随手写 `Style(flex=1)` 触发 `basis=0, shrink=1` 压扁子项 | 裁剪容器一律用 `NativeOreClipPanel`（`clips_children: true`）；显式分别传 `flexGrow`、`flexShrink=0`、`flexBasis` |
| **假悬停与预览** | 默认 `$focus_enabled: true` 点亮首按钮 `<`；预览态只换 `/default` 贴图 | `OreUI.json` 按钮全设 `"$focus_enabled": false`；`visualState` 直接切原生 `/default,/hover,/pressed` 真子节点与 `pressOffset` |
| **输入框与多行** | 禁用框只调 `SetTouchEnable(False)`；用单行居中框渲染 `<textarea>`；把 `Input` 套在 `Button` 里 | 禁用用 `NativeOreReadOnlyInput`；多行用 `ore_multiline_input_tmpl`（`enabled_newline:true` + `top_left`）；严禁 `Button` 套 `Input` |
| **Primitive 类名与双模滚动** | 去掉 `'ignored': '$touch'` 致双显白屏；或子类改名成 `NativeOreMouseScrollView` 破坏 `layout.py` `__name__ == 'ScrollViewPrimitive'` 判等 | 用 `type('ScrollViewPrimitive', ...)` 构造 Mouse/Touch 独立类对象（`type` 不同且 `__name__` 保持上游契约，按钮/标签同理）+ `unmount` 清缓存 |
| **下拉、层级与返回** | `Dropdown` 挂在 `ScrollView` 内被腰斩；`zIndex` 低于 `100` 被滚动条刺穿；按 `Esc` 退出输入时误关页面 | 浮层经 `NativeOrePortal` 挂 `/root` 并遵守 `100/200/500/800/1000/2000` 层级预算表；`OnKeyPressInGame` + 安卓返回键按五级栈消费（聚焦输入先失焦） |
| **坐标与接缝** | `int(round(v))` 整逻辑像素取整抹杀 `0.5` 逻辑 px；拿 `SafeArea` 当全屏遮罩尺寸 | 物理像素栅格取整 `round(v * S) / S` + `NativeOreJoinedRow` 共边吸附；全屏用 `GetScreenSize()` + 响应式视口 Hook |
| **音效系统** | 覆写全局 `"random.click"` 炸响原版音效；JSON 与 Python 双乘变静音；连点撞 `-3` 互斥锁吞音 | 独立 `pyreact_ore.*` 命名空间 `.ogg`（JSON `volume:1.0`，Python 单次增益）+ 4 通道轮转别名 `_0.._3` 零延迟连点 |
| **Py2 字符串键** | 组件/模板开启 `unicode_literals` 产生 `unicode` `key`，令 C++ 点击回调静默失效 | 组件/模板严禁 `unicode_literals`；Layer A 硬断言全部 `key` 与 `native_path` 为纯 ASCII `str`；缓存页加 `ore_cached_page_` 前缀 |
| **后台对拍脚本** | 调 `resize_window.py` 抢焦点、Win11 窗口四角圆角污染 diff、写死 `guiScale=2`、漏传 `inputMethod`、用 `tol=12` 放过丢边 | 纯后台 `SWP_NOACTIVATE` + `DWMWCP_DONOTROUND` 直角校准、实测整数 `S = view_w/screen_w`、必传 `inputMethod` 与 `animations=0`、汇报 `tol=0` 3-Up |
