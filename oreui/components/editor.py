# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Bedrock 1.26.71 Editor UI components for NetEase ModSDK + PyreactMC (Python 2.7)."""

from functools import partial

from ..core.pyreact_bridge import get_pyreact
from ..core.sound import play_semantic_sound
from ..core.theme import (
    get_active_editor_theme,
    palette_color,
    resolve_editor_color,
    set_active_editor_theme,
)
from ..tokens.colors import EDITOR_THEMES
from ..tokens.icons import EDITOR_ICONS
from ._utils import (
    build_button_state_image,
    build_frame_overlays,
    merge_style,
    normalize_children_list,
    split_container_style,
    to_text_str,
)
from .feedback import OreDivider
from .media import OreIcon
from .typography import OreCaption, OreText

pr = get_pyreact()

_THEME_ALIASES = {
    "dark": "minecraft:editor:theme:dark",
    "bedrock": "minecraft:editor:theme:dark",
    "light": "minecraft:editor:theme:light",
    "redstone": "minecraft:editor:theme:redstone",
    "highcontrast": "minecraft:editor:theme:high_contrast",
    "high_contrast": "minecraft:editor:theme:high_contrast",
    "high-contrast": "minecraft:editor:theme:high_contrast",
    "high contrast": "minecraft:editor:theme:high_contrast",
}

_DEFAULT_EDITOR_MENUS = (
    {
        "id": "file",
        "label": "File",
        "items": (
            {"id": "file.new", "label": "New Project", "shortcut": "Ctrl+N"},
            {"id": "file.save", "label": "Save", "shortcut": "Ctrl+S"},
            {"divider": True},
            {"id": "file.export", "label": "Export World"},
        ),
    },
    {
        "id": "edit",
        "label": "Edit",
        "items": (
            {"id": "edit.undo", "label": "Undo", "shortcut": "Ctrl+Z"},
            {"id": "edit.redo", "label": "Redo", "shortcut": "Ctrl+Y"},
        ),
    },
    {
        "id": "view",
        "label": "View",
        "items": (
            {"id": "view.grid", "label": "Show Grid", "checked": True},
            {"id": "view.wireframe", "label": "Wireframe"},
        ),
    },
    {
        "id": "window",
        "label": "Window",
        "items": (
            {"id": "window.inspector", "label": "Inspector", "checked": True},
            {"id": "window.output", "label": "Output Drawer", "checked": True},
        ),
    },
)

_DEFAULT_TOOL_RAIL = (
    {"id": "select", "label": "Select", "icon": "marqueeIcon"},
    {"id": "brush", "label": "Brush", "icon": "brushIcon"},
    {"id": "fill", "label": "Fill", "icon": "fillIcon"},
    {"id": "eyedropper", "label": "Eyedropper", "icon": "eyeDropperIcon"},
    {"id": "transform", "label": "Transform", "icon": "transformIcon"},
)


def resolve_editor_theme_id(theme_name=None):
    """Normalize friendly theme names ('Dark', 'Light', 'HighContrast', 'Redstone', 'Bedrock')."""
    if not theme_name:
        return get_active_editor_theme()
    raw = to_text_str(theme_name).strip()
    if raw in EDITOR_THEMES:
        return raw
    return _THEME_ALIASES.get(raw.lower(), "minecraft:editor:theme:dark")


def _ed_color(prop_name, theme_id=None):
    return resolve_editor_color(prop_name, theme_id=theme_id)


def _state_bg_builder(state_colors, state):
    return build_button_state_image(state_colors, state)


def _editor_icon_button(icon_name, on_click, theme_id, size=14.0):
    state_cols = {
        pr.ButtonState.default: palette_color("transparent"),
        pr.ButtonState.hover: _ed_color("PrimaryBackground1", theme_id),
        pr.ButtonState.pressed: _ed_color("PrimaryBackground3", theme_id),
    }
    return pr.Button(
        style=pr.Style(
            width=size,
            height=size,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
        ),
        onClick=on_click,
        buttonBuilder=partial(_state_bg_builder, state_cols),
        children=OreIcon(
            name=icon_name,
            size=max(7.0, size * 0.6),
            color=_ed_color("PrimaryDefault", theme_id),
        ),
    )


