# 步骤 7 前全量质量核查与系统性对齐总报告（Steps 1～6 最终门禁）

> **生成时间**：2026-12-27  
> **当前阶段门禁**：步骤 1～6 全部完成，且已完成**官方协议 Schema 全量提取 + Cohtml→Chromium 兼容层静态审计 + 运行时 Proxy 缺字段清零 + 原版 `sound_definitions.json` 音量对齐 + T1(272)/T2(216) 全量视觉与交互对齐**；**严格暂停在步骤 7（网易 ModSDK / PyreactMC 迁移）之前，等待用户审阅确认后再启动步骤 7**。  
> **在线预览地址**：`http://127.0.0.1:4173`（请按 `Ctrl+F5` 强制刷新；支持四大模式：`官方原版渲染`、`框架内核检视器`、`T1 组件展台 (272项)`、`T2 界面模板 (216项)`）

---

## 一、八道永久自动化门禁验收总表

| 门禁 | 脚本 / 检查目标 | 实测覆盖规模 | 最终结果 |
| :--- | :--- | :---: | :---: |
| **Build** | `npm run build` (`tsc --noEmit && vite build`) | 147 模块 | **EXIT 0（0 类型/构建错误）** |
| **Gate 1** | [`offline/tools/audit_cohtml_compat.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_cohtml_compat.py) | 全量 6 套官方 JS + 8 套官方 CSS Bundle | **PASS（31 条兼容规则全覆盖，含 5 处 Renoir 边框中线裁剪 + `overflow-anchor: none`）** |
| **Gate 2** | [`offline/tools/audit_mock_schema.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_mock_schema.py)（运行时 `?auditSchema=1` Proxy 探针） | **184 条**官方 Harness 路由 | **`missingFacets=0` / `missingFields=0` / `undefinedFields=0`** |
| **Gate 3** | [`offline/tools/audit_visual_integrity.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_visual_integrity.py) | **179 条**有效官方 Harness 路由 *(已剔除原版编译期裁剪桩)* | **`179 / 179 CLEAN`（0 报错、0 404、0 断图、0 拉伸、0 假错误弹窗）** |
| **Gate 4** | [`offline/tools/audit_t1_t2_visual.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_t1_t2_visual.py) | **272 个 T1 组件 + 216 个 T2 界面 + 4 套滑块松手防粘连 + 19 张核心 1280×720 截屏** | **T1 `272/272 CLEAN`、`4/4` 滑块 PASS、T2 `216/216 CLEAN`（0 水平溢出、0 断图、0 拉伸）** |
| **Gate 5** | [`offline/tools/audit_interactive_clickthrough.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_interactive_clickthrough.py) | 端到端点击切换、多级回退、技术详情、原版 FSB5→WAV 音效解码、路由/语言同步 | **`53 / 53 PASS`（0 失败）** |
| **Gate 6** | [`offline/tools/audit_workbench_ux.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_workbench_ux.py)（真人工作台外壳全交互回归） | 1700×935 宽屏 + 1280×720 标清、全部 4 模式输入/翻页/预设/滚动/拖拽/检视器 6 页签/左右对拍 | **`29 / 29 PASS`（0 失败）** |
| **Gate 7** | [`offline/tools/audit_matrix_and_crawler.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_matrix_and_crawler.py)（方法论加固版：真实命中测试 + 图片解码 + 竞态混沌 + 50 轮防泄漏） | **164** 唯一 Harness 路由 `elementFromPoint` 真实命中与点击（`138` 次实点 / `68` 次状态变化 / `0` 遮挡）+ **216×5 (1,080)** T2 真解图等待与开关翻转断言 + 全量 **216** 模板 `en_US` 溢出与硬编码中文摸底 + 刷新中竞态混沌 + **50 轮**高频切页 O(1) 零泄漏验证（DOM `578→578` / Facet `20→20` / Query `32→32` / Listener `305→305`） | **`11 / 11 PASS`（0 失败）** |
| **Gate 8** | [`offline/tools/audit_t2_vs_harness_diff.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_t2_vs_harness_diff.py)（方法论加固版：前景 ROI 掩码 + 边缘 F1 + 宽屏 `4x` 图标对拍） | 跨全部 6 套入口包的 **25 组**核心页面 1280×720 前景 ROI / 320×180 边缘 F1 / 像素热力图（[可视化报告](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/docs/inventory/t2_vs_harness_diff.html)）+ 1700×935 宽屏 `guiScale=4` 48×48px 图标验收 | **`23/25 ALIGNED` · `1 MINOR_DRIFT (mpp_pdp)` · `1 DIVERGENT (Editor 默认展开工作区面板)` · 平均 `r=0.860` / `edgeF1=0.650` / `roiMAE=25.26` / `MAE=21.64` · 宽屏 `4x` 图标 `[48×6]` PASS** |

