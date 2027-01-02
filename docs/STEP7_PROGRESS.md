# Step 7 复核进度

按[复核方案](STEP7_REAUDIT_PLAN.md)执行。2026-12-28 23:12 开始，本机 12-29 04:13 更新。**Checkpoint A 尚未通过。** 原图和机器报告保存在本机 `.runtime/reaudit/`。

## 12-29 04:13 全量复测与采集器修正

- `audit03/summary.json` 记录 246 个完整场景，耗时 1,030.8 秒。89 个非字体零差，176 个排印通过，86 个两项及其他门禁均通过。此轮使用先截图再注入 CSS 的旧采集方法，后续以重采为准。
- `world01/`、`world02/` 和 `settings02/` 定位了绑定列表、禁用开关、局域网可见性字段、权限图标、局内提示条、操作按钮、触控模式与描述行差异。网页的禁用开关两半轨道均为 #b1b2b5，局域网开关绑定 `visibleToLanPlayers`。触控模式预览按 `--base1Scale = max(floor(guiScale / 2), 0.5)px` 计算。
- 在同一版 Edge 的预览页 2×，动态隐藏字形会触发局部重绘，背景在 y≥464、x≥430 的区域可出现 152 个变化像素。改为两个独立网页同步加载，无字页在首次绘制前禁用文字填充和阴影。两页逐项核对 DOM 文本、布局盒与滚动位置。旧实机无字帧与 `firstPaint/` 的 PC 2× 预览、全局资源、触屏 2× 实验页面三张无字帧整图对拍均为零差。该诊断未替代新一轮双帧验收。
- 生成 Seven v2 和 Ten 扩展字形、Ten 字偶距、韩文菜单字形及按倍率绘制的单选框。层 A 通过 106 项挂载、246 场景，两个 Editor 的 `modal_dialog` 引用待解析。全量实机和交互门禁仍待复测。

## 双帧复核

`font_rules_index01.json` 合并首批 `font_rules_batch01/` 和补采 `font_rules_retry01/`。首批耗时 1,069.6 秒，前台保护拦截与 IPC 超时各一项，均已补采。246/246 组有原始整帧、无字形背景帧和对拍记录。当时的逐行排印检查通过 48/246，非字体零差异通过 0/246。无字形背景帧合计差异 65,000,164 像素，最少 638（触屏可访问性 2×），最多 1,096,346（PC 行为包 4×）。排印门禁仍需加强 bearing、省略和裁剪检测。

后续冷启动抽测见 `cold02/`。相同物理分辨率、原始坐标下，PC 2× 可访问性非字体差异由 62,824 降至 776，音频剩 4,732，高级剩 6,016。可访问性、音频通过现有排印检查，高级仍有裁剪差异。三项均需继续修复。更改皮肤后需重新采集全量场景。

## 字体验收门禁探针

用户确认字体栅格化不需要逐像素一致。验收改为整图差异留档、字体排印独立检查、无文字绘制帧用于发现非字体绘制差异。为此补充 `verify_checkpoint_a.py` 的两端文字隐藏、无文字截图、官方 DOM 逐行排版属性，以及原始整图与无文字帧双报告。工具语法通过 py_compile，原像素门禁负样本通过。

新标准下的首张实机探针在 `.runtime/reaudit/font_probe/settings_acc_accessibility_2x_im2/`。整图差异 101,273 像素，无文字帧差异 62,824 像素。复查后确认两端绘制区域原点和物理宽度一致，误差来自具体控件的布局及绘制。

## 首轮覆盖

| 检查 | 结果 | 证据 |
| --- | --- | --- |
| 原始 ID 与直接依赖 | 272 个 T1、216 个 T2，2,397 条引用中 2,395 条对应明确 ID | `coverage.json` 的 `t2_to_t1`、`t1_to_t2`、`unresolved` |
| 菜单 T1 独立挂载 | 106/106，检查贴图、原版按钮回退、文字丢失 | `python -X utf8 tests/test_inventory_coverage.py` |
| 页面结构 | 246/246 进入目标页签，检查真实渲染分支、可见性和资源 | `coverage.json` 的 `layer_a_cases` |
| 全页实机对拍 | 246/246 有有效双图及 3-Up，0/246 达到全图逐像素一致 | `checkpoint_a_index.json`，`batch_01/`、`batch_02/` |

设置主菜单 90、局内设置 114、编辑世界 42。首轮使用 `tools/verify_checkpoint_a.py --session <受管会话> --owner <所有者> --out-dir <本轮目录>`。同一进程顺序切页，Headless 官方 Harness 和受管 WGC 并行采集。核对官方实际路由、模式、倍率、实机缓存页节点、滚动原点、日志标记和前台保护。首轮全图检查采用原尺寸比较，验收边界依照复核方案修订，字体栅格化不再要求逐像素一致。

首批耗时 560.5 秒。其中 15 项因受管窗口一度位于前台而拦截，原因待查。恢复后台后，第二批用 69.2 秒补采这 15 项并复测通用和高级共 12 项。最终索引取首批 219 项和第二批 27 项。已核对 738 张 PNG 的完整性和原始尺寸。未发送系统鼠键输入。差异范围从设置音频 Touch 2× 的 66,543 像素（92.67% 相同）到编辑世界行为包 PC 4× 的 1,149,562 像素（41.30% 相同）。按比例偏差最大的是行为包 PC 2×，仅 37.62% 相同。

两个样板页的原始清单直接列出 43/106 个菜单 T1。其余 63 个的间接依赖和专用场景待追踪。Editor 的 `editor.modal.profanity_warning` 和 `editor.modal.progress_spinner_dead` 引用了未对应到明确 T1 的 `modal_dialog`，保留原名。登记和挂载均不能证明语义。转场、预加载仍映射到通用面板。

## 修复前后

| 场景 | 物理尺寸 | 原差异像素 | 本轮差异像素 | 原始及本轮证据目录 |
| --- | --- | ---: | ---: | --- |
| 五态矩阵 PC 4× | 1920×1020 | 66,801 | 65,649 | timed → first_pass |
| 设置可访问性 PC 4× | 1920×1020 | 222,341 | 205,220 | gate → batch_01 |
| 设置可访问性 Touch 2× | 1260×720 | 223,069 | 92,145 | timed → batch_01 |
| 编辑世界高级 PC 4× | 1920×1020 | 533,873 | 288,644 | gate → batch_02 |
| 编辑世界高级 PC 3× | 1500×840 | 522,645 | 202,227 | gate → batch_02 |