@pr.Component
def EditorThemeProvider(theme="Dark", style=None, children=None, **options):
    """Switch active Bedrock Editor theme via set_active_editor_theme & wrap themed container."""
    requested = options.get("forcedTheme", options.get("themeId", theme))
    theme_id = resolve_editor_theme_id(requested)
    set_active_editor_theme(theme_id)

    bg_col = _ed_color("PanelBackground", theme_id)
    border_col = _ed_color("PanelBorder", theme_id)
    bordered = bool(options.get("bordered", False))

    outer_style, inner_style = split_container_style(style)
    layers = build_frame_overlays(
        (1.0 if bordered else 0.0, 0.0, 0.0),
        {"bg": bg_col, "border": border_col},
        include_bg=True,
        z_base=1,
    )
    content_style = merge_style(
        pr.Style(
            flex=1,
            flexDirection=pr.FlexDirection.column,
            zIndex=2,
        ),
        inner_style,
    )
    layers.append(pr.Panel(
        style=content_style,
        children=normalize_children_list(children),
    ))
    return pr.Panel(
        style=merge_style(pr.Style(width="100%"), outer_style),
        children=layers,
    )


def _toggle_panel_collapse(cur_collapsed, set_internal, on_toggle):
    play_semantic_sound("click", "neutral")
    next_state = not bool(cur_collapsed)
    set_internal(next_state)
    if callable(on_toggle):
        on_toggle(next_state)


def _build_editor_panel_header(title, is_collapsed, callbacks, options):
    set_collapsed, on_close = callbacks
    theme_id = options.get("themeId", None)
    icon_name = options.get("icon", None)
    header_left = []
    if icon_name and icon_name in EDITOR_ICONS:
        header_left.append(OreIcon(
            name=icon_name, size=9.0, color=_ed_color("PrimaryActive", theme_id),
        ))
    header_left.append(OreText(
        content=to_text_str(title), variant="caption",
        color=_ed_color("PrimaryActive", theme_id), style=pr.Style(flex=1),
    ))
    header_actions = []
    if bool(options.get("collapsible", True)):
        t_icon = "chevronDownIconMedium" if is_collapsed else "minimizeIconMedium"
        header_actions.append(_editor_icon_button(
            t_icon,
            partial(_toggle_panel_collapse, is_collapsed, set_collapsed,
                    options.get("onToggleCollapse", None)),
            theme_id,
        ))
    if bool(options.get("closable", on_close is not None)):
        header_actions.append(_editor_icon_button("closeIconMedium", on_close, theme_id))

    return pr.Panel(
        style=pr.Style(
            width="100%", height=18.0, paddingHorizontal=5.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.space_between, gap=4.0,
        ),
        children=[
            pr.Image(
                color=_ed_color("HeaderBackground", theme_id),
                style=pr.Style(position=pr.Position.absolute, top=0.0, left=0.0, right=0.0, bottom=0.0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(flex=1, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0, zIndex=2),
                children=header_left,
            ),
            pr.Panel(
                style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=2.0, zIndex=2),
                children=header_actions,
            ),
        ],
    )


@pr.Component
def EditorPanel(title="", children=None, onClose=None, style=None, **options):
    """Dockable Bedrock Editor pane with header bar, collapse toggle & close action."""
    internal_collapsed, set_collapsed = pr.use_state(
        bool(options.get("initialCollapsed", False))
    )
    controlled = options.get("collapsed", None)
    is_collapsed = internal_collapsed if controlled is None else bool(controlled)
    theme_id = options.get("themeId", None)

    outer_style, inner_style = split_container_style(style)
    sections = [_build_editor_panel_header(
        title, is_collapsed, (set_collapsed, onClose), options
    )]
    if not is_collapsed:
        body_style = merge_style(
            pr.Style(width="100%", padding=6.0, flexDirection=pr.FlexDirection.column, gap=4.0),
            inner_style,
        )
        sections.append(pr.Panel(
            style=body_style, children=normalize_children_list(children),
        ))

    layers = build_frame_overlays(
        (1.0, 0.0, 0.0),
        {"bg": _ed_color("PanelBackground", theme_id), "border": _ed_color("PanelBorder", theme_id)},
        include_bg=True, z_base=1,
    )
    layers.append(pr.Panel(
        style=pr.Style(margin=1.0, flexDirection=pr.FlexDirection.column, zIndex=2),
        children=sections,
    ))
    return pr.Panel(style=merge_style(pr.Style(width="100%"), outer_style), children=layers)


