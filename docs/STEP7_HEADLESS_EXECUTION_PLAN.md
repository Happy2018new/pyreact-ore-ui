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