> **Gate 3 剔除说明（实证为国际版 1.26.71 原版行为，非离线缺失）**：
> - `gameplay-react.html` 下的 `/gameplay/block-actors/chest` 与 `/gameplay/inventory` 在原版 Bundle 中为已废弃空函数桩（`function dO(){return null}` / `function fO(){return null}`），实际运行在 `gameplay-solid.html`；
> - `gameplay.html` 下的 `/gameplay/pause-menu/debug-drawer` 在 1.26.71 零售版中被编译期裁剪为 `Fragment(null)`；
> - `/None` 与 `/<routerdefault` 为路由表提取时的合成占位符。

---

## 二、本轮系统性彻底加固的核心成果（第 1～4 阶段）

### 阶段 1：官方协议 Schema 全量提取 + 运行时 Proxy 探针 + 原版音效定义接入
- **确定性协议 Schema 提取器**：新增 [`offline/tools/extract_protocol_schema.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/extract_protocol_schema.py)（基于 TypeScript 5.7.2 Compiler API AST 数据流分析 + 48 套原版 `.brarchive` 音效合并 + IDA Pro `Minecraft.Windows.exe.i64` 7 个核心领域 C++ 交叉验证），产出 [`docs/inventory/protocol_schema.json`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/docs/inventory/protocol_schema.json)：
  - **116** 个 Legacy Facet（911 精确大小写属性 + 367 方法）、**138** 个 Modern Query（499 属性）、**57** 个 CommandGroup（178 命令）、**36** 个 SolidJS DataModel 根、**1,041** 个编译期 TS 枚举、**33** 个图像 URL 字段及精确宽高比约束（16:9 / 1:1 / 10:3）。
- **运行时 Proxy 零遗漏探针**：在 [`offline/harness/cohtml_mock_engine.js`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/harness/cohtml_mock_engine.js) 接入零常态开销的 `?auditSchema=1` 递归读写追踪 Proxy；通过 [`offline/tools/audit_mock_schema.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_mock_schema.py) 扫完 184 路由，将原本 **1 个缺失 Facet（`core.cloudStorage`）+ 60 个缺字段 + 23 处空串/类型错配 + 10 处真实路由渲染缺陷** 全部在 [`offline/harness/mock_data.js`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/harness/mock_data.js) 中根治至 **`0 / 0 / 0`**：
  - 修复 `/message/msg-news-1`（补齐 `images[].nonAnimatedUrl`/`animatedUrl`、`content`，无头像发件人 `senderProfileImage: null`）；
  - 修复 `/moderate-realms-feed/world-1`（修正 `deleteStatus` 被误判为方法引发假错误弹窗、补齐举报条目完整字段）；
  - 修复 `/gifting-purchase-confirm` 与 `/gifting-purchase-complete`（补齐 `vanilla.giftingFriends.purchaseConfirmationQuery`）；
  - 修复 `/achievements` 与 `/profile` 成就奖励图标拉伸（`ach-1.rewardImage` 改为 1:1 `geo-item://chest`）、修复 `playerProfile.avatarState: 2`（`HD.Success`）并接入透明背景全身纸娃娃 `paperdoll://SteveBuilder?width=222&height=294`；
  - 修复 `/screenshot-showcase` 与 `/manage-showcase` 的 `url(undefined)` 404（`rewriteCssValue` 自动转为 `none`）；
  - 修复 `/editor-menu` 自动规范化至 `/editor-menu/play/projects`；
  - 修复 `vanillaGameplayContainerInputLegendQuery` 重复键覆盖导致丢 `locKey`/`onPress` 的问题。