def _toggle_menu_open(cur_id, set_open, menu_id):
    play_semantic_sound("click", "neutral")
    set_open(None if cur_id == menu_id else menu_id)


def _fire_menu_item(item, on_item_click, set_open):
    if item.get("disabled", False):
        play_semantic_sound("reject", "neutral")
        return
    play_semantic_sound("click", "neutral")
    set_open(None)
    cb = item.get("onClick")
    if callable(cb):
        cb()
    if callable(on_item_click):
        on_item_click(item)


def _build_menu_item_row(idx, item, callbacks, state_cols, theme_id):
    on_item_click, set_open = callbacks
    if item.get("divider", False):
        return OreDivider(key="mdiv_" + str(idx))
    is_dis = bool(item.get("disabled", False))
    ink = _ed_color("DisableText" if is_dis else "PrimaryActive", theme_id)
    left_parts = []
    if item.get("checked", False):
        left_parts.append(OreIcon(name="checkmarkIconMedium", size=7.0, color=ink))
    left_parts.append(OreText(
        content=to_text_str(item.get("label", "")), variant="caption", color=ink,
    ))
    row_children = [
        pr.Panel(
            style=pr.Style(
                flex=1, flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center, gap=3.0,
            ),
            children=left_parts,
        ),
    ]
    if item.get("shortcut"):
        row_children.append(OreText(
            content=to_text_str(item["shortcut"]),
            variant="caption_short", color=_ed_color("PrimaryMute", theme_id),
        ))
    return pr.Button(
        key="mitem_" + to_text_str(item.get("id", idx)),
        style=pr.Style(
            width="100%", height=15.0, paddingHorizontal=5.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.space_between, gap=6.0,
        ),
        onClick=partial(_fire_menu_item, item, on_item_click, set_open),
        buttonBuilder=partial(_state_bg_builder, state_cols),
        children=row_children,
    )


def _build_menu_dropdown(items, on_item_click, set_open, theme_id):
    state_cols = {
        pr.ButtonState.default: palette_color("transparent"),
        pr.ButtonState.hover: _ed_color("PrimaryBackground1", theme_id),
        pr.ButtonState.pressed: _ed_color("PrimaryBackground3", theme_id),
    }
    rows = [
        _build_menu_item_row(idx, it, (on_item_click, set_open), state_cols, theme_id)
        for idx, it in enumerate(items or ())
    ]
    layers = build_frame_overlays(
        (1.0, 0.0, 0.0),
        {"bg": _ed_color("DropDown2", theme_id), "border": _ed_color("PanelBorder", theme_id)},
        include_bg=True, z_base=1,
    )
    layers.append(pr.Panel(
        style=pr.Style(
            margin=1.0, paddingVertical=2.0,
            flexDirection=pr.FlexDirection.column, gap=1.0, zIndex=2,
        ),
        children=rows,
    ))
    return pr.Panel(
        style=pr.Style(
            position=pr.Position.absolute, top=18.0, left=0.0,
            minWidth=100.0, zIndex=40,
        ),
        children=layers,
    )