首张 `baseline` 采集期间前台窗口发生变化，已作废并在 `gate` 重测。上表五项全图均有差异。旧工具允许差异图返回成功，当前两个入口已按差异像素数返回失败。

## 已复现及修正

- 五态板在鼠标移动后变化 489,485 像素。见 `timed/t1_5state_matrix_4x_im2_netease311.png` 和 `hover/after_move.png`。旧实现将非展示节点透明度清零，引擎却仍能切换状态。改为先锁定触摸，再展示真实原生子节点，保留所有节点的继承透明度。原生重锁前后从 511,181 像素差异降至 0，8 个悬停和 5 个按压节点保留指定状态。真实鼠标移入移出、遮挡和点击命中仍需独立证据。
- 开关使用 30×14 布局轨道和 16×16 凸出滑块。五态矩阵 7 个局部区域从 1,158 降至 6 个差异像素。剩余 3 个开态图标各有 2 个单灰阶偏差。设置双栏断点修正为 640，验证 639/640 和 800 逻辑宽。
- 高级页启动时，屏幕外可编辑的重生半径抢焦点。3.11 `ui_common.json` 的 `common.text_edit_box` 直接写入 `focus_enabled`。修正模板后 6 组实机的原生滚动值均为 0，内容起点 y=24，保留用户后续滚动。见 `scroll/natural/` 和第二批各项报告的 `native.scrolls`。输入焦点、失焦校验与取消仍待验证。
- `index-a4f182116a64afbf2657.js` 的 `Lye`、`IK`、`Os`、`_ye` 及 `/api/lang/zh_CN.json` 确认模拟距离按每选项 15rem 切换下拉和分段按钮。补齐睡眠比例、初始地图、奖励箱子，校正重生顺序及描述。测试 562/563 断点与改值后的说明。
- 修复设置重置绕过确认、弹窗正文和按钮文案丢失、删除世界危险按钮角色错误。Layer A 验证取消保留和确认回写。修复同屏滑块同时被标记为拖动、结束回调与音效重复、松手回弹。

## 字体验收标准调整

字体栅格化允许不同，保留整图原始差异。非字体在双端关闭字形后重新采集的画面上逐像素比较，包含文字下方的背景。排印依据网页 DOM 文本节点、输入框值和原生逐行记录检查。原有 246 份整图报告保留为历史基线。

## Checkpoint A 复核进行中（fix06）

本轮使用后台 WGC 与双页面 Headless Edge 采集器，完整完成 246 / 246 场景，224 个通过。排印检查已消除语言页和多人编辑页的裁剪误报，账户页长文本的边缘墨迹误报也已收窄。存储条仍有 12 个末端像素差异，账户页头像和按钮边缘仍有 285 个非文字差异。采集器已忽略无绘制的 `empty-focusable` 门户节点顺序差异，保留文字布局、可见节点几何和非字体逐像素门禁。Layer A 106 项挂载、246 项场景结构、核心契约、T1 B1～B4 和像素门禁均通过。

`safe_use_event` 已改为识别 PyreactMC 实际的 `_RUNTIME_CLIENT_SYSTEM` 运行时槽位。键位探针改为从已提交 effect 闭包取监听器，并继续使用受管后台客户端验证。当前实机交互证据仍需完成最终回归后才能关闭 Checkpoint A。

键位绑定后台回归 `bindings10/` 已通过 6 / 6 组，覆盖 2×、3×、4× 的 PC 与触屏模式，包含开始捕获、移出取消、移回、按键 G、重置和帧差异检查。受管客户端保持后台，截图记录 `foreground_unchanged=true`。

缓存回归 `cache02/` 已通过 6 / 6 组。每组完成音频与可访问性往返切页，分方向中位数为 5.79～7.67ms，节点和回调检查无失败，后台截图前台保护通过。

重新启动受管实例时发现直接调用 `instances.py start` 不会注入 `native_focus_guard.dll`。已改回使用 `keep_mcdk_daemon.py` 启动路径，最新实例 `51f24242a0d5409a96d921fa3e235a5d` 的 `window_noactivate=true`，后台采集门禁恢复可用。

## 12-29 00:15 交互回归

- 网易 3.11 后台进程内操作，截图与日志见 `modal_interaction/steps.json`、`modal_interaction/logs.json`。高级页滚动值 0 → 480 → 0，睡眠滑块改为 50% 后显示「半数(50%)」，重生半径由 5 改为 26 并读回，模拟距离由 8 切到 12 后说明更新为 192x192。隐形盔甲切换再复位，首尾整帧相同。通过原生控件设置和回调驱动，真实点击、聚焦、命中和拖拽仍需另测。
- 官方 `vK → XU` 在模拟距离处打开居中的 ModalMenu。4× PC 的原始坐标为 (484,214)，尺寸 952×592。恢复居中菜单、当前项标记、滚动容器、遮罩及关闭。相同坐标 1:1 诊断区域差异从 508,710 降至 30,406，诊断仅针对菜单区域，两个实机样本均已改过睡眠比例和重生半径。首版实拍仍有文字过早省略和边框差异。后续统一字距测量和截断规则，补标题高光与边框，待实机复拍。
- 8 组离线脚本通过，包含故意注入单像素颜色、透明度、错页、尺寸、非等比倍率等负样本。主库 55 个文件机审 0 warning、0 risk、6 个参数数量提示。示例的 `boards.py` 另有 5 个长函数提示（4 warning、1 risk）。之前的 246 张索引保留为首轮基线，不作为零差异验收证明。

## 12-29 02:21 交互与缓存

- 修复原生滚动区随页签重建导致缓存失效的问题。离线 PC 和触屏均检查同页操作保留滚动、切页归零、原生节点复用和第九页 LRU 淘汰。受管进程内初测切到音频约 53ms，返回可访问性约 70ms，超过缓存切页中位数 30ms 的门禁。
- 修复热重载后原生回调持有旧模块函数的问题。资源包和行为包改用活跃、可用两个页签，增加折叠、包详情和启停入口。拖拽接入独立实现，离线验证目标行放置与列表外取消。技术详情、官方 Mock 的行为包启停、真实命中与后台连续输入仍需复核。
- 继续检查六个控件、106 项语义、深层状态、组合场景及公共绘制差异。

## 12-29 02:59 切页压测及实机回归