- **原版 `sound_definitions.json` 直出音量/音高**：[`offline/server/server.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/server/server.py) 启动时按原版 67 个资源包优先级直接解析 `sounds.brarchive` 中的 2,105 条 `sound_definitions.json` 暴露 `/api/sound-config.json`（如 `random.click` 原版 `volume=0.2`、`ui.drawer_*` `volume=0.4`、`ui.hardcore_toggle_press` `volume=0.5`），Harness 与 T1/T2 统一按原版精确音量解码播放，彻底消除点击音效过响的问题。

### 阶段 2：独立、可静态审计的 Cohtml → Chromium 渲染兼容层
- 新增 [`offline/harness/cohtml_compat.css`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/harness/cohtml_compat.css)（30 条结构化规则）及自动化静态审计器 [`offline/tools/audit_cohtml_compat.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_cohtml_compat.py)，接入 [`offline/server/server.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/server/server.py)（按 `<html data-ore-entry="...">` 分入口注入）：
  - **5 处 Renoir 边框中线背景裁剪全覆盖**：还原 Cohtml/Renoir 在同节点同时设不透明背景与半透明高光边框时的半边框叠加特性（覆盖 `SideMenu.ListItem` 选中/悬停、`ServerForm` 底栏、`ScreenshotShowcase` 分页栏、`RealmsFeedModeration` 底栏、`EditorProject` 面板顶栏），精确消除侧边栏选中项与相邻项之间的双像素凹槽伪影；
  - **Cohtml 布局与控件默认差异**：全局 `border-box`、`[cohinline]` 行内化、8 个 `<fast-*>` 自定义标签展示属性、`<textarea> resize: none`、`Trade.Offer` 行内图标不重叠且不影响库存槽位、DDUI 样式作用域隔离、彻底屏蔽 Light/Shadow DOM 浏览器原生滚动条与原生输入框外框；
  - **真实 720p 默认比例与无模糊缩放**：默认 `guiScale=3`（`15px/rem`，匹配国际版 1280×720 实机全宽铺满模式，彻底消除设置/编辑世界外侧空隙与漂浮滚动条）及 `fit` 1:1 视口模式（彻底消除旧版 `scale(0.92)` 带来的边框发虚）；
  - **全局滑块松手防粘连保护**：覆盖官方 Harness（`cohtml_mock_engine.js` + `HarnessView.tsx`）与全部 4 套 T1 滑块（`menus_core/inputs.tsx`、`gameplay_ddui/ScrollingAndForms.tsx`、`editor/inputs.tsx`），监听 `window` 捕获阶段 `pointerup`/`mouseup`/`blur`/`visibilitychange` 及 `mousemove(buttons===0)` 自动释放拖拽。

### 阶段 3：T1（272 个组件）与 T2（216 个界面）全量逐项审计与官方对齐
- 新增 [`offline/tools/audit_t1_t2_visual.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_t1_t2_visual.py)，对全部 272 个 T1 组件与 216 个 T2 界面进行全量 DOM / Shadow DOM / 断图 / 拉伸 / 溢出 / 文本令牌 / 滑块粘连 / 19 路 1280×720 截屏比对，修复全部 P0～P3 缺陷：
  - **T1 基础设施修复**：13 个塌陷弹窗恢复正确宽高、4 处红底红字/同色不可见弹窗标题修复、全部 4 套滑块松手跟随清零、`ResponsiveGrid` 横向溢出清零、`Trade` 交易行防截断、浮动滚动条内边距防遮字、`Editor` 向量输入栏 `+18px` 溢出清零、暗色底禁用文字对比度修复、`NineSliceTabBar` 选中态白色底线与彩色像素图标对齐；
  - **T2 核心/系统页面对齐**：`MainMenu`、`Play`（樱花全景背景、彩色图标页签、`SNOWBALL SHOWDOWN` + `冬日仙境` 4 列货架）、`EditWorld`/`CreateNewWorld`（1280×720 铺满无外隙、`社交 (2)`、难度下拉框、`日照时长` 3 段）、`Settings`（对齐 1.26.71 侧边栏分组与平滑连续滑块、清除调试标签）、`Inbox`（樱花全景、5 分类珊瑚红未读角标、`最近`/`历史`、日期与删除按钮、0 溢出）、清除 `errors_and_chat` 原始 `undefined`；
  - **T2 社交/Realms/局内/编辑器对齐**：修复 `MarketplaceSearch`（原 `+755px` 溢出）与 `SocialDrawer`（原 `+135px` 溢出）、全部 7 处图片拉伸模板及 `RealmsPDP` 宣传卡、`Profile` 对齐原版两栏结构、`Achievements` 彩色分类标签与 16:9+1:1 奖励格、移除局内容器假工具栏与熔炉原生 `<input type="range">`、`Trade` 单行防重叠、`DDUI` 中文化标签、移除编辑器顶栏假元信息条并补齐快捷栏 `1`～`9` 序号与全中文日志面板。

