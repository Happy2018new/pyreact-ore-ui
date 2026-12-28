# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Ore UI v2 Gameplay & Container components for NetEase ModSDK + PyreactMC (Python 2.7)."""

from functools import partial
import math

from ..core.nineslice_helper import apply_button_state_nineslices
from ..core.pyreact_bridge import get_pyreact
from ..core.sound import play_semantic_sound
from ..core.theme import palette_color, resolve_nineslice, rgba_to_color
from ..tokens.spacing import LAYOUT
from ._utils import (
    build_frame_overlays,
    coerce_color,
    merge_style,
    normalize_children_list,
    split_container_style,
    to_text_str,
)
from .button import CloseButton
from .media import BevelBox, NineSlicePanel, OreIcon, OreImage
from .feedback import OreProgressBar
from .typography import OreCaption, OreHeading, OreText

pr = get_pyreact()

_PANEL_VARIANTS = {
    "default": ("hbui/container_default", True),
    "elevated": ("hbui/neutral-elevated-control-panel", False),
    "modal": ("hbui/neutral-elevated-control-panel", False),
    "dark": ("hbui/container_dark", False),
    "chest": ("hbui/container_chest", True),
    "barrel": ("hbui/container_barrel", True),
    "shulker": ("hbui/container_shulker_box_default", False),
    "furnace": ("hbui/container_furnace_input", True),
    "blast_furnace": ("hbui/container_blast_furnace", True),
    "anvil": ("hbui/container_anvil_slightly_damaged", True),
    "recipe_book": ("hbui/container_recipe_book", True),
}

_SLOT_TEXTURES = {
    "default": ("hbui/item_slot_default", "hbui/item_slot_default_hover"),
    "input": ("hbui/item_slot_default", "hbui/item_slot_default_hover"),
    "output": ("hbui/output_slot_default", "hbui/output_slot_default_hover"),
    "disabled": ("hbui/item_slot_default_disabled", "hbui/item_slot_default_disabled_hover"),
    "anvil": ("hbui/item_slot_anvil", "hbui/item_slot_anvil_hover"),
    "anvil_output": ("hbui/output_slot_anvil", "hbui/output_slot_anvil_hover"),
    "furnace": ("hbui/item_slot_furnace", "hbui/item_slot_furnace_hover"),
    "furnace_output": ("hbui/output_slot_furnace", "hbui/output_slot_furnace_hover"),
    "hotbar": ("hbui/item_slot_hotbar_default", "hbui/item_slot_hotbar_active"),
    "hotbar_active": ("hbui/item_slot_hotbar_active", "hbui/item_slot_hotbar_active"),
    "recipe": ("hbui/recipe_slot_default", "hbui/recipe_slot_default_hover"),
    "recipe_selected": ("hbui/recipe_slot_selected", "hbui/recipe_slot_selected_hover"),
    "recipe_disabled": ("hbui/recipe_slot_disabled", "hbui/recipe_slot_disabled_hover"),
}

_RECIPE_CATEGORIES = (
    {"id": "all", "label": "All", "textureId": "hbui/recipe_category_icon_all"},
    {"id": "construction", "label": "Construction", "textureId": "hbui/recipe_category_icon_construction"},
    {"id": "equipment", "label": "Equipment", "textureId": "hbui/recipe_category_icon_equipments"},
    {"id": "items", "label": "Items", "textureId": "hbui/recipe_category_icon_items"},
    {"id": "nature", "label": "Nature", "textureId": "hbui/recipe_category_icon_nature"},
)

_HEART_TEXTURES = {
    ("normal", False): ("vanilla/heart", "vanilla/heart_half"),
    ("normal", True): ("vanilla/hardcore/heart", "vanilla/hardcore/heart_half"),
    ("poison", False): ("vanilla/poison_heart", "vanilla/poison_heart_half"),
    ("poison", True): ("vanilla/hardcore/poison_heart", "vanilla/hardcore/poison_heart_half"),
    ("wither", False): ("vanilla/wither_heart", "vanilla/wither_heart_half"),
    ("wither", True): ("vanilla/hardcore/wither_heart", "vanilla/hardcore/wither_heart_half"),
    ("freeze", False): ("vanilla/freeze_heart", "vanilla/freeze_heart_half"),
    ("freeze", True): ("vanilla/hardcore/freeze_heart", "vanilla/freeze_heart_half"),
    ("absorption", False): ("vanilla/absorption_heart", "vanilla/absorption_heart_half"),
    ("absorption", True): ("vanilla/hardcore/absorption_heart", "vanilla/hardcore/absorption_heart_half"),
}

_XP_GREEN_RGBA = (0.5020, 1.0, 0.1255, 1.0)
_XP_RED_RGBA = (1.0, 0.3765, 0.3765, 1.0)
_EMBER_RGBA = (1.0, 0.5490, 0.1255, 1.0)
_DURABILITY_BG_RGBA = (0.0, 0.0, 0.0, 0.85)
_TRADE_ROW_DEFAULT_RGBA = (0.2824, 0.2863, 0.2902, 1.0)
_TRADE_ROW_HOVER_RGBA = (0.3451, 0.3451, 0.3529, 1.0)
_TRADE_ROW_PRESSED_RGBA = (0.1922, 0.1961, 0.2000, 1.0)
_TRADE_ROW_DISABLED_RGBA = (0.2353, 0.2353, 0.2431, 0.78)