def _build_top_menu_slot(idx, menu, menu_ctx, theme_id):
    open_id, set_open, on_item_click = menu_ctx
    mid = to_text_str(menu.get("id", idx))
    is_open = (open_id == mid)
    btn_cols = {
        pr.ButtonState.default: (
            _ed_color("PrimaryBackground1", theme_id) if is_open
            else palette_color("transparent")
        ),
        pr.ButtonState.hover: _ed_color("PrimaryBackground1", theme_id),
        pr.ButtonState.pressed: _ed_color("PrimaryBackground3", theme_id),
    }
    slot_children = [
        pr.Button(
            style=pr.Style(
                height=18.0, paddingHorizontal=6.0,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.center,
            ),
            onClick=partial(_toggle_menu_open, open_id, set_open, mid),
            buttonBuilder=partial(_state_bg_builder, btn_cols),
            children=OreText(
                content=to_text_str(menu.get("label", mid)),
                variant="caption", color=_ed_color("PrimaryActive", theme_id),
            ),
        ),
    ]
    if is_open:
        slot_children.append(_build_menu_dropdown(
            menu.get("items", ()), on_item_click, set_open, theme_id
        ))
    return pr.Panel(key="mtop_" + mid, style=pr.Style(height=18.0), children=slot_children)


@pr.Component
def EditorMenuBar(menus=None, onItemClick=None, style=None, **options):
    """Top Editor menu strip with File/Edit/View/Window dropdown menus."""
    open_id, set_open = pr.use_state(None)
    theme_id = options.get("themeId", None)
    menu_list = _DEFAULT_EDITOR_MENUS if menus is None else menus
    menu_ctx = (open_id, set_open, onItemClick)
    menu_els = [
        _build_top_menu_slot(idx, m, menu_ctx, theme_id)
        for idx, m in enumerate(menu_list)
    ]
    bar_layers = [
        pr.Image(
            color=_ed_color("TitleBarBackground", theme_id),
            style=pr.Style(position=pr.Position.absolute, top=0.0, left=0.0, right=0.0, bottom=0.0, zIndex=1),
        ),
        pr.Image(
            color=_ed_color("PanelBorder", theme_id),
            style=pr.Style(position=pr.Position.absolute, left=0.0, right=0.0, bottom=0.0, height=1.0, zIndex=2),
        ),
        pr.Panel(
            style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=2.0, zIndex=3),
            children=menu_els,
        ),
    ]
    return pr.Panel(
        style=merge_style(pr.Style(width="100%", height=18.0, zIndex=30), style),
        children=bar_layers,
    )


def _select_tool_id(on_select, tool_id):
    play_semantic_sound("click", "neutral")
    if callable(on_select):
        on_select(tool_id)


def _build_tool_rail_button(idx, tool, rail_ctx, theme_id):
    active_id, select_cb, item_sz = rail_ctx
    tid = to_text_str(tool.get("id", idx))
    icon_name = tool.get("icon", "brushIcon")
    if icon_name not in EDITOR_ICONS:
        icon_name = "brushIcon"
    is_sel = (tid == active_id)
    btn_cols = {
        pr.ButtonState.default: (
            _ed_color("PrimaryBackground1", theme_id) if is_sel
            else palette_color("transparent")
        ),
        pr.ButtonState.hover: _ed_color("PrimaryBackground1", theme_id),
        pr.ButtonState.pressed: _ed_color("PrimaryBackground3", theme_id),
    }
    icon_col = _ed_color("PrimaryActive" if is_sel else "PrimaryDefault", theme_id)
    btn_children = [OreIcon(name=icon_name, size=11.0, color=icon_col)]
    if is_sel:
        btn_children.append(pr.Image(
            color=_ed_color("Confirm1", theme_id),
            style=pr.Style(
                position=pr.Position.absolute,
                top=2.0, bottom=2.0, left=0.0, width=2.0, zIndex=3,
            ),
        ))
    return pr.Button(
        key="tool_" + tid,
        style=pr.Style(
            width=item_sz, height=item_sz,
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center,
        ),
        onClick=partial(_select_tool_id, select_cb, tid),
        buttonBuilder=partial(_state_bg_builder, btn_cols),
        children=btn_children,
    )


