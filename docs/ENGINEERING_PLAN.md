# Pyreact Ore UI v2 工程安排与分阶段实施计划

本文档记录 `pyreact-ore-ui` (`v2` 分支) 的完整 7 阶段工程规划、每阶段分析方法、目录结构、产物规格与验收标准。硬性约束与行为红线见根目录 [AGENTS.md](../AGENTS.md)。

---

## 一、目标架构与目录规划

UI 按三层组织。**基础组件**封装单控件的外观和交互，**UI 模板**把组件组合成可复用布局，**最终 UI** 在具体路由和数据下组合模板与直接使用的组件。T1/T2 继续记录官方元素和页面的覆盖范围。通过现有页面状态 ID、模板与组件调用链追踪依赖，按改动范围回归。见 [Step 7 日常开发流程](STEP7_DEVELOPMENT_WORKFLOW.md)。

```text
pyreact-ore-ui/ (branch: v2)
├── AGENTS.md                   # 最高工作规范、红线与工具链入口
├── README.md                   # 项目概览与阶段状态
├── docs/
│   ├── ENGINEERING_PLAN.md     # 本文档：7 阶段实施计划与进度追踪
│   ├── SKILLS_AND_MCP.md       # Skills 与 MCP 安装/配置/验证记录
│   ├── inventory/              # 步骤 1～3 结构化产出（JSON + Markdown）
│   │   ├── assets.json         # 全量资产清单（hbui + C++ 外部映射资源 + 图集 + 九宫格 + 字体）
│   │   ├── assets.md           # 资产盘点报告
│   │   ├── elements_t1.json    # 集合 T1：全量基础 UI 元素规格
│   │   ├── elements_t1.md      # T1 基础元素总目录
│   │   ├── screens_t2.json     # 集合 T2：全量实装界面与路由/Facet 依赖清单
│   │   └── screens_t2.md       # T2 实装界面总目录
│   └── vendor/                 # 第三方许可（PyreactMC、mcdk-assistant）
├── offline/                    # 步骤 4～6：离线 Ore UI 框架、原版 Mock 宿主、T1/T2 网页展台与像素对拍
├── oreui/                      # 步骤 7：基于 PyreactMC（Python 2.7）的 T1 组件底座 + T2 界面模板
├── resource_pack/              # 步骤 7：转换后的贴图、九宫格、序列帧、字体图集与 JsonUI 模板
├── examples/                   # 步骤 7：网易 ModSDK 可运行示例（T1 组件库 + T2 页面模板演示）
├── tests/                      # Python 2.7 契约测试、资产管线测试、逐像素回归验收测试
├── tools/                      # 逆向提取辅助、资源转换/打包、部署脚本、mcdk_docs.py 与像素验收工具
└── .agents/skills/             # 仓库内置开发与调试技能
```

---

## 二、阶段进度总览

| 阶段 | 名称 | 状态 | 核心产出 |
| --- | --- | --- | --- |
| **0** | 前置准备（切换 `v2` 分支、安装 Skills/MCP、确立工程约束） | 已完成 | `v2` 分支、`mcdk-assistant` v0.2.8 MCP、9 项 Skills、`AGENTS.md`、本计划 |
| **1** | 国际版 Ore UI 全量贴图、资源与代码文件盘点 | 已完成 | `docs/inventory/assets.{json,md}`、`tools/extract_step1_assets.py` |
| **2** | 集合 T1：国际版 Ore UI 全量基础元素盘点与规格提取 | 已完成 | `docs/inventory/elements_t1.{json,md}`（272 项全量 T1 元素） |
| **3** | 集合 T2：国际版 Ore UI 全量实装界面盘点 | 已完成 | `docs/inventory/screens_t2.{json,md}`（216 项 T2 界面 + C++ 114/103/49 总注册表） |
| **4** | 全新完整离线 Ore UI 框架 + 原版离线 Mock 渲染定标 | 已完成 | `offline/`（9 协议网关 + 原版 347 Schema 0 报错 Harness + 独立 TS/React 框架与中文工作台 + `generated/` + 步骤 7 资产管线抢跑） |
| **5** | 集合 T1 全量基础元素离线实现与网页展台（逐像素验收） | 已完成 | `offline/src/components/`（272 / 272 全量 T1 元素，0 TS 报错，0 断图/404/原生滚动条）+ 中文交互展台 |
| **6** | 集合 T2 全量实装界面模板离线实现与网页展台（逐像素验收） | 已完成（已冻结为只读基准） | `offline/src/templates/`（216 / 216 模板）+ 原版 Harness 双模式全量设置页 + [步骤 7 前全量质检报告](PRE_STEP7_AUDIT.md)（全门禁绿灯） |
| **7** | 基于 MCDK + PyreactMC 重写 `pyreact-ore-ui`（逐像素验收） | 进行中，Checkpoint A 待验 | [执行规范](STEP7_EXECUTION_PLAN.md) · [全量重新审计](STEP7_REAUDIT_PLAN.md) · [进度与证据](STEP7_PROGRESS.md) |

