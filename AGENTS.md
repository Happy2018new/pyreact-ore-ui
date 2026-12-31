# Pyreact Ore UI v2 — Agent 工作规范与硬性约束

本文件定义 `pyreact-ore-ui` (`v2` 分支) 从零重写过程中的**最高约束、质量红线、分析真值源、工具链入口与阶段推进纪律**。所有参与本仓库开发的 Agent 必须严格遵守；详细的 7 阶段实施细则与进度追踪见 [docs/ENGINEERING_PLAN.md](docs/ENGINEERING_PLAN.md)，步骤 7（ModSDK / PyreactMC 逐像素重铸）的权威执行细则见 [docs/STEP7_EXECUTION_PLAN.md](docs/STEP7_EXECUTION_PLAN.md)，**当前生效的 M0→M3 无头驱动执行方案、范围边界（仅 PC 鼠标 + 触屏，排除手柄/Focus）与双模型防呆契约见 [docs/STEP7_HEADLESS_EXECUTION_PLAN.md](docs/STEP7_HEADLESS_EXECUTION_PLAN.md)**。

---

## 1. 终极目标与不可妥协的红线

1. **最终交付物**：面向**网易《我的世界》基岩版 ModSDK + PyreactMC（Python 2.7 / JsonUI）**的全新 Ore UI 组件与界面库：
   - **基础设施底座（集合 T1）**：国际基岩版 Ore UI 已定义的**全部**基础 UI 元素、设计令牌（颜色/字号/间距/边框/九宫格/动效）与全量贴图/字体资源；
   - **全量页面模板（集合 T2）**：国际基岩版已通过 Ore UI 实装的**全部**实质页面/抽屉/弹窗/局内界面，统一实现为结构清晰、数据解耦、可直接复用的界面模板；
   - 让未来的开发者与 AI 能直接基于本库底座与页面模板，快速编写原生质感的 Ore UI 风格网易 Mod 界面。
2. **逐像素一致红线（Pixel-Perfect）**：
   - **禁止**退回旧版（`main` 分支）那种「开游戏截图 + 肉眼/像素猜样式」的逆向方式；所有视觉、布局、间距、切片、字号、字体度量、颜色、交互状态与动效必须来自**国际版客户端源码/资产 + IDA Pro 二进制逆向**的一手真值。
   - **步骤 5（T1 离线 Web）、步骤 6（T2 离线 Web）与步骤 7（网易 ModSDK `PyreactMC` 实机渲染）中，非字体绘制均按原始物理像素逐像素比较。字体栅格化允许不同。**
   - 字体另验家族、字号、字重、advance/bearing、基线、字距、行高、换行、省略和裁剪。始终保存未经处理的整图对照和差异指标。需检查非字体绘制时，在双方各自隐藏文字绘制，保留原布局和文字区域背景，生成独立底图并按原坐标比较。文字属性、逐元素字形边界、捕获原点和隐藏层范围写入报告。
   - 禁止缩放比较图或以整块文字控件区域遮罩误差。客户区或 UI 绘制原点不一致时先查清坐标来源；分别保存原图并记录差异。不得搜索偏移或裁去透明边距来宣称通过。
3. **无差别全覆盖红线**：
   - **集合 T1**（全部基础元素）与 **集合 T2**（全部实装界面，包括菜单、设置、创建/编辑世界、存储、好友、个人资料、局内界面、商城、Realms、Editor 等）均必须**无差别全量盘点、无差别全量写成模板**。非字体绘制逐像素一致，字体按排印标准验收。不得未经用户同意擅自裁剪或跳过。
4. **按阶段逐一推进**：
   - 严格按 `docs/ENGINEERING_PLAN.md` 中的步骤 1 → 7 依次执行；每完成一个阶段产出明确可验证的成果与文档记录，再进入下一阶段。

---

## 2. 本机真值来源与外部参考路径

