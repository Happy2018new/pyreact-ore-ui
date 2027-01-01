# Step 7 日常开发流程

本流程适用于 `v2` 分支。Checkpoint A 以 Settings 与 EditWorld 为主，输入范围为 PC 鼠标和触屏。验收环境与阶段范围见[无头执行方案](STEP7_HEADLESS_EXECUTION_PLAN.md)。

## 三层 UI 与依赖

| 层次 | 组成与例子 | 在这一层验证什么 |
|---|---|---|
| 基础组件 | 按钮、滑块、折叠栏等可复用控件 | 皮肤、尺寸、适用状态、事件与取消、动画和音效 |
| UI 模板 | 由组件构成的列表、双栏布局、资源包面板等 | 传入的属性、子控件联动、嵌套滚动、裁剪和弹层遮挡 |
| 最终 UI | 在指定路由、数据和输入环境下组合模板，也可直接调用组件 | 页面实际使用的变体、命中对象、导航、回写和跨页操作 |

复用 T1/T2 清单、状态图和已有用例。以 `screen_id` 定位最终 UI，沿 `trace.owners` 查看实际调用链，结合 `trace.props` 确认变体。例如 `ew_resource_packs_available_owned` 中的 `EditWorldTemplate → … → _PacksTab → OreAccordion → NativeOrePressable` 使用 `dark=true` 与 `skinPrefix=btn_dark`。公共组件改动沿调用链向上回归，页面特例回归对应路由。运行时追踪覆盖已挂载实例，其他分支从源码补查。

## 单项交付闭环

### 1. AI 主导提取，先交付规格再转写

工具批量定位源码、资源和运行时目标。AI 从路由沿条件分支、事件处理函数和宿主调用追到可观察结果，在 `docs/inventory/` 复用或补充 JSON 与 Markdown。按实际依赖记录三层信息，共享规则只写一次。

| 层次 | 转写前应能回答的问题 |
|---|---|
| 基础组件 | 哪些参数、资源和输入决定各状态的绘制、事件、动效及取消行为？ |
| UI 模板 | 谁持有状态、谁提供数据和回调？每个使用方如何打开、切换、关闭内部浮层？ |
| 最终 UI | 哪些数据和门控决定可达分支？操作将进入哪条路由、触发哪个宿主动作或更新什么状态？ |

每条路径保留源码定位、前置数据、操作序列、预期结果及对应场景 ID。将现有清单与源码分支、官方 DOM 发现结果双向核对。未查明的分支、待实现的目标和缺少自动断言的场景分别列出。转写已查明部分时保留这些缺口，不能用占位反馈代替官方目标。跨实例归纳的设计经验与有源码依据的规则分开标注。从[全仓转写准备索引](inventory/preparation.md)进入。按页面 ID 查 [page_specs.json](inventory/page_specs.json)，沿模板和 T1 追踪依赖，再按场景 ID 核对数据、输入和可观察结果。Play 的连续操作和精细断言见[专项规格](inventory/play.md)。

- 主题中出现的颜色或状态名只作为候选，依据实际分支决定适用范围。发现缺口时补入已有场景、用例或采集规则。
- 从对应入口 HTML、路由表和 JS/CSS Bundle 定位实现，不从组件名或单张截图推测行为。
- 记录官方 ID、源码文件与符号/组件、Props/defaults、依赖、DOM/层级、布局和断点公式、绘制资源、状态转换、事件及取消路径、焦点/键盘规则、动画/音效和卸载清理。
- 通过源码可确定的边界条件直接列入实现设计。例如下拉菜单应追踪展开方向、可用空间、最大高度、滚动、Portal、外点关闭、焦点回返、禁用、Escape/Back、父级滚动和 viewport 变化。
- 涉及网易宿主或 JsonUI 分发的内容，先查 ModSDK 文档、PyreactMC 源码及必要的 IDA 证据。标记 Web 与宿主能力差异及其依据。

### 2. 写 PyreactMC 等价实现

- 沿用官方职责和条件分支，映射至 PyreactMC 组件、Hooks、Style、原生 JsonUI 和公共 Ore UI 适配层。
- 优先修公共实现。页面级坐标修正只能处理已证明的页面特例，不能代替公共布局、事件或绘制逻辑。
- 为每个官方分支、边界和状态转换提供能直接观察结果的实现路径。组件 ID 复用同一代码时，各 ID 的语义仍需分别登记。
- 遵守 [AGENTS.md](../AGENTS.md) 的 Python 2.7、ModSDK 查询、运行时复用和许可要求。

### 3. 离线增量验证

复用 `tests/pyreact_harness.py`、Layer A 测试和 Rust 无头验证机。程序依据固定输入和规则自动采集、回放、比较并给出退出码。AI 根据失败证据定位根因，修复后复跑同一场景。

验证机独立发现官方 DOM 目标，核对提取规格与实际覆盖。漏掉的状态回到第 1 步，行为不符回到第 2 步。分别报告覆盖缺口和各通道机器结论，退出码失败或 `passed=false` 必须报告失败，单项指标不能覆盖整体结论。