---

## 三、分阶段详细安排

### 步骤 1：国际版 Ore UI 全量贴图、资源与相关代码文件盘点
- **目标**：找出国际基岩版（`D:\Program\Minecraft`，当前 `1.26.7101.0`）中 Ore UI 使用到的**全部**贴图文件、字体、动画、音频/本地化及相关代码/配置文件，不遗漏任何通过 C++ 映射进来的外部资源。
- **方法**：
  1. 静态全量扫描 `D:\Program\Minecraft\data\gui\dist\hbui\`：
     - 全部 HTML 入口（`index.html`、`gameplay.html`、`gameplay-react.html`、`gameplay-solid.html`、`editor-menu.html`、`editor-project.html`）；
     - 全部 JS/CSS bundle、主题样式表（`menus-theme-*.css`、`gameplay-theme-*.css`）、`atlas.json` 及图集位图、631+ `assets/`（PNG/JPG/JPEG/GIF/SVG/WebM）、`fonts/`、路由表 `routes*.json`。
  2. 解析全部 JS/CSS 中出现的资源 URL、自定义协议（如 `coui://`、`hbui/`、相对路径、动态拼接路径、atlas 引用、9-slice CSS `border-image-slice` 等）。
  3. 使用 IDA Pro 分析 `Minecraft.Windows.exe.i64` 中的 Cohtml / Gameface 资源处理器（ResourceHandler / FileSystem / 虚拟路径挂载 / 动态生成贴图 / 纹理与字体提供器 / 本地化文本注入），找出所有指向 `data/resource_packs/`、`data/fonts/`、`data/skin_packs/` 等外部目录的映射路径。
- **验收标准**：产出 `docs/inventory/assets.json` 与 `docs/inventory/assets.md`，每个资源均有唯一 ID、源路径、类型、尺寸、SHA-256、引用来源（CSS/JS/C++ 符号）及九宫格/图集切片元数据，无悬空或未解析引用。

### 步骤 2：集合 T1 — 全量基础 UI 元素盘点与规格提取
- **目标**：通过联合分析 `hbui` 全部 JS/CSS bundle 与 IDA Pro 二进制，找出国际版目前已定义的**所有**可出现在 Ore UI 中的基础元素/组件（包括按钮、复选框、开关、单选、滑块、进度条、输入框、下拉框、分段控件、页签、卡片、列表项、手风琴、徽标、标签、横幅、弹窗、抽屉、滚动条、提示、图标/图集/焦点框、网格槽位、Data-Driven UI 原语、Editor 专用基础控件等），记作**集合 T1**。
- **方法**：
  1. 解包/反混淆还原 `index`、`gameplay`、`gameplay-react`、`gameplay-solid`、`editor-menu`、`editor-project` 六套 bundle 的模块依赖图，识别底层设计系统包与公共组件目录（区分 React 组件与 Solid 组件）。
  2. 结合 IDA Pro 核对 C++ 侧通用 UI 能力（如原生文本输入、剪贴板、音效触发、手柄/触屏/键鼠输入状态、Data-Driven UI 节点类型定义 `DataDrivenUI` / `CustomForm` / `OreUI` 原语）。
  3. 提取每个 T1 元素的**精确规格**：DOM 层级、Flexbox/Grid 盒模型、精确像素尺寸与内边距、CSS 自定义属性（Design Tokens）、九宫格/边框立体阴影、字体/字号/字重/行高/字距、全部状态机（default / hover / pressed / focused / disabled / selected / error 等）及过渡动效。