| 资源 | 路径 / 来源 | 角色说明 |
| --- | --- | --- |
| 国际基岩版客户端（1.26.71） | `D:\Program\Minecraft` | 一手贴图、字体、`data\gui\dist\hbui\` 前端 bundle/路由/主题/图集及 `data\resource_packs\` 外部贴图真值源（**只读，严禁修改**） |
| 国际版 IDA Pro 数据库 | `C:\Users\Happy2018new\Desktop\Server\Minecraft.Windows.exe.i64` | C++ 宿主（Cohtml/Gameface 资源协议、Facets/Queries/Actions、路由注册与门控、Data-Driven UI 桥接）逆向真值源 |
| Mojang 开源基础设施 | `https://github.com/Mojang/ore-ui` | `@react-facet/*`、`@mojang/react-gamepad` 等基础框架参考（可能滞后或不完整，必须以 `hbui` + IDA 为准补全） |
| PyreactMC 运行时 | `d:\Happy2018newの个人文件\GitHub\PyreactMC` | 网易 ModSDK 声明式 UI 运行时与上游技能来源（**只读引用，不向其写项目代码**） |
| 历史参考分支 | 本仓库 `main` 分支 | 旧版 `0.1.0` 实现，仅供少量 ModSDK 踩坑经验/部署方式参考，**禁止直接照搬旧版非逐像素一致的样式与组件代码** |

> **关键架构认知**：国际版 Ore UI 是「`data/gui/dist/hbui` Web 前端 Bundle（含 React/Solid/CSS/Theme/Atlas）+ `Minecraft.Windows.exe` C++ Cohtml 宿主与 Facets」双端架构。步骤 1～6 必须联合分析两者，不能只看其一。

---

## 3. 已安装工具链、Skills 与 MCP 入口

所有工具安装详情见 [docs/SKILLS_AND_MCP.md](docs/SKILLS_AND_MCP.md)。

- **IDA Pro MCP**：通过已挂载的 `ida-pro-mcp` / `idalib` 分析 `Minecraft.Windows.exe.i64`（操作前先阅读 `ida-reversing` 技能；注意尊重用户可能已打开的 GUI IDA 会话，避免损坏数据库锁）。
- **mcdk-assistant MCP（v0.2.8）**：
  - 已安装至 `C:\Users\Happy2018new\.gemini\tools\mcdk-assistant\v0.2.8\mcdk-assistant.exe`，并已注册到全局 `~/.gemini/config/mcp_config.json`（server 名：`mcdk-assistant`）。
  - 提供 `minecraft_docs`、`minecraft_py`、`minecraft_ui`、`minecraft_sapi`、`minecraft_nbt`、`minecraft_model`、`minecraft_animation`、`minecraft_pixelart` 8 组工具。
  - 若当前对话尚未重新加载 MCP 工具列表，直接使用本仓库 stdio 客户端兜底：
    `python -X utf8 tools/mcdk_docs.py <tool_name> --command "<cmd>"`
- **MCDevTool（MCDK v1.6.1）**：已安装在 `%USERPROFILE%\.pyreact-debug\tools\mcdk\v1.6.1\mcdk.exe`，供 `.agents/skills/pyreact-debugging/scripts/` 拉起受管网易开发端实例执行实机 UI 树查询、真实输入模拟与截图验收。
- **已安装技能（`.agents/skills/`，同时镜像至 `~/.gemini/config/skills/`）**：
  - PyreactMC（commit `9580d01`）：`pyreact-ui-building`、`pyreact-debugging`（保留 `instances.py` 的 Windows junction 顺序修复）。
  - mcdk-assistant（`v0.2.8`）：`mc-search`、`mod-workflow`、`ffi-cache`、`hash-key`、`next-opt`、`py-except`、`py-init`。

---

## 4. 开发与验收铁律

