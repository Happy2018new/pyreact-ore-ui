# Step 7 无头驱动执行方案与双模型防呆契约（M0 → M3）

> **生效日期**：2026-12-29（基于 `pyreact-ore-ui` `v2@1057cde` 与 `pyreact-headless-mcui` `main@261a980`）。  
> **核心目的**：同时根治两类历史失衡——**“欠防御（放水门禁、只看静态图、漏交互暗病）”**与**“过防御（为 1px 舍入烧数小时、反复改流程文档、扩范围做手柄/Focus）”**。

---

## 1. 四条不可违反的硬红线

1. **硬工具做裁判，不信口头“应该没问题”**
   - 保留 `1057cde` 的严格门禁（非零即 fail、日志 marker 必查、负样本必 fail）。
   - 日常改代码统一走 **`pyreact-headless-mcui`**（Python 2.7 + `mcui_headless.dll`），每次必验四项：
     1. **单控件最差 bbox 像素误差**（拒绝全屏平均值稀释单个按钮/开关/文字错位）；
     2. **交互后节点可见性/透明度完整性**（防止移鼠隐身/预览解锁炸树）；
     3. **`SoundEventRecorder` 音效次数与名**（防止双重音效/多滑块串扰）；
     4. **切页/操作前后控件路径稳定性**（防止 `OrePageCache` 误重建）。
2. **范围一刀切（锁死边界，不再反复争论）**
   - **IN（当前必做）**：PC 鼠标 + 触屏；2D 布局、颜色/皮肤、9-slice、裁剪、hover/press/disabled/selected 状态、滚动、滑块、下拉、输入框、弹层/Portal、过渡动画、音效事件。
   - **OUT（明确排除）**：**手柄、键盘 Focus 框/方向键焦点导航**（`focus_border`/`floating_focus_indicator`/`focus_container`/`focus_enabled`）、TTS、3D 渲染（`ItemRenderer`/`PaperDoll` 仅参与布局并自动生成 `excluded_masks`）。
   - **DEFERRED（按需延迟）**：Settings 与 EditWorld **未直接用到**的专用 T1（如 `WorldCard`、`MarketplaceTile`、`ChatRail`、`VirtualList` 及 Gameplay/DDUI/Editor 166 项），**一律等到开发对应 T2 页面时再顺手精修**，拒绝提前空造。
3. **务实视觉门槛（禁止为 1px 浏览器舍入烧数小时）**
   - **零容忍（必须修）**：控件错位、尺寸不对、颜色深浅偏差、边框/阴影缺失、文字对齐/换行异常、hover/press 状态错乱、滚轮重置、滑块粘滞、双重音效。
   - **明确容忍（不准死磕）**：Chromium `1/64px` 舍入导致的单列边缘、双线性 LSB 微差（`MaxDelta <= 10`）、以及已商定的字体栅格化差异（排印位置/换行/省略仍严格检查）。**严禁为凑数学 0 像素去写按倍率特化的 1px 补丁。**
4. **反内耗与 20 分钟止损线**
   - **禁止再新建或重写流程/复核 Markdown**，禁止为单个控件另起孤立临时测试框架。
   - **20 分钟止损**：任何一个局部小问题 20 分钟内未收敛，立即暂停、记入已知问题清单交用户拍板，**严禁通宵静默重试几十轮**。

---

## 2. 验收环境与自动验证分工

基础组件、UI 模板、最终 UI 描述实现的组成关系。下表 L1～L3 描述验收环境，每种环境都可检查三层实现。最终 UI 可直接引用组件。三层各自的职责和依赖追踪见[日常开发流程](STEP7_DEVELOPMENT_WORKFLOW.md)。

| 层级 | 工具 | 负责抓什么 | 执行频率 | 单次耗时 |
|---|---|---|---|---|
| **L1 离线无头裁判** | `pyreact-headless-mcui`（`mcui_headless.dll` + Py2.7） | 真实 `PyreactBase/OreUI.json` 布局、单控件像素误差、Mouse/Touch 交互序列、动画时钟、音效日志、切页缓存节点复用 | **每次改完代码必跑** | **1–5 秒** |
| **L2 集中实机抽检** | 后台受管网易 3.11（MCDK + `native_focus_guard` + WGC） | 网易引擎原生命中/滚动/输入框/合成的最终确认 + 复核已有双帧门禁 | **仅阶段里程碑结束时集中跑 1 次** | 5–15 分钟 |
| **L3 人工手感过目** | 后台实例 + 明确交互验收清单 | 用户亲自确认观感与鼠标/触屏手感 | **每个里程碑交付时** | 用户决定 |

L1 日常按改动范围增量跑。上表的秒级耗时指已有样本的局部无头回放。重新启动官方 Web Harness 采集真值的耗时随页面和控件数增加。

- AI 从官方代码和资产确定适用状态、场景及预期，维护已有清单与用例。自动验证从发现到判定全程由程序执行。
- `verify_closed_loop.py` 的默认 `all` 包含 `interactions`。它独立扫描官方 DOM，在选定页面采集可操作目标的鼠标或触屏状态，追踪无头端实际命中的模板和组件，核对登记、真值、执行和比较结果。选中目标的缺证、未解析或差异均令总门禁失败。
- Ch4 FSM 继续负责已定义的控件状态机和专项操作。拖动、滚动、取消、跨页联动、动画与音效按原有用例验证。交互审计的结果仅覆盖报告列明的场景和状态。

---

## 3. 分阶段执行路线

### 阶段 M0：打通无头裁判闭环 + 4 组交互真机校准（约 1 小时）
1. 修复 `pyreact-headless-mcui` 两个小缺口：`StackPanelUIControl.SetOrientation` 同步透传 Rust，`GridUIControl.GetGridItem(x, y)` 按真实网格列宽寻址。
2. 在 `pyreact-ore-ui` 增加轻量薄入口 `tools/verify_headless_oreui.py`（直接运行在 `D:\Program\Python27\python.exe` + `pyreact-headless-mcui`），支持挂载任意 `oreui` 组件/页面，回放交互序列（`hover`/`down`/`move_out`/`move_in`/`up`/`drag`/`wheel`/`type`/`tick`），输出 PNG、单控件误差、音效日志与控件树断言。
3. 在后台网易 3.11 上抽检 **4 个代表性交互动作**（按钮 hover/press、滑块拖动松手、滚动视图滚轮、下拉框展开关闭），与无头结果交叉核对。

### 阶段 M1：集中收口 8 大核心交互底座（约 2–3 小时，80% 时间写代码）
对照国际版 `hbui` 源码逐组收口（**仅 PC 鼠标 + 触屏，不含手柄/Focus**），每组配齐 L1 无头交互 + 音效回归：
1. **Button / Pressable**：hover 音效与延迟点击边界、5 态皮肤、移出取消、防双重音效、预览锁定/解锁安全。
2. **Slider**：轨道点击、步进、连续拖动、松手不粘滞、官方 0.3s 弹性过渡（拖动期间关闭过渡）、多滑块严格隔离。
3. **Dropdown / ModalMenu**：24px 行高、150px 上限、视口上下左右边界、长列表滚动、外部点击穿透与关闭。
4. **Switch / Checkbox / Radio / SegmentedControl**：hover/disabled 态、过渡动画、单选互斥、音效准确。
5. **TextField / SearchBar**：聚焦/失焦活字与原生文字切换、占位符、禁用态、最大长度。
6. **ScrollView / PageCache**：PC 滚轮与触屏拖拽、裁剪边界、切页缓存不销毁节点且不误重置滚动条。
7. **Portal / Modal / ConfirmModal / Drawer / Toast / Tooltip**：层级遮挡、外部点击关闭、ESC 返回、模态不透传下层事件。
8. **统一动画时钟与音效封装**：无双重音效、无卸载后悬挂回调/定时器。

### 阶段 M2：Settings & EditWorld 深度交互回归 + 集中实机验收 → Checkpoint A（约 1.5–2 小时）
- 复用 `1057cde` 已通过的 246/246 静态基线，不推倒重做。
- 用 L1 无头脚本跑通 Settings（主菜单 + 局内）与 EditWorld（7 页签）真实操作链路（切页、改滑块/开关/下拉/输入、模拟距离弹窗、重置确认、删除世界危险弹窗、资源包/行为包启停、键位捕获）。
- **只开 1 次**后台网易 3.11 集中实机抽检与视觉回归确认。
- 输出极简人工检查清单交用户确认，关闭 Checkpoint A。

### 阶段 M3：按需批量推进 T2 页面（拉动式精修）
按使用频率与页面族分批推进（Play/Worlds + CreateWorld → Pause/Death/HUD → 容器/交易/背包 → 其余按需）：
- 读该页官方 `hbui` 源码 → 用到哪个未精修 T1 就顺手精修哪个 → L1 无头秒级过视觉+交互+音效 → 每完成 5–10 页集中开 1 次真机抽检。

---

## 4. 双模型分工与限时审计契约

- **主开发（Antigravity / Gemini）**：按 M0 → M1 → M2 推进代码实现与 L1 无头自动化回归，遵守 20 分钟止损与零放水门禁；每个阶段产出干净的本地 `git commit`。
- **独立审计（Codex / GPT，按阶段由用户触发）**：仅审本阶段 diff，限时一轮，**只做真实功能/交互/状态 Bug 挑刺**（列出文件与行号）；严禁修改流程文档、严禁引入已排除的手柄/Focus 需求、严禁纠结 1px 舍入微差。

---

## 5. 增补阶段 P1 → P4：人类可用实时无头预览、交互子态与动画时间轴门禁

> **增补日期**：2026-12-29（针对首版无头预览卡顿/低分/无声、以及“仅验路由首屏漏掉交互子态与动画过程”的方法论盲区，在不另建新文档的前提下直接增补为正式执行契约）。

### 阶段 P1：无头渲染“人类可视化可交互版”（`pyreact-headless-mcui` + `tools/headless_live_viewer.py`）
1. **Rust C ABI 内存直出 + 脏检测（消除 PNG 压盘与整屏空转）**：
   - `mcui-core` / `mcui-ffi` 新增 `mcui_render_rgba_fast`（`DisplayList` 摘要脏跳过 `dirty=0` + 前后帧像素最小脏矩形裁切 `dirty=1` + 全帧直出 `dirty=2`，并同步维护 `last_display_list` 以支持 `explain_pixel`）。
   - `NativeBridge` / `HeadlessSession` 暴露 `render_rgba_fast`，Python 2.7 通过 `ctypes` 零磁盘读取字节流。
2. **单往返 HTTP/1.1 Keep-Alive 二进制帧流**：
   - `tools/headless_live_viewer.py` 升级为 `HTTP/1.1` 长连接，事件响应采用 `[4B json_len][JSON][RGBA/patch]` 单次返回；前端按 `rAF` 合并鼠标移动、支持拖拽与中文 IME（`compositionend`），有动画时平滑推进虚拟时钟。
3. **画质、真实背景与原生分辨率**：
   - 默认 `oracle_bg=False`（透出 `hbui/background-main`，顶部保留实景/Oracle 切换）；
   - 增加“跟随窗口 1:1（原生 DPR）”与主流清晰预设（默认 `1920×1080@4x` 或自适应，仅整数倍开启 `pixelated`）；
   - 切至 `t1_5state_matrix` 等标定板时自动匹配其 `1920×1020@4x (480×255)` 尺寸；窄窗口默认折叠右侧检视器。
4. **Web Audio API 真实音效**：
   - 服务端解析 `resource_pack/sounds/sound_definitions.json` 并暴露 `/sounds/*.ogg`，前端按 `SoundEventRecorder` 返回的 `volume` 与 `pitch` 实时播放（含音量/静音开关与多音效标红日志）。

### 阶段 P2：交互子态 + 动画时间轴双端视觉门禁（`tools/verify_interactive_visual.py`）
1. **彻底堵死“路由首屏 ≠ 交互子态”盲区**：
   - 同一声明式动作脚本驱动官方 `:4173/harness/`（Playwright 缓存关键帧到 `.runtime/interactive_baselines/`）与无头端（`OreUiHeadlessSession` + Rust `diff_png`）。
   - 首批 Checkpoint A 必测子态：EditWorld 资源包（点“活跃”1包 / 2包排序手柄 / 展开首包详情 / 点“可用”）、行为包（空态 / 可用）、通用（下拉展开）、高级（删除确认弹窗）、社交抽屉、缩略图弹窗；Settings 可访问性（重置确认窗）、音频（拖滑块后）、视频（Gamma 子页）、轻触（3 种控制模式）。
2. **双端确定性动画时间轴采样（零时间抖动）**：
   - 官方端通过 Web Animations API `document.getAnimations()` 读取真实 `duration` / `cubic-bezier` 并用 `anim.pause(); anim.currentTime = t`（JS 动画用 `page.clock`）钉死在 `t = 0% / 25% / 50% / 75% / 100%`；
   - 无头端以 `_vclock + step_frame(1/60.0)` 步进到同毫秒；
   - 双门禁判定：**轨迹数值门禁**（位置 `±2px`、透明度 `±0.03`）+ **首/中/尾（`0% / 50% / 100%`）三帧 `diff_png`** + **精确音效计数**。

