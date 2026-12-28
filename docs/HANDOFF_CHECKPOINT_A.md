# Step 7 交接文档（Wave 2.2 → Checkpoint A 现场保存）

> **仓库**：`d:\Happy2018newの个人文件\GitHub\pyreact-ore-ui`（当前分支 `v2`）  
> **总设计方案**：[STEP7_EXECUTION_PLAN.md](STEP7_EXECUTION_PLAN.md)（严格作为唯一执行规范）  
> **保存时间**：2026-12-28 22:17

---

## 1. 硬约束（接手必读）

1. **只适配 PC（`inputMethod=2`）与触屏（`inputMethod=1`）**，跳过手柄适配（所有按钮 `$focus_enabled: false`）。
2. **唯一视觉真值**：官方离线 Harness `http://127.0.0.1:4173/harness/<entry>?route=...`（严禁参考 Step 6 `offline/src/templates/*.tsx`）。
3. **100% 纯后台无侵入调试**：必须通过 `tools/keep_mcdk_daemon.py`（内置 `native_focus_guard.dll` + 补丁 `mcdk.exe`）与 `native_wgc_capture.exe` 截屏；严禁将游戏置前或模拟系统鼠键。
4. **零作弊同分辨率像素比对**：使用精确整数 `guiScale=S` 分辨率，禁止缩放/裁剪/搜索平移/遮挡文字或图标；必须输出 `exact_tol0_pct` 并按 **1:1 物理像素局部放大裁剪图** 人工核对（不能只看整图百分比）。
5. **只读边界**：严禁修改 `offline/`、`D:\Program\Minecraft`、`PyreactMC`、`better-building-editor`、`main` 分支，严禁 `git push`。
6. **代码规范**：Python 2.7 兼容、`# -*- coding: utf-8 -*-`（无 BOM）、组件/模板禁用 `unicode_literals`、纯 ASCII `key`/`native_path`、循环内用 `functools.partial`、`minecraft_py review` `0 error / 0 warning / 0 risk`、保留 `本项目使用 PyreactMC 客户端 UI 框架` 声明。

---

## 2. 已完成并通过验证的模块

### Wave 0 & Wave 1（底座资产、字库、音效、核心原语）
- **官方真值与双模数据**：`oreui/tokens/harness_fixtures.py`（18 段完整数据，含 19 页签双模 `settings_main_zh` / `settings_ingame_zh`、`worlds_list_zh`、`world_editor_zh`、`resource_packs_zh`、`sound_config`）。
- **九宫格预合成皮肤 + 作用域 `OreUI.json`**：`tools/build_skin.py` 生成 121 张零光晕/无元数据 PNG 皮肤与 19 个 `OreUI.*` 模板（`resource_pack/ui/OreUI.json` + `PyreactBase.json` + `_ui_defs.json`）。
  - 注意：`SetImageAdaptionType("originNineSlice", (L, R, T, B))` 参数顺序是 **左、右、上、下**，而 JSON UI `"nineslice_size"` 顺序是 **[左, 上, 右, 下]**；`_patch_img()` 已自动完成转换。
  - `OreUI.slider` 已彻底覆写 `slider_bar_default` / `slider_bar_hover`，消除了原版 `common.slider_border` 16px 灰框与 `transparent_grey` 0.5 灰蒙版，并采用外层 `paddingHorizontal=8.0` + 内部轨道 `["100% + 16px", 6]` 实现滑块严密内缩行程（实机 `exact_tol0 = 99.98%`）。
  - `OreUI.input` 的 `display_text` 采用 `alpha=0.0, $text_alpha=0.0, locked_alpha=1.0, $locked_text_alpha=1.0` + `(not #text_edit_selected) -> #enabled` 绑定（参考 `better-building-editor` 做法），在未聚焦时 100% 隐藏原生文字、聚焦时恢复原生输入，彻底消除叠字。
- **双字重分级活字排版引擎**：`tools/build_typography.py`、`oreui/tokens/typography.py`、`oreui/core/_text.py`（59 张图集 PNG，像素/平滑双模板池分离；已修复热重载后 `OreString` 失效问题与 `rgba(0,0,0,0.30)` 阴影透明度）。
- **四通道隔离音效**：100 条 `pyreact_ore.*` 音效定义，避免原生按钮双重点击音。
- **16 项原生核心底座**：`oreui/core/` 全部落地，`tests/test_core_foundation.py` **8/8 门禁全部 PASS**。