### 4.0 源码等价移植与离线优先
- 按三层组织 UI 并追踪依赖：**基础组件**提供可复用的绘制和行为，**UI 模板**组合组件，**最终 UI** 按路由和业务状态组合模板，也可直接使用基础组件。复用 T1/T2 清单、页面状态 ID 和现有追踪结果。
- AI 在提取阶段主动读官方源码、资产与宿主分支，确定变体、适用状态和操作路径，补齐可执行的期望与场景。主题字段只提供候选线索。验证机在运行时独立发现官方 DOM 目标，自动采集、回放、比对、报告遗漏并返回退出码。AI 依据证据修复源头，禁止用模型判断放行。
- 每个组件和页面编码前，先阅读国际版 `hbui` 的实现、样式、主题、资源及依赖，查清 Props、默认值、状态、事件、动画、音效、边界条件和生命周期；涉及宿主能力时结合 IDA、ModSDK 文档和 PyreactMC 源码。
- 将已确认的官方规则直接移植到 PyreactMC。官方实现已有的边界行为应在编码阶段完成，例如下拉定位、视口约束、滚动裁剪、外点关闭、焦点及尺寸变化处理。平台差异需依据实际接口记录适配决策。
- 日常开发优先使用现有离线 PyreactMC Harness 与 Rust 无头验证机。沿组件、模板、最终 UI 的实际依赖增量回归。运行 `tools/verify_closed_loop.py --channels interactions` 核对真实命中归属与状态覆盖，配合已有 FSM、布局、事件、动画、声音及生命周期验证。命令与报告解读见[日常开发流程](docs/STEP7_DEVELOPMENT_WORKFLOW.md)。
- 实机集中验证离线环境不能裁决的网易引擎行为，包括真实命中、遮挡、焦点、原生输入、绘制合成、物理像素、触屏投递及动态播放。最终逐像素、排印和交互门禁保持本文件原标准。
- 证据需标明源码分析、离线验证和实机验证的实际范围。静态页通过不得表述为深层状态、真实交互、动画、声音或 Checkpoint A 全部门禁通过。

### 4.1 逆向与离线还原阶段（步骤 1～6）
- 所有资产、T1 元素、T2 界面必须落盘为结构化清单（`docs/inventory/` 下的 JSON + Markdown），做到来源可追溯（精确到文件、模块、路由或符号地址）。
- `offline/` 中的离线 Ore UI 框架、Mock Engine/Facets、T1 展台与 T2 界面模板展台必须支持**离线打开网页直接交互浏览**，不依赖启动国际版游戏本体。
- 原始游戏大文件与运行时截图输出放在 `.runtime/` 或直接挂载读取 `D:\Program\Minecraft`，不把原始大体积提取产物提交进 Git。

### 4.2 ModSDK / PyreactMC 迁移阶段（步骤 7）
- **先查资料再写代码**：凡涉及 ModAPI、事件、枚举、JsonUI 属性、绑定、九宫格或网易独占差异，必须先通过 `mc-search` / `mcdk-assistant` 查询确认，禁止编造字段或凭印象猜测。
- **遵循 `pyreact-ui-building` 规范**：
  - 游戏内代码（`oreui/`、`examples/` 游戏侧脚本）必须**严格兼容 Python 2.7**（带 `# -*- coding: utf-8 -*-`、避免 Py3 语法、注意 `str`/`unicode` 与网易机审规则，含 `key=`/`ref=` 的文件顶部添加 `# pylint: disable=unexpected-keyword-arg,E1123`，闭包变量捕获用 `functools.partial` 替代默认参数 lambda）。
  - 复用宿主模组已有 `PyreactMC` 运行时，不创建第二套运行时；遵守客户端/服务端 import 边界。
  - 遵循 `mod-workflow`、`ffi-cache`、`hash-key`、`next-opt`、`py-except`、`py-init` 的代码质量与性能约束，修改后通过 `minecraft_py` 的 `review` 子命令自检闭环。
- **日常开发闭环**：逐项执行 [`docs/STEP7_DEVELOPMENT_WORKFLOW.md`](docs/STEP7_DEVELOPMENT_WORKFLOW.md) 的源码分析 → 等价移植 → 离线增量回归 → 集中实机裁决流程；该流程减少重复实机迭代，不改变最终实机验收门禁。
- **实机逐像素验证**：通过 `pyreact-debugging` 拉起受管网易开发客户端，在严格对齐的分辨率与整数 `guiScale` 下截图，与离线真值渲染做自动化逐像素 diff。保留整图原始差异，非字体绘制差异必须定位根因并清零，字体按第 1 节的排印标准验收。

### 4.3 仓库与权限纪律
- 默认在 `v2` 分支开发，未经用户明确要求不推送（no `git push`），不修改 `main` 分支。
- 涉及第三方资产权利与 `PyreactMC` 自定义许可（必须保留 `本项目使用 PyreactMC 客户端 UI 框架` 归属陈述与 `docs/vendor/` 许可文件）时，必须严格保留合规声明。