def _clamp01(value):
    return max(0.0, min(1.0, float(value)))


def _hsl_to_rgb(h_deg, s_val, l_val):
    h = (float(h_deg) % 360.0) / 360.0
    s = float(s_val)
    l = float(l_val)
    if s <= 0.0:
        return (l, l, l)
    q = l * (1.0 + s) if l < 0.5 else l + s - l * s
    p = 2.0 * l - q

    def _chan(t_in):
        t = t_in
        if t < 0.0:
            t += 1.0
        if t > 1.0:
            t -= 1.0
        if t < (1.0 / 6.0):
            return p + (q - p) * 6.0 * t
        if t < 0.5:
            return q
        if t < (2.0 / 3.0):
            return p + (q - p) * ((2.0 / 3.0) - t) * 6.0
        return p

    return (_chan(h + (1.0 / 3.0)), _chan(h), _chan(h - (1.0 / 3.0)))


def _durability_color(remaining_ratio):
    damage_t = 1.0 - _clamp01(remaining_ratio)
    hue = 106.0 + (14.0 - 106.0) * damage_t
    r, g, b = _hsl_to_rgb(hue, 1.0, 0.5)
    return rgba_to_color((r, g, b, 1.0))


def _on_slot_press(disabled, on_click):
    if disabled:
        play_semantic_sound("reject", "neutral")
        return
    play_semantic_sound("click", "neutral")
    if callable(on_click):
        on_click()


def _slot_state_image_builder(state_srcs, state):
    src = state_srcs.get(state, state_srcs[pr.ButtonState.default])
    return pr.Image(src=src, style=pr.Style(width="100%", height="100%"))


def _apply_slot_nineslice_effect(btn_ref, lrtb):
    if btn_ref.current is not None and lrtb is not None:
        apply_button_state_nineslices(btn_ref.current, lrtb)


def _normalize_item_spec(spec, options):
    """Merge optional `item` dict with explicit keyword props."""
    out = {}
    if isinstance(spec, basestring):
        out["itemName"] = spec
    elif isinstance(spec, dict):
        out.update(spec)
    for key in (
        "itemName", "identifier", "itemDict", "aux", "enchant", "userData",
        "textureId", "icon", "src", "count", "amount", "durability",
        "damage", "maxDamage", "label",
    ):
        if key in options and options[key] is not None:
            out[key] = options[key]
    return out


def _resolve_slot_textures(variant, disabled, selected):
    if disabled:
        eff_key = "recipe_disabled" if variant == "recipe" else "disabled"
    elif selected and variant == "hotbar":
        eff_key = "hotbar_active"
    elif selected and variant == "recipe":
        eff_key = "recipe_selected"
    else:
        eff_key = variant
    def_id, hov_id = _SLOT_TEXTURES.get(eff_key, _SLOT_TEXTURES["default"])
    def_src, def_lrtb = resolve_nineslice(def_id)
    hov_src, _ = resolve_nineslice(hov_id)
    if hov_src is None:
        hov_src = def_src
    return (def_id, def_src, hov_src, def_lrtb)


def _build_item_visual(spec, inner_sz):
    item_dict = spec.get("itemDict")
    item_name = spec.get("itemName") or spec.get("identifier")
    if item_name or isinstance(item_dict, dict):
        item_props = {
            "style": pr.Style(width=inner_sz, height=inner_sz, zIndex=2),
        }
        if item_name:
            item_props["identifier"] = item_name
        if isinstance(item_dict, dict):
            item_props["itemDict"] = item_dict
        if spec.get("aux") is not None:
            item_props["aux"] = int(spec["aux"])
        if spec.get("enchant") is not None:
            item_props["enchant"] = bool(spec["enchant"])
        if spec.get("userData") is not None:
            item_props["userData"] = spec["userData"]
        return pr.Item(**item_props)

    tex_id = spec.get("textureId")
    src = spec.get("src")
    icon_name = spec.get("icon")
    if tex_id or src:
        return OreImage(
            src=src,
            textureId=tex_id,
            style=pr.Style(width=inner_sz, height=inner_sz, zIndex=2),
        )
    if icon_name:
        return OreIcon(
            name=icon_name,
            size=inner_sz,
            style=pr.Style(zIndex=2),
        )
    return None


def _build_durability_bar(spec, slot_size):
    dur = spec.get("durability")
    if dur is None:
        dmg = spec.get("damage")
        max_dmg = spec.get("maxDamage")
        if dmg is not None and max_dmg is not None and float(max_dmg) > 0.0:
            dur = 1.0 - (float(dmg) / float(max_dmg))
    if dur is None:
        return None
    ratio = _clamp01(dur)
    if ratio >= 1.0:
        return None
    stepped = max(0.0, min(1.0, 1.0 - (math.floor(15.0 * (1.0 - ratio)) / 15.0)))
    track_w = max(4.0, float(slot_size) - 4.0)
    fill_w = max(1.0, round(track_w * stepped, 2)) if ratio > 0.0 else 0.0
    bar_children = [
        pr.Image(
            color=rgba_to_color(_DURABILITY_BG_RGBA),
            style=pr.Style(
                position=pr.Position.absolute,
                top=0.0, left=0.0, right=0.0, bottom=0.0, zIndex=1,
            ),
        ),
    ]
    if fill_w > 0.0:
        bar_children.append(pr.Image(
            color=_durability_color(ratio),
            style=pr.Style(
                position=pr.Position.absolute,
                top=0.0, left=0.0, width=fill_w, height=1.0, zIndex=2,
            ),
        ))
    return pr.Panel(
        style=pr.Style(
            position=pr.Position.absolute,
            left=2.0, right=2.0, bottom=2.0, height=2.0, zIndex=4,
        ),
        children=bar_children,
    )