### Wave 2.1 & 2.2（`menus` 106 项 T1 组件 + 实机五态矩阵）
- `oreui/components/` 11 个模块 + `oreui/components/t1_registry.py`（`MENUS_T1_REGISTRY` **106/106** 全量挂载通过）。
- `minecraft_py review oreui/`：**55 文件，`0 error / 0 warning / 0 risk`**（5 条框架签名 `hint`）。
- **实机五态矩阵 `t1_5state_matrix`（`1920×1020` @ 精确 `4.0000×`，PC `inputMethod=2`）**：
  - 汇总指标：`exact_tol0_pct = 96.59%`、`tol2 = 97.95%`、`tol12 = 98.22%`、`MAE = 1.392`、`pearson_r = 0.981`、`edge_f1 = 0.9581`、`ui_error_count = 0`、`traceback_count = 0`、`missing_magenta_pixels = 0`。
  - 分区 1:1 实测：`Slider 100%` (`99.98%`, MAE `0.01`)、`Inputs ReadOnly+Editable` (`97.18%`)、`Segmented + Dropdown` (`97.10%`)、`Switches 7-state + Copy 3-state` (`96.53%`, MAE `1.07`)、`Play 3-state` (`93.85%`)、`Header Right Social` (`93.35%`)、`Realms 3-state` (`90.99%`)、`Header Title` (`90.05%`)。
  - 12 处文字纵向居中偏差全部在 `0.0 ~ 0.38` 逻辑像素以内；证据图位于 `.runtime/wave2_t1_matrix/`（含 3-Up 与全部 `zoom_*.png`）。

### Wave 2.3（`EditWorld` 与 `Settings` 整页模板 — Layer A 已过，Layer B 收尾中）
- `oreui/templates/worlds_edit.py`（`EditWorldTemplate`）：全部 7 页签 + 资源包/行为包「显示详细技术信息」非空子页 + 社交抽屉 + 缩略图选择弹窗 + 删除确认弹窗。
- `oreui/templates/settings_screen.py`（`SettingsTemplate`）：双模数据驱动（主菜单 15 页签 / 局内 19 页签），支持 `state=0/1/2`、确认弹窗、`KeybindRow`、`ControlModePreview`、`StorageGauge`、`GamertagCard`、`BuildInfoRow`、`GammaCalibrationBar`、`LanguageOptionRow` 与 `OrePageCache` 8 页 LRU。
- Layer A 测试：7 个 `EditWorld` 页签 + Pack Technical Details 子页 + 15 个主菜单设置页签 + 19 个局内设置页签 + 640×360 宽屏断点全部通过。
- 最新实机 4× 3-Up 基线（`.runtime/checkpoint_a/`）：
  - `settings_acc_4x_im2_diff_3up.png`：`exact_tol0_pct = 88.65%`、`MAE = 5.183`、`pearson_r = 0.9114`、`edge_f1 = 0.7971`（0 UI 错误）。
  - `edit_world_adv_4x_im2_diff_3up.png`：`exact_tol0_pct = 72.74%`、`MAE = 15.985`（左栏与顶栏几乎全黑，右栏因初始滚动偏移导致未回顶，见下方 #1）。

---

## 3. 已知未决问题与精确排查线索（接手直接从这里开始）

### Checkpoint A 收口清单（修完以下 4 项即可向用户交付 Checkpoint A）
1. **`EditWorld` 右栏挂载后自动滚动到中部（`生物战利品`..`重生半径`）**：
   - 现象：`settings_acc`（无 `text_edit_box`）挂载在顶部，`edit_world_adv`（第 15 行含可编辑 `OreTextField` `重生半径`）挂载后滚动条跑到中部。
   - 已加代码：`oreui/core/_scroll.py` 在 `apply_layout` 首次调用 `SetScrollViewPercentValue(0)`，但未生效（推测在引擎完成首次布局或 `text_edit_box` 自动聚焦之前执行）。
   - 建议方向：在 `mcdk.py exec` 中读取 `sv.GetScrollViewPercentValue()` / `GetScrollViewPos()`，确认是被延迟 1 tick 的引擎布局重置，还是 `edit_box` 触发滚动；可用下一 tick 延迟回顶或在 `OreUI.input` 上排查默认聚焦行为。