@pr.Component
def EditorToolRail(tools=None, selectedId=None, onSelect=None, style=None,
                   **options):
    """Vertical Editor tool palette rail using EDITOR_ICONS with active highlight."""
    theme_id = options.get("themeId", None)
    tool_list = _DEFAULT_TOOL_RAIL if tools is None else tools
    active_id = selectedId if selectedId is not None else options.get("selectedToolId", None)
    select_cb = onSelect if onSelect is not None else options.get("onSelectTool", None)
    item_sz = float(options.get("itemSize", 20.0))

    rail_ctx = (active_id, select_cb, item_sz)
    rail_items = [
        _build_tool_rail_button(idx, t, rail_ctx, theme_id)
        for idx, t in enumerate(tool_list)
    ]
    layers = build_frame_overlays(
        (1.0, 0.0, 0.0),
        {"bg": _ed_color("HeaderBackground", theme_id), "border": _ed_color("PanelBorder", theme_id)},
        include_bg=True, z_base=1,
    )
    layers.append(pr.Panel(
        style=pr.Style(
            margin=1.0, padding=1.0, flexDirection=pr.FlexDirection.column,
            alignItems=pr.AlignItems.center, gap=2.0, zIndex=2,
        ),
        children=rail_items,
    ))
    return pr.Panel(style=merge_style(pr.Style(width=item_sz + 4.0), style), children=layers)


def _normalize_vec3(value):
    if isinstance(value, dict):
        return (
            float(value.get("x", 0.0)),
            float(value.get("y", 0.0)),
            float(value.get("z", 0.0)),
            True,
        )
    if isinstance(value, (list, tuple)) and len(value) >= 3:
        return (float(value[0]), float(value[1]), float(value[2]), False)
    return (0.0, 0.0, 0.0, True)


def _format_axis_num(val, is_int):
    if is_int:
        return str(int(round(val)))
    return ("%.2f" % float(val)).rstrip("0").rstrip(".")


def _on_axis_input(cur_xyz, is_dict, axis_idx, opts, raw_text):
    on_change, is_int = opts
    try:
        parsed = float(to_text_str(raw_text).strip())
    except ValueError:
        return
    if is_int:
        parsed = int(round(parsed))
    vals = list(cur_xyz)
    vals[axis_idx] = parsed
    if callable(on_change):
        if is_dict:
            on_change({"x": vals[0], "y": vals[1], "z": vals[2]})
        else:
            on_change((vals[0], vals[1], vals[2]))


def _reset_vec3(is_dict, on_change):
    play_semantic_sound("click", "neutral")
    if callable(on_change):
        on_change({"x": 0.0, "y": 0.0, "z": 0.0} if is_dict else (0.0, 0.0, 0.0))


def _build_axis_badge(axis_lbl, coord_token, theme_id):
    return pr.Panel(
        style=pr.Style(
            width=11.0, height=16.0,
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center,
        ),
        children=[
            pr.Image(
                color=_ed_color(coord_token, theme_id),
                style=pr.Style(
                    position=pr.Position.absolute,
                    top=0.0, left=0.0, right=0.0, bottom=0.0, zIndex=1,
                ),
            ),
            OreText(
                content=axis_lbl, variant="caption_short",
                color=palette_color("text_dark"), style=pr.Style(zIndex=2),
            ),
        ],
    )


def _build_axis_cell(axis_cfg, cur_xyz, is_dict, opts, theme_id):
    axis_idx, axis_lbl, coord_token = axis_cfg
    input_layers = build_frame_overlays(
        (1.0, 0.0, 0.0),
        {
            "bg": _ed_color("PrimaryBackground4", theme_id),
            "border": _ed_color("ElementBorder", theme_id),
        },
        include_bg=True, z_base=1,
    )
    input_layers.append(pr.Input(
        value=_format_axis_num(cur_xyz[axis_idx], opts[1]),
        onChange=partial(_on_axis_input, cur_xyz, is_dict, axis_idx, opts),
        style=pr.Style(flex=1, height=14.0, marginHorizontal=2.0, zIndex=2),
    ))
    return pr.Panel(
        key="axis_" + axis_lbl,
        style=pr.Style(
            flex=1, height=16.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
        ),
        children=[
            _build_axis_badge(axis_lbl, coord_token, theme_id),
            pr.Panel(style=pr.Style(flex=1, height=16.0), children=input_layers),
        ],
    )


