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

## 2. 三层验证分工

| 层级 | 工具 | 负责抓什么 | 执行频率 | 单次耗时 |
|---|---|---|---|---|
| **L1 离线无头裁判** | `pyreact-headless-mcui`（`mcui_headless.dll` + Py2.7） | 真实 `PyreactBase/OreUI.json` 布局、单控件像素误差、Mouse/Touch 交互序列、动画时钟、音效日志、切页缓存节点复用 | **每次改完代码必跑** | **1–5 秒** |
| **L2 集中实机抽检** | 后台受管网易 3.11（MCDK + `native_focus_guard` + WGC） | 网易引擎原生命中/滚动/输入框/合成的最终确认 + 复核已有双帧门禁 | **仅阶段里程碑结束时集中跑 1 次** | 5–15 分钟 |
| **L3 人工手感过目** | 后台实例 + 明确交互验收清单 | 用户亲自确认观感与鼠标/触屏手感 | **每个里程碑交付时** | 用户决定 |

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