### 阶段 4：真人工作台全外壳交互加固（Gate 6 `audit_workbench_ux.py`）
- **滚动条与滚轮彻底加固**（[`cohtml_mock_engine.js`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/harness/cohtml_mock_engine.js)、[`cohtml_compat.css`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/harness/cohtml_compat.css)、[`HarnessView.tsx`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/workbench/HarnessView.tsx)）：
  - 拦截并阻断滚轮滚动后非用户导航引起的异常 `scrollTop = 0` 重置（如 `PlayScreen` `yce/sce` 因 `ResizeObserver`/`Wm()` 重渲染误调 `onPagination()`），同时记录完整堆栈并回传至工作台 `日志` 面板；
  - 抑制官方 `Zp`（`t.scrollTop += 2`）在 Chromium 中干扰 `Inbox`/`RealmsPDP` 滚轮动量的微偏移，并设置 `overflow-anchor: none`；
  - 修复父窗口 `blur` 误杀 iframe 内滚动条/滑块拖拽与拖拽结束尾随点击；
  - 滚轮事件自动从滚动条轨道与 `ScrollView` 右侧外边距转发至活动滚动容器。
- **工作台外壳 9 项真人体验缺陷清零**（[`App.tsx`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/workbench/App.tsx)、[`InspectorView.tsx`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/workbench/InspectorView.tsx)、[`T1GalleryView.tsx`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/workbench/T1GalleryView.tsx)、[`T2TemplatesView.tsx`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/workbench/T2TemplatesView.tsx)）：
  - 修复路由搜索框空 `route_pattern` 导致输入黑屏（并加装顶层 `WorkbenchErrorBoundary`）；
  - 宽屏（`>=1400px`）默认 `guiScale=4`（`--base1Scale=2px`，设置侧栏图标 48×48px 匹配实机比例），标清 `1280×720` 默认 `guiScale=3`；
  - 默认收起日志抽屉、单行精简顶栏并提供一键「收起顶栏/展开顶栏」；
  - 全模式（Harness / T1 / T2）接入 `< idx / total >` 翻页器与 `Alt+←/→`，并过滤 Harness 重定向桩（`/pre-start`）与重复 `/editor#*` 锚点消除翻页跳回第 1 页的死循环；
  - 非 Harness 模式隐藏无效的「视口尺寸」下拉框；拆分 Harness 与 T1/T2/检视器独立 `guiScale` 消除顶栏显示 `4x` 实际锁 `2x` 的割裂；
  - T1/T2 左右对拍 iframe 完整透传实时 `locale`/`guiScale`/`animations`/`sound`；
  - 修复检视器「资源协议」清空路径时 `<img src="">` 产生断图的问题。