@pr.Component
def EditorVector3Input(label="", value=None, onChange=None, style=None,
                       **options):
    """X/Y/Z axis-colored numeric input triplet (Red X, Green Y, Blue Z)."""
    theme_id = options.get("themeId", None)
    is_int = bool(options.get("isInteger", False))
    show_reset = bool(options.get("showReset", False))
    x_v, y_v, z_v, is_dict = _normalize_vec3(value)
    cur_xyz = (x_v, y_v, z_v)
    opts = (onChange, is_int)

    axis_specs = (
        (0, "X", "Coordinate1"),
        (1, "Y", "Coordinate2"),
        (2, "Z", "Coordinate3"),
    )
    cells = [
        _build_axis_cell(spec, cur_xyz, is_dict, opts, theme_id)
        for spec in axis_specs
    ]
    if show_reset:
        cells.append(_editor_icon_button(
            "clearIconMedium",
            partial(_reset_vec3, is_dict, onChange),
            theme_id,
            size=16.0,
        ))

    children = []
    if label:
        children.append(OreText(
            content=to_text_str(label),
            variant="caption",
            color=_ed_color("PrimaryDefault", theme_id),
        ))
    children.append(pr.Panel(
        style=pr.Style(
            width="100%",
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            gap=3.0,
        ),
        children=cells,
    ))
    return pr.Panel(
        style=merge_style(
            pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=2.0),
            style,
        ),
        children=children,
    )


@pr.Component
def EditorPropertyRow(label="", control=None, style=None, children=None,
                      **options):
    """Inspector key-value property row with themed label + editor control slot."""
    theme_id = options.get("themeId", None)
    disabled = bool(options.get("disabled", False))
    inline = bool(options.get("inline", True))
    label_w = float(options.get("labelWidth", 64.0))
    desc = options.get("description", None)

    label_col = _ed_color("DisableText" if disabled else "PrimaryDefault", theme_id)
    slot_nodes = (
        [control] if control is not None else normalize_children_list(children)
    )
    label_group = [
        OreText(content=to_text_str(label), variant="caption", color=label_col),
    ]
    if desc:
        label_group.append(OreCaption(
            content=to_text_str(desc),
            color=_ed_color("PrimaryMute", theme_id),
        ))

    if inline:
        row_style = merge_style(
            pr.Style(
                width="100%",
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                gap=6.0,
            ),
            style,
        )
        return pr.Panel(
            style=row_style,
            children=[
                pr.Panel(
                    style=pr.Style(
                        width=label_w,
                        flexDirection=pr.FlexDirection.column,
                        gap=1.0,
                    ),
                    children=label_group,
                ),
                pr.Panel(
                    style=pr.Style(flex=1, flexDirection=pr.FlexDirection.column),
                    children=slot_nodes,
                ),
            ],
        )

    col_style = merge_style(
        pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=2.0),
        style,
    )
    return pr.Panel(
        style=col_style,
        children=label_group + slot_nodes,
    )


def _select_drawer_tab(set_tab, on_select, tab_id):
    play_semantic_sound("click", "neutral")
    set_tab(tab_id)
    if callable(on_select):
        on_select(tab_id)


def _build_drawer_tab_button(tid, tab, is_sel, tab_cbs, theme_id):
    set_tab, on_select = tab_cbs
    btn_cols = {
        pr.ButtonState.default: (
            _ed_color("PanelBackground", theme_id) if is_sel
            else palette_color("transparent")
        ),
        pr.ButtonState.hover: _ed_color("PrimaryBackground1", theme_id),
        pr.ButtonState.pressed: _ed_color("PrimaryBackground3", theme_id),
    }
    ink = _ed_color("PrimaryActive" if is_sel else "PrimaryMute", theme_id)
    t_children = []
    t_icon = tab.get("icon", None)
    if t_icon and t_icon in EDITOR_ICONS:
        t_children.append(OreIcon(name=t_icon, size=8.0, color=ink))
    t_children.append(OreText(
        content=to_text_str(tab.get("label", tid)), variant="caption", color=ink,
    ))
    if is_sel:
        t_children.append(pr.Image(
            color=_ed_color("Info1", theme_id),
            style=pr.Style(
                position=pr.Position.absolute,
                left=0.0, right=0.0, bottom=0.0, height=1.0, zIndex=3,
            ),
        ))
    return pr.Button(
        key="dtab_" + tid,
        style=pr.Style(
            height=18.0, paddingHorizontal=6.0,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center, gap=3.0,
        ),
        onClick=partial(_select_drawer_tab, set_tab, on_select, tid),
        buttonBuilder=partial(_state_bg_builder, btn_cols),
        children=t_children,
    )