### 阶段 P3：修掉资源包/TabBar 确认缺陷并扫清首批交互子态
1. 修复 `_pack_group_title`（[worlds_edit.py](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/oreui/templates/worlds_edit.py#L570-L587)）：去掉实心 `4px` 黑块，改为 `1px` 顶黑线 + `3px` `#48494a` 灰面填充、标签底边打通的文件夹页签结构。
2. 新增独立扁平 `pack_row_*` 皮肤（[build_skin.py](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/tools/build_skin.py) + [lists_social.py](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/oreui/components/lists_social.py)）：替换 `ResourcePackRow`、`_pack_action`、`_drag_handle` 误用的 `tab_unselected` 3D 厚底唇皮肤，还原原版 `1px` 淡顶高光 + `1px` 底暗线与 `1px 暗 + 1px 淡高光` 无缝拼接。
3. 校准 `OreTabBar` 选中白条（[navigation.py](file:///d:/Happy2018newの个人文件/GitHub/pyreact-ore-ui/oreui/components/navigation.py#L106)）：校准为原版 `height=1.0, width=24.0`，并通跑 P2 首批子态门禁扫除其余视觉问题。

### 阶段 P4：统一 `cubic-bezier` 动画底座 + 6 类高频动画 + 实机抽检收口
1. 先用 Playwright 从官方 `:4173/harness/` 的 `document.getAnimations()` 导出真实时长与曲线参数（`.runtime/official_animation_specs.json`），不拍脑袋编参数。
2. 新增 `oreui/core/_motion.py`（基于 `GameRenderTickEvent` + `time.time()`，精确 `cubic-bezier` 求解，尊重 `are_animations_enabled()`，卸载零泄漏；遵守网易 3.11 边界，不强求离屏 Group Opacity / 3D 透视 / 毛玻璃）。
3. 接入 6 类高频动画：`OreSwitch`/`HardcoreSwitch` 滑块平移、`OreSlider` 点击/步进弹性过渡（拖动禁用）、`OreDrawer` 侧滑与遮罩淡入淡出、`OreModal`/`OreConfirmModal`/`OreToast` 淡入与位移、`OreDropdown`/`OreAccordion` 展开收起，以及官方实测存在的按钮/页签过渡。
4. 全部通过 P2 交互子态 + 动画时间轴门禁，在 P1 预览器实操确认后，执行 **1 次集中后台网易 3.11 实机抽检**，关闭 Checkpoint A。

---

## 6. 增补阶段 C → A/B → D：无头真 60fps 性能闭环与三通道封闭自动门禁（Checkpoint A 范围）

> **增补日期**：2026-12-29（针对用户实测暴露的无头端交互/动画卡顿、滑块点轨动画被短路、社交抽屉死页签/图标/L形分组条/LinkButton 文字重叠等缺陷，以及旧门禁“全局 3% 稀释局部错像素、手工子态漏死按钮、文字渲染耦合导致无人管字”三大方法论缺口，制定完全封闭的自动验证与修复方案）。

### 阶段 C：彻底解决无头卡顿与补齐 Checkpoint A 官方动画（最高优先级）
1. **Rust 真正脏区裁剪光栅化（`pyreact-headless-mcui`）**：
   - `UiEngine::render_rgba_fast` 在光栅化**之前**对比新旧 `DisplayList`，求出新增/删除/变更命令的并集脏矩形 `dirty_rect`，在 `mcui-render` 中以 `dirty_rect` 为 scissor 裁剪窗口原地重绘增量区域（hover/局部动画耗时目标 `< 5ms`，0 LSB 比特级一致）。
2. **Python 2.7 `mock_modsdk` & `oreui/core/metrics.py` 去冗余 JSON FFI 缓存**：
   - 缓存 `get_screen_info`（仅在 resize/reset 失效）、`ScreenNode.GetBaseUIControl` 命中已存在控件直接 O(1) 返回（在 `RemoveChildControl`/`_clear_internal_state` 时精确清理）、缓存控件不可变类型名 `BaseUIControl._get_type_name()`，并在 `oreui/core/metrics.py` 缓存视口/缩放率（`ScreenSizeChangedClientEvent` 触发失效），将单次 `layout_tree` 从 `395ms` 压至 `< 30ms`。
3. **直写原生控件的零重排运动引擎（`oreui/core/_motion.py`）**：
   - `OreSwitch`、`OreDrawer`、`OreToast`、`OreHighlightIcon` 等过渡动画中间帧通过 `use_animation_frame` 直接修改原生控件 `SetPosition / SetSize / SetAlpha / SetSpriteUV`（仅在起止点做一次 React 挂载/卸载），彻底消除每帧 `324ms` 全树重排。
   - **修复 `OreSlider` / `OreStepSlider` 鼠标点轨 300ms 弹簧动画**：区分“单次点轨跳跃（无拖动位移）”与“连续拖拽跟随（0ms linear）”，使点轨跳跃在无头端与网易 3.11 均真实触发 `cubic-bezier(0.39, 1.34, 0.66, 1.02)`。
   - **补齐 Checkpoint A 缺失官方动画**：`OreToast` 600ms 退场滑出、滚动条 2s 自动淡出、非法输入 200ms 水平抖动（`±2px`）、以及 `HardcoreSwitch` 世界封面联动动效（红框余烬/白光/烟雾/脉冲红心）。
4. **预览器零阻塞传输（`tools/headless_live_viewer.py`）**：
   - 大脏区（`> 64KB`）自适应走 `zlib(level=1)` + 浏览器原生 `DecompressionStream('deflate')` 传输，前端对滚轮 `wheel` 与 `mousemove` 一并做队列合并，保证快速滚轮与连续 hover 零积压。

### 阶段 A + B：三通道封闭自动门禁（Checkpoint A 全部界面）
1. **通道 1 — 去字逐像素零容忍连通域门禁**：
   - 在 `pyreact-headless-mcui` 的 Rust `diff_png` 中新增 **4/8-连通域分析器**，直接输出每个超阈值（`delta > 10`）误差连通块的 `(x, y, w, h, area, max_delta, control_path)`。
   - **废除全屏 `3%` 面积宽容阈值**：在双端隐藏全部文字后（排除显式声明的 3D/一次性新手引导白名单遮罩），**任何面积 `>= 16` 物理像素（`2×2` 逻辑像素）的连通误差块即刻 FAIL**。
2. **通道 2 — 统一 HTML→Pyreact 排版转换规格 + 5 条自动文字几何/属性门禁**：
   - 从官方 `:4173/harness/` 抽取完整 `ComputedStyle` 排版编译表（`.runtime/official_typography_specs.json`），作为 `OreText` 字体/字号/字重/斜体/阴影/颜色/基线补偿的唯一真值来源，并由原子校准集验证转换器正确性。
   - 爬虫每访问一个状态节点，同步抽取双端结构化文本清单，自动执行 **5 条硬断言**：
     1. 文本内容 1:1 匹配（无缺字/错字/占位符）；
     2. 同层零重叠碰撞（捕获 `LinkButton` 挤压叠字）；
     3. 零父容器溢出裁切（捕获紧凑标签压字）；
     4. 位置与换行对齐（`|dx|, |dy| <= 1.5 logical px` 且 `line_count` 一致）；
     5. 排版属性一致（`bold` / `italic` / `shadow` / `color` / `font_family`）。
3. **通道 3 — Checkpoint A 有向状态图自动爬虫 + 因果同构检测 + 全量动画对账**：
   - 范围锁定为 Checkpoint A 全部页面（`EditWorld` 7 页 + 弹窗 + 社交抽屉全部页签 + 资源包/行为包全部展开与排序 + 技术详情；`Settings` 主界面 15 页 + 局内 19 页 + Gamma + 确认窗 + 下拉 + 轻触模式 + 键位绑定；T1 标定板）。
   - 用规范化 `state_sig` 做有环安全 BFS 遍历；对每个结构节点内全部可用控件在双端执行相同点击，若官方产生状态/路由/DOM 迁移而 Pyreact 无变化则直接报 **`DEAD_CONTROL`**；同步拦截官方 `document.getAnimations()`，核对 Pyreact 动画触发、曲线与时长。

### 阶段 D：全量清零缺陷 + 端到端性能验证 + 网易 3.11 抽检与本地提交
1. 运行三通道封闭门禁全量扫描 Checkpoint A 状态图，集中修复所有暴露缺陷（含已定位的 `LinkButton` 宽度重叠、社交抽屉右页签图标与真实切页内容、L 形无缝 `在线/离线` 分组条、好友卡右侧 `⋮` 按钮与粗体/灰阶头像、滑块点轨动画及缺失官方动画）。
2. 验证端到端交互延迟（hover `< 10ms`、点击/动画帧 `< 16ms`、滚动流畅不积压）、全部单测与三通道封闭门禁 **100% PASS**。
3. 重启最新版实时预览器 `http://127.0.0.1:8765/`，执行 **1 次纯后台网易 3.11 实机抽检**，最后按模块创建干净的本地提交（不执行 `git push`）。

---

## 7. Phase 1–4 深度性能根治、Snackbar/Toast 重构、页面进出场动画与 Channel 4 控件 FSM 闭环（已获用户批准）

在 §6（Stage C → A/B → D）交付并完成 Checkpoint A 51 态三通道基线验收后，基于实测性能剖析（`1920×1080@4x`）与国际基岩版 1.26.71 游戏包（`index-*.js/css` + `toast_screen.json`）复核，本节定义下一轮 **Phase 1 → Phase 2 → Phase 3 → Phase 4** 闭环执行方案：

### 7.1 Phase 1：无头渲染与切页/抽屉卡顿根治（目标：1080p 全交互稳定 60 FPS）

实测基线（`1920×1080@4x`）：设置冷切换 `344 ms`（`4,736` 次 JSON-RPC 占 `258 ms`）、热切换 `140–147 ms`（隐藏缓存页仍触发 `layout_tree` `85–88 ms`）、好友抽屉开关动画 `56–71 ms/帧`（全屏遮罩透明动画退化为 `1920×1080` 全帧单线程浮点重绘 `35–43 ms` + Python `zlib` `19–24 ms` + 浏览器解压与二次拷贝）。

1. **直通 C ABI 消除高频 JSON-RPC（`pyreact-headless-mcui`）**：
   - 在 `mcui-core` / `mcui-ffi` / `native_bridge.py` / `mock_modsdk` 为高频写/构建接口（`Clone`、`RemoveChild`、`SetLayer`、`SetSprite`、`SetSpriteUV`、`SetSpriteUVSize`、`SetSpriteColor`、`SetSpriteClipRatio`、`SetText`、`SetTouchEnable`、`SetClipChildren`、`SetFullPosition`、`SetFullSize`、`SetAnchorFrom`、`SetAnchorTo` 等）提供零 JSON 的直接 typed C ABI 函数，将冷切换 FFI 开销从 `258 ms` 压至 `< 10 ms`。
2. **Rust 静态背景快照 + 整数快路径 + 水平分带并行光栅化（`mcui-render`）**：
   - 当高 `layer`（`>= 800`）浮层（`OreDrawer` / `OreModal` / `OreSnackbar` / `OreToast`）动画而底层静态命令列表未变时，直接复用缓存的底层背景帧缓冲，每帧仅做纯色遮罩整数快速混合 + 仅重绘滑入浮层子树；
   - `rasterizer.rs` 增加不透明/纯色/直通整数混合快路径，并使用 Rust 标准库 `std::thread::scope` 做零外部依赖的水平分带并行光栅化，1080p 抽屉动画每帧光栅化从 `35–43 ms` 压至 `< 6 ms`。
3. **`OrePageCache` 零重排热切换（`pyreact-ore-ui`）**：
   - 在 `oreui/core/_page_cache.py` 中对已缓存页的显隐切换采用 Direct Native Mutation（直接通过 ref 调用 `SetVisible`，不改 `Style` 不触发整树 `layout_tree`），使热切换耗时从 `140 ms` 压至 `< 15 ms`、冷切换压至 `< 50 ms`。
4. **Live Viewer 本机低延迟传输与节拍重构（`tools/headless_live_viewer.py`）**：
   - 本机 `127.0.0.1` 默认直传原始脏矩形 RGBA（跳过 Python `zlib` `20 ms` 与浏览器 `DecompressionStream` `15 ms`）；
   - 消除前端 `new ImageData(new Uint8ClampedArray(view))` 二次全帧拷贝；
   - 动画 `animStep` 改用墙钟 `deadline` 节拍替代 `inFlight + 15ms` 串行空等；
   - 鼠标移动未改变命中控件且无拖拽时短路空帧渲染；支持页面切换滑屏预览。

### 7.2 Phase 2：Snackbar 与 Toast 拆分重构（对齐 Mojang 原版真值）

修复旧版 `OreToast` 的 5 大问题（永不自动消失、顶部 `10px` 遮挡标题栏、将 Snackbar/Toast/EditorToast 混用、无队列/同文案不可重触发、音效缺失）：
1. **全局 FIFO 通知队列（`oreui/core/_notifications.py`）**：
   - 提供 `queue_snackbar(message, duration_ms=2800)` 与 `queue_toast(title, subtitle, icon, duration_ms=3500)` 及 Hook `use_snackbar_queue` / `use_toast_queue`；
   - 支持单调递增 `id`（连续相同文案可正常重新排队/重播）、FIFO 串行播放、基于 `time.time()`（兼容无头 `_vclock`）的自动消失与卸载自动清理。
2. **`OreSnackbar`（菜单操作反馈，严格对齐 `toast_screen.json`）**：
   - 底部居中（`bottom_middle`，绝不遮挡顶部导航栏），`#1f1f1f`（`[0.12, 0.12, 0.12]`）极简深灰底 + 底部 `2px` `#000000` 阴影条 + `4px` 左右内边距 + 紧凑单行白字（无左侧彩条、无图标）；
   - 零重排底部滑入/淡入 → 自动停留 → 淡出滑出销毁，不拦截底层点击；替换 `EditWorldTemplate` 与 `SettingsTemplate` 现有菜单提示。
3. **`OreToast`（顶部系统通知弹窗 `popup`）**：
   - 顶部居中（从屏幕外 `-height` 滑入，停留后自动收回屏幕外），`13×13` 图标 + `toastTitle`/`toastSubtitle` 双行 + 像素边框 + `random.toast` 音效，纳入队列管理与自动关闭。

### 7.3 Phase 3：页面级进出场动画与设置开关联动

基于国际基岩版 1.26.71 `index-*.js/css` 逆向核实的真实动效规格：
1. **通用页面过渡容器（`oreui/core/_transitions.py`）**：
   - 实现 `OreScreenTransition`，支持原版 `slide`（`gC`：`400ms`，前进 `100%→0%` / `0%→-100%`，返回 `-100%→0%` / `0%→100%`）与 `fade`（`Uee` `mainMenuFade`：`400ms ease-out`，`opacity 0↔1`），全程 Direct Native Mutation（`SetPosition` / `SetAlpha`，`0 layout_tree`），并沉淀到通用路由层供 Checkpoint A 之后的界面直接复用。
2. **Checkpoint A 接入与原版边界**：
   - `SettingsTemplate`（`Settings ↔ Gamma` 子页）与 `EditWorldTemplate`（`EditWorld ↔ 技术详细信息 / 市场桥接`）接入 `400ms` 左右滑屏进出场动画；
   - Settings / EditWorld 内部左侧导航切 Tab 严格保持原版语义（内容区瞬切 + 左侧 `OreHighlightIcon` `500ms steps(8)` 高光扫过）；Modal/Dropdown 保持原版瞬显。
3. **设置项「启用界面动画」真实联动 + 控件微动效补齐**：
   - `Settings → 可访问性 → 启用界面动画` 开关与 `oreui.core.metrics.set_animations_enabled()` 双向打通（关闭时所有页面/抽屉/开关/滑块/Snackbar 动画自动 0ms 瞬切）；
   - 补齐 `HardcoreSwitch` `800ms` 红边脉冲与 `OreTooltip` `200ms` 弹出过渡。

### 7.4 Phase 4：Channel 4 原子控件全状态机（FSM）自动门禁

在现有 Ch1/Ch2/Ch3 基础上新增 **Channel 4（`tools/verify_control_fsm.py` 并集成至 `verify_closed_loop.py --channels fsm`）**，以 $O(\text{控件种类})$ 封闭 Checkpoint A 全部 **15 类原子控件** 的完整状态机（视觉 + 行为 + 音效）：
1. **全部按钮角色**（`primary / secondary / neutral / destructive / realms / header / back / close / square_icon / link / pack_cell / modal_option`）：验证 `default / hover / pressed`（含 `2px` 顶面下沉）/ `disabled` 像素差异、悬停移入移出复原、**按下拖出取消（drag-out cancel：0 回调、0 音效）**、拖出再拖回触发（re-arm）、`disabled` 零响应、有效释放严格 1 次 `random.click`。
2. **开关族**（`OreSwitch` / `HardcoreSwitch`）：`{off, on} × {default, hover, pressed, disabled}` + 整行点击与滑块点击均仅 1 次切换/1 次音效 + 250ms 弹性形变 + Hardcore 800ms 红边脉冲。
3. **滑块族**（连续 & 步进 `OreSlider`）：`default / hover / track-click(300ms spring) / drag / out-of-bounds clamp / disabled`。
4. **选择与下拉族**（`OreRadio` / `OreCheckbox` / `OreSegmentedControl` / `OreDropdown`）：`{unselected, selected} × {default, hover, pressed, disabled}` + 重复点已选项静默 + Dropdown 展开/悬停/选中/遮罩取消/Esc 关闭。
5. **输入与容器/浮层族**（`OreTextField` / `OreSearchBar` / `OreScrollView` / `OreAccordion` / `ResourcePackRow` / `OreModal` / `OreDrawer` / `OreSnackbar` / `OreToast`）：键入与超长 200ms 抖动、滚动顶底钳位、折叠中途反点可逆、**Modal/Drawer 遮罩严格阻断穿透 hover 与穿透点击**、Snackbar/Toast 队列与定时自动消失。

### 7.5 验收与交付标准
1. **性能硬指标（`1920×1080@4x`）**：设置冷切换 `< 60 ms`、热切换 `< 20 ms`、好友抽屉动画每帧渲染 `< 10 ms`（`0 layout_tree`），Live Viewer 1080p 丝滑 60 FPS。
2. **全量闭环门禁**：`Ch1` + `Ch2` + `Ch3A` + `Ch3B`（含页面 400ms 滑屏、Snackbar/Toast 自动消失、动画开关联动）+ `Ch4`（15 类控件 FSM 100% PASS），既有回归套件全绿。
3. **实机抽查与本地提交**：重启 Live Viewer `http://127.0.0.1:8765/`，执行 1 次纯后台网易 3.11 WGC 抽查（验证 Snackbar 底部弹出与自动消失、Gamma 滑屏、`0 [UI][error]`、`fg_pid_not_game=true`），按模块创建干净的本地提交（绝不 `git push`）。

---

## 8. 封闭性闭环升级方案（A/B/C/D 深度加固、Slider 物理等价重构与全轨迹动画验证）

本节在 §7 基础上彻底封堵四类未封闭缺口：**(A) Toast/Snackbar 一等控件化真值与队列闭环**、**(B) PC 与手机 Touch 双环境正交测试矩阵**、**(C) 官方全量动画清单 + 首次加载淡入等遗漏动画补齐 + 全时窗轨迹等价性验证（Ch3B v2）**、**(D) 实时预览 Keep-Alive 死锁根治 + `OrePageCache` 零重排热切 + 瓦片增量帧流 + Ch5 并发压测**。

### 8.1 Phase A：根治网页实时预览卡死与热切卡顿（Ch5 防假死门禁）
1. **消灭单线程 Keep-Alive 死锁（`tools/headless_live_viewer.py`）**：
   - 将 `ReusableHTTPServer` 升级为 `SocketServer.ThreadingMixIn + BaseHTTPServer.HTTPServer`（`daemon_threads = True`、单请求套接字超时 `15s`）；
   - 静态资源（`/`、`/sounds/*.ogg`）完全无锁并发响应，仅无头引擎 `controller.handle_event_binary` 持有细粒度 `threading.Lock()`；
   - 前端 `pumpQueue()` 增加 `AbortController` 超时保护（8s）、`.catch()` 强制恢复队列并重置 `isPointerDown`、`rAF` 合并限频 `mousemove`（最高 60Hz），后端在无事件且无活跃动画时直接返回 `dirty=0`（0 字节）。
2. **`OrePageCache` 零重排热切（`oreui/core/_page_cache.py`、`oreui/templates/settings_screen.py`、`oreui/templates/worlds_edit.py`）**：
   - 解决实测 `1920×1080@4x` 设置热切耗时 `171ms` 中 `PyreactMC.layout_tree()` 占 `95ms` 的核心瓶颈：
   - 缓存页首次排版后保持原生布局几何，**仅在 backing `data`/配置变更时重建子树**；纯切 Tab 回到已缓存页时，通过原生控件 `ref` 直接切换 `SetVisible(is_current, False)` + 仅更新侧栏选中态，实现热切 `0` 全页 `layout_tree`（目标 `< 25 ms`）。
3. **Rust `64×64` 瓦片增量帧流（`pyreact-headless-mcui` `mcui_render_rgba_tiles`）**：
   - 对比当前帧与上次发送帧的 `64×64` 瓦片，仅回传发生变化的瓦片二进制块（`>75%` 变更时退化为整帧），100% bit-exact，将 1080p 滚屏/抽屉/滑屏每帧流量从 `8.3 MB` 压到 `100–600 KB`，前端仅 `putImageData` 变更瓦片。
4. **Ch5 并发防假死与帧预算压测（`tools/verify_viewer_stress.py`）**：
   - 启动真实 `headless_live_viewer.py`，并发施加 8 路 `/sounds/*.ogg` + 120Hz `mousemove` + 快速切 Tab + 社交抽屉开合 + 滚轮，硬性断言：**0 超时/死锁、0 未捕获异常、热切 `< 30 ms`、稳态动画帧 `< 16.6 ms`**。

### 8.2 Phase B：Slider 视觉层物理重构、Snackbar 真值对齐与官方遗漏动画全补齐
1. **根治 Slider "奇异回弹"（`oreui/core/_slider.py` + `resource_pack` 传感器模板）**：
   - **根因**：原生 C++ `SliderComponent` 在 `mouse_down` 时立即将内部 `slider_box`/`slider_progress` 瞬移到点击处并锁定 `dragging=true`，而旧实现在 `mouse_up` 强行倒回 `pre_raw` 再起弹簧，产生 `100% → 25% → 100% → 21% → 25%` 倒飞鬼畜；且单步慢拖 `changes==1` 与结束取整也会触发假回弹。
   - **架构重构**：原生 `SliderComponent` 仅作为不可见的输入/拖拽感应层（隐藏其内部 `slider_box`/`slider_progress`），进度条与 3D 滑块改由独立零重排原生视觉层（`ore_vis_progress` + `ore_vis_thumb`）统一以 60Hz 直接驱动：
     - **PC 点击轨道**：`mouse_down` 瞬间直接从当前视觉位置 `old_vis → target` 启动 `300ms cubic-bezier(0.39,1.34,0.66,1.02)` 弹簧（零瞬移、零倒飞！）；
     - **PC 拖动滑块**：对齐官方 `Cme` `.a039c6` 规则，拖动过程 `0ms` 线性跟手；连续滑块松手 `0` 回弹，步进滑块仅从松手位置轻弹至最近刻度；
     - **Touch 拖动滑块**：对齐官方 `Cme`（无 `.a039c6`），手指拖动全程保持 `300ms` 弹簧插值跟随；
     - **中途打断与程序重置**：从当前视觉坐标 `y(t_now)` 无缝衔接新目标，关闭动画时 `0ms` 瞬切。
2. **Snackbar / Toast 严格对齐 Mojang `toast_screen.json` 与跨页持久化**：
   - 精确对齐原版 `vanilla/ui/toast_screen.json` `snackbar`：`12px` 高度、`4px` 左右边距、`1px` 顶距、`2px` 黑底阴影（主体左偏 `-2px`）、底部 `12px` 偏移、线性 alpha 淡入淡出；
   - `SettingsTemplate` / `EditWorldTemplate` 切至全局 `queue_snackbar` + 顶层宿主，确保切 Tab / 进出 Gamma 或技术详情子页时通知队列不丢失；
   - 打通 `Settings → 可访问性 → 通知持续时间` (`acc-notif-duration`) 到 `set_notification_duration_ms()`。
3. **基于官方源码 `animation_manifest.json` 补齐 Checkpoint A 全部遗漏动画（零重排 + 受 `acc-screen-anim` 控制）**：
   - **① `ScrollView` (`hf`) 首次访问 `500ms ease-out` 内容淡入**（首次进入 Settings / EditWorld 任一 Tab 淡入 500ms，后续再次切回不淡入，精确还原 `lA + hf` 行为）；
   - **② Touch 滚动条 (`nf`) `0s` 显形（`opacity 0.9`）+ `2s` 淡出（`opacity 0`）**；
   - **③ Touch 滑块拖拽 `300ms` 弹簧 vs PC 拖拽 `0ms` 线性**；
   - **④ 按键绑定捕获 `Xme` 左右 Chevron 双向微动画**（`cc5ff2` / `c99aca`）；
   - **⑤ 社交抽屉 `invite-item` 周期轻跳动画**（`aa5514`，延迟 2s、周期 `2100ms infinite`）；
   - *(按钮按压 2px 下沉保持与原生 `ButtonComponent` `/pressed` 贴图同步，避免文字与按钮边错位，并在 `animation_manifest.json` 显式登记为 `synced_native_bevel_2px`。)*

### 8.3 Phase C：全封闭多维验证闭环（Ch1/Ch2 双环境 + Ch3B v2 轨迹等价 + Ch4 双环境 FSM + 动画清单）
1. **官方动画清单封闭门禁（`tools/extract_animation_manifest.py` → `docs/animation_manifest.json`）**：
   - 自动解析官方 `index-*.css` / `index-*.js` / `toast_screen.json` 全部 `@keyframes` 与 `transition`；Checkpoint A 路由内的每条规则必须显式绑定 `ch3b_test_id`，漏绑直接门禁失败。
2. **Ch3B v2 全时窗轨迹等价性门禁（`tools/extract_trajectory_oracle.py` + `tools/verify_closed_loop.py`）**：
   - 利用官方 Web Harness（Chromium）Web Animations `document.getAnimations()` `currentTime` 精确拖曳（+ 精确解析曲线），导出 60Hz 属性真值轨迹 $y_{\text{ref}}(t)$ 与密采无字像素真值 $I_{\text{ref}}(t_k)$；
   - 采样时窗强制覆盖 `pre → pointer_down → hold(0ms/150ms) → move → pointer_up → anim → post_settle(+100ms)` 全程无盲区；
   - 同步校验 **四项等价性条件**：① 逐帧 $L_\infty$ 误差 $\max_t |y(t) - y_{\text{ref}}(t)| \le \varepsilon_{\text{pos}}$、② 逐帧速度连续性 $\max_k |\Delta y_k - \Delta y_{\text{ref},k}| \le \varepsilon_{\text{vel}}$（专杀瞬移与倒飞回弹）、③ 密采时间点 Ch1 无字像素对齐、④ 每类控件全场景完备矩阵（含 Slider 6 场景与中断反转）。
3. **PC + Touch 双环境矩阵 & Snackbar/Toast 一等控件化**：
   - 状态空间正式扩维至 `(Node, LocalState, Overlay, Env ∈ {PC, Touch})`；
   - 环境敏感页面在官方 Harness 下同步抽取 Touch 真值纳入 Ch1/Ch2；
   - 使用 Rust 无头引擎直接渲染原版 `vanilla/ui/toast_screen.json` 的 `snackbar`/`popup` 作为 Ch1 基准真值图，与 `OreSnackbar`/`OreToast` 走同一套 Ch1/Ch2 与 Ch4 FIFO/透传/跨页/叠加/时长联动门禁；
   - Ch4 全控件 FSM 门禁参数化运行 `PC` 与 `Touch` 两遍。
4. **验收交付**：
   - `Ch1`（PC+Touch+Snackbar/Toast）+ `Ch2` + `Ch3B v2`（轨迹等价 + `animation_manifest.json` 100% 绑定）+ `Ch4`（PC+Touch 全绿）+ `Ch5`（并发防卡死压测）+ 全部既有回归全绿；
   - 重启 `http://127.0.0.1:8765/`、执行 1 次纯后台网易 3.11 WGC 抽检并人工核图、两仓库分类创建本地提交（绝不 `git push`）。

---

## 9. 阶段九：封闭性五大盲区清零与 200 FPS GPU 无头实时架构（已定案并执行）

> **触发复盘**：用户在 Live Viewer 实操中发现「设置页从可访问性切换到视频时，可访问性与视频两个图标同时播放了 8 帧 glint 特效」。根因系 `OreHighlightIcon` 使用 `use_keyframe_timeline(is_sel, ...)` 监听布尔变更，导致 `True → False` 下降沿也触发动画，在 Phase A 将 glint 节点改为常驻后未校验 `is_sel` 即强行 `SetVisible(True)`。
> 此问题暴露了验证体系中**“只检目标区（ROI）、不检补集区（反副作用）”**等 5 处结构性不封闭盲区；同时实测 `1920×1080` 下无头 Live Viewer 受 CPU 软光栅（`8.3 MB`）+ HTTP POST + JS `putImageData` + Rust `update_screen` 全树重扫 + 首次挂载冷卡顿拖累，帧率仍不足 30 FPS。本阶段同步根治五大盲区与 200 FPS 性能瓶颈。

### 9.1 修复 `OreHighlightIcon` 下降沿误触发（`oreui/components/media.py`）
- `OreHighlightIcon` 引入 `prev_sel_ref` 与单调递增 `play_gen_ref`，严格仅在 **`(not prev_sel) and is_sel` 上升沿** 递增触发键并播放 500ms 8 帧 glint；
- `_apply_glint_frame` 内部增加 `is_sel_ref.current` 守卫，`enabled=is_sel, rerender_on_end=False`，确保失焦图标 100% 立即隐藏且 0 额外帧。

### 9.2 彻底封闭五大验证盲区（Blind Spots 1–5）
1. **盲区 1 — 反副作用补集门禁（Frame Condition Gate）+ 186 张官方中间帧像素核验**：
   - 在官方 Chromium 抽取关键交互动画的**全屏无字帧序列**（`F_ref_pre`, `F_ref(t_k)`, `F_ref_end`）及官方允许变化掩码 `AllowedMask_ref` 与动画期持续变化掩码 `MotionMask_ref`（`.runtime/closed_loop_oracle/anim_masks/`）；
   - Ch3B v2 对每次交互断言补集区域 $\left(\bigcup_k \text{diff}(F_{\text{pyr}}(t_k), F_{\text{pyr}}(t_{\text{pre}}))\right) \setminus \text{AllowedMask}_{\text{ref}}$ 与持续运动补集区域内 **连通块 $\ge 16\text{px}$ 数量严格为 0**（无需特判即可自动抓出「失焦图标闪烁」等任意意外副作用）；
   - 将已抽取的 **186 张官方中间帧 ROI PNG** 全部正式接入 Ch3B v2 逐帧像素比对。
2. **盲区 2 — 消灭弱断言、补齐双向成对轨迹、新增“动画稳态收敛等价”门禁**：
   - 替换 `OreSwitch`、`ResourcePackRow`、`OreTextField`、`HardcoreSwitch`、`KeybindCapture` 中仅判 `len(set) > 1` 的弱检查，升级为 60Hz 实测曲线对真值 $y_{\text{ref}}(t)$ 的 $L_\infty$ 误差校验；
   - 补齐所有双向配对轨迹（`OreSubpageSlide_400ms_Gamma_Back`、`OreSnackbar_250ms_exit`、`OreToast_600ms_exit`、`OreHighlightIcon_Deselect_ZeroGlint`）；
   - 新增 **稳态收敛等价门禁（Convergence Gate）**：对每个交互分别运行 `anim=True`（交互后等待 $T + 100\text{ms}$）与 `anim=False`（同一交互），严格断言二者最终无字全屏画面 **0 像素差异**（专杀动画收尾残留、遮罩未隐、坐标漂移）。
3. **盲区 3 — Ch4 Hover / Pressed 升级为官方 Chromium 像素真值比对**：
   - 抽取 Checkpoint A 全部核心按钮角色（primary / secondary / destructive / back / header_social / close / nav_item）及 `OreSwitch` / `OreSlider` / `OreDropdown` / `OreTabBar` / `PackRow` 在官方 Chromium 下的无字 `default / hover / pressed` ROI PNG（`.runtime/closed_loop_oracle/hover_pressed/`）；
   - Ch4 FSM 从仅检查 `diff > 0` 升级为逐状态比对官方像素色值与边框形状。
4. **盲区 4 — Ch1 静态全绿清零（PC + Touch 100% PASS）+ Touch Ch3A 因果探测**：
   - 逐项定位并修复剩余真实 Ch1 静态像素差异（`social_drawer_tab2_party` 按钮偏移、`OreTabBar` 1px 底部边框、`ew_general_thumbnail_modal`、`ew_advanced_simdist_dropdown`、`ew_resource_packs` 对齐等），仅将客观非 UI 外部桥接差异显式白名单留痕，确保 Ch1 PC + Touch 100% 全绿；
   - 为 Touch 环境补齐 Ch3A 死控件/点击因果门禁。
5. **盲区 5 — `1920×1080@4x` Compact 布局动态复核**：
   - 在 Ch3B v2 与 Ch4 中新增 `compact_4x`（`1920×1080@4x` / `480×270` 逻辑 Compact 布局，与 Live Viewer 默认分辨率一致）动态验证轨道，防止窄屏/大缩放特有的裁剪、换折、触达与动画越界漏检。

### 9.3 200 FPS 目标 / 80 FPS 全操作硬下限架构（Live Viewer + 无头引擎）
> **硬指标（`1920×1080` 全场景）**：
> - **稳态交互与动画**（悬停、滚轮、滑块拖动、抽屉滑行、Tab 切换）：平均 **`<= 5.0 ms`（`>= 200 FPS`）**；
> - **全操作最坏单帧下限**（含首次打开抽屉、首次点击任意设置/编辑世界 Tab、面板切换）：严格 **`<= 12.5 ms`（`>= 80 FPS`）**。

1. **Rust 二进制 DisplayList C ABI（`pyreact-headless-mcui`：`mcui_export_display_list` + `mcui_get_texture_rgba`）**：
   - 彻底告别 Live Viewer 每帧 `1920×1080` CPU 软光栅（`8.3 MB`）+ HTTP + JS `putImageData`（`30–55 ms`）；
   - 直接从 `mcui-core` / `mcui-render` 共享几何管线（精确 Q16 边缘对齐、9-slice、tiled、clip_ratio、scissor、字形图集 `tex_id=1`）导出扁平二进制 `MUDL` 48 字节 `GpuQuad` 列表（每帧仅 `~300–1200` quad ≈ `25–60 KB`，`< 0.3 ms`）；
   - 静态 UI 纹理与动态字形图集通过 `mcui_get_texture_rgba` 一次性上传至本机 GPU（RTX 4060）显存长期复用；CPU 软光栅 `mcui_render_rgba` / `mcui_render_rgba_tiles` 完整保留用于离线像素金标准校验。
2. **Rust 增量脏树 `update_visual_tree`（`mcui-core`）**：
   - 针对实测 `native_bridge.update_screen` 在 2,500 节点树上每帧耗时 `2.2–6.2 ms` 的瓶颈，为 `SetPosition` / `SetAlpha` / `SetVisible` / `SetSpriteUV` / `SetSpriteClipRatio` 建立细粒度脏标志，跳过无关的全树绑定重算与布局重排，将 `update_screen` 压至 **`< 0.3 ms`**。
3. **长连接二进制 WebSocket（`/ws`）+ WebGL2 GPU 批处理渲染器（`tools/headless_live_viewer.py`）**：
   - 纯 Python 2.7 标准库实现同端口 RFC 6455 二进制 WebSocket（`TCP_NODELAY=1`），前端通过 WebGL2 实例化/批处理一次绘制全部 `GpuQuad`（精确像素正交投影、精确 scissor、nearest/bilinear 采样、grayscale、alpha 混合，不支持 WebGL2 时自动降级 Canvas 2D），顶栏实时显示引擎+GPU 帧耗时/FPS 与显示器刷新 FPS。
4. **消除冷切换卡顿（Idle `OrePageCache` 预热 + `OreDrawer` 常驻外壳）**：
   - `use_first_mount_fade_in` 改为监听 **`active` 首次变 `True`** 触发 `500ms ease-out` 淡入（而非挂载即触发），保证后台静默预热的 Tab 首次点击仍 100% 保留官方首次访问淡入；
   - `OrePageCache` 支持 `preloadKeys` 空闲分帧逐页预热（仅在无活跃动画时每帧预热 1 个未访 Tab），消灭点击未访 Tab 的 `113ms` 冷挂载尖峰；
   - `OreDrawer` 支持 `keepMounted` 常驻外壳（隐藏时 `visible=False` 且不挂 TouchShield/Esc 栈），消灭首次打开社交抽屉的 `47ms` 挂载尖峰。
5. **Ch5 v2 200 FPS / 80 FPS 门禁（`tools/verify_viewer_stress.py`）**：
   - 通过真实 WebSocket `/ws` + 并发 `/sounds/*.ogg` + `/api/tex/*` 施加全套操作压力测试（40 次 hover、8 次滚轮、滑块拖动、冷/热切 Tab、社交抽屉开合+动画帧、切盘），硬性断言：**所有操作单帧 `<= 12.5 ms`（`>= 80 FPS`），稳态均值 `<= 5.0 ms`（`>= 200 FPS`）**，并附带 DisplayList 与 CPU 软光栅一致性自检。

---

## 10. 阶段十：全场景 200 FPS 零卡顿架构升级与 G1–G8 验证全闭环（已定案并执行）

> **触发复盘**：阶段九虽将稳态空转帧率推至 `1,493 FPS`，但实机交互与微秒级剖析暴露了 6 类深层卡顿（最坏单帧 `227 ms / 4.4 FPS`）及验证流水线中尚未封闭的 8 处缺口（`G1–G8`）：
> 1. **PyreactMC 全局重排放大**：`eager_preload` 将全部 15 个设置页（`2,458` LayoutNodes / `8,039` 节点）保持在 `Display.flex`，导致任意触发 `layout_tree()` 的操作（开关起/止 `221 ms × 2`、Gamma `227 ms`、Snackbar `128 ms`、好友抽屉切 Tab `107–111 ms`、删除弹窗 `108 ms`、下拉框 `90 ms`、搜索聚焦 `76 ms`、抽屉关闭中段 `56 ms`）跌至 `4–18 FPS`；
> 2. **Rust 同步懒解码 PNG**：未预热纹理在首次进入 `export_display_list` 时同步读盘解码（好友抽屉首帧 `35.2 ms`、队伍空态图 `27.0 ms`、键位捕获 `17.2 ms`）；
> 3. **浏览器 HTTP 纹理拉取风暴 & 活字 DrawCall 爆炸**：好友抽屉打开触发 16 次并发 `/api/tex/*` 争抢 `controller._lock` 并同步重绘整屏 16 次（`glFrames=55`），且活字单字独立 `tex_id` 导致 `204–226` 次 WebGL2 DrawCall/帧；
> 4. **窗口缩放/切盘整会重启**（`1.1–1.76 s` 卡死）与 `Ch5` 漏测所有重排路径与真实浏览器端。

### 10.1 A 线：全交互 200 FPS 目标 / ≥ 80 FPS 无死角架构（覆盖所有 6 项根因）
1. **Rust 并行纹理预解码 + 小图/活字 GPU 图集（`StaticAtlas`）+ 原地 `resize`（`pyreact-headless-mcui`）**：
   - 新增 `mcui_prewarm_textures`（基于 `rayon` 并行预解码资源包全部皮肤/图标/活字/素材 PNG，消灭运行期 `17–35 ms` 磁盘解码毛刺）；
   - 在 `display_list_export.rs` 新增货架打包 RGBA8 `StaticAtlas`（`tex_id = 2`，1px 夹紧复制边界，自动扩容 `1024 → 2048 → 4096`，与 CPU 软光栅 0 像素误差），自动合批所有非重复小纹理（`<= 128×128`，涵盖 100% 活字单字 PNG 与皮肤图标），将 WebGL2 DrawCalls 从 **`226 → < 20`**；
   - 新增原地 `mcui_resize`（窗口缩放保留纹理库、字库与图集，不重建会话）与 Python 2.7 `mock_modsdk` 控件属性幂等缓存（跳过无变化的冗余 `ctypes` FFI 写入）。
2. **`oreui/` 交互零重排化 + 冻结隐藏子树布局跳过（零修改 `PyreactMC` 源码）**：
   - `OreSwitch` 改为**单一常驻滑块节点**（`sw_thumb`），切换起止零卸载/重建、零 `layout_tree()`（`221 ms × 2 → < 1.0 ms`）；
   - `_EditWorldSocialHost` 好友抽屉「人员 / 队伍」双 Tab 改为 `keepMounted` 显隐切换且剥离 `drawer_open` 结构性变更（`107 / 56 ms → < 1.5 ms`）；
   - `OreSearchBar` / `OreTextField` 聚焦边框与清空按钮直接原生 `SetSprite`/`SetVisible` 驱动（`76 ms → < 1.0 ms`）；
   - `OreSnackbarHost` 改为常驻零重排外壳（`74–128 ms → < 1.5 ms`）；
   - `OrePageCache` + `oreui.core.pyreact_bridge` 引入**隐藏页冻结子树布局缓存（`_oreFrozenHidden`）**：首次布局后冻结非激活页原生帧，后续弹窗/下拉/Gamma/分段/展开包触发 `layout_tree()` 时自动跳过所有未变化的隐藏页（从 `2,458 → ~300` 节点），同时保持视口变化或状态变更时自动失效重算，100% 兼容网易 3.11。
3. **Live Viewer 协议升级：WS 内联纹理推送 + 原地缩放 + 空闲分片预热 + 真实 `dt` 推进（`tools/headless_live_viewer.py`）**：
   - 每个 WebSocket 连接维护 `sent_tex_gens`，本帧新增或更新的纹理（含 `GlyphAtlas`/`StaticAtlas`/大图）**直接内联打包进同一条 WS 二进制帧**（客户端先 `texImage2D` 再 `renderMudl`），彻底实现 **0 交互期 HTTP `/api/tex/` 请求、0 锁竞争、0 闪屏漏绘、0 冗余重绘**；
   - `res=auto` 缩放改走原地 `resize`；切 Board 采用首屏即渲染 + 空闲帧逐页分片预热；`move` 与 `tick` 统一按真实流逝 `dt` 推进。

### 10.2 B 线：全面封闭流水线剩余 8 处缺口（G1–G8）
1. **G1 — Ch5 v3 全交互 + 真实 Chromium WebGL2 端到端门禁（`tools/verify_viewer_stress.py`）**：
   - 必测全部曾卡顿操作：Settings `OreSwitch` 点击+动画终帧、好友抽屉开合全帧 + Tab 1↔2 + 搜索聚焦/输入 + 好友选项弹窗、EditWorld 删除弹窗 + 模拟距离下拉 + 游戏模式切换 + 资源包展开/折叠 + Snackbar + Gamma 校准 + 窗口原地缩放；
   - 启动真实 Playwright Chromium WebGL2 端到端检验：断言稳态 `<= 5.0 ms`（`>= 200 FPS`）、全交互最坏单帧 `<= 12.5 ms`（`>= 80 FPS`）、交互期 `/api/tex/` HTTP 请求 `== 0`、`lastFrameDraws <= 40`、`rAF` 无掉帧尖刺。
2. **G2 — Ch3B 接通全部 12 / 12 全屏反副作用掩码 & 完整稳态收敛（`tools/verify_trajectory_v2.py`）**：
   - 补齐剩余 7 组已提取掩码（`OreSwitch_250ms_off`、`OreDrawer_275ms_close`、`OreSubpageSlide_400ms_Gamma_Forward/Back`、`ResourcePackRow_Expand/Collapse`、`OreSnackbar_Enter_Exit`），实现 **`12 / 12` 掩码 100% 校验** 与全场景稳态收敛 `0` 差异像素。
3. **G3 — Ch3B 186 张官方中间帧 ROI 逐像素比对（`tools/verify_trajectory_v2.py`）**：
   - 将 `official_186_pngs` 从“文件解码完整性检查”升级为**真实动画中间帧无字 ROI 逐像素比对**，防错贴图/错混色/错阴影逃过标量曲线检测。
4. **G4 — Ch4 Hover / Pressed 全控件扩展 + 连通域严格门禁 + 4x/Touch 覆盖 + 文字变色校验**：
   - 在 `tools/extract_hover_and_anim_masks.py` 补齐 `OreCheckbox`、`OreRadio`、`OreSegmentedControl`、`OreTextField` 聚焦、`OreSearchBar` 清空、`OreScrollView` 拖拽条、`HardcoreSwitch`、`CloseButton(light=True/False)`、`btn_realms` 及 `4x` / `Touch pressed` 真值；
   - `tools/verify_control_fsm.py` 将 Hover/Pressed 像素判定升级为 Ch1 级 8-连通域门禁并验证 Hover/Pressed 文案颜色变化。
5. **G5 — Ch1 分辨率自适应最小连通面积 & 严格色差审计（`tools/verify_closed_loop.py`）**：
   - 将 Ch1 `min_component_area` 升级为缩放自适应 `scale * scale`（`2x: >=4px`, `3x: >=9px`, `4x: >=16px`，统一等价于 `1×1` 逻辑像素灵敏度），确保 `1×1` 逻辑像素边角瑕疵在 `2x/3x` 即被拦截；审计色差阈值 `thr`。
6. **G6 — Ch2 收紧文字几何容差 + 动态文字断言（`tools/verify_closed_loop.py` + `tools/verify_control_fsm.py`）**：
   - 核查全 61 状态实测文字偏移分布，将 Ch2 位置容差从 `|dx|<=3.0, |dy|<=2.5` 收紧至 `<= 1.5` 逻辑像素（目标 `<= 1.0`），并新增输入态/滑块变数/滚动裁切的动态文字几何断言。
7. **G7 — 扩充交叉组合 / 多缩放 / Touch 状态图谱与 Ch3A 多模态因果（`extract_checkpoint_a_oracle.py` + `verify_closed_loop.py`）**：
   - 新增高价值交叉组合状态（高级页+好友抽屉、资源包+好友抽屉、设置滚动到底部、3x/4x 设置与编辑世界、扩充 Touch 页面），并为 Ch3A 增加全部弹窗/抽屉/下拉的 `Esc` 关闭因果与全部可滚动页面的滚轮因果探测。
8. **G8 — WebGL2 ↔ CPU 软光栅逐像素等价 + 官方音效真值门禁 + 网易 3.11 自动回归脚本**：
   - **G8a**：真实 Chromium WebGL2 `<canvas>` 读回 PNG 与 Rust CPU 软光栅 PNG 在关键 Checkpoint A 状态做逐像素零差比对（`max_delta <= 1, 0` 连通块）；
   - **G8b**：新增 `tools/extract_audio_manifest.py` → `docs/audio_manifest.json` 抽取官方全控件音效真值并在 Ch4 全量校验（ID/音量/触发沿/防重复/禁用静音）；
   - **G8c**：新增 `tools/verify_netease311_parity.py`，通过 `keep_mcdk_daemon.py` 纯后台无焦点驱动网易 3.11 实机，自动化校验关键页面节点树/单高光/WGC 截图与 `0 [UI][error]` 日志并确保 `remaining_mc_procs=0`。

### 10.3 验收标准
- 全量 6 通道闭环门禁（含 G1–G8 全部新增项）`100% PASS`；
- Live Viewer 真实浏览器 WebGL2 + WebSocket 实测全操作 **`worst <= 12.5 ms`（`>= 80 FPS`）**、**`steady <= 5.0 ms`（`>= 200 FPS`）**、**交互期 `0` HTTP 拉图**、**`DrawCalls <= 40`**；
- `verify_netease311_parity.py` 纯后台实机自动回归 `PASS`（`fg_pid_not_game=true, remaining_mc_procs=0`）；
- 重启最新 `http://127.0.0.1:8765/` 实时预览，并在两仓库按类别创建干净本地提交（绝不 `git push`）。

---

## 11. 阶段十一：6 原语双端对齐、通用几何/热区/轨迹闭环与全边流畅度（已定案并执行）

> **触发复盘**：阶段十后由用户在真机（网易 3.11 交互窗口 `442×267` 等）与无头预览器上手实测，集中暴露 6 个具体问题：
> 1. **P1（跨 Board 切页 1.27–2.25 s 卡顿）**：`headless_live_viewer.py` 开启全量 `eager_preload` 并在顶层套 `OreScreenTransition`，导致切换至 `settings_ingame`（19 页）或 `edit_world_packs` 时首帧同步建树+双树并存卸载耗时高达 `1267–2252 ms`；
> 2. **P2（真机滑块裂脑，点击中间刻度无反应）**：`libminecraftpe.so 0x6f44da4` 在 `mouse_down` 只置 `mDragging=1` 不发事件、直到 `mouse_up` 才发 `finished=True`，而 Rust `widgets.rs` 在 `pointer_down` 误发了 `finished=False` 掩盖了 `_slider.py` 提前污染 `_ore_raw_val` 导致的 `PyreactMC` 受控回滚裂脑（实机探针实锤 `vis_norm` 与 `native_slider_val` 永久错位）；
> 3. **P3（滑块/阶梯滑块连续按住慢拖怪异）**：未按官方 Bedrock 1.26.71 JS (`Cme`) 实现“拖动期连续 `0ms linear` 跟随鼠标 X、松手才 `300ms` 弹簧吸刻度”，且 `_slider.py` 误把慢拖第一格判为 `track_click` 触发过冲弹簧，叠加原生 `1px` 纵向手抖脱手；
> 4. **P4（真机控件首次 Hover 轻微闪烁）**：`libminecraftpe.so` `SpriteComponent::render 0x6f489d0` 对未加载进 `TextureGroup` 的 `/hover` 贴图在异步加载期间直接 `return`（画空 1–2 帧），而 Rust 同步解码抹平了该行为；
> 5. **P5（窄窗下「图形模式 → 绚丽视觉 (Vibrant Visuals)」文字左右溢出）**：`settings_screen.py` 未复用官方 `que + IK` 响应式降级规则，且 `OreSegmentedControl` 强制单行无换行无裁切；
> 6. **P6（Step Slider 左右两端 8px 视觉轨道红框死区）**：`OreSlider` 外层 `paddingHorizontal=8` 导致热区仅 `[8, W-8]`，而视觉轨道 `100% + 16px` 覆盖 `[0, W]`，两端各出现 8px 死区。

### 11.1 工程治理（一次性根治 P1–P6）
1. **Rust 无头底座 6 原语逆向核对与审计能力（`pyreact-headless-mcui`）**：
   - 核对 `Panel / Image / Button / Slider / TextEdit / ScrollView` 对照 `spec_02~04`：修正 `SliderComponent` `mouse_down`（仅置 `dragging=true`，不提前发 `SliderChanged`）与 `mouse_up`（按 `hovered || drag_locked` 结算），确认 `GestureComponent` 按住拖动期间无论指针是否在控件内均发射精确 `TouchPosX/Y` 的 `button_touch_move`；
   - 新增可开关的 `cold_texture_audit` 模式（模拟 `0x6f489d0` 未预热贴图首帧画空并记录 `cold_misses`）以及 `hit_test(x, y)` / `get_rendered_rects()` 引擎查询 FFI。
2. **OreUI 滑块按官方 `Cme` 重构 + 全宽热区 + 零裂脑（`oreui/core/_slider.py`, `oreui/components/inputs.py`, `tools/build_skin.py` → `OreUI.json`）**：
   - 滑块交互热区覆盖完整视觉宽度 `[0, W]`（消除左右 8px 红框死区），内部按 `[8, W-8]` 映射比例并 `clamp(0, 1)`；
   - 通过原生 `TouchDown/TouchMove/TouchUp/TouchCancel`（`SetHandleButtonMoveEvent(True)`）实时捕获连续指针 X：拖动期 PC `0ms linear` 连续跟手（不卡格、不反跳、上下手抖不脱手），松手瞬间阶梯滑块以 `300ms` 弹簧吸附到最近刻度；原子同步 `vis_norm` 与底层原生 `Slider` 状态（兼顾 `simulate.py`），彻底杜绝裂脑。
3. **通用交互皮肤首帧预热（`oreui/core/_preloader.py`）**：
   - 挂载轻量 `OreSkinPreloader`（2 帧后自动隐藏，稳态 0 DrawCall、0 像素差），提前将 `skins_manifest.py` 活跃交互态贴图送入网易 C++ `TextureGroup` 缓存，根除真机首次 Hover 闪烁。
4. **通用响应式选项组件与自动换行（`oreui/components/selection.py`, `settings_screen.py`, `worlds_edit.py`）**：
   - 统一抽出 `OreResponsiveChoice` 严格实现官方 `que + IK` 降级规则；`OreSegmentedControl` 支持 `wrapToggleText=True` 多行居中换行自适应高度及安全边界裁切。
5. **空闲时间分片预热与瞬切 Board（`oreui/core/_page_cache.py`, `tools/headless_live_viewer.py`）**：
   - 将 `eager_preload` 升级为 `incremental_preload`：切页首帧只建当前可见 1 页（取消顶层双巨树并存过渡），空闲帧每帧后台预热 1 个隐藏子页，将跨 Board 切换首帧从 `1.27–2.25 s` 压至 **`<= 80 ms`**，页内热切继续保持 **`<= 5 ms`（200+ FPS）**。

### 11.2 固化进自动验证机的 6 条通用闭环算法（A1–A6）
1. **A1 — 6 原语事件流同构对账（`tools/verify_primitive_parity.py`）**：用 1 张含 6 个原生原语的对账板向 Rust 无头与网易 3.11 纯后台真机喂入同一原子操作序列，断言事件顺序、参数与最终原生状态 100% 一致；
2. **A2 — 全树“表里一致”扫描 + 冷贴图集合模拟（`verify_control_fsm.py`）**：每步操作静置后遍历全树受控原生控件断言 `视觉状态 == 原生状态`（0 裂脑）；开启 Rust `cold_texture_audit` 扫描全交互首次触发断言 `cold_miss_textures == 0`；
3. **A3 — 连续带抖动轨迹对比 + 单调性检验（`verify_control_fsm.py`）**：FSM 补齐通用 `Drag` 动作家族（Button 拖出取消/拖回、Slider/StepSlider 带 `±2px` 纵向手抖连续慢拖与松手收敛、ScrollView 拖块与 5px 吞点击、DragAndDrop 排序），并与官方 HTML 连续轨迹对比；
4. **A4 — 无截图“矩形几何冲突检测”（`verify_closed_loop.py` `Ch2B`）**：在多视口网格（`320×240`、`442×267`、`480×270`、`640×360`、`960×540` × `2x/3x/4x`）遍历有向图全量页面（含 `settings_ingame` 19 页），纯扫布局树断言：文字不出父框、兄弟不重叠、浮层不出屏；
5. **A5 — “所见即所点”热区等价检验（`verify_control_fsm.py` `Ch4B`）**：从引擎实际绘制矩形取每个可见交互控件的绘制边界，校验边界内缩 `1px` 采样点必命中自身、外扩 `2px` 空白绝不误命中（彻底杜绝边缘死区与幽灵热区）；
6. **A6 — 有向图全边耗时门禁（`verify_viewer_stress.py` Ch5 v4）**：纳入顶部下拉框全部跨 Board 切换边，硬门槛：高频交互 `<= 5.0 ms`（`>= 200 FPS`）、页内切换 `<= 12.5 ms`（`>= 80 FPS`）、跨顶层 Board 首帧 `<= 80 ms`。

### 11.3 验收标准
- 全量闭环（`Ch1 / Ch2 / Ch2B / Ch3A / Ch3B / Ch4 / Ch4B / Ch5 v4` + `verify_primitive_parity` + `verify_netease311_parity` + `cargo test` + `pytest` + `minecraft_py review`）`100% PASS`，真机退出后 `remaining_mc_procs=0`；
- 双仓库按类别创建干净本地提交（绝不 `git push`），重启 `http://127.0.0.1:8765/` 实时预览服务。

---

## 12. 阶段十二：Windows 3.11 严格底座对齐、3 项实机交互缺陷根治与 4 条验证方法论封闭铁律（已定案并执行）

> **触发复盘**：阶段十一后在网易 3.11 Windows 实机上手验证暴露出 3 项真机专属交互缺陷，以及验证方法论的 4 处非封闭盲区：
> 1. **实机缺陷 1（PC & 触屏滑块无法连续拖动）**：
>    - 逆向 `nemc-Minecraft.Windows.unpacked.exe`（`0x1471d0680` / `0x1471d2370` / `0x147549250` / `0x1475499b0`）并反射真机 `mod.client.ui.*` 证实：
>      - `ButtonUIControl` 根本不存在 `SetHandleButtonMoveEvent` 方法；
>      - `UIControlFactory` 仅当 JSON 显式声明 `"is_handle_button_move_event": true` 时才给 `button` 挂载 `GestureComponent`；
>      - Windows 3.11 `GestureComponent::receive` Case 7 叠加 `enable_multi_touch == 1` 与 `checkMultiTouch(..., 0)`（`currentTouchId == -1` 拒绝 PC 鼠标），导致 `TouchMove (4)` 在 **PC 鼠标模式下永远被 C++ 双重阻断**，仅在触屏模式下生效。
>    - 实机纯后台探针同时证实官方 `ActorMotionComponentClient.GetMousePosition()`（`gui.get_mouse_position` `0x14b5bc8f0`）在 PC 模式下按住拖动时实时返回精确 **UI 逻辑坐标 `(ui_x, ui_y)`**（与 `TouchPosX/Y` 同坐标系，非 PC 返回 `None`）。
> 2. **实机缺陷 2（普通按钮按住拖出后底板弹起、文字仍卡在下沉态）**：
>    - 普通 `pressable` 模板未声明 `"is_handle_button_move_event": true` 故无 `GestureComponent`，拖出时绝不触发 `TouchMoveOut (6)`；
>    - 同时 Windows 3.11 `ButtonComponent::receive`（`0x147989fc0`）在 `Event 6 (Hover)` 移出时清空 `mPressed = 0` 使皮肤弹回 `/default`，而**移回时只设 `mHovered = 1`、绝不恢复 `mPressed = 1`**（皮肤保持抬起的 `/hover`，触屏保持 `/default`）。此前 Rust 与 `_button.py` 均误将拖回恢复成下沉态。
> 3. **实机缺陷 3（设置页关闭动画后关窗重开，“启用界面动画”开关回弹为开启但全局动画仍关闭）**：
>    - `_SettingsStore.__init__` 每次挂载仅深拷贝静态 fixture 默认值 `True`，未从全局运行时状态 `are_animations_enabled()` / `get_notification_duration_ms()` 反向水合，导致重载页面后控件 UI 与全局状态裂脑。

### 12.1 底座收口与 3 项 OreUI 根治方案
1. **严格对齐 Windows 3.11 的 Rust 无头引擎与 `mock_modsdk`（`pyreact-headless-mcui`）**：
   - 固化 [spec_02_win311_delta.md](../../pyreact-headless-mcui/docs/spec_02_win311_delta.md) 与真机 14 类公开 API 白名单单测（含 `ActorMotionComponent`），彻底删除所有杜撰方法（如 `SetHandleButtonMoveEvent` / `GetAlpha` / `SetClipChildren` 等）；
   - 按 `0x1471d0680` / `0x147549250` / `0x147989fc0` 严格对齐条件 `GestureComponent`、PC 阻断 `TouchMove (4)`、拖出清 `mPressed` 且拖回不恢复、以及 `AddTouchEventParams` / `AddHoverEventParams` / `mIsPC` / `INPUT_MODE` 门控；
   - 实现官方 `ActorMotionComponent.GetMousePosition()`（UI 逻辑坐标，非 PC 返回 `None`）、`clientApi.GetLocalPlayerId()` 与 `clientApi.GetTouchPos()`。
2. **滑块双端全功能拖动（`oreui/core/_slider.py` + `tools/build_skin.py` → `OreUI.json`）**：
   - `slider_sensor@PyreactBase.button` 正式保留 `"is_handle_button_move_event": true` 驱动触屏原生 `TouchMove (4)`，删除不存在的 `SetHandleButtonMoveEvent` 调用；
   - PC 鼠标拖动期通过 `screen.pyreact_register_animation_frame` 轮询官方 `ActorMotionComponent.GetMousePosition()`（缓存组件于 `screen` 实例）馈入与触屏共用的 `_apply_slider_drag_move`，并在松手帧补采终值，保持 0ms 线性跟手、连续拖动不卡格、松手 300ms 弹簧吸刻度、0 纵向抖动脱手与 0 倒退。
3. **按钮皮肤与文字严格同步不变量（`oreui/core/_button.py` + `tools/build_skin.py` → `OreUI.json`）**：
   - `pressable@PyreactBase.button` 声明 `"is_handle_button_move_event": true`（保障触屏拖出即时触发 `TouchMoveOut (6)`），同时 `pressOffset != 0` 的按钮始终绑定 `AddHoverEventParams` + `HoverIn/HoverOut`（保障 PC 拖出即时弹起）；
   - 拆分 `rec["sunk"]` 与 `rec["inside"]`：拖出清 `inside=False, sunk=False` 并归零 `/content` 偏移；拖回**仅恢复 `inside=True`**（保证松手仍触发 `onClick`），**绝不再下沉 `/content`**，在所有中间态严格维持 `text_sunk ⇔ native_skin == /pressed`。
4. **设置页全局状态水合（`oreui/templates/settings_screen.py` + `oreui/core/_notifications.py`）**：
   - `_SettingsStore.__init__` 挂载时从 `are_animations_enabled()` 与 `get_notification_duration_preset()` 水合 `acc-screen-anim`、`vid-screen-anim`、`acc-notif-duration`，根除关窗重开后的状态裂脑。

### 12.2 固化进验证流水线的 4 条方法论封闭铁律（R1–R4）
1. **R1（零杜撰 API + 引擎树只读观测铁律）**：
   - `mock_modsdk` 公开属性集合严格受限于真机反射白名单单测；验证脚本（`verify_control_fsm.py` / `verify_trajectory_v2.py`）严禁调用不存在于真机的 `ctrl.GetAlpha()` 等方法，内部状态观测统一经由无副作用引擎快照 `hl.node_by_path(path).get("alpha")` 读取。
2. **R2（A1 实机对账禁用 Python 回调旁路，统一走真实纯后台 Win32 C++ 输入管线）**：
   - `tools/verify_primitive_parity.py` 彻底移除对网易 3.11 手工调 `host._pp_btn_*` / `host._ore_slider_*` 的旁路代码；统一采用零抢焦点纯后台 Win32 `PostMessageW(hwnd, WM_MOUSEMOVE / WM_LBUTTONDOWN / WM_LBUTTONUP)`（按 `GetClientRect / GetScreenSize` 精确映射逻辑坐标），每步断言 `fg_pid_not_game == True`，驱动真实 Windows 3.11 C++ 完整输入管线与 Rust 无头逐项对账（含按钮皮肤与文字同步状态）。
3. **R3（5 态边沿转换矩阵 + 终点到达断言 + 皮肤/文字通用不变量）**：
   - `assert_visual_native_parity` #4 升级为强制校验每个可见按钮 `content_y == top_inset + (press_offset if visible_skin == "pressed" else 0.0)`；
   - `_fsm_buttons` 在 12 种按钮角色的 PC & Touch 流程中，于**按住拖出中间帧**与**按住拖回中间帧**直接调用 `assert_visual_native_parity`；
   - `_fsm_sliders` 场景 C（PC 拖动）新增终点到达断言（`abs(post_drag[-1] - 0.35) <= 0.02`）与中段位移断言，杜绝 `|0.85 - 0.85| == 0` 的空真通过。
4. **R4（页面卸载/重挂全局状态一致性门禁）**：
   - 在 `tools/verify_control_fsm.py` 新增 `_fsm_remount_global_coherence`：挂载 `SettingsTemplate` → 关闭 `acc-screen-anim` 并修改 `acc-notif-duration` → 彻底卸载页面 → 重新挂载 `SettingsTemplate` → 断言开关视觉状态、`are_animations_enabled() == False`、零帧动画生效与通知时长预设均严格一致，随后恢复开启并二次重挂验真。

### 12.3 验收标准
- `pyreact-headless-mcui`：`cargo test --workspace` + Py2.7 `unittest`（含白名单与实 DLL `GetMousePosition`）`100% PASS`；
- `pyreact-ore-ui`：`verify_control_fsm.py`、`verify_trajectory_v2.py`、`verify_interactive_visual.py`、`verify_headless_oreui.py`、`pytest`、`minecraft_py review`，以及纯后台真实 Win32 `PostMessageW` 的 `verify_primitive_parity.py`（`fg_pid_not_game=true, remaining_mc_procs=0`）`100% PASS`；
- 双仓库按类别创建干净本地提交（绝不 `git push`）。

---

## 13. 阶段十三：弹窗 Hover 穿透根治、Slider 分区 Hover、会话淡入解耦、三层解耦 Ore 输入框与 M1–M4 方法论封闭（已定案并执行）

> **触发复盘**：阶段十二后在网易 3.11 Windows 真机与无头实时预览器实测暴露出 4 项问题及对应的 4 处方法论非封闭盲区：
> 1. **R1（设置页已访问淡入在真机里会“忘掉”并重播，无头正常）**：
>    - `settings_screen.py` `OrePageCache(maxCached=8)` 在 `headless_live_viewer.py` 开启 `incremental_preload=True` 时自动扩容到 `19`，而真机默认为 `False`（容量 `8`）；访问第 9 个 Tab 触发 LRU 驱逐并销毁 `OreScrollContainer` 内 `use_first_mount_fade_in` 的局部 `use_ref`，回访时重新挂载导致重播 500ms 淡入。
> 2. **R2（Slider / StepSlider 悬浮在轨道非滑块处也会触发 Hover，双端均有）**：
>    - 官方 Bedrock 1.26.71 `Cme` 中轨道与绿色填充仅绑 `onClick: trackClick` 且无 hover 样式，仅 `16×16` Thumb 绑定 `onMouseEnter`/`onMouseLeave` 并在 `isDragging || isThumbHovered` 时切换 Thumb 皮肤；我方 `_slider.py` 将 `_ore_slider_hover_in` 绑在全宽 `ore_drag_sensor` 上导致轨道任意处误亮 Hover。
> 3. **R3（弹窗按钮与遮罩发生 Hover 穿透——仅真机复现，Rust 无头正常）**：
>    - `libminecraftpe.so` 单指令级反汇编证实：`ScreenView::handlePointerLocation` (`0x74aba6c`) 顺序遍历 `ScreenView+104` 全量输入控件从不 `break`，而 `InputComponent::handlePointerLocation` (`0x6fd7b20`) 在 `hover_enabled == 0` 分支直接执行 `v16 = 0`，**不查可见性/坐标直接把上层传下的 `v28` (`hover_consumed`) 从 1 清零回 0**！
>    - `build_skin.py` (`OreUI.json`) 给继承 `layer: 4` 的 `slider_box@common.slider_box` 写了 `"hover_enabled": false`，使其 `mZOrder` 夹在弹窗（`~1308`）与底层控件（`~10–13`）之间，每次鼠标移动均把弹窗消费标志清零导致底层下拉框和左侧导航穿透 Hover；Rust `widgets.rs` 的 `continue`/`break` 过度理想化循环掩盖了该真机缺陷。
> 4. **R4（输入框 `OreTextField` / `OreSearchBar` / `OreTextArea` 目前仅能静态显示）**：
>    - `build_skin.py` 为防离屏模板自动抢焦写死了 `"focus_enabled": False`，彻底阻断真机点击聚焦与输入；同时旧 `OreUI.field_text` 在 `#text_edit_selected` 时会切回原版丑字体+原版白光标，且反汇编 `0x6f4c9f0` / `0x8afbf5c` / `0x6f4d550` 证实原生光标硬编码在 `Font` 网格里改不了样式、ModSDK 缺失 `getCaretPosition`/`setCaretPosition`，原生框放原位时点中间会暗中 `setCaretPosition` 造成与自绘绿光标脱节。

### 13.1 4 项工程根治方案（R1–R4）
1. **R1（设置页已访问淡入解耦 + 配置统一）**：
   - 在 `_SettingsStore` 维护会话级 `visited_tabs` 集合（首次激活某 Tab 后即记录，供 `OreScrollContainer` 控制 `fadeOnMount`），与 `OrePageCache` LRU 驱逐彻底解耦；即使被驱逐重挂，已访问 Tab 绝不再重播首次淡入；
   - 统一无头测试与真机的默认 `OrePageCache` 配置（不再在预览器/测试脚本中静默改变语义上限；如需测试大缓存与驱逐边界均显式传入）。
2. **R2（Slider 仅 Thumb 响应 Hover）**：
   - 全宽 `ore_drag_sensor`（`layer: 8`）只负责轨道点击与拖拽，移除其 Hover 视觉绑定；
   - 新增随滑块位置 `(tx, 0)` 同步移动的 `16×16` 透明 `ore_thumb_hover_sensor`（`layer: 9`，或与点击拖拽无缝协同），严格实现官方 `Cme`：仅指针位于 `16×16` Thumb 内或拖拽中才切 `thumb_hover`，轨道非 Thumb 区不触发 Hover，Track 与 Fill 永不变色。
3. **R3（弹窗 Hover 穿透根治 + Rust C++ 同构）**：
   - **OreUI 侧**：从 `build_skin.py` 的 `slider_box` 移除 `"hover_enabled": False`（保留 `"consume_hover_events": False` 并设 `"layer": 0`），全量审计 `OreUI.json` 确保**零残留**输入控件 `"hover_enabled": false` 声明；为弹窗/抽屉覆层评估补齐原版 `modal: true` 纵深防御。
   - **Rust 无头侧**：`crates/mcui-core/src/widgets.rs` 的 Mouse Hover 分发循环改写为与 `libminecraftpe.so` (`0x74aba6c` + `0x6fd7b20`) 逐条等价——顺序遍历所有输入控件不提前 `break`，遇到 `hover_enabled == false` 同样将 `consumed` 清零，使 Rust 在今后能 100% 提前暴露此类穿透。
4. **R4（三层解耦 Ore 输入框全栈实现：`OreTextField` / `OreSearchBar` / `OreTextArea`）**：
   - **输入捕获层（屏外原生 `text_edit_box` + 守卫池）**：
     - 原生接收器放置屏外 `(-10000, -10000, 1, 1)`、`layer: 0`、`focus_enabled: true`、`hover_enabled: true`（模板 `/root/ore_*_input_tmpl` 保持 `visible: false` 防开屏自动抢焦），聚焦/失焦由 `ScreenNode.SetSelectControl(path, True/False)` 控制；
     - 聚焦时预填 64 字符守卫池（优先 `U+FDD0..U+FDEF` 或 `\u200b` 经 Phase 0 真机实测确认，移动端按需回退单空格），打字过程中不回写 `SetEditText`（仅空闲且余量 `< 8` 时回充）；
     - `BF_EditChanged` + 帧轮询对前后串做最长公共前缀 diff 提取 `(deleted, inserted)`：普通输入、中文 IME 上屏、退格连发、粘贴、多行 `\n` 全走 Post-IME；监听 `BF_EditFinished` 同步失焦（零僵尸光标）。
   - **编辑状态层（`oreui/core/_editor.py`，共享活字精确字宽）**：
     - 框面透明按钮接管点击、鼠标拖选与双击选词，直接按 `NativeOreFieldText` 活字字宽表做字符缝命中测试 → 点击文字中间落光标、插入、删除、拖蓝选区与细绿光标 100% 重合；
     - 仅导航与编辑快捷键（`←/→/↑/↓/Home/End/Delete/Ctrl+A/C/X/Z/Y`）走 `OnKeyPressInGame`（失焦/点击自动清空修饰键防 `Alt+Tab` 卡 `Ctrl`）；点击外部按钮（如 `<`）一次直接失焦并触发目标按钮；
     - 完整支持单行水平跟随滚动、多行 `OreTextArea` 自动折行与可视行裁剪、撤销/重做、`maxLength` 拒绝音效 `ui.reject` + 水平抖动、`OreSearchBar` 搜索图标与清空按钮 `×`。
   - **渲染与 Rust 无头同构层**：
     - 活字全程常驻（点击前后字体 100% 不变，空值时以 `#b1b2b5` 渲染占位符）+ 自绘 `1px` `#6cc349` 闪烁细绿光标（520ms 闪烁，键入/移动即时常亮重置）+ 聚焦外扩 `1px` 亮框（`baseTextField_focused`）+ 蓝底选区高亮；
     - `pyreact-headless-mcui` 补齐 `ScreenNode.SetSelectControl`、`OnKeyPressInGame` 派发与 `GameComp.GetClipboardContent/SetClipboardContent` 桥接，`headless_live_viewer.py` 前端补通键盘与剪贴板事件透传。

### 13.2 固化进自动验证机的 4 条方法论封闭升级（M1–M4）
1. **M1（缓存越界长环 + 零配置分叉）**：
   - 有向图回归对所有含缓存容器的路由新增长度 `K = maxCached + 2` 的驱逐回环（访问 `10` 页后回到首 Tab），断言驱逐重挂后首次淡入不再重播；双端测试共享统一缓存默认配置。
2. **M2（复合控件子区域分区对拍 · Sub-Region Partition Oracle）**：
   - 按官方 HTML DOM 将复合控件划分为正例响应区（如 Slider Thumb）与被动/非响应区（如非 Thumb 轨道），双引擎与官方 Chromium 逐区比对 Hover/Click 布尔响应与局部像素变化。
3. **M3（输入框真机真实输入闭环 · 废除 `SetEditText` 旁路）**：
   - A1 真机 Win32 `PostMessageW` 对拍纳入 `OreTextField` / `OreSearchBar` / `OreTextArea`：真实发送点击聚焦 + 点击文字中间 + 键盘键入 + `Backspace` + `←/→` + 点外部 `<` 失焦，断言中间插入文本结果、字体零变化像素、细绿 `#6cc349` 光标与聚焦亮框。
4. **M4（跨层叠遮挡 + 多控件共存全局不变量 + 静态门禁）**：
   - 在 Modal / Drawer / Dropdown 覆盖且同屏共存 Slider / ScrollView / Input / Button 的真实页面及 A1 组合板上扫掠遮罩与弹窗按钮网格，双引擎强制断言：**底层控件 Hover 数恒为 `0`，全局同时 Hover 控件数 `<= 1`**；
   - 新增静态门禁扫描 `OreUI.json`，禁止任何输入树控件声明 `"hover_enabled": false`。

### 13.3 验收标准
- `pyreact-headless-mcui`：`cargo test --workspace` + Py2.7 `unittest`（含 C++ `0x6fd7b20` 穿透复现单测、`SetSelectControl`、`OnKeyPressInGame`、剪贴板 API）`100% PASS`；
- `pyreact-ore-ui`：全量闭环（`Ch1 / Ch2 / Ch2B / Ch3A / Ch3B / Ch4 / Ch4B / Ch5 v4` + M1–M4 新增门禁 + `verify_primitive_parity.py` 纯后台 Win32 真机对拍 + `pytest` + `minecraft_py review`）`100% PASS`，帧率地板维持 `>= 80 FPS`（稳态 `>= 200 FPS`），真机退出后 `remaining_mc_procs=0`；
- 双仓库按类别创建干净本地提交（绝不 `git push`），热重载真机与 `http://127.0.0.1:8765/` 实时预览供复测。

---

## 14. 阶段十四：验证方法论泛化闭环与 Switch 整行 Hover 修复（已定案并执行）

> **触发复盘**：审计全部验证工具后确认，除主骨架（Ch1 无字逐像素、Ch2 文字几何、Ch2B 多视口几何、反副作用补集掩码、A1 6 原语对拍）已泛化外，多处近期门禁仍停留在“针对单次 Bug 的定点抽检”：
> 1. **M2 仅覆盖 Slider 且仅测单向被动不亮**，漏掉了相反方向的真实缺陷——官方 Bedrock 1.26.71 (`PO + kg + SO`) 将整行挂在 `Qd` 上，悬浮/按压开关所在整行任意位置（含左侧文字与空白区）都会点亮右侧 `30×16` 开关滑块；我方 `OreOptionPanel + OreSwitch`、`OreToggleRow` 与带标题 `HardcoreSwitch` 未将整行 Hover/Press 转发至开关，导致仅悬停滑块本体才高亮；
> 2. **M1 / M4 / R4 / Ch3A / Ch5 均为单案例或固定剧本**：M1 只测 `Settings` 的 1 个 Tab 淡入、M4 只测 1 张合成板 + 1 个真实弹窗、R4 只测 2 个写死设置项、Ch3A 只判 `after != before` 且静默跳过部分 `hit is None`、Ch5 写死 4 条跨 Board 边；
> 3. **官方 CSS `:hover`/`.hovered`/`transition`/`@keyframes` 缺少源码级自动覆盖守卫**，且 `Ch2B` / `Ch4 (fsm_10~15)` 仅在 PC 模式下运行，未覆盖 `touch` 与 `compact_4x`；
> 4. **“官方 ↔ 无头 ↔ 真机”缺最后一条渲染闭环腿**：`verify_netease311_parity.py` 尚未做真机 WGC 截图与同参数 Rust 无头渲染图的直接无字像素对拍。

### 14.1 工程修复与 4 块高 ROI 方法论泛化（S1–S5）
1. **S1（Switch / HardcoreSwitch / OreToggleRow 整行 Hover & Press 联动）**：
   - 改造 `oreui/components/containers.py`（`OreOptionPanel`）、`oreui/components/inputs.py`（`OreToggleRow`）、`oreui/components/selection.py`（`OreSwitch` / `HardcoreSwitch`）及 `oreui/components/ddui.py` 开关行：通过零重排轻量 `rowHoverBridge` 将整行 `row_bg_btn` 的 `HoverIn/HoverOut/PressIn/PressOut` 同步至内部 `30×16` 开关（跨边缘无缝无闪、`HardcoreSwitch` 保持完整按压/开关音效、禁用态静默、M4 `global_hovered <= 1` 恒成立）。
2. **S2（泛化 M2 双向“交互响应场”门禁 + 官方 CSS 交互/动效静态覆盖守卫）**：
   - 新增 `tools/extract_interaction_css_manifest.py` → `docs/interaction_css_manifest.json`（支持 `--check`）：全量扫描官方 Bedrock 1.26.71 `hbui/index-*.css` 与 `index-*.js` 的 `:hover` / `.hovered` / `transition` / `@keyframes` 规则，确保 Checkpoint A 范围内 0 漏检；
   - 升级 M2 为**通用双向交互响应场对拍（Bidirectional Hover-Field Oracle）**：在真实页面自动覆盖 `OreSlider`、`OreStepSlider`、`OreSwitch` 行、`HardcoreSwitch` 行、`OreCheckbox` 行、`OreRadio` 行、`OreDropdown`、`PackRow`、`OreTextField`、`OreSearchBar`，对每个复合控件采**核心区 / 同行外围区 / 外部空白**三类探针，双向比对官方 Chromium 与 Pyreact 的像素响应区间；补齐 `pc_fsm_9` 被跳过的文字变色校验。
3. **S3（全图不变量泛化：M4 全覆层 / M1 全缓存容器 / R4 注册表重挂 / Ch3A 边后继校验）**：
   - **M4 全覆层扫掠**：自动遍历全部真实覆层状态（创造模式弹窗、重置弹窗、删除世界弹窗、社交抽屉、模拟距离下拉 Portal、Gamma 子页）扫掠遮罩与上层按钮断言底层 Hover=0、全局 Hover≤1，叠加 `OreSnackbar`/`OreToast` 反向透传断言与 `OreUI.json` 覆层属性静态检查；
   - **M1 通用 `OrePageCache` 驱逐门禁**：推广至 `SettingsTemplate(inGame=True)`、`SettingsTemplate(inGame=False)` 与 `EditWorldTemplate`，断言 `K = maxCached + 2` 驱逐回环后不重播首访淡入、已改 Store 值零回弹、无僵尸节点；
   - **R4 注册表化重挂门禁**：从全局状态注册表自动驱动“改 → 卸 → 重挂 → 一致”；
   - **Ch3A 边后继校验**：为 `controls_causal.json` 与 `verify_closed_loop.py` 补齐点击后目标状态方向/文本/覆层变更核对，收紧 `hit is None` 静默跳过口子。
4. **S4（多环境矩阵补齐 + Ch5 自动全图边枚举）**：
   - `Ch4`（`verify_control_fsm.py`）解除 `fsm_10~15` 仅限 PC 的限制，将适用门禁推广至 `touch` 与 `compact_4x`；
   - `Ch2B`（`verify_closed_loop.py`）增加 `touch_mode=True` 多视口几何冲突扫描；
   - `Ch5`（`verify_viewer_stress.py`）改为从 `headless_live_viewer.py` 的 `BOARD_SPECS` 动态枚举跨 Board 切换边，并新增高频输入框连打 burst 压测。
5. **S5（补齐“真机渲染 ↔ 无头渲染”直接像素闭环腿）**：
   - 升级 `tools/verify_netease311_parity.py`：引入进程集合隔离（`pre_mc_pids` / `own_proc_cleaned` / `leaked_mc_procs == 0`，不干扰已有用户游戏实例）；
   - 新增**真机 WGC 截图 ↔ Rust 无头截图无字像素直接对拍**（在相同窗口客户区尺寸与 `gui_scale` 下对 `settings_acc`、`settings_video`、`edit_world_gen_social_tab1`、`edit_world_delete_modal` 隐藏文字层抓取真机 WGC 帧，与同参 Rust 软光栅直接比对色差与连通域），彻底封死“官方 ↔ 无头 ↔ 真机”三端闭环。

### 14.2 验收标准
- 全量门禁（`extract_interaction_css_manifest --check`、`Ch1 / Ch2 / Ch2B(PC+Touch) / Ch3A / Ch3B / Ch4(PC+Touch+4x) / Ch5`、`verify_primitive_parity.py`、`verify_netease311_parity.py` 含真机 WGC vs Rust 像素对拍、`pytest`、`test_ore_text_editor.py`、`minecraft_py review`）`100% PASS`；
- 凡被泛化后的新自动验证机抓出的真问题均同步根治并复验通过；
- 零触碰用户运行中游戏实例，重启 `http://127.0.0.1:8765/`，按类别创建本地提交（绝不 `git push`）。

---

## 15. 阶段十五：Toast / Snackbar 官方真值对齐、双真值源零假 Oracle、Ch3B 严判据与 Mealy 副作用闭环（已完成）

> **触发复盘**：实机切换至「编辑世界 → 资源包」复测 Toast 与 Snackbar 后，对照 Bedrock 1.26.71 官方真值（`Minecraft.Windows.exe` 反汇编 `ToastMessage` / `ToastScreenController` / `ToastManager`、`vanilla/ui/toast_screen.json`、`textures/ui/greyBorder.png`、`index-a4f182116a64afbf2657.js` 与 `zh_CN.lang`）查出 4 大类实质偏差及 4 处方法论非封闭盲区：
> 1. **`OreSnackbar` 8 处偏差**：缺失右侧 `2×10px` 投影（`right_shadow`）、阴影透明度硬编码 `1.0`（官方 `0.45`）、时长对称 `250/250ms`（官方 `200/150ms`）、缓动 `EASE_OUT/EASE_IN_OUT`（官方 `linear`）、静止距底 `12px` 且退场滑出屏外（官方 `[0,0]→[0,-26]` 静止主条距底 `15px` / 阴影底 `13px`，退场仅下沉 `8px` 到 `[0,-18]` 淡出）、真机 `Panel.SetAlpha` 不透传子 `Label` 致文字硬切不淡出、字号未用 `0.8` 缩放 smooth 与 `4px/3px` 内边距、停留时长缺失 `extraDisplayTime = min(3.0, byte_len * 0.05)`；
> 2. **`OreToast` 6 处偏差**：背景用直角 `BevelBox`（官方 `textures/ui/greyBorder` 16×16 圆角 9-slice）、尺寸停靠 `140~260px` 悬浮 `top=10px`（官方 `["100% - 50px", 32]` 紧贴顶边 `top=0`，Pocket 局内叠加 `[0, +12px]`）、时长缓动 `600/600ms EASE_IN_OUT`（官方 `500/400ms linear`）、停留时长缺 `min(7.0, len*0.05)`、自造 `CloseButton` 与图标染色且无输入拦截/`visual_button`、`SettingsTemplate` 与 `EditWorldTemplate` 未挂载 `OreToastHost()`；
> 3. **业务触发与官方文案偏差**：`worlds_edit.py` 资源包/行为包激活、停用、拖拽调序保存、开启「共享包」4 处 Snackbar 完全缺失；复制种子、复制构建版本信息、复制玩家代号（含 3s 节流）、删除/复制/导出世界 6 处文案与 `zh_CN.lang` 不一致；
> 4. **自动验证机 4 处非封闭盲区**：
>    - 用 Chromium `page.set_content` 手编假 HTML 冒充原生 JSON UI 真值，`verify_native_toast_oracle` 向原版探针注入错误假参数且仅查粗 bbox；
>    - Ch3B 9 处滥用 `scale_norm=True` 抹掉端点/幅值、`linf <= 0.15` 放行错误缓动、退场只查单调、全 ROI `max_mae=8~35` 被背景摊平；
>    - A1 双引擎原语对齐未覆盖 `SetAlpha` / `SetVisible` 等视觉属性在父子层级上的传播语义；
>    - UI 有向图只验状态转移 $\delta(s,a)=s'$，未按 Mealy 自动机校验边上的副作用输出 $\Lambda(s,a)=o$（通知触发、文案模板、停留时长与队列语义）。

### 15.1 五阶段执行流程（先真值底座与红灯门禁 → 再改业务实现）
1. **Stage 0（定点真值核查，只读）**：
   - 补齐 `Minecraft.Windows.exe` `ToastManager` 剩余 3 细节（连发队列语义、普通 popup / snackbar 音效触发条件、Pocket Y 偏移 `0x105175c0` 与超长文本行为）；
   - 在独立临时网易 3.11 实例（零触碰用户运行中交互实例）实测 `Panel.SetAlpha` / `SetVisible` / `clips_children` 对子 `{Panel, Image, Label}` 的真实传播矩阵，以及 `Label.SetAlpha` 自身有效性；
   - 固化带反汇编地址/实机证据溯源的真值表 `docs/native_toast_truth.json`。
2. **Stage 1（真值底座与 Rust 引擎语义对齐，不改业务代码）**：
   - 按 Stage 0.2 实测结果对齐 `pyreact-headless-mcui` Rust 渲染器的 `SetAlpha`/`SetVisible` 传播语义并重编，在 `tools/verify_primitive_parity.py` 新增 **A1 `M_prop`（视觉属性传播双引擎对齐）**；
   - 废除 `extract_trajectory_oracle.py` 与 `extract_hover_and_anim_masks.py` 中所有 `set_content` 假 HTML 真值，建立通用 **`NativeJsonUiOracle` 抽取器**：由 Rust `HeadlessSession` 直接加载官方只读 `vanilla/ui/toast_screen.json` + 注入 `docs/native_toast_truth.json` 的真实 C++ 变量，以 60Hz 驱动原生 `anims` 产出入场/停留/退场完整轨迹与无字关键帧真值 PNG（含 PC / Touch）；新增“零手编真值”静态门禁。
3. **Stage 2（自动验证机泛化收紧 + 红灯验证 & 扫雷）**：
   - **Ch3B 全量收紧**（`tools/verify_trajectory_v2.py`）：移除 9 处屏蔽端点/幅值的 `scale_norm=True`，改为入场/退场独立绝对端点（`<= 1.0px`）与真实时长校验、`L_inf_shape <= 0.04` 严格缓动区分、前景并集掩码像素 Diff（`fg_mae` + `IoU` + 阴影/主色 alpha 校验）；重写 `verify_native_toast_oracle` 为真原生无字逐像素 Diff；
   - **Ch4 Mealy 副作用输出对账**：新增 `tools/extract_notification_manifest.py` → `docs/notification_manifest.json`（自动解析官方 `index-*.js` + `oreui/texts/zh_CN.lang` + `vanilla/texts/zh_CN.lang` 的 Checkpoint A 全量 `queueSnackbar` 调用点、文案模板与条件/节流规则），在 `verify_control_fsm.py` 对交互边 $(s,a)$ 自动断言触发/静默、文案逐字一致、停留时长公式与队列语义；
   - **红灯验证检查点**：在不改任何 OreUI 业务代码前运行新版 A1 / Ch3B / Ch4，确认已知全部缺陷 100% 自动报红，并汇总泛化收紧顺手扫出的其他控件隐藏问题一并纳入 Stage 3。
4. **Stage 3（修复 OreUI 组件、动画引擎、业务触发与扫雷项）**：
   - `_motion.py` & `_notifications.py`：对齐非对称时长（Snackbar `200/150ms`、Toast `500/400ms`）、C++ `extraDisplayTime` 公式、连发队列与音效规则；
   - `overlays.py` (`OreSnackbar`)：补齐 `2×10px` `right_shadow` 与底阴影并统一 `0.45` 透明度、对齐 `200/150ms linear` 与 `[0,0]→[0,-26]→[0,-18]`（退场仅降 8px 淡出）、显式同步驱动子 `Label.SetAlpha(prog)`、对齐 `0.8` 缩放 smooth 字体与 `4px/3px/1px` 内边距；
   - `overlays.py` (`OreToast`)：皮肤改用原版 `textures/ui/greyBorder` 9-slice、尺寸停靠对齐 `["100% - 50px", 32]` + 顶边 `top=0`（Pocket 局内叠加 `[0, +12px]`）、动画改为 `500/400ms linear`、去自造 `CloseButton`/图标染色、补齐输入拦截/`onClick`/可选 `visual_button`、`SettingsTemplate` 与 `EditWorldTemplate` 挂载 `OreToastHost()`；
   - `worlds_edit.py` / `settings_screen.py` / `_worlds_edit_social.py`：补全资源包/行为包 4 处 Snackbar 触发、修正 6 处官方文案与 3s 节流，并同步修复 Stage 2 扫雷发现的全部隐藏项。
5. **Stage 4（全通道回归 + 真机复验 + 归档提交）**：
   - 全量无头与双引擎门禁 100% PASS（A1 含 `M_prop`、Ch1 / Ch2 / Ch2B / Ch3A / Ch3B v2 严标准 / Ch4 含 Mealy `notification_manifest` / Ch5 / Py2 语法与 `pytest` / `minecraft_py review`）；
   - 热载到用户当前交互实例（零触碰/不杀 PID `41244`）复验资源包 Snackbar 与 `OreToast` 实机表现；
   - 更新文档验收记录，双仓库按类别本地 `git commit`（绝不 `git push`）。

### 15.2 阶段十五实测验收记录
- **Stage 0 & Stage 1（真值底座与底层语义对齐）**：
  - `docs/native_toast_truth.json` 固化 Bedrock 1.26.71 C++ 真值常量（连续 Snackbar 严格 FIFO、非配方解锁类弹窗与 Snackbar 均播放 `random.toast`、Pocket 局内叠加 `[0, +12]`）；
  - A1 `M_prop` 视觉属性传播双引擎对拍 `12/12 PASS`（最大 `|Δeff_a| = 0.0216`，确认 `Panel[propagate_alpha=true].SetAlpha` 在网易 3.11 真机可平滑淡出 `OreText` 活字、`Label` 与普通 `Image`；同步修正 `pyreact-headless-mcui` `render_bridge.rs` 中 `oldNineSlice` 无视父级 `propagate_alpha` 的 C++ 渲染规则，`cargo test --workspace` `91/91 PASS`，Py2.7 unittest `23/23 PASS`）；
  - `tools/extract_native_jsonui_oracle.py` 取代全部手编假 HTML，由 Rust 直驱官方 `vanilla/ui/toast_screen.json` 产出 60Hz 真值轨迹与无字关键帧，`tools/check_no_synthetic_oracles.py`（24 脚本 + 24 JSON 零违规）、`extract_notification_manifest.py --check`（58/58 `queueSnackbar` 全量审计，Checkpoint A 16 触发 + 2 静默）、`extract_audio_manifest.py --check`（36/36）、`extract_animation_manifest.py --check`（88 规则 48/48 绑定）、`extract_interaction_css_manifest.py --check`（183 规则 94/94 绑定）全部 `PASS`。
- **Stage 2 红灯扫雷额外检出的 3 处真实隐藏 Bug（均已同步根治）**：
  1. Rust 引擎 `oldNineSlice` 透明度传播启发式与网易 3.11 C++ (`SpriteComponent::render @ 0x1471a8aff`) 不一致 → 已在 `render_bridge.rs` 对齐并由 A1 `M_prop` 守门；
  2. `SocialInvite_Bounce_2100ms`（`oreui/core/_motion.py` `eval_invite_bounce`）错用 `EASE_IN_OUT` 而非官方 CSS `linear`（先前被宽松阈值掩盖）→ 已改 `LINEAR`（`shape_linf = 0.0062 <= 0.04`）；
  3. 触屏模式编辑世界资源包拖拽把手排序被祖先 `OreScrollView` 垂直滚动手势抢占 → 已通过 `oreui/core/_scroll.py` + `oreui/components/lists_social.py` 显式拖拽锁修复（`touch_fsm_16_mealy_notifications` 40/40 PASS）。
- **Stage 4 全通道回归结果**：
  - `Ch1` 像素：`75 / 75 PASS` | `Ch2` 文字：`75 / 75 PASS` | `Ch2B` 多视口布局：`540 / 540 PASS (0 violations)` | `Ch3A` 因果边：`75 / 75 PASS (901 probed, 0 fail)`；
  - `Ch3B v2`（新零 `scale_norm` + `L_inf <= 0.04` + 前景并集 Diff）：`29 / 29 PASS`、`Masks 12/12`、`Conv 9/9`、`RoiAudit 21/21 (157 frames)`、`Native_Mojang_ToastScreen_Ch1_Oracle PASS`（Snackbar 与 Toast 均达成 `fg_iou = 1.000, fg_mae = 0.00`，Snackbar 右阴影 `80/80 px`、阴影色差 `0.0`、退场 `8.0px` 下沉与文字同步淡出）；
  - `Ch4`（PC + Touch + Compact 4x）：`48 / 48 PASS`（含三模式 `fsm_16_mealy_notifications` `40/40`、`fsm_10` `36/36`、`fsm_15` Toast 拦截与 Snackbar 穿透）；
  - `pytest`：`41 / 41 PASS` | `test_ore_text_editor.py`：`8 / 8 PASS` | `minecraft_py review`：全部改动文件 0 告警；
  - `OreSnackbar` 帧耗时实测：首帧挂载 `2.75ms`，动画帧 `0.076ms`（Ch5 `steady_fps = 309.2`，`g8a_parity = 3/3 PASS (0 mismatch px)`；本机后台长期运行游戏处于 2.2GHz 降频态致全量跨页冷切延迟受主机频率制约，无组件级性能回退）。

---

## 16. 自底向上分批真值闭环实施计划（方式 A：Checkpoint A 之后逐批通过官方 Harness 全量门禁）

> **批准日期**：2026-12-31（用户明确选择「方式 A」：回退未经官方 Web 逐像素验收的批量骨架，从 Checkpoint A 干净基线 `a1ea55f` 出发，严格遵守 GPT/Codex 合并后的 `STEP7_DEVELOPMENT_WORKFLOW.md` 三层自底向上架构与**每批实时官方 `:4173/harness/` 逐像素闭环验收**，不以 `OfflineRenderSession.mount()` 替代官方 DOM/CSS 源码分析与逐像素门禁）。

### 16.1 三层自底向上架构与铁律
1. **第一层（基础组件 — Layer 1）**：`oreui/core/` + `oreui/tokens/` + `oreui/components/`，仅从真实官方 `D:\Program\Minecraft\data\gui\dist\hbui\` JS/CSS 与实时 `:4173/harness/` DOM 抽取精确尺寸、色板、皮肤、交互态与布局公式；不靠清单摘要凭空编造。
2. **第二层（UI 模板 — Layer 2）**：`oreui/templates/`，按官方真实页面骨架提炼可复用模板（保留 `SettingsTemplate` / `EditWorldTemplate` 零回退）。
3. **第三层（最终 UI — Layer 3）**：`oreui/screens/`（及路由壳），按官方路由/数据装配最终界面；在 `tools/interaction_trace.py` 补全 `oreui.screens.` 归属解析。
4. **每批强制闭环门禁（缺一不得进入下一批）**：
   - 实时官方 `:4173/harness/` 抽取真值（`official_full.png` / `official_base.png` / `text_nodes.json` / `controls_causal.json` + Touch 变体）；
   - `Ch1` 无字 8-连通域像素门禁 `0` 越界簇（`area >= max(4, scale^2)`）；
   - `Ch2` 5 项文字排印与几何断言 `100% PASS`；
   - `Ch2B` 多视口几何防冲突（PC + Touch）`100% PASS`；
   - `Ch3A` 因果死控件探测 `0 DEAD_CONTROL`；
   - Codex `interactions`（`interaction_audit.py verify` PC + Touch + Fiber 归属溯源）`100% PASS`；
   - 人工/AI 通过 `read_file` 肉眼审阅官方 Web vs Rust 无头 vs 4× Diff 三联图；
   - Checkpoint A（`Settings` + `EditWorld` 75/75 + `legacy 133/133`）零回退 + 后台网易 3.11 实机抽检（`0 [UI][error]`, `0 Traceback`）。

### 16.2 分批推进清单（当前：**Batch 1 — Play & CreateNewWorld 已完成验收**）

| 批次 | 范围（Layer 1 → Layer 2 → Layer 3） | 验收标准 | 状态 |
|---|---|---|---|
| **Phase 0** | Checkpoint A 正式封版（`Settings` + `EditWorld` 75/75、`Ch5 318.4 FPS`、回退清干净至 `a1ea55f`、`pytest 47/47`） | 基线干净可复现 | `done` |
| **Batch 1** | **Play (`/play/*` 世界网格/列表、Realms、服务器、添加服务器) + CreateNewWorld (`/create-new-world/*` 全 8 标签页与种子模板页)** 所需的 Layer 1 基础组件、Layer 2 模板与 Layer 3 最终 UI | 官方 `:4173/harness/` `Ch1 24/24 + Ch2 24/24 + Ch2B 696/696 + Ch3A 24/24 + interactions 914/914(PC+Touch)` 全绿 + 10/10 2-Up 视觉核验 + Live Viewer 预览 + 后台网易 3.11 7/7 实机抽检 | `done` |
| **Batch 2+** | 其余核心菜单、Realms、社交/Profile、Gameplay、DDUI、Bedrock Editor（按批逐一复用本闭环流程） | 每批交付前必过官方 Harness 逐像素与交互门禁 | `pending` |

### 16.3 Batch 1（Play + CreateNewWorld）实测验收记录（2027-01-01）

- **三层自底向上交付清单**：
  - **Layer 1（基础组件与皮肤）**：新增 `oreui/components/play_cards.py`（`WorldListItem`、`MediaTileCard`、`RealmListItem` 6 态零重排斜切面板）、扩展 `oreui/components/lists_social.py`（`WorldCard` 1:1 网格封面与硬件级边沿对齐）、`oreui/components/feedback.py` / `navigation.py` / `selection.py`（`HardcoreSwitch` 触屏按压皮肤 `hardcore_switch_*_pressed_touch`）、`oreui/core/_slider.py`（对齐官方 Bedrock 1.26.71 `Cme` PC 轨道按住静止 + 松手 300ms 弹簧 + `dx>=0.5px` 即时拖拽）、`tools/build_skin.py`（`media_tile_footer_pressed(_touch)` 与 `hardcore_switch_*_pressed_touch`）及 `tools/build_resource_pack.py`（修复 Chromium `data:` 导航合成器下采样以匹配实景 `world_default_573x322.png`）。
  - **Layer 2（可复用页面模板）**：新增 `oreui/templates/play_screen.py`、`_play_worlds.py`（含网格/列表切换与触屏滚动条精确偏移）、`_play_realms.py`（邀请与中心角标随按钮按压同步下沉 `2.0px`）、`_play_servers.py`、`oreui/templates/create_new_world.py`（含 `_CnwAdvancedTab` 渐进水合优化，首帧切页耗时 `182.0ms → 107.8ms` WS / `203.4ms → 107.2ms` 浏览器）。
  - **Layer 3（最终 UI 与预览接入）**：新增 `oreui/screens/{__init__,play,create_new_world}.py`（`PlayScreen`、`AddServerScreen`、`CreateNewWorldScreen`、`SeedTemplatesScreen`），并接入 `examples/showcase_addon/behavior_pack/oreui_showcase/boards.py` 与 `tools/headless_live_viewer.py` 新增 5 块面板（`play_worlds`、`play_realms`、`play_servers`、`cnw_general`、`cnw_advanced`）。
- **官方 `:4173/harness/` 全通道验收数据**：
  - `Ch1` 像素门禁：`24 / 24 PASS`（16 PC + 8 Touch，含 `play_worlds_grid_4x` 与渐进水合后复测 `cnw_advanced` 3/3，0 非白名单 8-连通簇 `>= scale^2`）；
  - `Ch2` 排印与几何：`24 / 24 PASS`；
  - `Ch2B` 多视口几何防冲突（Checkpoint A 45 页 + Batch 1 13 页 = 58 页 × 6 视口 × PC/Touch）：`696 / 696 PASS (0 violations, 0 errors)`；
  - `Ch3A` 因果死控件探测：`24 / 24 PASS (probed=254, fail=0, hit_miss=0, skipped=29)`；
  - Codex `interactions`（`interaction_audit.py verify`，PC + Touch + Fiber 归属溯源）：**`914 / 914 PASS (100.00%)`**（PC `708/708` [16 屏 236 控件] + Touch `206/206` [8 屏 103 控件]，`0 fail`, `0 untraced`, `0 errors`）；
  - 人工/AI 视觉 2-Up 审阅：`10 / 10 PASS`（`play_worlds_grid`、`play_worlds_grid_4x`、`play_worlds_list`、`play_realms`、`play_realms_joined`、`play_servers`、`play_servers_add`、`cnw_general`、`cnw_advanced`、`cnw_seed_templates` 全文字双图核对零裁切/零重叠/零错位）。
- **零回归与工程质量门禁**：
  - Checkpoint A 回归：`Ch1/Ch2/Ch3A 75/75 PASS (901 probed, 0 fail)`、`Ch3B v2 29/29 PASS`（`Masks 12/12`, `Conv 9/9`, `RoiAudit 21/21`, `ToastOracle PASS`）、`legacy interactions 133/133 PASS (102 PC + 10 Touch + 21 4x)`；
  - 离线测试与静态门禁：`pytest tests/ -q` `47 passed`、`check_no_synthetic_oracles.py PASS`（25 脚本 + 24 JSON 干净）、Py2.7 `compileall` 0 错误、`minecraft_py review` 全部新增 `screens/` 与 `templates/` 0 warning（0 Tier-1 缺陷）；
  - `Ch5` 压测（宿主 i7-14650HX 处于 `2200 MHz` 功耗降频态，同 §15.2）：`steady_fps = 318.3 FPS (3.14ms <= 5.0ms)`、`g8a_parity = 3/3 PASS (0 mismatch px)`、`max_draw_calls = 28 <= 50`、`boot/interactive_http_tex_fetches = 0`、`ws_missing_textures = 0`、`browser_typing_burst = PASS`；跨页冷切 `81–135ms` 受宿主 2.2 GHz 降频制约，Batch 1 新增页面与 Checkpoint A 基线同级（零性能回退）；
  - 网易 3.11 后台无抢焦点实机抽检（`native_focus_guard.dll`, `background_safe=true`, `window_noactivate=true`, `foreground_unchanged=true`）：全部 7 个 Batch 1 界面逐页跨帧挂载并通过 `get_ui_tree` 核验（`play_worlds` 550 节点、`play_realms` 517 节点、`play_servers` 415 节点、`cnw_general` 481 节点、`cnw_advanced` 774 节点、`AddServerScreen` 102 节点、`SeedTemplatesScreen` 95 节点），`0 [UI][error]`、`0 Traceback`、`REMAINING_MC_PROCS = 0`。

---

## 17. 全仓三层准备后的闭环实施流程（Phase 0 → Phase 1 → Phase 2+）

> **批准日期**：2027-01-01（在 Codex 完成全仓三层转写前资料收集 `v2@a2c3a74`——272 个基础组件、116 个共享模板、216 个最终 UI 条目、510 组通用网页样本 + 9 组异常样本 + Play 176 条专项场景——之后，确立本轮完整闭环流程与防漏守门规则）。

### 17.1 每批固定执行的 6 步标准闭环
1. **读规格并切分边界（先查后写）**：从 `docs/inventory/page_specs.json` 出发，沿 `ui_templates.json` → `component_sources.json` → `web_scenarios.json`（及专项 JSON 如 `play.json`）逐项核对条件 `fixtures`、多步 `steps` 终点与 `diagnostics` 异常样本；本批内目标必须真实实现，跨组目标/纯原生宿主服务显式登记原因与依赖组，严禁用占位提示充当已完成。
2. **自底向上三层转写（Layer 1 → Layer 2 → Layer 3）**：先补齐基础组件变体/皮肤/状态，再落地状态自封闭的 UI 模板（消灭隐式回环协议与静默丢弃未知 key），最后组合最终 UI 并接入 Showcase / Live Viewer。
3. **官方真值采集 + 源码级行为断言接入**：用含来源路由的缓存键采集官方 `:4173/harness/` 真值，并将本批对应场景全部接入通用场景回放器；**对 Codex 510 组通用样本中偏重观察记录的条目，必须结合源码补全精确行为断言**（路由参数、关键标题与文案集合、控件显隐/禁用态、菜单分组顺序、目标对象/XUID、状态回写与宿主调用实参），严禁“操作未报错”或“页面任意变了一下”即判通过。
4. **全自动验证机独立裁决（含 Graph Closure Audit 与全量分母守门）**：
   - `Ch1`（无字像素 8-连通域）+ `Ch2`（排印与几何）+ `Ch2B`（多视口几何）；
   - `Ch3A`（因果死控件 + **动态全批次 in-scope 路由目标文案重合校验**）；
   - `Codex interactions`（PC + Touch 视觉交互态 + Fiber 归属溯源）；
   - `Ch3B` / `Ch4`（动效轨迹、零重排、音效、原子控件 FSM）；
   - **Graph Closure Audit（状态图闭包检查，纳入 Phase 0）**：自动验证机独立扫描并发现各宿主下尚未登记的可达交互状态（特别是不同宿主挂载的抽屉、弹窗、分组菜单、下拉及其内部操作），对未闭合覆盖边和内部死控件直接标红报错；
   - **活基线场景守门（Scenario Gate）**：以 `510`（`web_scenarios.json`）+ `176`（`play.json`）为初始基线，并持续吸收后续 AI 源码分析、Graph Closure Audit 独立发现及人工发现的 Bug 扩充至 `docs/inventory/extended_scenarios.json`。每次运行严格按 **四类分列统计**：**正式通过（`passed`）/ 显式挂起（`deferred` / `platform_only`，含原因与依赖组，依赖组交付后自动转红催缴）/ 失败（`failed`）/ 未接入（`unwired`）**；凡已交付分组出现 `unwired > 0` 或 `failed > 0`，命令直接返回非零且 `passed=false`。
   - 工程与回归：`pytest` + Py2.7 `compileall` + `check_no_synthetic_oracles` + `minecraft_py review` + 已封版批次零回归 + `Ch5` 性能核验。
5. **视觉抽审 + 按需集中网易 3.11 后台实机裁决**：用 `read_file` 核对 2-Up / Diff 图；涉及新原生绘制/焦点输入/触屏手势或跨帧挂载时，启动 `native_focus_guard.dll` 后台无抢焦点实例集中验证（`0 [UI][error]`、`0 Traceback`、`foreground_unchanged=true`、`REMAINING_MC_PROCS=0`）。
6. **诚实汇报与本地留档**：所有通道严格按机器原始退出码与 `passed` 如实报告（任意通道 `passed=false` 必须标红，不得以单项指标覆盖总 verdict）；更新进度与四态场景账本，本地提交至 `v2`（绝不 `git push`）。

### 17.2 分阶段实施路线（当前：执行 Phase 0 + Phase 1 后暂停审阅）

| 阶段 | 核心交付范围 | 验收与暂停条件 | 状态 |
|---|---|---|---|
| **Phase 0** | 1. 单独提交 Codex 前置资料基线（`a2c3a74`）；<br>2. 修复 `extract_checkpoint_a_oracle.py` 缓存键缺来源路由；<br>3. 泛化 `verify_closed_loop.py` `Ch3A` 路由范围校验；<br>4. 落地 **Graph Closure Audit**（独立发现各宿主未闭合抽屉/弹窗/菜单及其内部操作）；<br>5. 落地 **通用场景回放器 + 活基线四态分母守门**（`510 + 176 + extended_scenarios.json`）。 | 基线独立留档；验证机补洞完成；Graph Closure Audit 与 Scenario Gate 可独立运行并准确输出四态账本。 | `done` |
| **Phase 1** | 1. 社交抽屉（`_worlds_edit_social.py`）状态自封闭重构（内部持有 `friend_menu`，补全条件分组/换人 XUID 切换/外点分层关闭，消灭静默吞 key，真实像素重绘 FTUE 气泡并移除气泡遮罩）；<br>2. 对照 `play.md` / `play.json` 补齐 Play 12 路由、数据注入、子页身份重挂与 CreateNewWorld 缺失条件分支；<br>3. 为已交付 4 组（`play` 26 + 专项 176、`create_world` 18、`edit_world` 25、`settings` 41，共 `110/510 + 176/176 + 16 extended`）补全源码级精确行为断言与输入聚焦回放，全部接入回放器；<br>4. 上游 `PyreactMC@74cbf26` 布局修复合入 + 全通道验证机 + Graph Closure（Batch 1 & Checkpoint A 双 0 未闭合）+ 网易 3.11 后台 4 场景 WGC↔Rust 像素对拍与架构联调抽检。 | **Phase 0 + Phase 1 及联合架构审查收口已完成，暂停待审**：除 `Ch5` 原始机器结果 `passed=false`（`ws_benchmark` 单操作峰值 `27.55ms` 与跨页冷切 `131.78ms`，`browser_webgl2_e2e` 全绿）如实留档外，其余离线/无头/真机门禁均 100% PASS。 | `done_pending_review` |
| **Phase 2+** | 按三层依赖分批推进剩余 21 组（`400 / 510`）：Batch 2 核心菜单与壳 → Batch 3 社交与资料 → Batch 4 Realms 与商城 → Batch 5 Gameplay/容器/DDUI → Batch 6 Bedrock Editor。 | 每批复用 6 步闭环，同步解冻跨组挂起项，直至全仓 `510/510 + 176/176 + extended` 闭合。 | `pending` |

### 17.3 暂停节点现状快照（2027-01-01 22:36，待联合架构审查）
- **已验证通过（最新工作树）**：
  - 活基线场景门禁（`tools/verify_scenarios.py`）：**`total=698 | passed=298 | deferred=0 | failed=0 | unwired=400`**（已交付 4 组 `298/298 PASS`：`web_510` `110/110`、`play_176` `176/176`、`extended` `12/12`）；
  - Graph Closure Audit（`tools/verify_graph_closure.py`）：Batch 1 **`PASS`（Pass A `6 checked, 0 unclosed`，Pass B `16/16 cases, 102 probed, 0 dead`）**；Checkpoint A 冻结真值 Pass B `8/8 cases, 42 probed, 0 dead`，Pass A 独立检出 4 条未闭合确认弹窗边（已登记 3 条活基线回归至 `extended_scenarios.json`）；
  - Batch 1 扩展 30 态（22 PC + 8 Touch，含 6 个新增覆盖态）：`Ch1 30/30 PASS`、`Ch2 30/30 PASS`、`Ch3A 30/30 PASS (281 probed, 0 fail)`、`Interactions Touch 206/206 PASS`、`Interactions PC` 初轮 `792/822`（仅 2 张社交抽屉屏 30 项缺 Canvas 头像/FTUE 遮罩）→ 补齐 `replay_interactions.py` 允许遮罩后 2 张社交抽屉屏复测 **`66/66 PASS`**；
  - `Ch4` 多环境原子控件状态机（`tools/verify_control_fsm.py`）：**`48 / 48 PASS`（PC + Touch + Compact 4×）**；
  - Checkpoint A `legacy interactions`（`tools/interaction_audit.py legacy`）：**`133 / 133 PASS`（102 PC + 10 Touch + 21 4×）**；
  - 静态与单测：`pytest tests/ -q` **`47 passed`**、Py2.7 `compileall` `exit 0`、`check_no_synthetic_oracles.py PASS`（27 脚本 + 24 JSON）、`git diff --check` 干净、`minecraft_py review`（62 文件 0 Tier-1 缺陷，仅长度/参数数建议提示）。
- **尚未完成（已按指令暂停，未继续执行）**：
  1. Checkpoint A 全通道零回退完整重跑（`verify_closed_loop.py --oracle-dir .runtime\closed_loop_oracle --channels pixel,text,geom,causal,anim`）：已在最终代码上启动，53 项 PC 2× 与 3 项 4× 全部绿灯并推进至触屏阶段时按暂停指令终止，尚未生成完整单次汇总 `report.json`；
  2. Batch 1 `Interactions` 在 `replay_interactions.py` 补齐允许遮罩后的单次全量 22 PC + 8 Touch 合并重跑；
  3. `Ch5` 性能压测（`tools/verify_viewer_stress.py`）；
  4. 网易 3.11 后台无抢焦点实机抽检（`native_focus_guard.dll` + Play 社交抽屉 `⋮` 实机验证）；
  5. Phase 2+ 剩余 21 组（`400 / 510` 通用场景）开发与接入。
- **保留的运行产物与报告（均位于 `.runtime/`，原样保留未清理）**：
  - `.runtime/batch1_oracle/`（22 PC + 8 Touch 含路由缓存重采真值）
  - `.runtime/batch1_report/`、`.runtime/batch1_report_social_int/`、`.runtime/batch1_closure_report.json`
  - `.runtime/closed_loop_report_p1/channel4_fsm.json`（及中断前的历史报告）
  - `.runtime/interaction_audit/legacy_{pc,touch,4x}_*`
  - `.runtime/phase1_review_bp/`（`minecraft_py review` 离线副本）

### 17.4 联合架构审查收口验收快照（2027-01-02，暂停待审阅）
- **上游布局底座**：`PyreactMC@74cbf26`（本地合入 `master`，未推送；`compileall=0`、`unittest 5/5 OK`），移除 `oreui/core/_button.py` 临时 monkey-patch，并修正 `oreui/components/lists_social.py` `_pack_details` `minHeight=23.0`；消费者 UI 5 场景（`examples/waypoints/` 未修改未跟踪 + `commission_board.py`）`Ch2B` 全绿（`0 violations`）。
- **活基线与单测**：`pytest tests/ -q` `49 passed`（含 `tests/test_reusable_ui.py`）、`compileall=0`、`check_no_synthetic_oracles.py PASS`、`minecraft_py review` 0 Tier-1 缺陷；`tools/verify_scenarios.py` **`total=702 | passed=286 | deferred=16 | failed=0 | unwired=400`**（已交付 4 组 `0 failed, 0 unwired`）。
- **无气泡遮罩双全量闭环**：
  - Batch 1（`.runtime/architecture_review/batch1_final/report.json`）：`Ch1 30/30`、`Ch2 30/30`、`Ch3A 30/30 (281 probed, 0 fail)`、`Graph Closure PASS (unclosed=0, live_probed=110, dead=0)`、`Interactions 1,028/1,028`（`822/822 PC + 206/206 Touch`, `0 untraced`）；
  - Checkpoint A 78 态（`.runtime/architecture_review/checkpoint_a_final/report.json`）：补采 3 个确认弹窗状态后 `Ch1 78/78`、`Ch2 78/78`、`Ch2B 696/696 (0 violations，含 control_containment & button_skin_occluded)`、`Ch3A 78/78 (910 probed, 0 fail)`、`Graph Closure PASS (unclosed=0, live_probed=56, dead=0)`、`Ch3B v2 29/29`、`Ch4 48/48`、`legacy 133/133`；4 张社交抽屉屏无气泡遮罩交互 `195/195`（`117/117 PC + 78/78 Touch`）。
- **`Ch5` 压测原始结论（`.runtime/architecture_review/channel5_viewer_stress.json`）**：**`passed=false`**（`browser_webgl2_e2e.passed=true`，`browser_cross_board_max=71.0ms`，`steady_fps=859.6`，`g8a_parity=3/3 (0 mismatch)`，`typing_burst=true`；但 `ws_benchmark` 检出 `social_friend_modal_open_ms=27.55ms > 12.5ms` 及 13/18 跨页冷切 `82.35–131.78ms > 80ms`，如实记录未放宽门禁）。
- **网易 3.11 后台无抢焦点双验收**：`verify_netease311_parity.py` 4 场景 WGC↔Rust 无字像素对拍 **`4/4 PASS (clusters=0)`**、`21/21` 焦点校验全过、`0 [UI][error]`、`0 Traceback`、`remaining_mc_procs=0`；架构联调 5 步抽检（`SavedServers` A→B 切换、Play 社交抽屉 FTUE 吞噬与 `⋮` 好友菜单、`OreTextField` 卸载写回、`WaypointScreen` 161 节点与 `DirectBoard` 已领取 + WGC 截图目检）**`PASS`**，`foreground_unchanged=true`、`remaining_mc_procs=0`（注：WGC 窗口客户区存在缩放采样，按背景视觉抽检留档）。

---

## 18. 解耦基线收口与 Phase 2+ 规模化五批实施计划（Batch 2 → Batch 6）

> **生效日期**：2027-01-02（同步 Codex/GPT `"Ore UI"` 会话完整解耦成果、独立 AI 试用检验与 191 界面 / 400 未接入场景五批推进方案；基础设施、解耦改造与 AI 易用性首轮检验正式收口，转入规模化全量移植）。

### 18.1 解耦基线收口（Step 1 版本边界）
1. **公开服务边界与布局插槽**：新增 [oreui/template_services.py](../oreui/template_services.py)（`TemplateServices(data, state, actions)`、`navigate()`、`notify()` 与展台兼容适配器 `_HarnessTemplateServices`），为 `OreCenteredPageLayout` / `OreTwoColumnLayout` 增补 `overlays` 插槽，清理 Play / Settings / CreateNewWorld / EditWorld / Social / Servers / Realms / Companion 模板中的直接夹具耦合、硬编码世界/玩家 ID 与无处理器伪成功提示；修复展台兼容回归（保留官方 Mealy Snackbar、Realms/导出/复制按钮状态与 CNW `betaFeatures`/`resourcePacks` 初始化）。
2. **公开文档与独立 AI 示例**：落地 [TEMPLATE_API.md](TEMPLATE_API.md)、[BUILDING_CUSTOM_UI.md](BUILDING_CUSTOM_UI.md)、[examples/guild_management_ui.py](../examples/guild_management_ui.py)、[examples/task_management_ui.py](../examples/task_management_ui.py) 及 [examples/task_management_preview.py](../examples/task_management_preview.py)；保留 `examples/waypoints/` 未跟踪未修改。
3. **后续所有新模板/新页面强制规范**：从编写第一天起即通过 `TemplateServices` 与显式数据/回调参数解耦，禁止在 `oreui/templates/` 内直接 import `harness_fixtures`，禁止无处理器伪成功提示，禁止硬编码 mock ID。

### 18.2 剩余 21 场景组 / 191 界面条目 / 400 未接入场景五批划分

| 批次 | 场景组（21 组） | 界面条目 | 未接入场景 | 专项备注 |
|---|---|---:|---:|---|
| **Batch 2 核心菜单与公共外壳** | `main_menu` (1/4)、`new_player_path` (8/32)、`sign_in_and_account` (8/13)、`pre_start` (9/12)、`storage` (4/30)、`disconnected_and_errors` (6/8)、`misc_and_overlays` (6/6) | **42** | **105** | **立即启动**；分 4 组并行开发（A: 主菜单+全局覆盖层 / B: 首次启动+新玩家引导 / C: 登录账号+错误举报 / D: 存储管理）；同步定位 Ch5 跨页冷切耗时 |
| **Batch 3 社交与个人资料** | `friends_and_party` (8/27)、`profile_and_achievements` (4/14)、`inbox_and_announcements` (4/20)、`screenshots` (6/12)、`chat` (1/3) | **23** | **76** | 复用 Batch 1 社交能力；集中根治 Ch5 `social_friend_modal_open_ms` (`27.55ms > 12.5ms`) |
| **Batch 4 Realms 与商城** | `realms` (40/87)、`marketplace` (9/12) | **49** | **99** | 沉淀商品展示、套餐比较、成员权限与多步确认通用模板 |
| **Batch 5 Gameplay、容器与 DDUI** | `gameplay_block_actors` (16/32)、`gameplay_screens` (8/14)、`gameplay_ddui` (6/9)、`gameplay_inventory` (1/2) | **31** | **57** | 拓展局内浮层、容器格子、物品槽与 DDUI 数据驱动能力 |
| **Batch 6 Bedrock Editor** | `editor_menu` (9/15)、`editor_panels_and_modals` (34/44)、`editor_workspace` (3/4) | **46** | **63** | 多面板工作区、工具栏、属性面板与编辑器弹窗 |
| **合计** | **21 组** | **191** | **400** | 全量完成后进入终期全量回归、实机验收、面向 AI 的声明式设计研究与对照组重放实验 |

### 18.3 Batch 2 并行分工与交付门禁
- **主协调（Coordinator）**：共享 Layer 1 组件/皮肤/Token/夹具同步、`oreui/screens/router.py`、Live Viewer 集成、官方 `:4173/harness/` 真值采集、全量自动验证机闭环与实机抽检；
- **Agent A（主菜单与全局覆盖层）**：`main_menu` + `misc_and_overlays`（7 界面 / 10 场景）；
- **Agent B（首次启动与新玩家引导）**：`pre_start` + `new_player_path`（17 界面 / 44 场景）；
- **Agent C（登录、账号与错误处理）**：`sign_in_and_account` + `disconnected_and_errors`（14 界面 / 21 场景）；
- **Agent D（存储管理）**：`storage`（4 界面 / 30 场景）；
- **Batch 2 验收出口**：105 条 Batch 2 通用场景全部结合官方源码补齐行为断言并接入 `verify_scenarios.py`（总计 `passed + deferred` 覆盖 11/25 组，`failed=0`，已交付 11 组 `unwired=0`）；官方 `:4173/harness/` Batch 2 逐像素（Ch1/Ch2/Ch2B/Ch3A/Graph Closure/Interactions PC+Touch）全绿；Checkpoint A & Batch 1 零回归；Live Viewer 可直接切换体验 Batch 2 代表页面；网易 3.11 后台无抢焦点实机抽检通过。