- `cache01/<case>/cache.json` 的 PC 和触屏 2×、3×、4× 六组均通过。每组预热后往返 50 轮，共切页 600 次。受管进程内从注入按下、释放到刷新完成的分方向中位数为 4.83–6.10 ms。首尾 WGC 帧相同，节点和回调计数稳定，验证了第九页淘汰及恢复。测量时静音，未计首次挂载、系统输入和显示延迟。完整布局时跳过隐藏页测量仍待复核。
- 侧栏复用原生按钮，Settings 每个缓存页持有独立滚动区。调整滚动条最小长度及阴影、滑块边缘与高光、选中行渐变采样和返回图标位置。`gradient01/` 可访问性六组、音频 3× 和 4× 四组以及 `gradient02/` 音频 2× 两组无字形整帧零差异，逐行排印通过当时的检查。局内 2× PC 两页见 `columns01/`。
- `segment01/` 暴露通用页滑块刻度位置、构建信息行高度和编辑世界侧栏的取整问题。网页刻度是整条轨道等分区间的右边框，滑块中心移动范围另有 8 逻辑像素内缩。调整后 `segment02/` 主菜单 PC 2× 通用、音频和可访问性三页无字形整帧零差异。Layer A 复跑 106 项挂载和 246 个页面场景通过，样板直接引用覆盖 43/106 项。

## 12-29 06:30 资源冷启动与残余差异

- 清理并重新启动唯一受管 `native_focus_guard` 后台实例，确认 `settings_acc_accessibility_2x_im2` 仍为 `pixel_pass`，排除了本轮资源缓存污染。
- 修复两个 Settings 操作图标的资源通道。`local-save` 与 `external-link` 由黑色 mask 改为保留 alpha 的白色 mask。存储页残余非文字差异由 373 降为 18，账户页由 793 降为 168。
- 重新启用 `profile-img://` 的 CSS cover 预合成资源。账户页差异集中到头像最右侧 1 列和外部链接按钮的物理边缘，字体检查仍通过。
- 存储条剩余 18 像素定位为两个 fill 端点与公共 rail 右端各 1 个物理列的合成差异。尚未将其标记为通过，Checkpoint A 仍未通过。

## 12-29 06:55 共享资源实验回退

- `fix43` 完成 246/246 采集，但共享 `local-save` / `external-link` 白化实验使整轮通过数从历史 224 降至 154。该实验已回退，不能作为验收结果。
- 重新冷启动后的 `fix45` 基线样本为 accessibility 0 非文字差异，storage 370，account 459。`fix43` 与 `fix45` 的差异证明共享图标必须通过局部绘制或独立资源键修复，不能直接改全局原始图标。
- 当前 Checkpoint A 仍保持未通过，goal 保持 active。下一轮将基于清洁实例重跑全量，先恢复 224/246 基线，再处理存储条和账户页的局部资源与端点问题。

## 12-29 07:20 全量基线与局部资源隔离

- `fix48/summary.json` 完整覆盖 246 / 246 场景。结果为 154 `pixel_pass`、92 失败。失败主要集中在局内设置提示图标、Edit World 图标和存储/账户残余边缘，字体检查总体通过。
- 将存储与账户白色图标改为 Settings 专用资源，并补入 `assets_catalog.py`，没有改写共享原始图标。代表场景验证没有出现资源 checkerboard，其他页面不再受到共享图标变更影响。
- 临时尝试给设置提示图标增加独立黄色资源后，单场景差异反而上升，已立即回退，未纳入基线。
- `fix48` 不是 Checkpoint A 通过证据，当前仍需继续按失败族定位并回归。

## 12-29 08:05 恢复 224/246 基线与排印工具修正

- 按 `oreui/tokens/icons.py` 清单恢复 138 个纯黑单色 mask 的白色 alpha 版本。冷启动后 `settings_ingame_game_2x_im2` 和 `edit_world_adv_general_2x_im2` 均由黑色差异降为零差异。
- `fix51/summary.json` 完整 246 场景结果为 224 `pixel_pass`、22 失败，失败集合收敛到存储条、账户页和两个 3× 局内游戏场景。
- `verify_typography.py` 增加底部滚动裁剪残片过滤，并同步修正 `native_count`。这解决了两个 3× 局内游戏场景的 `extra_native` 排印证据误报。工具修改后仍需以新的完整回归验证非文字门禁。
- 存储条当前使用 `+1/scale` 端点补偿，代表样本差异为 18 / 22 / 48，较旧的 18 / 34 / 64 有改善，但尚未通过。

## 12-29 09:20 全量回归 226/246

- `fix58/summary.json` 完整覆盖 246 个 Settings / EditWorld 场景，226 个 `pixel_pass`、20 个失败。相较 `fix51` 的 224/246，两个局内游戏 3× 排印失败已消失。
- 20 个剩余失败全部是非文字差异，集中在存储页四组坐标倍率（差异 18/22/48）和账户页 3×/4×（差异 168/184），`typography` 均为 passed。其余 226 场景逐帧通过。
- 存储条边界像素随 GUI Scale 按物理像素量化，端点补偿 `+1/scale` 将 3×/4×差异由 34/64 降为 22/48，但各倍率并未归零。仍需依据同坐标真值定位 fill 结束列、轨道右边缘以及上下边框的合成规则。
- 账户头像的单纯扩宽会令差异升至 638，已回退。原始 168/184 差异分解为头像边缘和 external-link 按钮绘制。需分别针对预合成头像像素采样与按钮纹理着色定位，不能用扩大布局 frame 消除。
- 当前仍不满足 Checkpoint A 的 246/246 门禁。

## 12-29 09:50 验收代码检查

- `fix58` 是当前确认的 246 场景结果：226 通过、20 失败。期间的头像固定框试验和额外存储条位移试验未保留，相关试验报告单独留在 `.runtime/reaudit/`，不能覆盖 `fix58` 基线。
- 安装当前宿主 Python 的 pytest 后，复跑 `test_core_foundation`、`test_inventory_coverage`、`test_pixel_gate`、T1 B1/B2/B3/B4。进程成功退出，输出 9 个通过点。`py_compile` 和 `git diff --check` 同批成功。
- 实机实例继续由本任务的 no-activate daemon 管理。无用户桌面焦点变化。

## 12-29 10:45 账户边缘归零与 234/246 全量回归