def _build_drawer_header(tab_els, is_collapsed, collapse_cbs, options):
    set_collapsed, on_close = collapse_cbs
    theme_id = options.get("themeId", None)
    if not tab_els and options.get("title"):
        tab_els = [OreText(
            content=to_text_str(options["title"]),
            variant="caption", color=_ed_color("PrimaryActive", theme_id),
        )]
    actions = [
        _editor_icon_button(
            "chevronUpIconMedium" if is_collapsed else "chevronDownIconMedium",
            partial(_toggle_panel_collapse, is_collapsed, set_collapsed,
                    options.get("onToggleCollapse", None)),
            theme_id,
        ),
    ]
    if on_close is not None:
        actions.append(_editor_icon_button("closeIconMedium", on_close, theme_id))
    return pr.Panel(
        style=pr.Style(
            width="100%", height=18.0, paddingHorizontal=4.0,
            flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.space_between,
        ),
        children=[
            pr.Image(
                color=_ed_color("HeaderBackground", theme_id),
                style=pr.Style(position=pr.Position.absolute, top=0.0, left=0.0, right=0.0, bottom=0.0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(flex=1, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=2.0, zIndex=2),
                children=tab_els,
            ),
            pr.Panel(
                style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=2.0, zIndex=2),
                children=actions,
            ),
        ],
    )


@pr.Component
def EditorDrawer(tabs=None, activeTabId=None, onSelectTab=None, style=None,
                 **options):
    """Collapsible bottom/side Editor output/log/asset drawer with tabs."""
    tab_list = list(tabs or ())
    first_id = to_text_str(tab_list[0].get("id", "0")) if tab_list else None
    internal_tab, set_tab = pr.use_state(first_id)
    internal_collapsed, set_collapsed = pr.use_state(
        bool(options.get("initialCollapsed", False))
    )
    cur_tab_id = internal_tab if activeTabId is None else to_text_str(activeTabId)
    controlled_col = options.get("collapsed", None)
    is_collapsed = internal_collapsed if controlled_col is None else bool(controlled_col)
    theme_id = options.get("themeId", None)

    tab_els = []
    active_content = None
    for idx, tab in enumerate(tab_list):
        tid = to_text_str(tab.get("id", idx))
        is_sel = (tid == cur_tab_id)
        if is_sel:
            active_content = tab.get("content", None)
        tab_els.append(_build_drawer_tab_button(
            tid, tab, is_sel, (set_tab, onSelectTab), theme_id
        ))

    sections = [_build_drawer_header(
        tab_els, is_collapsed, (set_collapsed, options.get("onClose", None)), options
    )]
    if not is_collapsed:
        body_nodes = (
            normalize_children_list(active_content) if active_content is not None
            else normalize_children_list(options.get("children", None))
        )
        sections.append(pr.Panel(
            style=pr.Style(width="100%", padding=5.0, flexDirection=pr.FlexDirection.column, gap=3.0),
            children=body_nodes,
        ))

    layers = build_frame_overlays(
        (1.0, 0.0, 0.0),
        {"bg": _ed_color("PanelBackground", theme_id), "border": _ed_color("PanelBorder", theme_id)},
        include_bg=True, z_base=1,
    )
    layers.append(pr.Panel(
        style=pr.Style(margin=1.0, flexDirection=pr.FlexDirection.column, zIndex=2),
        children=sections,
    ))
    return pr.Panel(style=merge_style(pr.Style(width="100%"), style), children=layers)


__all__ = [
    "resolve_editor_theme_id",
    "EditorThemeProvider",
    "EditorPanel",
    "EditorMenuBar",
    "EditorToolRail",
    "EditorVector3Input",
    "EditorPropertyRow",
    "EditorDrawer",
]