2. **PC 滚动条滑块宽度偏细（实机 `2px` vs 官方 `6px`）**：
   - 根因已定位：`PyreactBase.json` 的 `scrollBase` 设置了 `"$scroll_size": [2, "100%"]`，`OreUI.scroll` 与 `OreUI.scroll_mouse_only` 继承后未覆写。
   - 修法：在 `tools/build_skin.py` 中给 `OreUI.scroll` 和 `OreUI.scroll_mouse_only` 增加 `"$scroll_size": [6, "100%"]`，重新生成后 `--reload-jsonui` 即可与官方 6px（4× 下 16px 白芯）精确对齐。
3. **`OreOptionPanel` 右侧 `OreSwitch` 偏移（左偏 `1px`、下偏 `1px`）**：
   - 实测坐标（4× 物理像素）：Official `Switch1 X=[1756..1875] Y=[412..475]`；我方 `X=[1752..1871] Y=[416..479]`。
   - 修法：`oreui/components/containers.py` 中 `OreOptionPanel` 调整 `paddingRight=11.0` 并平衡 `paddingTop=5.0, paddingBottom=5.0`（或让开关容器垂直上移 `1px`），同时核对文本 `y` 不偏。
4. **`EditWorld` 缩略图与 `EditImage` 角标微偏 + 补跑多缩放/触屏/局内设置验收**：
   - 核对 `EditWorld` 缩略图 `id://world-2` 裁切比例与左下 `EditImage` 按钮偏移（约 `1px`）。
   - 补跑 `EditWorld` & `Settings` 的 `3×`（`1500×840`，PC）、`2×`（`1280×720` 或 `1260×720`，PC & Touch `inputMethod=1`）、局内设置 `settings_ingame`（`inGame=1`）3-Up 对拍，以及 IPC 实测 `< 30ms` 缓存页签切换和资源包技术详情子页回退。
   - **所有图都必须做分区 1:1 物理像素放大核对**，达标后向用户展示 3 张 3-Up 对比图并等待 Checkpoint A 确认。

### 后续 Wave 3 & Wave 4（Checkpoint A 用户确认后执行）
- **Wave 3（Step 8）**：补齐剩余 166 个 T1（`gameplay_react` 36 + `gameplay_solid` 42 + `ddui` 34 + `editor` 54）到 `oreui/components/{gameplay,ddui,editor}.py` 与 `t1_registry.py`（`272/272`）+ Checkpoint B 五态实机对拍。
- **Wave 4（Step 9）**：落地全量 216 个 T2 路由到 `oreui/templates/` 与 `t2_registry.py`、`tests/test_inventory_coverage.py`（272/272 + 216/216）、拆分 `examples/showcase_addon/behavior_pack/oreui_showcase/boards.py` 遗留的 5 个长函数告警、多入口整页 3-Up 抽检、50 轮防泄漏压测。

---

## 4. 常用恢复与验证命令（Windows PowerShell 5.1）

```powershell
# 1. 启动官方离线 Harness（唯一视觉真值，端口 4173）
python -X utf8 offline/server/server.py --host 127.0.0.1 --port 4173

# 2. 启动纯后台受管网易 3.11 实例（零前台抢焦）
python -X utf8 tools/keep_mcdk_daemon.py `
  --project "d:\Happy2018newの个人文件\GitHub\pyreact-ore-ui\examples\showcase_addon" `
  --owner oreui-v2 --preset ui `
  --game-exe "D:\MCStudioDownload\game\MinecraftPE_Netease\3.11.0.499929\Minecraft.Windows.exe" `
  --wait 150

# 3. 修改皮肤或 OreUI.json 后重新生成
python -X utf8 tools/build_skin.py

# 4. Layer A 底座 8 项门禁
python -X utf8 tests/test_core_foundation.py

# 5. Layer B T1 五态矩阵（含 1:1 分区 zoom 裁剪；改了 OreUI.json/皮肤时加 --reload-jsonui）
python -X utf8 tools/verify_t1_5state_matrix.py --session "<session.json>" --owner oreui-v2

# 6. Layer B 整页 3-Up 像素验收（4x=1920x1020, 3x=1500x840, 2x=1260x720）
python -X utf8 tools/verify_pyreact_pixel.py --session "<session.json>" --owner oreui-v2 `
  --board edit_world_adv --harness-route "/edit-world/world-2/advanced" `
  --client-size 1920x1020 --gui-scale 4 --input-method 2 --animations 0 --in-game 0 `
  --out-dir ".runtime/checkpoint_a" --strict-logs
```
