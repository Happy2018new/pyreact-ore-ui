# Pyreact Ore UI (`v2`)

面向**网易《我的世界》基岩版 ModSDK + [PyreactMC](https://github.com/EnderWolf006/PyreactMC)** 的全量、**逐像素一致** Ore UI 组件库与界面模板库（`v2` 从零重写分支；历史 `0.1.0` 版本保留在 `main` 分支）。

## 目标与路线

本分支彻底抛弃过去依赖「开游戏截图 + 肉眼比对」的做法，改为以国际基岩版（`1.26.71`）客户端前端包、资源目录与 `Minecraft.Windows.exe` IDA Pro 二进制逆向作为唯一真值源，按 7 个阶段推进：

1. 全量提取国际版 Ore UI 贴图、字体、图集、九宫格与相关代码/外部映射资源；
2. 完整盘点国际版所有基础 UI 元素（集合 **T1**）；
3. 完整盘点国际版所有已通过 Ore UI 实装的界面（集合 **T2**）；
4. 联合 `Mojang/ore-ui` 与 IDA Pro 构建全新的独立离线 Ore UI 框架及真值定标环境；
5. 基于离线框架逐像素实现 **T1** 全量基础元素并提供网页展台；
6. 基于离线框架与 T1 底座无差别将 **T2** 全量界面写成模板并逐像素验收；
7. 借助 `mcdk-assistant` 与 `PyreactMC` 将 T1 底座与 T2 全量界面模板逐像素迁移落地到网易 ModSDK（Python 2.7）。

## 关键文档

- Agent 硬性约束与工作规范：[AGENTS.md](AGENTS.md)
- 7 阶段详细工程安排与进度追踪：[docs/ENGINEERING_PLAN.md](docs/ENGINEERING_PLAN.md)
- Skills 与 MCP 环境配置：[docs/SKILLS_AND_MCP.md](docs/SKILLS_AND_MCP.md)
- 第三方许可与归属声明：[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)、[docs/vendor/](docs/vendor/)

> 本项目使用 PyreactMC 客户端 UI 框架。