def _build_slot_overlays(spec, slot_size, selected, extra_children):
    layers = []
    inner_sz = max(8.0, float(slot_size) - 4.0)
    visual = _build_item_visual(spec, inner_sz)
    if visual is not None:
        layers.append(visual)

    dur_bar = _build_durability_bar(spec, slot_size)
    if dur_bar is not None:
        layers.append(dur_bar)

    raw_count = spec.get("count")
    if raw_count is None:
        raw_count = spec.get("amount")
    if raw_count is not None and int(raw_count) > 1:
        num = int(raw_count)
        count_text = "99+" if num > 99 else str(num)
        layers.append(pr.Panel(
            style=pr.Style(
                position=pr.Position.absolute,
                right=1.0, bottom=1.0, zIndex=5,
            ),
            children=OreText(
                content=count_text,
                variant="item_count",
                color=palette_color("white"),
                shadow=True,
                singleLine=True,
            ),
        ))

    if selected:
        layers.extend(build_frame_overlays(
            (1.0, 0.0, 0.0),
            {"border": palette_color("focus_white")},
            include_bg=False,
            z_base=5,
        ))

    layers.extend(normalize_children_list(extra_children))
    return layers


def _build_mc_panel_header(title, is_light, show_close, options):
    header_icon = options.get("icon", None)
    if not title and not show_close and not header_icon:
        return None
    title_col = palette_color("text_dark") if is_light else palette_color("white")
    left_items = []
    if header_icon:
        left_items.append(OreImage(
            textureId=header_icon,
            style=pr.Style(width=12.0, height=12.0),
        ))
    if title:
        left_items.append(OreHeading(
            content=title, level=4, color=title_col, shadow=(not is_light),
        ))
    header_children = [
        pr.Panel(
            style=pr.Style(
                flex=1, flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center, gap=4.0,
            ),
            children=left_items,
        ),
    ]
    if show_close:
        header_children.append(CloseButton(
            onClick=options.get("onClose", None), light=is_light, size=14.0,
        ))
    return pr.Panel(
        style=pr.Style(
            width="100%", flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.space_between, marginBottom=4.0,
        ),
        children=header_children,
    )


@pr.Component
def McPanel(title="", variant="elevated", style=None, children=None, **options):
    """Bedrock classic/Ore gameplay container 9-slice panel."""
    default_tex, is_light = _PANEL_VARIANTS.get(
        variant, _PANEL_VARIANTS["elevated"]
    )
    tex_id = options.get("textureId", None) or default_tex
    show_close = bool(options.get("showClose", options.get("onClose") is not None))

    body_items = []
    header = _build_mc_panel_header(title, is_light, show_close, options)
    if header is not None:
        body_items.append(header)
    body_items.extend(normalize_children_list(children))

    panel_style = merge_style(
        pr.Style(padding=6.0, flexDirection=pr.FlexDirection.column, gap=4.0),
        style,
    )
    return NineSlicePanel(
        textureId=tex_id,
        sliceLrtb=options.get("sliceLrtb", None),
        color=options.get("color", None),
        style=panel_style,
        children=body_items,
    )


def _resolve_slot_size(variant, options):
    if "size" in options and options["size"] is not None:
        return float(options["size"])
    if variant in ("output", "anvil_output", "furnace_output"):
        return 22.0
    if variant in ("hotbar", "hotbar_active"):
        return 20.0
    return LAYOUT["item_slot_size"]


@pr.Component
def ItemSlot(itemName=None, count=None, onClick=None, style=None, **options):
    """18x18 logical px recessed Minecraft inventory slot with pr.Item, count & durability."""
    btn_ref = pr.use_ref(None)
    variant = options.get("variant", "default")
    disabled = bool(options.get("disabled", False))
    selected = bool(options.get("selected", False))
    slot_size = _resolve_slot_size(variant, options)

    merged_opts = dict(options)
    if itemName is not None:
        merged_opts["itemName"] = itemName
    if count is not None:
        merged_opts["count"] = count
    spec = _normalize_item_spec(options.get("item", None), merged_opts)
    def_id, def_src, hov_src, lrtb = _resolve_slot_textures(
        variant, disabled, selected
    )
    pr.use_effect(partial(_apply_slot_nineslice_effect, btn_ref, lrtb), [def_id])

    layers = _build_slot_overlays(
        spec, slot_size, selected, options.get("children", None)
    )
    slot_style = merge_style(
        pr.Style(
            width=slot_size, height=slot_size,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
            opacity=0.65 if disabled else 1.0,
        ),
        style,
    )
    if not bool(options.get("interactive", True)):
        return NineSlicePanel(
            textureId=def_id, sliceLrtb=lrtb, style=slot_style, children=layers,
        )
    state_srcs = {
        pr.ButtonState.default: def_src,
        pr.ButtonState.hover: hov_src,
        pr.ButtonState.pressed: hov_src,
    }
    return pr.Button(
        ref=btn_ref, style=slot_style,
        onClick=partial(_on_slot_press, disabled, onClick),
        buttonBuilder=partial(_slot_state_image_builder, state_srcs),
        children=layers,
    )