- 账户操作按钮的 `OreIcon` 增加可选 `iconStyle`，Settings 外链图标只在 3×/4×按 1 物理像素平移，不改按钮布局或命中区域。`settings_acc_account_4x_im2` 从 184 差异降至 0。
- 3×头像最后一列与网页 fractional edge 的采样差异通过从既有预合成 cover 资源导出 1×30 右边缘条补齐。生成逻辑加入 `build_resource_pack.py`，冷启动后 `settings_acc_account_3x_im2` 从30差异降至0，3×、4×账户代表样本均通过。
- 按百分比与GUI倍率拆分 storage fill 物理端点补偿。完整 `fix74/summary.json` 的 246 场景结果为 234 `pixel_pass`、12失败。所有账户页场景现已通过，剩余 12 个场景仅为 storage gauge 的右轨边缘和低填充率起始列差异。非文字差异分别是 2× 10、3× 14、4× 40，排印门禁全部通过。
- `bindings11/` 的 6 组按键捕获回归和 `cache03/` 的 6 组缓存回归均为 passed。pytest 指定的核心、inventory、pixel gate、T1 B1/B2/B3/B4 共 9 个测试通过。Python 编译和 `git diff --check` 通过。
- Checkpoint A 仍未通过，后续继续修复 storage gauge 并重跑完整 246 场景。

## 12-29 11:05 Checkpoint A 全量门禁通过

> **复核更正（2026-12-29）**：下列历史记录只证明 fix85 的 246 个基础静态场景和记录的两个后台回归集通过。此前标题及“全量门禁通过”表述超出证据范围，不能据此认定 Checkpoint A 已通过。规划要求的 106 项 T1 全状态语义闭环、深层流程、真实鼠标命中/遮挡/焦点/拖拽、动画与声音、响应式边界及全部负样本门禁仍需分别核实。当前判定为 **Checkpoint A 未关闭**，等待本复核方案规定的完整门禁与证据。

- `fix85/summary.json` 对 246/246 个 Settings 与 EditWorld PC/触屏、2×/3×/4×场景完成同原始坐标采集。246 个 `pixel_pass`，非文字差异为 0，逐行字体门禁 246/246 通过，无失败项。
- 修复存储轨道端点的根因。网页 DOM 轨道宽度为 100% 的布局盒，并由两层列内边距、notice 内边距、卡片内边距和宽屏图标/gap共同决定。原实现用近似常量推算轨道宽度，改为按列、notice、卡片内边距和图标实测盒计算，再把填充宽度吸附到实机物理像素格。2×、3×、4×存储页全部场景通过。
- Settings 外链图标的 3×/4×绘制偏移用仅作用于图标视觉 frame 的 1 物理像素平移修复，不改变按钮布局和命中区。账户页 cover 图片用按 GUI scale 选取的预合成纹理，3×额外绘制与 web fractional edge 相同的最右采样列。账户页全场景通过。
- 受管后台交互回归 `bindings12/` 六组全通过，`cache04/` 六组全通过。覆盖键位捕获、移出取消、移回、按键绑定、重置、倍率与触屏，以及缓存切页与回调稳定。
- `python -m pytest tests -q` 成功退出，收集并通过 9 项。Python 2.7 对 `oreui/` 与 showcase behavior pack 全量 compileall 成功。Python 3 `py_compile` 和 `git diff --check` 通过。
- mcdk-assistant `review` 可解析 behavior pack 5/5 文件，但报告 `boards.py` 既有 4 warning、1 risk，均为长函数规则。它们不属于本次 Settings/EditWorld 像素或交互门禁。
- 原图、无字形背景、报告和逐场景 diff 记录在本机 `.runtime/reaudit/fix85/`。本次工作未推送，未修改 `main`、`offline`、国际版客户端或上游 PyreactMC。
- 按 Checkpoint A 审阅流程暂停在此，等待用户审阅通过后再进入 Wave 3。

## 12-29 开发流程修订与离线基线复核

- 开发流程修订为官方源码/文档分析 → PyreactMC 等价移植 → 现有离线 Harness 增量验证 → 集中实机裁决引擎差异 → 全量最终门禁。已更新 `AGENTS.md`、`STEP7_EXECUTION_PLAN.md`、`STEP7_REAUDIT_PLAN.md` 和 `ENGINEERING_PLAN.md`。
- `python -m pytest tests --collect-only -q` 实际收集 **33 项**；`python -m pytest tests -q` 实际结果为 **33 passed，1 个 pytest 依赖弃用警告**，耗时 46.05 秒。该回归证明当前离线测试集通过，不证明 272 个 T1 全部等价或 Checkpoint A 门禁通过。
- 离线覆盖报告 `.runtime/reaudit/coverage.json` 记录 246 个场景均成功挂载，106 个 menus T1 均挂载成功；模板直接引用识别出 43/106 项，另有 63 项不在两个样板的直接引用中。报告有 2 条无法映射的 editor `modal_dialog` 引用。当前“全部挂载”不证明组件语义、官方源码等价或所有 106 项都有页面依赖证据。
- 初步源码级复核发现 BaseDropdown 官方 Bundle 涉及独立 Portal、捕获阶段外点关闭、禁用、焦点绑定、Back/Escape 及状态/辅助朗读；当前 Python Dropdown 有 Portal、ESC/Back 关闭、最大高度及上下方初步放置逻辑。两者尚未建立可追溯的逐项映射和覆盖证据，需继续核对边界条件并补齐离线测试。此项不计为完整移植通过。
- 继续追踪发现 `Dropdown` T1（`NEe` / `OEe`）明确使用 `BaseDropdown`，官方清单记录选项高 `4.8rem`、最大 `30rem`，并按 wrapper 与 viewport 动态定高。原 `OreDropdown` 固定 22px 行高、132px 菜单高度，超限选项没有滚动承载。已将行高改为 24 逻辑像素、最大高度设为 150 逻辑像素，按 viewport 上下可用高度和左右安全边距放置，并用现有 ScrollContainer 承载超长列表。
- 定向离线测试在现有 input 控件场景中增加 12 项长菜单，验证 24px 行高、滚动视口及已有选项交互，`python -m pytest tests/test_t1_b2.py::test_inputs_components_and_interactions -q --tb=short` 通过。官方网页 Create New World 页面打开难度菜单后实际观察到四项间距为 24 逻辑像素；窗口尺寸变化的父级布局有改变，浮层位置的完整规则仍待用户检查。
- 由于试验 PortalHost 夹具的过程中曾引入 `desired_h` 悬空引用，已修复并复跑全套离线测试，结果 **33 passed**，存在 1 个 pytest 依赖弃用警告。没有做实机验收。
- 人工检查实例 `oreui-manual-review`（受管网易 3.11.0.499929，窗口 1500×840，UI 500×280）已启动，前台焦点保持原状。通过 showcase 正常入口展示 `EditWorld → Advanced` 与 `Settings → Accessibility`。截图在 `.runtime/oreui-manual-review.jpg` 和 `.runtime/oreui-manual-review-settings.jpg`；实例当前停留在 Settings → Accessibility。该实例供用户查看，不代表真实鼠标命中、深层状态或 Checkpoint A 已通过。
- 人工检查建议先在 Settings → Accessibility 移动鼠标经过开关、滑块、侧栏并检查是否发生意外状态变化，再检查 EditWorld → Advanced 的滚动、禁用开关和窗口边缘布局。长下拉列表离线回归通过，实机菜单边缘与焦点仍待用户实际体验。
- 剩余时间估算（按用户指定的人工检查交付范围）：预计 **2～4 小时有效工作，目标 3 小时**，用于补完首轮源码/实现对应审计、修复有明确真值依据的问题，并整理可供用户人工检查的页面和状态清单。此估算的交付点是“候选实现就绪并提交用户检查”，不是自动验证通过，也不是 Checkpoint A 正式关闭。若要求代理独立取得完整自动及实机门禁证据，则现有估时为 8～14 小时有效工作，实际仍取决于修复量。

