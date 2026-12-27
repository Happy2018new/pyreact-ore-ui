# Skills 与 MCP 环境配置记录

更新日期：2026-12-27（`v2` 分支初始化）。

## 1. 已安装的 MCP Server

### mcdk-assistant (`v0.2.8`)
- **来源**：`https://github.com/GitHub-Zero123/mcdk-assistant/releases/tag/v0.2.8`（`mcdk-assistant-windows-x64.zip`）
- **本机安装位置**：`C:\Users\Happy2018new\.gemini\tools\mcdk-assistant\v0.2.8\`
  - 完整版：`mcdk-assistant.exe`（8 个工具：`minecraft_docs`, `minecraft_py`, `minecraft_ui`, `minecraft_sapi`, `minecraft_nbt`, `minecraft_model`, `minecraft_animation`, `minecraft_pixelart`）
  - 轻量版：`mcdk-asst-lite.exe`（3 个工具：`minecraft_docs`, `minecraft_py`, `minecraft_sapi`）
- **全局 Antigravity MCP 注册**：`C:\Users\Happy2018new\.gemini\config\mcp_config.json`
  ```json
  {
    "mcpServers": {
      "mcdk-assistant": {
        "command": "C:\\Users\\Happy2018new\\.gemini\\tools\\mcdk-assistant\\v0.2.8\\mcdk-assistant.exe",
        "args": ["--stdio"]
      }
    }
  }
  ```
- **仓库内 Stdio CLI 兜底入口**：[tools/mcdk_docs.py](../tools/mcdk_docs.py)（自动探测上述路径，也支持 `--exe` 与 `MCDK_ASSISTANT_EXE`）：
  ```powershell
  python -X utf8 tools/mcdk_docs.py list_tools
  python -X utf8 tools/mcdk_docs.py minecraft_docs --command "help"
  python -X utf8 tools/mcdk_docs.py minecraft_py --command "help"
  python -X utf8 tools/mcdk_docs.py minecraft_ui --command "help"
  ```

### MCDevTool / MCDK (`v1.6.1`)
- **用途**：启动受管网易开发端游戏实例、提供实机 UI 树查询、真实输入模拟、截图与代码热执行（与 `mcdk-assistant` 资料/审查 MCP 是两套独立程序）。
- **本机安装位置**：`%USERPROFILE%\.pyreact-debug\tools\mcdk\v1.6.1\mcdk.exe`（已就绪）。
- **调用入口**：`.agents/skills/pyreact-debugging/scripts/`（见 `references/setup.md`）。

### IDA Pro MCP (`ida-pro-mcp`)
- 已安装于 `~/.gemini/config/plugins/ida-pro-mcp`，配合内置技能 `ida-reversing` / `idapython` 分析 `C:\Users\Happy2018new\Desktop\Server\Minecraft.Windows.exe.i64`。

---

## 2. 已安装的 Skills（共 9 项）

所有技能同时部署于：
1. **仓库内**：`.agents/skills/`（随 `v2` 分支版本控制）
2. **本机全局**：`C:\Users\Happy2018new\.gemini\config\skills\`（跨工作区自动发现）

| 技能名称 | 来源与版本 | 职责说明 |
| --- | --- | --- |
| `pyreact-ui-building` | `EnderWolf006/PyreactMC` (`9580d01`) | PyreactMC 架构、Primitive/Composite 完整参数表、Style/Props 规范与机审约定 |
| `pyreact-debugging` | `EnderWolf006/PyreactMC` (`9580d01`) | MCDK 受管实例启动、Fiber 树读取、真实键鼠/触屏模拟、截图与回归编排（保留本仓库 `instances.py` 的 Windows junction 迁移顺序修复） |
| `mc-search` | `GitHub-Zero123/mcdk-assistant` (`v0.2.8`) | 先查资料库再写 ModAPI / JsonUI / 原版资源代码 |
| `mod-workflow` | `GitHub-Zero123/mcdk-assistant` (`v0.2.8`) | 网易 Mod Python 开发强制工作流、端侧边界与审查门控 |
| `ffi-cache` | `GitHub-Zero123/mcdk-assistant` (`v0.2.8`) | 避免高频重复跨 C++/Python FFI 查询 |
| `hash-key` | `GitHub-Zero123/mcdk-assistant` (`v0.2.8`) | 高频字典/集合键设计与哈希优化 |
| `next-opt` | `GitHub-Zero123/mcdk-assistant` (`v0.2.8`) | 生成器/迭代器查询优化 |
| `py-except` | `GitHub-Zero123/mcdk-assistant` (`v0.2.8`) | 禁止吞异常与滥用宽泛 `try/except` |
| `py-init` | `GitHub-Zero123/mcdk-assistant` (`v0.2.8`) | Python2 Mod 模块初始化与依赖组织规范 |

> 注：旧版基于「游戏截图肉眼比对」的 `bedrock-ore-reference` 技能与 `better-building-editor` 遗留的 `projection.md` 已在 `v2` 分支清理移除。第三方许可证副本保留在 [docs/vendor/](vendor/)。

---

## 3. 3.11 基础设施实测记录与踩坑备忘

已在 **NetEase 3.11.0.499929**（`D:\MCStudioDownload\game\MinecraftPE_Netease\3.11.0.499929\Minecraft.Windows.exe`）完成全链路验证（`PyreactMC 9580d01` + `MCDevTool v1.6.1` + `mcdk-assistant v0.2.8`），以下两条实测坑点务必遵守：

1. **在 Antigravity 中启动受管游戏实例必须用守护任务（`IsDaemon: true`）**：普通 shell 命令返回后宿主会回收 Job Object 下的子进程树，会连带杀掉 `instances.py start` 拉起的 `mcdk.exe` 与 `Minecraft.Windows.exe`。启动实例时必须以 `IsDaemon: true` 执行 `instances.py start` 并在脚本尾部 `Wait-Process -Id $info.mcdk_pid` 保持托管，结束测试时再调用 `instances.py stop` 正常退出。
2. **`mcdk-assistant` 的 Windows 路径约定**：
   - `command` 参数内的 Windows 路径必须使用正斜杠 `/`（反斜杠会被 `command_parser` 转义）。
   - `minecraft_py` 完整支持含中文/日文的路径（如 `D:/Happy2018newの个人文件/...`）；`minecraft_ui --file` 当前对含非 ASCII 字符的绝对路径无法打开文件，涉及该路径的 JSON UI 诊断/查询请改用 `--content` 传入 JSON 文本或纯 ASCII 临时路径。