def _fire_slot_index(on_slot_click, idx):
    if callable(on_slot_click):
        on_slot_click(idx)


@pr.Component
def ContainerGrid(columns=9, rows=3, items=None, style=None, **options):
    """Configurable columns x rows ItemSlot grid for Chest/Barrel/Shulker/Inventory."""
    cols = max(1, int(columns))
    num_rows = max(1, int(rows))
    on_slot_click = options.get("onSlotClick", None)
    selected_idx = options.get("selectedIndex", None)
    slot_variant = options.get("slotVariant", "default")
    slot_size = float(options.get("slotSize", LAYOUT["item_slot_size"]))
    gap = float(options.get("gap", 0.0))
    disabled = bool(options.get("disabled", False))
    items_seq = items if items is not None else ()

    row_panels = []
    for r in range(num_rows):
        row_slots = []
        for c in range(cols):
            idx = r * cols + c
            entry = None
            if isinstance(items_seq, dict):
                entry = items_seq.get(idx)
            elif idx < len(items_seq):
                entry = items_seq[idx]
            row_slots.append(ItemSlot(
                key="grid_slot_" + str(idx),
                item=entry,
                variant=slot_variant,
                size=slot_size,
                selected=(selected_idx == idx),
                disabled=disabled,
                onClick=partial(_fire_slot_index, on_slot_click, idx),
            ))
        row_panels.append(pr.Panel(
            key="grid_row_" + str(r),
            style=pr.Style(
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                gap=gap,
            ),
            children=row_slots,
        ))

    grid_style = merge_style(
        pr.Style(
            flexDirection=pr.FlexDirection.column,
            gap=gap,
        ),
        style,
    )
    grid_el = pr.Panel(style=grid_style, children=row_panels)
    title = options.get("title", None)
    panel_variant = options.get("panelVariant", None)
    if title or panel_variant or options.get("framed", False):
        return McPanel(
            title=title or "",
            variant=panel_variant or "chest",
            onClose=options.get("onClose", None),
            children=grid_el,
        )
    return grid_el


def _build_furnace_flame(burn, flame_sz, blast):
    flame_bg = (
        "hbui/fuel_slot_flame_bg_blast_furnace" if blast
        else "hbui/fuel_slot_flame_bg_furnace"
    )
    flame_layers = [
        OreImage(
            textureId=flame_bg,
            style=pr.Style(
                position=pr.Position.absolute,
                top=0.0, left=0.0, right=0.0, bottom=0.0, zIndex=1,
            ),
        ),
    ]
    if burn > 0.0:
        lit_h = max(2.0, round(flame_sz * burn, 2))
        flame_layers.append(OreImage(
            textureId="hbui/fuel_slot_flame_fill_blast_furnace",
            style=pr.Style(
                position=pr.Position.absolute,
                left=0.0, right=0.0, bottom=0.0, height=lit_h, zIndex=2,
            ),
        ))
        flame_layers.append(pr.Image(
            color=rgba_to_color(_EMBER_RGBA),
            style=pr.Style(
                position=pr.Position.absolute,
                left=2.0, right=2.0, bottom=0.0, height=1.0, zIndex=3,
            ),
        ))
    return pr.Panel(
        style=pr.Style(width=flame_sz, height=flame_sz),
        children=flame_layers,
    )


def _build_furnace_cook_box(cook, arrow_w, show_pct):
    cook_items = [
        OreImage(
            textureId="hbui/arrow-right",
            color=rgba_to_color(_EMBER_RGBA) if cook > 0.0 else palette_color("text_dim"),
            style=pr.Style(width=10.0, height=10.0),
        ),
        OreProgressBar(
            value=cook, maxValue=1.0, role="primary", height=5.0,
            style=pr.Style(width=arrow_w),
        ),
    ]
    if show_pct:
        cook_items.append(OreCaption(
            content="%d%%" % int(round(cook * 100.0)),
            singleLine=True,
        ))
    return pr.Panel(
        style=pr.Style(
            flexDirection=pr.FlexDirection.column,
            alignItems=pr.AlignItems.center, gap=2.0,
        ),
        children=cook_items,
    )


@pr.Component
def FurnaceProgress(burnProgress=0.0, cookProgress=0.0, style=None, **options):
    """Furnace burn flame + cooking arrow progress indicators (0..1 each)."""
    burn = _clamp01(burnProgress)
    cook = _clamp01(cookProgress)
    flame_box = _build_furnace_flame(
        burn, float(options.get("flameSize", 16.0)), bool(options.get("blast", False))
    )
    cook_box = _build_furnace_cook_box(
        cook, float(options.get("arrowWidth", 24.0)), bool(options.get("showPercent", False))
    )
    root_style = merge_style(
        pr.Style(
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center, gap=6.0,
        ),
        style,
    )
    return pr.Panel(style=root_style, children=[flame_box, cook_box])