- **验收标准**：产出 `docs/inventory/elements_t1.json` 与 `docs/inventory/elements_t1.md`，覆盖全部 6 个入口中出现的基础元素，每项均有源码模块定位与完整视觉/状态规格。

### 步骤 3：集合 T2 — 全量实装界面盘点
- **目标**：找出国际版目前已经通过 Ore UI 框架实际实现的**所有**实质界面（全屏页面、子页签视图、全局抽屉、模态弹窗、局内 HUD/交互界面、Data-Driven 界面、Editor 界面等），记作**集合 T2**。
- **方法**：
  1. 完整解析 `routes.json`、`routes-react.json`、`routes-solid.json` 及各 JS bundle 内的路由定义、嵌套子路由、条件弹层与模态视图。
  2. 使用 IDA Pro 逆向 `Minecraft.Windows.exe.i64` 中的 Ore UI Router、Screen Factory、Facet Registry 与 Feature Flag / Toggle 门控逻辑，确认是否存在未直接列在 `routes*.json` 或受实验开关控制的实装界面，以及每个界面绑定的全部 C++ Facets / Queries / Actions。
  3. 建立 `T2 界面 ↔ 入口 HTML ↔ 路由 ↔ 依赖 Facets ↔ 使用到的 T1 组件` 映射关系表。
- **验收标准**：产出 `docs/inventory/screens_t2.json` 与 `docs/inventory/screens_t2.md`，不遗漏任何实装界面，全部纳入后续无差别复刻范围。

### 步骤 4：构建全新、完整、最新的离线 Ore UI 框架
- **目标**：联合 `https://github.com/Mojang/ore-ui`、步骤 1 资产、`hbui` 运行时内核与 IDA Pro 逆向得到的完整 C++ 宿主/Facet 协议，构建一个全新、完整、最新的离线 Ore UI 框架，无需打开游戏即可离线精确渲染。
- **架构要求**：
  1. **真值定标层（Original Bundle Mock Harness）**：
     - 完整模拟 Gameface/Cohtml 的 `window.engine` 桥接（事件触发、Facet 绑定、Resource 路由、本地化解析、字体与缩放配置），使原版 `hbui` 六套 bundle 可以直接在本地无头浏览器/网页中离线跑通并截图作为**零误差像素基准**；
     - 显式校准并处理 Cohtml 与现代 Chromium 的渲染差异（如 `guiScale` 整数倍缩放、字体渲染/抗锯齿与基线、九宫格切片、Flexbox 像素舍入），确保离线真值图与游戏内实际画面逐像素一致。
  2. **全新独立 Ore UI 框架内核（`offline/`）**：
     - 整合并升级 `Mojang/ore-ui` 理念（Facet 响应式状态、主题与 Design Tokens、Router、国际化、无障碍/焦点导航、输入模式切换键鼠/触屏/手柄），补齐开源版缺失和过时的全部最新特性；
     - 资产加载器直接对接步骤 1 的全量资产表，支持 `guiScale` 切换、实时尺寸标尺与自动化逐像素对比工具。
- **验收标准**：在本地启动离线服务即可渲染核心框架与主题系统，且原版 Harness 能稳定加载主要入口并输出确定性像素截图。

### 步骤 5：实现集合 T1 全量基础元素 + 网页展台（逐像素验收）
- **目标**：逐一分析集合 T1 每个基础元素的代码实现，使用步骤 4 的全新离线 Ore UI 框架完整实现全部 T1 元素，并提供交互式网页展台供审查。
- **交付与验收**：
  - 覆盖 T1 的全部元素、全部变体（variant/size/density）与全部交互状态（default/hover/pressed/focused/disabled/selected）；
  - 网页展台支持：按分类筛选、实时切换状态/主题/`guiScale`/输入模式/中英文案、查看精确盒模型尺寸与令牌、一键叠图对比（Side-by-Side / Onion-Skin / Pixel Diff）；
  - **自动化逐像素验收**：每个 T1 元素在所有关键状态下与步骤 4 真值渲染图做自动逐像素比对，达到**逐像素一致（0 误差）**后标记验收通过。