### 阶段 5：方法论盲区补强与四项「假绿」根治（升级版 Gate 7 + Gate 8）
- **服务端分层缓存策略**（[`offline/server/server.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/server/server.py)）：本地 HTML/JS/CSS/Workbench/API 保持 `Cache-Control: no-store, must-revalidate` 防旧码残留，同时对游戏安装目录内带内容哈希的不可变二进制资产（`/hbui/assets/*`、`/hbui/fonts/*`、`/api/sound/*`）开启 `public, max-age=3600`，彻底消除 4K 图集冷切图重复解码卡顿。
- **Gate 7 四重方法论加固暴露并根治的真实缺陷**（[`offline/tools/audit_matrix_and_crawler.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_matrix_and_crawler.py)）：
  1. **真实 `elementFromPoint` 命中测试 + 点击后状态变更验证**：抓出并根治两类此前被盲 `el.click()` 漏过的真实缺陷——(a) [`cohtml_mock_engine.js`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/harness/cohtml_mock_engine.js) 的 `NATIVE_BRIDGE_PREFIXES` 误将已实装的 `/player-banned-modal` 与 `/post-to-realm-stories` 用 `z-index: 99999` 假桥接遮罩完全挡住；(b) [`mock_data.js`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/harness/mock_data.js) 本地世界缺失 `gameVersion` / `templateVersion` 对象导致 `/play/touch-control-selection/world-1` 点击「选择」抛出 `Cannot read properties of undefined (reading 'major')` 崩溃；最终 **164 路由 138 次实点、68 次真实状态变化、0 遮挡、0 崩溃**；
  2. **T2 `216 × 5 (1,080)` 预设态真图片解码等待 + 开关真实翻转断言**：修复冷图集切图竞态，验证 1,080 态 0 断图、0 失效开关（同时兼容主控开关合法联锁禁用子开关）；
  3. **全量 `216/216` T2 模板 `en_US` 溢出与硬编码中文摸底**：全部 216 模板在英文下 `0` 横向溢出、`0` 报错；**透明记录多语言覆盖摸底**：`103/216` 模板（`menus_core_flow`、`menus_system`、`gameplay`）已完整双语本地化，其余 `113/216` 模板（集中于 `menus_realms`、`menus_social_market`、`editor` 演示文案）在 `en_US` 下仍含硬编码中文文案；
  4. **刷新竞态混沌 + 50 轮高频切页 O(1) 零泄漏耐力压测**：抓出并根治 [`cohtml_mock_engine.js`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/harness/cohtml_mock_engine.js) 跳出深度 ≥3 面包屑栈（如 `/storage/list/worlds` → `/main-menu`）时单步直跳导致中间 `Settings`（`+648` 节点 + 1 活跃 Facet）滞留未卸载的真实泄漏；改为逐级 `POP` 退栈（`navigateToRoute`）后，50 轮切页稳态达到 **DOM `578→578→578 (+0)`、Facet `20→20`、Query `32→32`、Listener `305→305`**。
- **Gate 8 前景 ROI 掩码 + 320×180 边缘 F1 + 宽屏 `4x` 图标对拍暴露并根治的 6 项真实视觉偏差**（[`offline/tools/audit_t2_vs_harness_diff.py`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/tools/audit_t2_vs_harness_diff.py)、[`docs/inventory/t2_vs_harness_diff.html`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/docs/inventory/t2_vs_harness_diff.html)）：
  - **背包路由命中旧空桩缺陷**：修复 [`T2TemplatesView.tsx`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/workbench/T2TemplatesView.tsx) 忽略 `selectedEntry` 且未跳过已废弃 `stub` 导致 `/gameplay/inventory` 错误命中旧 React 空桩而非 SolidJS 背包的问题（`inventory`: `r=+0.764→+0.977`, `edgeF1=0.395→0.822`, `roiMAE=87.0→19.1`）；
  - **死亡界面前景偏移（被 90.6% 暗背景掩盖）**：按原版 1280×720 DOM 实测修正 [`ScreensAndWidgets.tsx`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/components/gameplay_ddui/ScreensAndWidgets.tsx) 标题字号（`header3 / 3.2rem`）与容器纵高/内边距（`death`: `r=+0.420→+0.994`, `edgeF1=0.188→0.650`, `roiMAE=88.7→18.8`, `MAE=11.4→4.1`, `DIVERGENT → ALIGNED`）；
  - **Play · Realms 结构错位**：将 [`play.tsx`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/templates/menus_core_flow/play.tsx) Realms 页签按 1.26.71 原版重写为双栏分屏（左侧邀请/你的 Realms/已加入 Realms/添加加入 + 右侧预览图/在线人数/Realm Hub/紫色游戏按钮/关于卡片）（`play_realms`: `r=+0.646→+0.852`, `edgeF1=0.449→0.624`, `MINOR_DRIFT → ALIGNED`）；
  - **村民交易页比例与背景**：修正 [`gameplay/styles.css`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/templates/gameplay/styles.css) 为垂直居中、暗色平底与原版 `48.4rem × 34rem` 交易列表尺寸（`trade`: `r=+0.763→+0.971`, `edgeF1=0.521→0.673`, `MAE=40.3→18.8`）；
  - **设置页与编辑世界双栏几何及控件对齐**：按原版 `2.4rem` 外边距 + `39.5rem` 左栏宽度对齐 [`menus_system/styles.css`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/templates/menus_system/styles.css) 与 [`menus_core_flow/styles.css`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/templates/menus_core_flow/styles.css)，并将 [`world_forms.tsx`](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/offline/src/templates/menus_core_flow/world_forms.tsx) 的「难度」改为原版 4 段切换组、「文件管理」改为原版双列+通栏导出布局（`settings_acc`: `r=+0.898→+0.973`, `edgeF1=0.472→0.599`; `edit_world_gen`: `edgeF1=0.580→0.675`; `create_world`: `edgeF1=0.583→0.696`）；
  - **MarketplacePassPDP**：对齐原版 `78.4rem` 居中宽度、精简「新增内容」4 卡货架并将「常见问题」手风琴提至首屏下方。

---

## 三、完全透明告知的离线浏览器残余边界（非遗漏、非隐藏）

在继续使用浏览器工作台（而非重写闭源商业 C++ 引擎 `cohtml.WindowsDesktop.dll`）的前提下，以下 **3 类物理级差异** 为客观残余边界，在此明确记录供你知情评估：

1. **字体光栅化微差（~1px 级）**：国际版使用 `coh-font-sdf` GPU 签名距离场渲染，Chromium 使用 DirectWrite/Skia 光栅化，相同 `rem` 与字重下汉字边缘抗锯齿存在约 0.5～1px 级别微差；
2. **自定义资源包 `coh-color-matrix()` 滤镜**：官方 `gameplay*.js` 存在 2 处基于 `filter: coh-color-matrix(...)` 的第三方资源包自定义边框染色调用，Chromium 不原生支持该非标准滤镜（原版默认资源包不触发差异）；
3. **C++ 3D 实时渲染协议的离线 2D 替代**：`geo-item://`（3D 物品方块）、`paperdoll://`（3D 角色纸娃娃）、主菜单动态 3D 全景、以及外部服务器动态云端缩略图在离线浏览器环境下使用确定性本地 2D 贴图/静态截图替代（已全部对齐精确宽高比与透明通道，0 断图、0 拉伸）。

> 注：以上 3 项仅影响**离线浏览器预览工作台**；进入**步骤 7（网易基岩版 ModSDK + PyreactMC）**后，字体与渲染将原生运行于网易基岩版游戏引擎本身的 JsonUI 管线中。

---

## 四、一键复现八道门禁命令

```powershell
# 0. 类型检查与生产构建
Set-Location 'd:\Happy2018newの个人文件\GitHub\pyreact-ore-ui\offline'
npm run build

# Gate 1: Cohtml -> Chromium 兼容层静态审计
python -X utf8 offline/tools/audit_cohtml_compat.py

# Gate 2: 全量 184 路由运行时 Proxy 缺字段探针 (目标 0/0/0)
python -X utf8 offline/tools/audit_mock_schema.py

# Gate 3: 全量 179 有效官方 Harness 路由视觉与网络完整性巡检 (目标 179/179 Clean)
python -X utf8 offline/tools/audit_visual_integrity.py

# Gate 4: 全量 272 T1 + 216 T2 + 4 套滑块防粘连 + 19 张核心对拍截屏审计
python -X utf8 offline/tools/audit_t1_t2_visual.py

# Gate 5: 53 项端到端交互点击、多级回退、技术详情与原版 FSB5->WAV 音效回归
python -X utf8 offline/tools/audit_interactive_clickthrough.py

# Gate 6: 29 项真人工作台全外壳交互回归（搜索/翻页/滚轮/拖拽/比例/6页签检视器/左右对拍）
python -X utf8 offline/tools/audit_workbench_ux.py

# Gate 7: 全站 165 Harness 交互爬取 + 216x5 T2 预设压测 + 高危维度矩阵 (anim=0 / DPR=1.5 / Touch / KB+GP / en_US)
python -X utf8 offline/tools/audit_matrix_and_crawler.py

# Gate 8: 25 组核心页面 T2 <-> 官方 Harness 1280x720 自动视觉对拍与差异热力图报告
python -X utf8 offline/tools/audit_t2_vs_harness_diff.py
```