def _build_anvil_cost_row(repair_cost, can_afford, too_expensive, cost_text):
    if repair_cost <= 0 and not too_expensive and not cost_text:
        return None
    is_red = bool(too_expensive) or (not bool(can_afford))
    ink = rgba_to_color(_XP_RED_RGBA if is_red else _XP_GREEN_RGBA)
    if cost_text:
        label_str = to_text_str(cost_text)
    elif too_expensive:
        label_str = "Too Expensive!"
    else:
        label_str = "Enchantment Cost: %d" % int(repair_cost)
    return pr.Panel(
        style=pr.Style(
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.flex_end,
            gap=3.0,
            marginTop=2.0,
        ),
        children=[
            OreIcon(name="XpOrb", size=9.0),
            OreText(content=label_str, variant="caption", color=ink, shadow=True),
        ],
    )


def _build_anvil_slot_row(slots_triple, invalid, on_slot_click):
    input_a, input_b, output = slots_triple
    arrow_layers = [
        OreImage(
            textureId="hbui/arrow-right",
            color=palette_color("text_dark"),
            style=pr.Style(width=12.0, height=12.0, zIndex=1),
        ),
    ]
    if invalid:
        arrow_layers.append(OreImage(
            textureId="hbui/disabled_cross",
            style=pr.Style(
                position=pr.Position.absolute,
                top=1.0, left=1.0, width=10.0, height=10.0, zIndex=2,
            ),
        ))
    return pr.Panel(
        style=pr.Style(
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center, gap=6.0,
        ),
        children=[
            ItemSlot(
                item=input_a, variant="anvil",
                onClick=partial(_fire_slot_index, on_slot_click, 0),
            ),
            OreImage(
                textureId="hbui/plus_light", color=palette_color("text_dark"),
                style=pr.Style(width=8.0, height=8.0),
            ),
            ItemSlot(
                item=input_b, variant="anvil",
                onClick=partial(_fire_slot_index, on_slot_click, 1),
            ),
            pr.Panel(
                style=pr.Style(
                    width=12.0, height=12.0,
                    alignItems=pr.AlignItems.center,
                    justifyContent=pr.JustifyContent.center,
                ),
                children=arrow_layers,
            ),
            ItemSlot(
                item=output, variant="anvil_output",
                onClick=partial(_fire_slot_index, on_slot_click, 2),
            ),
        ],
    )


@pr.Component
def AnvilPanel(inputA=None, inputB=None, output=None, style=None, **options):
    """Bedrock Anvil 2-input + plus + arrow + output slot + XP repair cost label."""
    repair_cost = int(options.get("repairCost", 0))
    can_afford = bool(options.get("canAfford", True))
    too_expensive = bool(options.get("tooExpensive", repair_cost >= 40))
    invalid = bool(options.get("invalid", False)) or too_expensive
    rename_val = options.get("renameValue", None)
    on_rename = options.get("onRenameChange", None)

    children = []
    if rename_val is not None or on_rename is not None or options.get("showRename", False):
        children.append(NineSlicePanel(
            textureId="hbui/text_field_anvil_default",
            style=pr.Style(width="100%", height=18.0, paddingHorizontal=4.0),
            children=pr.Input(
                value="" if rename_val is None else to_text_str(rename_val),
                onChange=on_rename,
                style=pr.Style(width="100%", height=14.0),
            ),
        ))

    children.append(_build_anvil_slot_row(
        (inputA, inputB, output), invalid, options.get("onSlotClick", None),
    ))
    cost_row = _build_anvil_cost_row(
        repair_cost, can_afford, too_expensive, options.get("costText", None)
    )
    if cost_row is not None:
        children.append(cost_row)

    return McPanel(
        title=options.get("title", "Anvil"),
        variant="anvil",
        icon="hbui/anvil",
        onClose=options.get("onClose", None),
        style=style,
        children=children,
    )


def _filter_recipes(recipes, active_cat, query_text, craftable_only):
    q = to_text_str(query_text).strip().lower()
    out = []
    for idx, rec in enumerate(recipes or ()):
        spec = rec if isinstance(rec, dict) else {"itemName": to_text_str(rec)}
        cat = spec.get("category", "all")
        if active_cat != "all" and cat != active_cat:
            continue
        if craftable_only and not bool(spec.get("craftable", True)):
            continue
        if q:
            hay = (
                to_text_str(spec.get("name", ""))
                + " "
                + to_text_str(spec.get("itemName", ""))
            ).lower()
            if q not in hay:
                continue
        out.append((idx, spec))
    return out


def _select_recipe_tab(set_cat, cat_id):
    play_semantic_sound("click", "neutral")
    set_cat(cat_id)


def _toggle_craftable_filter(cur_val, set_val):
    play_semantic_sound("toggle", "neutral")
    set_val(not bool(cur_val))


def _pick_recipe(set_sel, on_select, idx, spec):
    set_sel(idx)
    if callable(on_select):
        on_select(spec)