### 步骤 6：将集合 T2 全量实装界面写成模板 + 网页展台（逐像素验收）
- **目标**：逐一分析集合 T2 每个实装界面的代码实现，基于步骤 4 框架与步骤 5 的 T1 底座，**无差别**将 T2 全部界面实现为结构干净、数据与表现解耦的**界面模板**，并在网页展台中可交互查看。
- **模板化设计要求**：
  - 所有页面模板通过清晰的 `props` / `Mock Facet Data` 驱动，剥离 Xbox Live / PlayFab / 商城联网耦合，但**完整保留其视觉布局、交互态与可配置数据槽位**，便于未来 AI 和开发者直接复用；
  - 网页展台支持：完整 T2 导航目录、按模块/路由跳转、预设多组典型 Mock 状态（空列表/长列表/多存档/不同设置项/背包物品等）、视口分辨率与 `guiScale` 切换；
  - **自动化逐像素验收**：T2 所有界面模板与步骤 4 原版真值渲染图做逐页自动化像素比对，达到**逐像素一致（0 误差）**。

### 步骤 7：借助 MCDK 与 PyreactMC 迁移重写 `pyreact-ore-ui`（逐像素验收）
- **目标**：以步骤 4 官方原版 Harness 为唯一视觉基准，结合官方资产、宿主逆向成果与 T1/T2 清单，在 `v2` 分支完成 ModSDK 库重写。通过 `mcdk-assistant` 查证接口并审查代码，通过 `pyreact-debugging` 完成后台实机验收。
- **开发闭环**：编码前追踪国际版 `hbui` 组件、样式、主题、资产和依赖，将 Props、布局公式、状态、事件、焦点、动画、音效、边界条件和生命周期等价转写到 PyreactMC。日常复用离线 `tests/pyreact_harness.py` 做增量结构化回归。MCDK 实机集中裁决离线模型无法证明的网易引擎绘制、命中、焦点、输入、触屏及动态播放行为。最终实机门禁不变，静态截图通过不代替深层状态和真实交互证据。详细流程见 [STEP7_EXECUTION_PLAN.md](STEP7_EXECUTION_PLAN.md#15-源码等价移植与离线优先开发流程)。
- **关键工程攻关**：
  1. **确定性资产转换管线（`tools/` → `resource_pack/`）**：
     - 全量纹理去重与稳定语义命名（不依赖 webpack hash）；
     - 精确转换全部 CSS 九宫格切片（JsonUI `nineslice_size` 左/上/右/下，`SetImageAdaptionType` 左/右/上/下）、多层像素边框与状态图；
     - 精确烘焙原版字体（`hbui/fonts/`）与中文补充字体图集，锁定字形宽度、基线与行高；
     - GIF/WebM/SVG 等 Web 专属资源按帧率与整数倍像素无损转换为 ModSDK 支持的 PNG / UV 序列帧动画。
  2. **T1 底座库（`oreui/`）**：
     - 严格兼容 Python 2.7 与网易机审规则，完整复用宿主 `PyreactMC` 运行时；
     - 全部 T1 基础元素与设计令牌 1:1 映射步骤 5 的规范，解决 JsonUI 与 Flexbox 在整数 `guiScale` 下的 1px 边界/圆整/点击偏移/裁剪细节。
  3. **T2 全量界面模板（`oreui/screens/` 或 `oreui/templates/`）**：
     - 无差别完整迁移步骤 6 的全部 T2 界面模板，提供清晰、类型一致、AI 友好的声明式 Python API，并附带完整示例 Demo（`examples/`）与 API/集成文档。
  4. **实机自动化逐像素验收**：
     - 运行 `minecraft_py review` 完成结构性静态审查清零；
     - 运行 Python 2.7 契约测试与资产校验；
     - 使用 `pyreact-debugging` 拉起受管网易开发客户端，固定窗口尺寸与整数 `guiScale`（核验 `GetScreenSize()` 与 `GetScreenViewInfo()` 一致），逐组件（T1）、逐页面（T2）采集无损截图并与离线真值图执行**自动化逐像素 diff**，修复每一处残余像素误差直至验收达标。