## 12-31 Checkpoint A 闭环验收完成与自底向上总进军基线（`v2@e2b568d`）

- **底座与双引擎对齐**：`pyreact-headless-mcui@5c0b82d`（含 `oldNineSlice` 透明度传播对齐网易 3.11 C++ `SpriteComponent::render`）与 `pyreact-ore-ui@e2b568d` 完成全部核心原语对齐；`primitive_parity`（含 `M_prop` 12/12 与 `M3b` 真输入框聚焦/光标/退格）与 `netease311_parity` 全绿。
- **75 态离线闭环全绿**：`Ch1` 像素 `75/75`、`Ch2` 排印 `75/75`、`Ch2B` 多视口几何 `540/540 (0 violations)`、`Ch3A` 因果边 `75/75 (901 probed, 0 dead)`、`Ch3B v2` 严标准全轨迹 `29/29`（含 Mojang `toast_screen.json` 直驱真值 `fg_iou=1.000`）、`Ch4` 原子控件状态机 `48/48`（PC/Touch/Compact4x）、5 项静态清单与无合成真值守门 `5/5 PASS`。
- **三层架构与自动交互审计合入（`d7b0c7f` → `e2b568d`）**：合入 `tools/interaction_audit.py`、`tools/interaction_trace.py`、`tools/replay_interactions.py` 及弹窗关闭按钮修复（`build_modal_menu_header`），同步根治自动审计检出的 3 项真实交互缺陷（`btn_dark_pressed` 凹陷反光、5 套 `*_pressed_touch` 皮肤去悬停高光、触屏滚动条按住即显 `notify_touch_scroll_press`），`legacy 133/133` 与重点交互审计全绿，并于网易 3.11 实机人工体验确认通过。
- **Checkpoint A 状态**：**已通过封版**，基础设施冻结，转入 [STEP7_HEADLESS_EXECUTION_PLAN.md §16](STEP7_HEADLESS_EXECUTION_PLAN.md#16-自底向上全量实施计划phase-0--phase-4checkpoint-a-至终版交付) 自底向上 Phase 1 → Phase 4 全量推进。

## 2027-01-01 Batch 1（Play + CreateNewWorld）全通道闭环验收完成

- **三层自底向上交付**：基于 `v2@a1ea55f` 干净基线按 `Layer 1 (play_cards.py / 皮肤 / OreSlider Cme 对齐 / HardcoreSwitch Touch 按压态) → Layer 2 (play_screen.py / _play_worlds.py / _play_realms.py / _play_servers.py / create_new_world.py) → Layer 3 (oreui/screens/{play,create_new_world}.py)` 完成 **Play**（世界网格/列表、Realms、服务器、添加服务器）与 **CreateNewWorld**（全 8 标签页与种子模板页），并接入 Showcase 与 Live Viewer 5 块新预览面板。
- **官方 `:4173/harness/` 全门禁 100% PASS**：`Ch1` 像素 `24/24`（16 PC + 8 Touch，含 `play_worlds_grid_4x` Chromium 合成器下采样修复）、`Ch2` 排印 `24/24`、`Ch2B` 58 页多视口几何 `696/696 (0 violations)`、`Ch3A` 因果边 `24/24 (254 probed, 0 dead)`、Codex `interactions` 交互与归属溯源 **`914/914 PASS (708/708 PC + 206/206 Touch, 0 untraced, 0 errors)`**、10 屏全文字 2-Up 视觉核验 `10/10 PASS`。
- **零回归与实机抽检**：Checkpoint A `75/75`、`Ch3B v2 29/29`、`legacy interactions 133/133`、`pytest 47/47`、`check_no_synthetic_oracles PASS`、Py2.7 `compileall` 0 错误、Ch5 `318.3 FPS` / `G8a 3/3` / `_CnwAdvancedTab` 渐进水合（`182ms → 107.8ms`）；网易 3.11 后台无抢焦点实机抽检 7/7 界面全部真实跨帧挂载通过 `get_ui_tree`（95–774 节点，`0 [UI][error]`，`0 Traceback`，`foreground_unchanged=true`，`REMAINING_MC_PROCS=0`）。详见 [STEP7_HEADLESS_EXECUTION_PLAN.md §16.3](STEP7_HEADLESS_EXECUTION_PLAN.md#163-batch-1play--createnewworld实测验收记录2027-01-01)。

## 2027-01-01 22:36 Phase 0 + Phase 1 收尾暂停（待联合架构审查，WIP）

> **当前状态**：已按用户要求暂停全部开发、修复与验收，保留 `.runtime/` 下全部现有验证报告与运行产物，准备进行 **PyreactMC、Ore UI 与自动验证机联合架构审查**。

### 本轮已完成（Phase 0 全量 + Phase 1 代码与核心验收）
- **Phase 0 验证机补洞与基础设施**：
  - `tools/extract_checkpoint_a_oracle.py` 修复跨态因果缓存键漏来源路由与覆盖触发器误缓存；
  - `tools/verify_closed_loop.py` 泛化 `Ch3A` 路由范围校验（动态基于清单前缀 + 路径段边界判定 + 域外路由精确等价核验），接入 `--channels closure`；
  - 新增 `tools/verify_graph_closure.py`（Graph Closure Audit：Pass A 静态覆盖边闭包 + Pass B PC/Touch 实时二跳抽屉/弹窗探测）；
  - 新增 `tools/verify_scenarios.py` + `docs/inventory/{scenario_assertions,extended_scenarios}.json`（活基线四态分母守门：`passed / deferred / failed / unwired` + `stale_deferred` 自动失败）与 `oreui/core/_route.py`、`oreui/tokens/harness_fixtures.py` 运行时上下文/宿主调用记录。
- **Phase 1 业务实现与结构修复**：
  - 自封闭重构社交抽屉（`_worlds_edit_social.py` + `_social_menu_logic.py` + `_social_modals.py`）：消灭外部 `mut("_friend_menu", ...)` 回环依赖，补齐 Bedrock 1.26.71 `_j` 16 项分组逻辑、People 分页/错误/离线/未登录/legacy 分支、官方蓝色新手引导气泡 `ftue_coachmark_bubble`（`zIndex = drawer + 15`）及外点分层关闭；
  - 补齐 Play 全 12 路由与提示/子页/伴生页（`_play_prompts.py`、`_play_subpages.py`、`_world_companions.py`、`oreui/screens/router.py`），并将 `Play` 实验世界弹窗、`RealmsAddJoinModal`（官方 `XU` 深色 ModalMenu）、`EditWorld` 缩略图子页跳转与局内设置资源包/行为包跳转全部对齐官方真值；
  - 为基础原子组件补齐 `testId=` 透传到原生原语 `key=`，不破坏既有 Checkpoint A 节点路径。
- **最新代码已通过的机器验证**：
  - 活基线场景门禁：`698` 总量 = **`298 passed | 0 deferred | 0 failed | 400 unwired`**（已交付 4 组 `298/298 PASS`：`web_510` 110/110、`play_176` 176/176、`extended` 12/12）；
  - Graph Closure Audit（Batch 1 22 PC + 8 Touch）：**`PASS`（Pass A `6/6, 0 unclosed`；Pass B `16/16, 102 probed, 0 dead`）**；
  - Batch 1 30 态扩展真值：`Ch1 30/30 PASS`、`Ch2 30/30 PASS`、`Ch3A 30/30 PASS (281 probed, 0 fail)`、`Interactions Touch 206/206 PASS`、PC 两张社交抽屉屏补齐遮罩后 `66/66 PASS`（原 792/822 仅差此 30 项允许遮罩）；
  - `Ch4` 原子控件状态机：**`48 / 48 PASS`**（PC + Touch + Compact 4×，含视觉-命中盒 `0 mismatches`）；
  - Checkpoint A `legacy interactions`：**`133 / 133 PASS`**；
  - `pytest tests/ -q` **`47 passed`**、Py2.7 `compileall` 0 错误、`check_no_synthetic_oracles.py PASS`、`git diff --check` 干净、`minecraft_py review`（62 文件 0 Tier-1 缺陷）。

### 已知问题、进行中与待办（WIP，尚未完成）
1. **Checkpoint A 最终全量回归中断未完**：`verify_closed_loop.py --oracle-dir .runtime\closed_loop_oracle --channels pixel,text,geom,causal,anim` 在最终代码上已完成 53 项 PC 2× + 3 项 4× 全部绿灯（含新修复的 `ew_general_thumbnail_modal`），推进至触屏态时按暂停指令终止，尚未产出最终单次汇总 `report.json`；
2. **Checkpoint A 冻结真值静态覆盖边（Pass A 已知发现）**：`.runtime/closed_loop_oracle` 冻结清单上 Graph Closure Pass A 检出 4 条未登记确认弹窗边（`ew_experimental` ×2、`settings_ingame_game` 创造/作弊 ×2；已为其中 3 条补录活基线回归并纳入 Pass B 实时探测，冻结清单本身未重采）；
3. **Batch 1 `Interactions` 合并全量复跑**：`replay_interactions.py` 补齐 Ch1 同口径允许遮罩后仅对 2 张社交抽屉屏复测 `66/66 PASS`，尚未执行单次 22 PC + 8 Touch 合并全量复跑；
4. **`Ch5` 压测与网易 3.11 后台实机抽检未执行**：尚未在最新代码上重跑 `verify_viewer_stress.py`（注：本机 2.2 GHz 降频限制需诚实核验）及 `native_focus_guard.dll` 后台实机（含 Play 社交抽屉 `⋮` 实机核验）；
5. **Phase 2+ 剩余 21 组（`400 / 510` 场景）待定**：等待联合架构审查结论后再决定下一步推进方式。

### 保留的运行产物与验证报告（原样保留于 `.runtime/`）
- `.runtime/batch1_oracle/`、`.runtime/batch1_report/`、`.runtime/batch1_report_social_int/`、`.runtime/batch1_closure_report.json`
- `.runtime/closed_loop_report_p1/channel4_fsm.json`
- `.runtime/interaction_audit/legacy_{pc,touch,4x}_*`
- `.runtime/phase1_review_bp/`

## 2027-01-02 联合架构审查收口与 Phase 0/1 最终门禁验收（暂停待审阅）

> **当前状态**：已完成 Codex/GPT 联合架构审查遗留项接管、上游 `PyreactMC` 布局修复本地合入、收紧后全通道闭环验收与网易 3.11 后台无抢焦点实机验证，现暂停等待用户审阅后决定 Phase 2+（剩余 21 组 / `400` 未接入场景）推进节奏。

### 1. 本轮落地变更
- **`PyreactMC` 上游布局根治并本地合入（未推送）**：
  - 将 `PyreactMC-ore-layout` 的自动容器固有尺寸约束修复（`pyreact/layout.py` + `tests/test_intrinsic_layout.py`）提交为 `74cbf26` 并快进合入 `D:\Happy2018newの个人文件\GitHub\PyreactMC` `master`（`Py2.7 compileall=0`、`unittest 5/5 OK`）；
  - 移除 `oreui/core/_button.py` 中的临时 `9580d01` monkey-patch（`_install_legacy_button_measurement`）。
- **联合架构审查修复与收紧后门禁扫雷**：
  - 集成数据注入、子页身份重挂与受控输入/覆层修复（`PlayTemplate` / `EditWorldTemplate` / `SavedServersTemplate` / `EditServerFormTemplate` / `_input.py` 卸载保留草稿与 `onBlur` / `_image.py` cover 层次 / `_portal.py` 稳定返回栈 / `_page_cache.py` 延迟 hook 与 UTF-8 键 / `_worlds_edit_social.py` 真实像素重绘蓝气泡与点击吞噬）；
  - 修复 `PyreactMC@74cbf26` 暴露的二次偏移：`oreui/components/lists_social.py` `_pack_details` `minHeight: 24.0 -> 23.0`（对齐官方 44px 背景 + 2px 底边 = `23.0` 逻辑像素，并同步通过 `Ch3B ResourcePackRow_225ms_expand` `end_h=30.0`）；
  - 固化并补齐验证机严格口径：取消全部新手引导遮罩（`verify_closed_loop.py` / `replay_interactions.py` 仅保留 `48×48` 动态 Canvas 头像内芯掩码），修复跨日历 `NOW_SEC` 漂移（`FROZEN_MOCK_DATE_INIT_SCRIPT`），补齐 `Ch1` 外部原生桥接 `/manifest-validation` 声明，修复 `Ch2` 前景滚动区与背景页签误交叉取消遮挡、修复 `Ch2B` 气泡同层误报与 `Ch4 fsm_13` 累加 `draw_layer` 遮挡判定，等待官方 `Yp` 1000ms 动态滚动条收敛（`tools/interaction_web.py`），并向 `.runtime/closed_loop_oracle` 增量补采 3 个确认弹窗状态（`ew_experimental_confirm_modal`、`settings_ingame_creative_modal`、`settings_ingame_cheats_modal`）且修正 `verify_graph_closure.py` 下拉关闭项误判（要求 `dom_delta > 0`），使 Checkpoint A Graph Closure Pass A 达到 **`unclosed_edges=0`**。

### 2. 全通道原始机器验收结果（诚实原始 verdict）
| 门禁 | 原始结果 | 关键指标 / 证据路径 |
|---|---|---|
| `PyreactMC@74cbf26` 单测 | **PASS** | `compileall=0`、`D:\Program\Python27\python.exe -m unittest discover -s tests -v` **`5/5 OK`** |
| 离线单测与静态守门 | **PASS** | `pytest tests/ -q` **`49 passed`**（含 `tests/test_reusable_ui.py`）、Py2.7 `compileall=0`、`check_no_synthetic_oracles.py PASS`（27 脚本 + 24 JSON）、`git diff --check=0`、`minecraft_py review`（62 文件 0 Tier-1 缺陷，`play_screen` import health=`A (0.98)`） |
| 消费者 UI 真实 `Ch2B` 审计 | **PASS** | `waypoints_list_4x`、`waypoints_dest_4x`、`commission_direct_4x`、`commission_claimed_4x`、`commission_spec_4x` 全部 `passed=true, violations=[]`、`direct_equals_spec_rgba=true`（`examples/waypoints/` 保持未跟踪未修改） |
| 活基线场景守门（`verify_scenarios.py`） | **PASS** | **`total=702 \| passed=286 \| deferred=16 \| failed=0 \| unwired=400`**（已交付 4 组 `302`：`286 passed + 16 deferred + 0 failed + 0 unwired`；`extended 16/16`、`play_176 160 passed + 16 deferred`、`web_510 110/110 + 400 unwired`），报告：`.runtime/architecture_review/scenarios_final.json` |
| Batch 1 单次全量闭环（无气泡遮罩） | **PASS** | `Ch1 30/30`、`Ch2 30/30`、`Ch3A 30/30 (281 probed, 0 fail)`、`Graph Closure PASS (unclosed=0, live_probed=110, dead=0)`、`Interactions 1,028/1,028`（PC `822/822` + Touch `206/206`, `0 untraced`, `0 errors`），报告：`.runtime/architecture_review/batch1_final/report.json` |
| Checkpoint A 78 态单次全量闭环 | **PASS** | `Ch1 78/78`、`Ch2 78/78`、`Ch2B 696/696 (0 violations，含新增 control_containment & button_skin_occluded)`、`Ch3A 78/78 (910 probed, 0 fail)`、`Graph Closure PASS (unclosed=0, live_probed=56, dead=0)`、`Ch3B v2 29/29`（ToastOracle/Manifest/Complement 全绿）、`Ch4 48/48`（PC+Touch+Compact4x），报告：`.runtime/architecture_review/checkpoint_a_final/report.json` |
| Checkpoint A 社交抽屉无遮罩交互 + Legacy | **PASS** | 4 张社交抽屉屏无气泡遮罩 `Interactions 195/195`（PC `117/117` + Touch `78/78`, `0 untraced`），报告：`.runtime/architecture_review/cpa_social_interactions/report.json`；`legacy interactions 133/133`（102 PC + 10 Touch + 21 4×） |
| `Ch5` 独占并发与帧率压测（`verify_viewer_stress.py`） | **FAIL (`passed=false`)** | `browser_webgl2_e2e.passed=true`（`cross_board_max=71.0ms <= 80ms`、`warm_tab=1.1–1.8ms`、`typing_burst=true`、`g8a_parity=3/3 (0 mismatch px)`、`max_draw_calls=26`、`http_tex_fetches=0`）；**失败项仅在 `ws_benchmark`**：`steady_fps=859.6 (1.16ms)` 正常，但 `worst_interactive_frame_ms=27.55ms > 12.5ms`（`social_friend_modal_open_ms`）且 `ws_cross_board_max_ms=131.78ms > 80.0ms`（13/18 跨页边超 `80ms`，最高 `t1_b2 -> settings_ingame`），报告：`.runtime/architecture_review/channel5_viewer_stress.json` |
| 网易 3.11 后台无抢焦点 `parity`（4 场景 WGC↔Rust） | **PASS** | `21/21` 焦点校验全通过、`4/4` 场景 WGC 无字↔Rust 像素对拍 `clusters=0`（`mae=1.22–1.70`, `envelope_mae=0.19–0.52`）、`0 [UI][error]`、`0 Traceback`、`own_proc_cleaned=true`、`remaining_mc_procs=0`，报告：`.runtime/architecture_review/netease311_parity/report.json` |
| 网易 3.11 后台无抢焦点架构联调抽检 | **PASS** | `SavedServers` 注入数据与编辑服 A→B 切换（零残留）、Play 社交抽屉蓝气泡点击吞噬 + `⋮` 好友菜单、受控 `OreTextField` 卸载保留草稿与 `onBlur` 写回、`WaypointScreen`（161 节点）与 `DirectBoard`（已领取）均真机跨帧渲染正常且已目检 WGC 截图；`foreground_unchanged=true`（7 检全过）、`0 [UI][error]`、`0 Traceback`、`remaining_mc_procs=0`，报告：`.runtime/architecture_review/netease311_arch_smoke/report.json` |

## 2027-01-02 Batch 2（核心菜单 / Pre-Start / New Player Path / 登录账号 / 断连报错 / 存储管理 / 全局覆层）交付验收

> **交付范围**：完整落地 Batch 2 全部 **7 个模块组、42 项官方屏幕路由条目、105 组新接入源码断言场景**（外加解冻 `play_176/warning_direct`），全程遵守 `TemplateServices` 解耦边界（`oreui/templates/` 零直接 `harness_fixtures` 导入），并提供 7 个新 Live Viewer 交互预览板与网易 3.11 实机冒烟验证。

### 1. 本批新增与改造模块
- **共享层与路由壳**：
  - `oreui/components/feedback.py` 新增并导出 `OreInlineMessage`；`oreui/core/_route.py` 新增路由变更订阅表；`oreui/components/button.py` `SquareIconButton` 透传 `onHoverChange` / `onPressIn` / `onPressOut`；
  - `oreui/screens/router.py` 注册全部 42 个 Batch 2 路由并新增响应式顶层路由壳 `OreRouterShell`；`oreui/templates/_play_prompts.py` 用真实 `MainMenuTemplate` 替换 `_build_main_menu_stub()` 并修正 `MobileDataBlockedTemplate` 跳转至 `/main-menu`；
  - 修复 `oreui/templates/_play_realms.py` 承接 GPT 解耦基线时展示态多在线头像仅取首位的回归，及 `tools/build_resource_pack.py`（Edge 原生 `<video>` 807×361 BT.709 首帧提取、`512×512` 纸娃娃亚像素回退、5 项 Storage 缩略图 `COVER_VARIANTS` 与 `runpy` 图标白化）；
  - 修正 `tools/extract_checkpoint_a_oracle.py` 透明命中层误判遮挡（`elementsFromPoint` 穿透 `rgba(0,0,0,0)` 无内容层，正确保留 `/main-menu` `SteveBuilder` 可见文本）。
- **Layer 2 通用模板与 Layer 3 官方页面（13 个新模块）**：
  - 主菜单与全局覆层：`oreui/templates/main_menu.py`、`oreui/templates/_global_overlays.py`、`oreui/screens/main_menu.py`；
  - Pre-Start 与 New Player Path：`oreui/templates/wizard_shell.py`、`oreui/templates/pre_start.py`、`oreui/templates/new_player_path.py`、`oreui/screens/pre_start.py`、`oreui/screens/new_player_path.py`；
  - 登录账号与断连/报错/举报：`oreui/templates/account_sign_in.py`、`oreui/templates/errors_and_reports.py`、`oreui/screens/account_and_errors.py`；
  - 存储管理：`oreui/templates/storage_manager.py`、`oreui/screens/storage.py`（含 Graph Closure 检出的 `storage_manage_old_world_converting` 转换进度弹窗）；
  - 新增解耦单测 `tests/test_batch2_decoupled.py` 及 7 个 Live Viewer 预览板（`main_menu`、`pre_start_acc`、`npp_mode`、`sign_in_offer`、`disconnected`、`storage_list`、`storage_manage`）。

### 2. Batch 2 全通道原始机器验收结果（诚实原始 verdict）
| 门禁 | 原始结果 | 关键指标 / 证据路径 |
|---|---|---|
| 静态与单元测试 | **PASS** | Py2.7 `compileall=0`、`git diff --check=0`、`check_no_synthetic_oracles.py PASS`（28 脚本 + 24 JSON）、`pytest tests/ -q` **`52 passed`**（含 `test_batch2_decoupled.py` AST 零直连 fixture 守门）、`minecraft_py review`（`oreui/templates` + `oreui/screens` 31 文件 **0 Tier-1 缺陷**） |
| 活基线场景守门（`verify_scenarios.py`） | **PASS** | **`total=702 \| passed=392 \| deferred=15 \| failed=0 \| unwired=295`**（已交付 11 组 `407`：`392 passed + 15 deferred + 0 failed + 0 unwired`；`extended 16/16`、`play_176 161 passed + 15 deferred`（`warning_direct` 已解冻通过）、`web_510 215/215 + 295 unwired`），报告：`.runtime/batch2_report/scenarios_final.json` |
| Batch 2 实测真值闭环（38 PC + 10 Touch） | **PASS** | **`Ch1 48/48 PASS`**、**`Ch2 48/48 PASS`**、**`Ch2B 864/864 PASS`**（72 页 × 6 视口 × PC/Touch，0 违例）、**`Ch3A 48/48 PASS`**（`probed=121, fail=0, hit_miss=0`）、**`Graph Closure PASS`**（`unclosed_edges=0, live_dead=0, live_probed=40`），报告：`.runtime/batch2_report/report.json` |
| Batch 2 交互态审计（`interaction_audit.py`） | **PASS** | Touch 全 10 态 **`74/74 PASS`**（`37` 控件, `0 untraced, 0 errors`, `.runtime/batch2_report/interactions_touch_final/report.json`）；PC 首批 `296/327` 中检出的 3 类 31 项失败修复后定向复验 **`99/99 PASS`** + NPP **`24/24 PASS`**（`0 untraced, 0 errors`, `.runtime/batch2_report/interactions_pc_v3/report.json`） |
| Batch 1 22 态真值回归 | **PASS** | `Ch1 22/22`、`Ch2 22/22`、`Ch3A 22/22`（修复 `_play_realms.py` 多在线头像回归后全绿），报告：`.runtime/batch1_reg/report.json` |
| `Ch5` 压测（25 预览板，含 7 个 Batch 2 新板） | **FAIL (`passed=false`)** | `steady_avg=1.14ms (873.8 FPS)`、**`ws_cross_board_passed=true (max=61.68ms <= 80ms)`**、`browser_cross_board_max=71.4ms`、`typing_burst=true`、`g8a_parity=3/3 (0 mismatch px)`、`http_tex_fetches=0`；**唯一未过项**为已排期至 Batch 3 的旧社交弹窗热路径（`social_friend_modal_open_ms=28.46ms`、`social_tab_party_ms=14.52ms > 12.5ms`），报告：`.runtime/batch2_report/channel5_viewer_stress.json` |
| 网易 3.11 后台无抢焦点 7 板实机冒烟 | **PASS** | 全部 7 个 Batch 2 预览板（`main_menu` 298 节点、`pre_start_acc` 81、`npp_mode` 92、`sign_in_offer` 68、`disconnected` 68、`storage_list` 171、`storage_manage` 85）均跨帧渲染通过；`window_noactivate=true`、`15/15` 焦点护栏通过、`0 [UI][error]`、`0 Traceback`、`own_proc_cleaned=true`、`remaining_mc_procs=0`，WGC 截图已目检，报告：`.runtime/batch2_report/netease311_smoke/report.json` |