def _build_recipe_tabs_row(categories, active_cat, set_cat):
    tab_els = []
    for idx, cat in enumerate(categories):
        cid = cat.get("id", str(idx))
        is_sel = (cid == active_cat)
        bg_id = (
            "hbui/recipe_book_tab_up_selected" if is_sel
            else "hbui/recipe_book_tab_up_default"
        )
        tab_src, _ = resolve_nineslice(bg_id)
        icon_tex = cat.get("textureId", "hbui/recipe_category_icon_all")
        tab_els.append(pr.Button(
            key="rtab_" + str(cid),
            style=pr.Style(width=20.0, height=18.0),
            onClick=partial(_select_recipe_tab, set_cat, cid),
            buttonBuilder=partial(
                _slot_state_image_builder,
                {
                    pr.ButtonState.default: tab_src,
                    pr.ButtonState.hover: tab_src,
                    pr.ButtonState.pressed: tab_src,
                },
            ),
            children=OreImage(
                textureId=icon_tex,
                style=pr.Style(width=12.0, height=12.0),
            ),
        ))
    return pr.Panel(
        style=pr.Style(
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            gap=2.0,
        ),
        children=tab_els,
    )


def _build_recipe_grid_rows(filtered, cols, selected_idx, on_pick_ctx):
    set_sel, on_select = on_pick_ctx
    rows = []
    total = len(filtered)
    for start in range(0, total, cols):
        chunk = filtered[start:start + cols]
        row_slots = []
        for idx, spec in chunk:
            craftable = bool(spec.get("craftable", True))
            row_slots.append(ItemSlot(
                key="rec_" + str(idx),
                item=spec,
                variant="recipe",
                selected=(selected_idx == idx),
                disabled=(not craftable),
                onClick=partial(_pick_recipe, set_sel, on_select, idx, spec),
            ))
        rows.append(pr.Panel(
            key="rrow_" + str(start),
            style=pr.Style(
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                gap=1.0,
            ),
            children=row_slots,
        ))
    return rows


def _build_recipe_search_row(query, set_query, craftable_only, set_craftable):
    craft_tex = (
        "hbui/craftable_icon_default" if craftable_only
        else "hbui/craftable_icon_disabled"
    )
    craft_src, _ = resolve_nineslice("hbui/item_slot_default")
    craft_states = {
        pr.ButtonState.default: craft_src,
        pr.ButtonState.hover: craft_src,
        pr.ButtonState.pressed: craft_src,
    }
    return pr.Panel(
        style=pr.Style(
            width="100%", flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center, gap=4.0,
        ),
        children=[
            NineSlicePanel(
                textureId="hbui/text_field_recipe_book_default",
                style=pr.Style(
                    flex=1, height=16.0, paddingHorizontal=3.0,
                    flexDirection=pr.FlexDirection.row,
                    alignItems=pr.AlignItems.center, gap=3.0,
                ),
                children=[
                    OreIcon(name="Search", size=8.0, color=palette_color("white")),
                    pr.Input(
                        value=query, onChange=set_query,
                        style=pr.Style(flex=1, height=12.0),
                    ),
                ],
            ),
            pr.Button(
                style=pr.Style(width=16.0, height=16.0),
                onClick=partial(_toggle_craftable_filter, craftable_only, set_craftable),
                buttonBuilder=partial(_slot_state_image_builder, craft_states),
                children=OreImage(
                    textureId=craft_tex, style=pr.Style(width=11.0, height=11.0),
                ),
            ),
        ],
    )


@pr.Component
def RecipeBookPanel(recipes=None, onSelectRecipe=None, style=None, **options):
    """Searchable craftable recipe grid with Bedrock category tabs."""
    active_cat, set_cat = pr.use_state(options.get("initialCategory", "all"))
    query, set_query = pr.use_state(options.get("initialQuery", ""))
    craftable_only, set_craftable = pr.use_state(
        bool(options.get("craftableOnly", False))
    )
    selected_idx, set_sel = pr.use_state(None)

    categories = options.get("categories") or _RECIPE_CATEGORIES
    cols = max(1, int(options.get("columns", 5)))
    grid_h = float(options.get("gridHeight", 64.0))
    filtered = _filter_recipes(recipes, active_cat, query, craftable_only)

    grid_rows = _build_recipe_grid_rows(
        filtered, cols, selected_idx, (set_sel, onSelectRecipe)
    )
    if not grid_rows:
        grid_rows = [
            OreCaption(content="No matching recipes", color=palette_color("text_dim")),
        ]

    grid_box = NineSlicePanel(
        textureId="hbui/scrollview_border_recipe_book",
        style=pr.Style(width="100%", height=grid_h, padding=3.0),
        children=pr.ScrollView(
            style=pr.Style(width="100%", height=max(16.0, grid_h - 6.0)),
            children=pr.Panel(
                style=pr.Style(flexDirection=pr.FlexDirection.column, gap=1.0),
                children=grid_rows,
            ),
        ),
    )
    return McPanel(
        title=options.get("title", "Recipe Book"),
        variant="recipe_book",
        onClose=options.get("onClose", None),
        style=style,
        children=[
            _build_recipe_tabs_row(categories, active_cat, set_cat),
            _build_recipe_search_row(query, set_query, craftable_only, set_craftable),
            grid_box,
        ],
    )


def _trade_row_bg_builder(disabled, state):
    if disabled:
        col = rgba_to_color(_TRADE_ROW_DISABLED_RGBA)
    elif state == pr.ButtonState.pressed:
        col = rgba_to_color(_TRADE_ROW_PRESSED_RGBA)
    elif state == pr.ButtonState.hover:
        col = rgba_to_color(_TRADE_ROW_HOVER_RGBA)
    else:
        col = rgba_to_color(_TRADE_ROW_DEFAULT_RGBA)
    return pr.Image(
        src="textures/ui/white_bg",
        color=col,
        style=pr.Style(width="100%", height="100%"),
    )


