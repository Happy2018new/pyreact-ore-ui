"""Synthesize Step 3 (Set T2 — All International Bedrock 1.26.71 Ore UI Implemented Screens)
from verified scratch extracts into docs/inventory/screens_t2.{json,md}.
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def build_t2_inventory(scratch_dir: Path) -> dict:
    menus_raw = json.loads((scratch_dir / "t2_menus.json").read_text(encoding="utf-8"))
    gp_ed_raw = json.loads((scratch_dir / "t2_gameplay_editor.json").read_text(encoding="utf-8"))
    cpp_raw = json.loads((scratch_dir / "t2_cpp_router_facets.json").read_text(encoding="utf-8"))

    all_screens = []
    seen_ids = set()
    for raw in menus_raw["screens"] + gp_ed_raw["screens"]:
        sid = raw["id"]
        if sid in seen_ids:
            sid = f"{raw['module_group']}__{sid}"
        seen_ids.add(sid)
        entry = dict(raw, id=sid, t2_index=len(all_screens) + 1)
        all_screens.append(entry)

    by_group = dict(Counter(s["module_group"] for s in all_screens))
    by_entry = dict(Counter(s["entry_html"] for s in all_screens))
    by_status = dict(Counter(s["implementation_status"] for s in all_screens))

    # Cross-check C++ hardcoded gameplay routes vs JS T2 screens
    js_routes_all = {s.get("route_pattern") for s in all_screens if s.get("route_pattern")}
    cpp_gp_only = [
        r for r in cpp_raw["cpp_gameplay_route_table_23"]
        if r not in js_routes_all and not any(
            s.get("route_pattern") == "/gameplay/block-actors/:id" and r.endswith("/" + s["id"].replace("_", "-"))
            for s in all_screens
        )
    ]

    # Collect unique facets/queries referenced across all T2 screens
    js_facets_used = sorted({
        f for s in all_screens for f in (s.get("facets_and_queries") or []) if isinstance(f, str)
    })

    total_sub_tabs = sum(len(s.get("sub_tabs_or_variants") or []) for s in all_screens)

    summary = {
        "minecraft_version": "1.26.7101.0",
        "total_t2_entries": len(all_screens),
        "by_implementation_status": by_status,
        "by_entry_html": by_entry,
        "by_module_group": by_group,
        "total_sub_tabs_and_variants": total_sub_tabs,
        "unique_facets_queries_referenced_in_js": len(js_facets_used),
        "cpp_legacy_facets_registered": len(cpp_raw["legacy_facets_114"]),
        "cpp_modern_queries_registered": sum(len(v) for v in cpp_raw["modern_queries_103"].values()),
        "cpp_command_groups_registered": len(cpp_raw["command_groups_49"]),
        "cpp_gameplay_route_table_entries": len(cpp_raw["cpp_gameplay_route_table_23"]),
        "cpp_gameplay_routes_not_in_js_solid_or_gameplay": cpp_gp_only,
    }

    return {
        "schema_version": 1,
        "step": "step3_t2_screens_inventory",
        "summary": summary,
        "menus_metadata": menus_raw.get("metadata", {}),
        "gameplay_editor_metadata": gp_ed_raw.get("metadata", {}),
        "solid_global_overlays_and_models": gp_ed_raw.get("solid_global_overlays_and_models", {}),
        "editor_architecture_reference": gp_ed_raw.get("editor_architecture_reference", {}),
        "external_navigation_targets": gp_ed_raw.get("external_navigation_targets", {}),
        "cpp_router_and_facet_registries": cpp_raw,
        "screens": all_screens,
    }


def _short(val, limit=5) -> str:
    if not val:
        return "—"
    if isinstance(val, list):
        items = []
        for x in val:
            if isinstance(x, dict):
                items.append(str(x.get("name") or x.get("tab") or x.get("id") or x.get("value") or next(iter(x.values()), "")))
            else:
                items.append(str(x))
        s = ", ".join(items[:limit])
        return s + (f" (+{len(items) - limit})" if len(items) > limit else "")
    return str(val)[:80]


def render_markdown(inv: dict) -> str:
    s = inv["summary"]
    cpp = inv["cpp_router_and_facet_registries"]
    lines = [
        "# 步骤 3：国际版 Bedrock 1.26.71 Ore UI 全量实装界面盘点报告（集合 T2）",
        "",
        "> **数据来源**：3 份路由清单（`routes.json` / `routes-react.json` / `routes-solid.json`）+ 全部 6 套前端 JS Bundle 路由/面板/弹窗源码解析 + `Minecraft.Windows.exe.i64` IDA Pro C++ Router / 特性门控 / Facet & CommandGroup 总注册表逆向。",
        "> **完整机读清单（含逐页路由、子页签枚举、依赖 Facets、使用到的 T1 组件及 C++ 全部 114 Facets + 103 Queries + 49 CommandGroups）**：见同目录 [screens_t2.json](screens_t2.json)。",
        "",
        "---",
        "",
        "## 一、集合 T2 总规模与分布",
        "",
        f"国际基岩版 `1.26.7101.0` Ore UI 共盘点出 **{s['total_t2_entries']} 个界面/路由/面板/弹窗条目**（含 **{s['total_sub_tabs_and_variants']}** 个已核实的子页签/变体状态），覆盖全部 6 个 HTML 入口：",
        "",
        "### 1.1 按实现状态统计",
        "| 状态 (`implementation_status`) | 数量 | 说明 |",
        "| --- | ---: | --- |",
        f"| `implemented` | **{s['by_implementation_status'].get('implemented', 0)}** | 完整实装页面、方块实体容器界面、全局抽屉、编辑器面板与弹窗 |",
        f"| `variant_of_route` | **{s['by_implementation_status'].get('variant_of_route', 0)}** | 同一宿主路由下的具体内置模板或模式视图（如 `minecraft:custom_form` / `message_box` / `mc_custom_form` / 编辑器模式层） |",
        f"| `redirect` | **{s['by_implementation_status'].get('redirect', 0)}** | 路由重定向条目（跳转至规范路由） |",
        f"| `alias` | **{s['by_implementation_status'].get('alias', 0)}** | 路由别名条目 |",
        f"| `stub` | **{s['by_implementation_status'].get('stub', 0)}** | 源码确认空桩（`gameplay-react` 2 条已迁往 Solid、`pause-menu/debug-drawer` 发布版剥离、1 条菜单空桩、1 条编辑器未引用死代码弹窗） |",
        "",
        "### 1.2 按 HTML 入口统计",
        "| 入口文件 (`entry_html`) | 条目数 |",
        "| --- | ---: |",
    ]
    for k, v in sorted(s["by_entry_html"].items()):
        lines.append(f"| `{k}` | **{v}** |")

    lines += [
        "",
        "### 1.3 按功能模块分组（共 25 组，步骤 6 & 步骤 7 无差别全量模板化清单）",
        "| 模块分组 (`module_group`) | 条目数 |",
        "| --- | ---: |",
    ]
    for k, v in sorted(s["by_module_group"].items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append(f"| `{k}` | **{v}** |")

    lines += [
        "",
        "---",
        "",
        "## 二、C++ 宿主路由门控与全量数据桥接总表（步骤 4 离线框架一手契约）",
        "",
        "1. **C++ 完整注册表规模（IDA 数学证明无遗漏）**：",
        f"   - **Legacy Facets**：**{s['cpp_legacy_facets_registered']}** 个（`core.screenReader` 1 + `vanilla.editor*` 11 + `vanilla.*` 102，`sub_147233A40` 全局 228 次调用 = 114×2）；",
        f"   - **现代 `*Query`**：**{s['cpp_modern_queries_registered']}** 个（`editor.*` 7 + Core/通用 8 + `vanilla.*`/Realms 63 + `vanillaGameplay*` 25）；",
        f"   - **`__commands__` CommandGroups**：**{s['cpp_command_groups_registered']}** 个（36 主池 + 13 Realms/Marketplace 池）；",
        "   - **独立 Core 模型**：`core.input`, `core.safeZone`, `core.animation`, `core.locale`, `core.device.{display,network,platform,storage}`, `core.RouterState`, `core.RouterLocation` 等 17 项。",
        "2. **`OreUI::Router` 事件协议（`sub_147234D90` / `sub_147234FF0`）**：",
        "   - 入站 5 事件：`core:router:push`, `core:router:replace`, `core:router:back`, `core:router:go`, `core:router:requestState`；",
        "   - 出站 1 事件：`core:router:changed`（载荷 `core.RouterState { length, action, location, history }`）。",
        "3. **前端入口选择与特性门控（`sub_1466BF110` / `sub_14202BDD0`）**：",
        "   - Option `593`：`val == 1` 加载 `/hbui/gameplay-react.html` + `routes-react.json`；`val == 3` 加载 `/hbui/gameplay-solid.html` + `routes-solid.json`；`0`/`2` 跳过；",
        "   - 动态重写器：`/settings` → `/oreui-settings`（`sub_142058A30`）；`/main-menu` ↔ `/legacy-main-menu`（`sub_142926C60`）。",
        f"4. **C++ vs JS 局内路由差异核对**：C++ 23 项静态局内路由表（`0x15034fab8`）中包含 `{', '.join(s['cpp_gameplay_routes_not_in_js_solid_or_gameplay']) or '无差异'}`，其在 `1.26.71` `gameplay-solid.js` 中尚未挂载实现（`gameplay-solid` 已实装其余全部 16 种方块实体容器 + 背包 + DDUI）。",
        "",
        "---",
        "",
        "## 三、集合 T2 完整 216 项实装界面总目录",
        "",
    ]

    by_grp_list = defaultdict(list)
    for sc in inv["screens"]:
        by_grp_list[sc["module_group"]].append(sc)

    for grp in sorted(by_grp_list.keys()):
        items = by_grp_list[grp]
        lines += [
            f"### `{grp}` — 共 {len(items)} 项",
            "",
            "| # | ID | 界面名称 | 入口 | 路由模式 | 状态 | 子页签 / 变体 | 关键 Facets / Queries |",
            "| ---: | --- | --- | --- | --- | --- | --- | --- |",
        ]
        for sc in items:
            ep = Path(sc["entry_html"]).name
            rp = sc.get("route_pattern") or "*(overlay/modal)*"
            tabs = _short(sc.get("sub_tabs_or_variants"), 4)
            facets = _short(sc.get("facets_and_queries"), 3)
            lines.append(
                f"| {sc['t2_index']} | `{sc['id']}` | `{sc['name']}` | `{ep}` | `{rp}` | `{sc['implementation_status']}` | {tabs} | {facets} |"
            )
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scratch-dir", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, default=REPO_ROOT / "docs" / "inventory")
    args = parser.parse_args()

    inv = build_t2_inventory(args.scratch_dir)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    jp = args.out_dir / "screens_t2.json"
    mp = args.out_dir / "screens_t2.md"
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
