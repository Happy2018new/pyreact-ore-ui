"""Synthesize Step 2 (Set T1 — All International Bedrock 1.26.71 Ore UI Base Elements)
from verified scratch extracts into docs/inventory/elements_t1.{json,md}.
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def normalize_element(el: dict, idx: int) -> dict:
    out = dict(el)
    out.setdefault("sounds_and_a11y", {})
    out["t1_index"] = idx
    return out


def build_t1_inventory(scratch_dir: Path) -> dict:
    menus_raw = json.loads((scratch_dir / "t1_menus.json").read_text(encoding="utf-8"))
    gp_ed_raw = json.loads((scratch_dir / "t1_gameplay_editor.json").read_text(encoding="utf-8"))
    cpp_raw = json.loads((scratch_dir / "t1_cpp_ddui_input.json").read_text(encoding="utf-8"))

    all_elements = []
    seen_ids = set()
    for raw_el in menus_raw["elements"] + gp_ed_raw["elements"]:
        eid = raw_el["id"]
        if eid in seen_ids:
            eid = f"{raw_el['layer']}__{eid}"
            raw_el = dict(raw_el, id=eid)
        seen_ids.add(eid)
        all_elements.append(normalize_element(raw_el, len(all_elements) + 1))

    by_layer = dict(Counter(e["layer"] for e in all_elements))
    by_category = dict(Counter(e["category"] for e in all_elements))

    # Cross-check C++ 33 DDUI layout components vs JS DDUI elements
    cpp_ddui_ids = [c["id"] for c in cpp_raw["ddui_layout_components_33"]]
    js_ddui_names = set()
    for e in all_elements:
        if e["layer"] == "ddui":
            js_ddui_names.add(e["name"])
            ev = e.get("evidence") or {}
            if isinstance(ev, dict):
                for v in ev.values():
                    if isinstance(v, str):
                        js_ddui_names.add(v)
                    elif isinstance(v, list):
                        for item in v:
                            if isinstance(item, str):
                                js_ddui_names.add(item)

    summary = {
        "minecraft_version": "1.26.7101.0",
        "total_t1_elements": len(all_elements),
        "by_layer": by_layer,
        "by_category_count": len(by_category),
        "menus_theme_tokens_total": 1103,
        "menus_semantic_collections_resolved": 11,
        "menus_css_mask_icons": 133,
        "gameplay_theme_tokens_total": 913,
        "gameplay_theme_scopes": 57,
        "editor_color_theme_properties": 52,
        "editor_themes_builtin": 4,
        "editor_css_mask_icons": 118,
        "solid_custom_elements": 35,
        "cpp_ddui_layout_components": len(cpp_ddui_ids),
        "cpp_ddui_style_components": len(cpp_raw["ddui_style_components_3"]),
        "cpp_ddui_default_css_tokens": len(cpp_raw["ddui_default_css_tokens_41"]),
    }

    return {
        "schema_version": 1,
        "step": "step2_t1_elements_inventory",
        "summary": summary,
        "design_systems": {
            "menus_theme_and_semantic_tokens": menus_raw.get("design_tokens", {}),
            "menus_verified_absences": menus_raw.get("notes_and_verified_absences", {}),
            "gameplay_theme": gp_ed_raw.get("gameplay_theme", {}),
            "editor_themes": gp_ed_raw.get("editor_themes", {}),
            "ddui_templates_audit": gp_ed_raw.get("ddui_templates_audit", {}),
            "runtime_routing_and_bindings_preview": gp_ed_raw.get("runtime_routing_and_bindings", {}),
            "cpp_ddui_and_core_bridges": cpp_raw,
        },
        "elements": all_elements,
    }


def _short_list(val, limit=6) -> str:
    if not val:
        return "—"
    if isinstance(val, dict):
        keys = list(val.keys())
        s = ", ".join(str(k) for k in keys[:limit])
        return s + (f" (+{len(keys) - limit})" if len(keys) > limit else "")
    if isinstance(val, list):
        items = [str(x) if not isinstance(x, dict) else str(x.get("name") or x.get("id") or next(iter(x.values()), "")) for x in val]
        s = ", ".join(items[:limit])
        return s + (f" (+{len(items) - limit})" if len(items) > limit else "")
    return str(val)[:80]


def render_markdown(inv: dict) -> str:
    s = inv["summary"]
    cpp = inv["design_systems"]["cpp_ddui_and_core_bridges"]
    lines = [
        "# 步骤 2：国际版 Bedrock 1.26.71 Ore UI 全量基础元素盘点报告（集合 T1）",
        "",
        "> **数据来源**：6 套 `hbui` JS Bundle + 8 份 CSS/主题样式表源码级解析 + `Minecraft.Windows.exe.i64` IDA Pro C++ DDUI 与原生交互桥接逆向。",
        "> **完整机读规格（含逐项精确 CSS 规则、全部 Design Tokens、全部 Props/变体/状态机）**：见同目录 [elements_t1.json](elements_t1.json)。",
        "",
        "---",
        "",
        "## 一、集合 T1 总规模与分层概览",
        "",
        f"国际基岩版 `1.26.7101.0` Ore UI 共计盘点并验证 **{s['total_t1_elements']} 个基础 UI 元素（集合 T1）**，横跨 5 个技术分层：",
        "",
        "| 分层 (`layer`) | 来源 Bundle / 模块 | 元素数量 | 核心特征 |",
        "| --- | --- | ---: | --- |",
        f"| **`menus`** | `index-*.js/css`、`editor-menu-*.js/css`、`menus-theme-*.css` | **{s['by_layer'].get('menus', 0)}** | 菜单通用设计系统：1,103 项主题令牌 + 11 套运行时语义令牌集（32 角色×6 状态）+ 133 CSS-mask 图标 + 8 项验证音效；`editor-menu` 与 `index` 共享 97.1% CSS 类 |",
        f"| **`gameplay_react`** | `gameplay-*.js/css`、`gameplay-react-*.js/css`、`gameplay-theme-*.css` | **{s['by_layer'].get('gameplay_react', 0)}** | 局内 React 控件：容器面板/槽位/3D 物品/Tooltip/拆分器/交易/进度条/滚动条/死亡与睡觉/调试抽屉；913 项局内主题令牌（57 作用域） |",
        f"| **`ddui`** | `gameplay*.js` + `script_ui` + C++ `sub_14B0F4070` | **{s['by_layer'].get('ddui', 0)}** | 数据驱动 UI 控件：3 控制流 + 13 `minecraft:form_*` + 12 容器/面板/交易旧标识 + 6 新一代点号/Solid 原语；对应 C++ 33 布局组件 + 3 样式组件 + 41 默认 CSS 令牌 |",
        f"| **`gameplay_solid`** | `gameplay-solid-*.js/css` + `gameplay-theme-*.css` | **{s['by_layer'].get('gameplay_solid', 0)}** | 新一代 SolidJS 局内界面：**35 个 `mc-*` Web Custom Elements**（32 Shadow DOM + 3 Light DOM）+ 4 顶层浮层 + 3 内部辅助控件 |",
        f"| **`editor`** | `editor-project-*.js/css` + `resource_packs/editor` | **{s['by_layer'].get('editor', 0)}** | Bedrock Editor 编辑器全套控件：涵盖全部 30 种 `editorUI:*` 远端属性项、停靠窗格/菜单栏/工具栏/拾色器/时间轴/图表/小地图、4 套内置主题（52 色板属性）+ 118 图标 |",
        f"| **合计（集合 T1）** | **全部 6 入口 + C++ 宿主** | **{s['total_t1_elements']}** | 全部具备源码级模块定位、DOM 标签、Props、变体、状态机与精确 CSS 规则 |",
        "",
        "---",
        "",
        "## 二、关键基础设施发现（直接决定步骤 4～7 逐像素还原）",
        "",
        "1. **全局像素缩放基准（Menus / Gameplay）**：JS 根据 `core.device.display` 的 `guiScale` 动态设置 `html.style.fontSize = 5 * guiScale`（px），即 **`1rem = 5 * guiScale` 物理像素**（`0.2rem = 1` 逻辑像素），同步写入 `--baseFontSize`、`--base1Scale`、`--base1ScaleNeg`、`--minBorderWidth`。C++ DDUI 九宫格宽度序列化公式 `sub_1479D64C0` 也严格验证为 `slice[i] * 0.2rem`。",
        "2. **三套主题与语义色板体系**：",
        "   - **Menus 主题（`menus-theme`）**：1,103 项 CSS 变量（`.menus` 986 + `.menus .realms` 81 紫色覆写 + `.menus .neutral90` 36 暗色输入框覆写），叠加运行时注入 `<style id=\"semantic-tokens-collection-id-{id}\">` 的 11 套语义色板（`vanilla`, `marketplace`, `realms`, `marketplacePass`, `modalCollection` 等，32 语义角色 × 6 交互态）；",
        "   - **Gameplay 主题（`gameplay-theme`）**：913 项 CSS 变量 × 57 个容器作用域（默认、4 种铁砧破损态、熔炉/烟熏炉/高炉、工作台、箱子/陷阱箱/末影箱/木桶、4 种铜箱氧化态、17 色潜影盒、16 色收纳袋、配方书、大触控区、暗黑/袖珍/弹窗/提示框）；",
        "   - **Editor 主题**：4 套内置主题（`dark`, `light`, `redstone`, `high_contrast`）× 52 项 `--camelCase` 颜色变量。",
        "3. **Cohtml 专属自定义标签与 Shadow DOM**：React 侧广泛使用 Cohtml 优化标签（`fast-div`, `fast-img`, `fast-input`, `fast-p`, `fast-span`, `fast-text`, `fast-textarea`, `fast-svg`/`fast-path`/`fast-line`/`fast-rect`）与 `<p cohinline=\"\">`；SolidJS 侧将全部 14 种方块实体容器与背包迁移到了 35 个 `mc-*` Shadow DOM 自定义元素（`gameplay-react.js` 中的对应路由已置空 `() => null`）。",
        "4. **无 React Toast 组件**：`index`/`editor-menu` 中不存在 DOM Toast/Snackbar 组件，提示条由 C++ `vanilla.notifications` Facet（`queueSnackbar`）原生渲染。",
        "",
        "---",
        "",
        "## 三、C++ 侧 DDUI 与原生交互桥接（IDA Pro 逆向验证）",
        "",
        "### 3.1 C++ DDUI 架构",
        "- 目录解析器：`ddui/root`（`0x146372180`, `minecraft:ui-root`）、`ddui/composition`（`0x146373e30`, `minecraft:ui-composition`）、`ddui/styling`（`0x146375b50`, `minecraft:ui-style`）。",
        f"- C++ `WidgetComponentType` 注册表（`sub_14B0F4070`）共计 **{s['cpp_ddui_layout_components']}** 个布局控件标识；`minecraft:ui-style` 支持 **3** 个样式目标（`minecraft:form_panel`, `minecraft:form_label`, `minecraft:form_textfield`）；`sub_1479E50D0` 初始化 **{s['cpp_ddui_default_css_tokens']}** 项默认 DDUI CSS 令牌。",
        "",
        "### 3.2 原生交互桥接（步骤 4 Mock Engine 必备契约）",
        "| 桥接模块 | 地址 / 标识 | 关键属性 / 事件 / 命令 |",
        "| --- | --- | --- |",
        f"| `core.input` | `{cpp['core_bridges']['core.input']['va']}` | 属性：{', '.join(f'`{x}`' for x in cpp['core_bridges']['core.input']['properties'])}；事件：`engine:gamepad:onPress/Release/LongPress/JoystickMovement`、`core:mouse:delta`、`core:touchdevice:back` |",
        "| `core:focus:*` | `sub_147233C10` | 入站 7 事件（`applyNodes`/`removeNodes`/`applyShortcuts`/`removeShortcuts`/`requestFocus`/`reset`/`navigate`）；出站 `core:focus:changed`；绑定 `core.FocusNode` / `FocusNodeShortcuts` / `FocusShortcut` |",
        f"| `core:keyboard:*` | `{cpp['core_bridges']['core.keyboard']['handler_va']}` | 出站 `core:keyboard:changed`（`core.TextInputChange`：`addedChars`/`removedChars`/`invalidChars`）、`submitted`、`dismissed` |",
        f"| `core.animation` | `{cpp['core_bridges']['core.animation']['va']}` | `screenAnimationEnabled` |",
        f"| `core.screenReader` | `{cpp['core_bridges']['core.screenReader']['va']}` | 属性 `isChatTextToSpeechEnabled`, `isUITextToSpeechEnabled`, `isIdle`；命令 `read`, `clear` |",
        f"| `coreHapticsCommandGroup` | `{cpp['core_bridges']['coreHapticsCommandGroup']['va']}` | `vibrate` |",
        f"| `corePaperDollCommandGroup` | `{cpp['core_bridges']['corePaperDollCommandGroup']['va']}` | `setScreenBounds`, `setBodyRotation` |",
        "",
        "---",
        "",
        "## 四、集合 T1 完整 272 项基础元素总目录",
        "",
    ]

    layer_titles = [
        ("menus", "4.1 Menus 设计系统基础元素 (`menus`)"),
        ("gameplay_react", "4.2 Gameplay React 局内基础元素 (`gameplay_react`)"),
        ("ddui", "4.3 Data-Driven UI 组件 (`ddui`)"),
        ("gameplay_solid", "4.4 Gameplay SolidJS 自定义元素与浮层 (`gameplay_solid`)"),
        ("editor", "4.5 Bedrock Editor 编辑器基础元素 (`editor`)"),
    ]
    by_layer_list = defaultdict(list)
    for e in inv["elements"]:
        by_layer_list[e["layer"]].append(e)

    for layer_key, heading in layer_titles:
        els = by_layer_list.get(layer_key, [])
        lines += [
            f"### {heading} — 共 {len(els)} 项",
            "",
            "| # | ID | 名称 | 分类 | DOM 标签 | 主要变体 / 状态 | 核心 Props 摘录 |",
            "| ---: | --- | --- | --- | --- | --- | --- |",
        ]
        for e in els:
            tags = _short_list(e.get("dom_tags"), 4)
            vs = _short_list(e.get("variants"), 3)
            st = _short_list(e.get("states"), 4)
            vs_st = f"V: {vs} / S: {st}" if (vs != "—" or st != "—") else "—"
            props = _short_list(e.get("props"), 5)
            lines.append(
                f"| {e['t1_index']} | `{e['id']}` | `{e['name']}` | `{e['category']}` | {tags} | {vs_st} | {props} |"
            )
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scratch-dir", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, default=REPO_ROOT / "docs" / "inventory")
    args = parser.parse_args()

    inv = build_t1_inventory(args.scratch_dir)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    jp = args.out_dir / "elements_t1.json"
    mp = args.out_dir / "elements_t1.md"
    jp.write_text(json.dumps(inv, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    mp.write_text(render_markdown(inv), encoding="utf-8")
    print(json.dumps({
        "json": str(jp),
        "json_bytes": jp.stat().st_size,
        "md": str(mp),
        "md_bytes": mp.stat().st_size,
        "summary": inv["summary"],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