def _build_trade_arrow(disabled, out_of_stock):
    layers = [
        OreImage(
            textureId="hbui/arrow-right",
            color=palette_color("white") if not disabled else palette_color("text_dim"),
            style=pr.Style(width=10.0, height=10.0, zIndex=1),
        ),
    ]
    if out_of_stock or disabled:
        layers.append(OreImage(
            textureId="hbui/disabled_cross",
            style=pr.Style(
                position=pr.Position.absolute,
                top=0.0, left=0.0, width=10.0, height=10.0, zIndex=2,
            ),
        ))
    return pr.Panel(
        style=pr.Style(
            width=12.0, height=12.0,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
        ),
        children=layers,
    )


def _build_trade_row_items(buy_a, sell, options, flags):
    disabled, out_of_stock, can_afford = flags
    items = []
    if buy_a is not None:
        items.append(ItemSlot(item=buy_a, size=18.0, interactive=False))
    emerald_cost = options.get("emeraldCost", None)
    if emerald_cost is not None:
        cost_col = palette_color("white") if can_afford else rgba_to_color(_XP_RED_RGBA)
        items.append(pr.Panel(
            style=pr.Style(
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center, gap=2.0,
            ),
            children=[
                OreIcon(name="Emerald", size=10.0),
                OreText(content=str(emerald_cost), variant="caption", color=cost_col, shadow=True),
            ],
        ))
    buy_b = options.get("buyB", None)
    if buy_b is not None:
        items.append(OreImage(textureId="hbui/plus_light", style=pr.Style(width=7.0, height=7.0)))
        items.append(ItemSlot(item=buy_b, size=18.0, interactive=False))
    items.append(_build_trade_arrow(disabled, out_of_stock))
    if sell is not None:
        items.append(ItemSlot(item=sell, size=18.0, interactive=False))
    label = options.get("label", None)
    if label:
        items.append(OreText(
            content=label, variant="caption",
            color=palette_color("white") if can_afford else palette_color("text_dim"),
            style=pr.Style(flex=1),
        ))
    return items


@pr.Component
def TradeOfferRow(buyA=None, sell=None, onClick=None, style=None, **options):
    """Villager trade row: input A (+ optional input B) -> arrow -> output + emerald cost."""
    out_of_stock = bool(options.get("outOfStock", False))
    disabled = bool(options.get("disabled", False)) or out_of_stock
    can_afford = bool(options.get("canAfford", True))
    selected = bool(options.get("selected", False))

    row_items = _build_trade_row_items(
        buyA, sell, options, (disabled, out_of_stock, can_afford)
    )
    border_col = (
        palette_color("focus_white") if selected else palette_color("border_dark")
    )
    layers = build_frame_overlays(
        (1.0, 1.0, 0.0),
        {
            "border": border_col,
            "top_bevel": rgba_to_color((1.0, 1.0, 1.0, 0.16)),
            "bot_bevel": rgba_to_color((0.0, 0.0, 0.0, 0.28)),
        },
        include_bg=False, z_base=1,
    )
    layers.append(pr.Panel(
        style=pr.Style(
            width="100%", paddingHorizontal=5.0, paddingVertical=3.0,
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center, gap=4.0, zIndex=2,
        ),
        children=row_items,
    ))
    btn_style = merge_style(
        pr.Style(
            width="100%", minHeight=24.0,
            opacity=0.65 if (disabled or not can_afford) else 1.0,
        ),
        style,
    )
    return pr.Button(
        style=btn_style,
        onClick=partial(_on_slot_press, disabled, onClick),
        buttonBuilder=partial(_trade_row_bg_builder, disabled),
        children=layers,
    )


def _build_paper_doll_props(entity_id_pair, render_type, dims, options):
    entity_ident, entity_id = entity_id_pair
    width, height = dims
    props = {
        "style": pr.Style(width=max(16.0, width - 8.0), height=max(16.0, height - 8.0)),
    }
    if render_type is not None:
        props["renderType"] = render_type
    if entity_ident is not None:
        props["entityIdentifier"] = entity_ident
    if entity_id is not None:
        props["entityId"] = entity_id
    if options.get("dollRef") is not None:
        props["ref"] = options["dollRef"]
    for key in (
        "skeletonModelName", "animation", "animationLooped",
        "blockGeometryModelName", "scale", "renderDepth",
        "initRotX", "initRotY", "initRotZ", "molangDict",
        "rotationAxis", "lightDirection",
    ):
        if key in options and options[key] is not None:
            props[key] = options[key]
    return props