- 组件树、布局计算、样式和资源映射。
- Props/defaults、不同数据量和空/长数据。
- 默认、悬停、按下、禁用、选中和状态转换。
- 真实组件回调路径、一次触发、取消、Escape/Back 与状态回写。
- 动画控制时钟、关键进度、反向/取消及卸载清理；声音调用次数与参数。
- Portal、滚动/裁剪、嵌套和响应式断点。
- Python 2.7 静态兼容、资源存在和页面组合。

从官方 DOM/源码采集的实际值作为期望值。记录来源和场景 ID，不能把未建立的数值映射写成“自动逐项比较已实现”。先运行单项和受影响组件回归，问题修复后再扩展影响范围。

#### 交互覆盖与增量命令

在仓库根目录使用既有 `.runtime/closed_loop_oracle`、官方离线 Harness、Python 3 的 Playwright 和 Python 2.7 的无头运行时。第一条直接执行端到端检查，其余命令按需用于定位和专项回归。

```powershell
D:\Program\Python27\python.exe tools/verify_closed_loop.py --channels interactions --env all --states ew_resource_packs_available --interaction-match '^accordion-pressable$'
$gate = Get-Content .runtime/closed_loop_report/report.json -Raw -Encoding UTF8 | ConvertFrom-Json
$pcRun = Split-Path -Parent $gate.interaction_audit.modes.pc.report
python -X utf8 tools/interaction_audit.py query $pcRun --match btn_dark
python -X utf8 tools/interaction_audit.py inventory --trace --screen '^ew_resource_packs'
D:\Program\Python27\python.exe tools/verify_closed_loop.py --channels fsm --env pc
```

- `--states` 按页面状态 ID 子串筛选，上例同时覆盖折叠和展开场景。`--interaction-match` 只筛选交互审计的 Web 目标，省略时自动检查可操作目标。用 `query` 在分环境报告中反查组件名和皮肤。只需查依赖时，运行 `inventory --trace` 并将其输出目录传给 `query`。
- 默认 `--channels all` 包含 `interactions`。它从官方 DOM 独立发现目标，核对旧清单，采集鼠标默认、悬停、按下或触屏默认、按下状态，在无头端回放并沿命中路径追踪实际组件。旧清单漏登的可操作目标也进入本轮回放。Ch4 FSM 继续检查已有专项状态与操作序列，拖动、取消、动画轨迹、音效等由相应专项用例判定。
- 总报告的 `interaction_audit.modes` 列出分环境报告路径。`discovery` 记录扫描范围、旧清单覆盖和受遮挡等候选项。离线 Harness 为原生 JSON UI 注入的桥接按钮标记为 `external_legacy_bridge`，只作来源记录。分环境 `summary` 分别统计应测、已登记、有真值、已比较、通过的状态数。
- 未命中筛选、显式选中却无法操作、缺图、漏执行、归属未解析或比较失败，都会使总报告的 `summary.interactions_pass` 和 `summary.passed` 为假，命令返回非零。通过范围以选定目标和实际测过的状态为准。

### 4. 集中实机验收

只有以下情况需要实机裁决：网易引擎的原生绘制与合成、物理像素取整、原生命中/遮挡、焦点和输入投递、滚动/拖拽/触屏投递、动态播放与实际声音。按公共原语或组件批次启动受管后台实例，保留实际输入事件、原生树/状态、日志和截图等所需证据。不要在每次颜色、间距或普通业务逻辑修改后机械运行整套实机采集。

实机发现的可复现引擎差异需回到公共适配层，并增加离线回归约束。完整阶段交付时仍执行计划指定的最终实机、逐像素、排印及动态门禁。

## 证据状态

每项在追踪表中分别登记以下状态，禁止用单项结果替代其他层次：

| 状态 | 表示内容 |
|---|---|
| Source traced | 官方实现及适用条件已读并记录来源 |
| Ported | PyreactMC 分支已完成映射 |
| Offline passed | 对应离线断言通过，列出实际覆盖状态 |
| Runtime pending | 尚未验证的网易引擎行为 |
| Runtime passed | 必要的原生行为已在受管实例验证 |
| Pixel/typography passed | 对应场景满足各自视觉门禁 |

一个 T1/T2 只有所有适用门禁均有证据才可标记完成。246 个静态页面场景仅代表其静态基础状态。

## 批次顺序

1. 锁定真值入口、源码路径、路由与依赖。
2. 分析一组共享公共机制的组件。
3. 完成等价移植和离线回归。
4. 集中裁决该批的引擎边界并修复公共根因。
5. 回归受影响 T1/T2 和既有静态基线。
6. 更新追踪、证据索引、缺口和剩余时间。

最终关闭 Checkpoint A 仍遵循 [复核方案](STEP7_REAUDIT_PLAN.md) 的全项门禁和用户审阅流程。