@pr.Component
def OrePaperDoll(entityIdentifier=None, entityId=None, renderType=None,
                 style=None, **options):
    """Framed pr.PaperDoll entity/player/block model preview inside an Ore recessed viewport."""
    width = float(options.get("width", 64.0))
    height = float(options.get("height", 80.0))
    title = options.get("title", None)
    caption = options.get("caption", None)
    bg_col = coerce_color(options.get("backgroundColor", None)) or palette_color("bg_darker")
    doll_props = _build_paper_doll_props(
        (entityIdentifier, entityId), renderType, (width, height), options
    )
    viewport = BevelBox(
        role="neutral80", reversedBevel=True,
        backgroundColor=bg_col, borderColor=palette_color("border_dark"),
        style=pr.Style(
            width=width, height=height, padding=3.0,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.center,
        ),
        children=pr.PaperDoll(**doll_props),
    )
    if not title and not caption:
        outer_style, _ = split_container_style(style)
        return viewport if outer_style is None else pr.Panel(style=outer_style, children=viewport)

    frame_items = []
    if title:
        frame_items.append(OreText(content=title, variant="caption", shadow=True))
    frame_items.append(viewport)
    if caption:
        frame_items.append(OreCaption(content=caption))
    return pr.Panel(
        style=merge_style(
            pr.Style(
                flexDirection=pr.FlexDirection.column,
                alignItems=pr.AlignItems.center, gap=3.0,
            ),
            style,
        ),
        children=frame_items,
    )


def _heart_icon_box(key_str, fill_tex, size):
    layers = [
        OreImage(
            textureId="vanilla/heart_background",
            style=pr.Style(
                position=pr.Position.absolute,
                top=0.0, left=0.0, width=size, height=size, zIndex=1,
            ),
        ),
    ]
    if fill_tex is not None:
        layers.append(OreImage(
            textureId=fill_tex,
            style=pr.Style(
                position=pr.Position.absolute,
                top=0.0, left=0.0, width=size, height=size, zIndex=2,
            ),
        ))
    return pr.Panel(
        key=key_str,
        style=pr.Style(width=size, height=size),
        children=layers,
    )


@pr.Component
def HealthHeartBar(health=20, maxHealth=20, hardcore=False, style=None,
                   **options):
    """Minecraft heart HUD bar using authentic extracted vanilla heart textures."""
    hp = max(0.0, float(health))
    max_hp = max(2.0, float(maxHealth))
    absorption = max(0.0, float(options.get("absorption", 0.0)))
    variant = options.get("variant", "normal")
    is_hc = bool(hardcore)
    heart_sz = float(options.get("heartSize", 9.0))
    gap = float(options.get("gap", 1.0))
    per_row = max(1, int(options.get("perRow", 10)))

    full_tex, half_tex = _HEART_TEXTURES.get(
        (variant, is_hc), _HEART_TEXTURES[("normal", is_hc)]
    )
    abs_full, abs_half = _HEART_TEXTURES[("absorption", is_hc)]

    heart_nodes = []
    num_hearts = int(math.ceil(max_hp / 2.0))
    for i in range(num_hearts):
        rem = hp - (i * 2.0)
        if rem >= 2.0:
            fg = full_tex
        elif rem >= 1.0:
            fg = half_tex
        else:
            fg = None
        heart_nodes.append(_heart_icon_box("hp_" + str(i), fg, heart_sz))

    num_abs = int(math.ceil(absorption / 2.0))
    for j in range(num_abs):
        rem = absorption - (j * 2.0)
        fg = abs_full if rem >= 2.0 else (abs_half if rem >= 1.0 else None)
        heart_nodes.append(_heart_icon_box("abs_" + str(j), fg, heart_sz))

    rows = []
    for start in range(0, len(heart_nodes), per_row):
        rows.append(pr.Panel(
            key="hrow_" + str(start),
            style=pr.Style(
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                gap=gap,
            ),
            children=heart_nodes[start:start + per_row],
        ))

    bar_style = merge_style(
        pr.Style(flexDirection=pr.FlexDirection.column, gap=gap),
        style,
    )
    return pr.Panel(style=bar_style, children=rows)


@pr.Component
def InventoryHotbar(items=None, selectedIndex=0, onSelect=None, style=None,
                    **options):
    """9-slot Minecraft hotbar strip with active selection frame."""
    slot_count = max(1, int(options.get("slots", 9)))
    slot_size = float(options.get("slotSize", 20.0))
    disabled = bool(options.get("disabled", False))
    items_seq = items if items is not None else ()

    slots = []
    for i in range(slot_count):
        entry = None
        if isinstance(items_seq, dict):
            entry = items_seq.get(i)
        elif i < len(items_seq):
            entry = items_seq[i]
        is_active = (selectedIndex == i)
        slots.append(ItemSlot(
            key="hb_" + str(i),
            item=entry,
            variant="hotbar_active" if is_active else "hotbar",
            size=slot_size,
            selected=is_active,
            disabled=disabled,
            onClick=partial(_fire_slot_index, onSelect, i),
        ))

    bar_style = merge_style(
        pr.Style(
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            padding=1.0,
            gap=0.0,
        ),
        style,
    )
    return BevelBox(
        role="neutral100",
        borderWidth=1.0,
        bevelWidth=0.0,
        backgroundColor=palette_color("bg_darker"),
        borderColor=palette_color("border_dark"),
        style=bar_style,
        children=slots,
    )


__all__ = [
    "McPanel",
    "ItemSlot",
    "ContainerGrid",
    "FurnaceProgress",
    "AnvilPanel",
    "RecipeBookPanel",
    "TradeOfferRow",
    "OrePaperDoll",
    "HealthHeartBar",
    "InventoryHotbar",
]
