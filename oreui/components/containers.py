# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Ore UI v2 Containers, Continuous OptionPanel, 1/3-2/3 Split Layout & Native ScrollView (Python 2.7).

Implements Sections 3.2, 3.4.5, 3.6 of `docs/STEP7_EXECUTION_PLAN.md`:
  - `OreOptionPanel`: 32px minimum row with inset top and bottom bevels.
  - `OreScrollView`: delegates directly to `OreScrollContainer` (`NativeOreMouseScrollView`
    with `6px` 3D thumb inset `2px` over centered `2px` `#58585a` rail, or `NativeOreTouchScrollView`).
  - `OreTwoColumnLayout`: exact `33.333%` (`#313233` + `1px` `#1e1e1f` border) / `66.667%`
    (`#48494a`) split verified against `:4173/harness/` `EditWorld` & `Settings` live DOM.
"""

from functools import partial

from ..core._button import NativeOrePressable
from ..core._clip import NativeOreClipPanel
from ..core._motion import (
    ACCORDION_COLLAPSE_MS,
    ACCORDION_EXPAND_MS,
    ACCORDION_SPRING,
    LINEAR,
    use_presence_transition,
)
from ..core._page_cache import OrePageCache
from ..core._portal import OrePortalHost
from ..core._preloader import OreSkinPreloader
from ..core._protocol_visuals import OreAssetImage, cover_texture
from ..core._scroll import OreScrollContainer, get_scrollbar_gutter
from ..core.input_mode import is_touch_mode, use_input_mode
from ..core.metrics import get_oracle_backdrop, is_oracle_mode, use_viewport
from ..core.pyreact_bridge import get_pyreact
from ..core.theme import palette_color, resolve_semantic_color
from ..tokens.spacing import BREAKPOINTS, LAYERS, LAYOUT
from ._utils import coerce_color, merge_style, normalize_children_list, split_container_style
from .button import OreButton
from .feedback import OreDivider
from .media import BevelBox, NineSlicePanel, OreIcon, OreImage
from .selection import (
    build_switch_row_backdrop,
    resolve_switch_sound,
    toggle_switch_cb,
    use_switch_row_bridge,
)
from .typography import OreCaption, OreHeading, OreLabel, OreText

pr = get_pyreact()


@pr.Component
def OreSurface(role="neutral", state="default", style=None, children=None, **options):
    """Semantic Bedrock Ore UI surface background panel."""
    collection_id = options.get("collectionId", None)
    bg_col = coerce_color(options.get("backgroundColor", None))
    if bg_col is None:
        bg_col = resolve_semantic_color(
            role, "background", state, collection_id=collection_id, fallback_palette="bg_surface",
        )

    if bool(options.get("elevated", False)):
        return NineSlicePanel(
            textureId="panel_elevated_dark",
            style=style,
            children=children,
        )
    if bool(options.get("bordered", False)) or bool(options.get("beveled", False)):
        return BevelBox(
            role=role,
            state=state,
            collectionId=collection_id,
            backgroundColor=bg_col,
            borderWidth=float(options.get("borderWidth", 1.0)),
            bevelWidth=float(options.get("bevelWidth", 1.0 if options.get("beveled", False) else 0.0)),
            bottomLip=float(options.get("bottomLip", 0.0)),
            style=style,
            children=children,
        )

    outer_style, inner_style = split_container_style(style)
    layers = [
        pr.Image(
            color=bg_col,
            style=pr.Style(position=pr.Position.absolute, top=0.0, left=0.0, right=0.0, bottom=0.0, zIndex=1),
        ),
    ]
    child_list = normalize_children_list(children)
    if child_list or inner_style is not None:
        layers.append(
            pr.Panel(
                style=merge_style(pr.Style(flexGrow=1, flexShrink=0, zIndex=2), inner_style),
                children=child_list,
            )
        )
    return pr.Panel(style=outer_style, children=layers)


@pr.Component
def OreSectionHeader(title="", style=None, **options):
    """Settings / Option list section header with full-width `2px` groove divider."""
    show_divider = bool(options.get("showDivider", True))
    description = options.get("description", None)
    action = options.get("action", None)
    compact = bool(options.get("compact", False))

    title_el = (
        OreText(content=title, variant="body", color=palette_color("secondary_grey"), singleLine=True)
        if compact else OreHeading(content=title, level=int(options.get("level", 4)))
    )
    row_items = [pr.Panel(style=pr.Style(flexGrow=1, flexShrink=1), children=title_el)]
    if action is not None:
        row_items.append(action)

    rows = [
        pr.Panel(
            style=pr.Style(
                width="100%",
                paddingHorizontal=float(options.get("paddingHorizontal", 12.0)),
                paddingTop=float(options.get("paddingTop", 6.0)),
                paddingBottom=float(options.get("paddingBottom", 4.0)),
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.space_between,
                gap=6.0,
            ),
            children=row_items,
        ),
    ]
    if description:
        rows.append(
            pr.Panel(
                style=pr.Style(width="100%", paddingHorizontal=12.0, paddingBottom=4.0),
                children=OreCaption(content=description),
            )
        )
    if show_divider:
        rows.append(OreDivider())

    return pr.Panel(
        style=merge_style(pr.Style(width="100%", flexDirection=pr.FlexDirection.column, flexShrink=0), style),
        children=rows,
    )


def _build_option_top_row(title, description, control, disabled, show_lock):
    copy_items = []
    if title:
        copy_items.append(OreLabel(content=title, disabled=disabled))
    if description:
        copy_items.append(OreCaption(content=description))

    top_items = []
    if copy_items:
        top_items.append(
            pr.Panel(
                style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, gap=0.0),
                children=copy_items,
            )
        )
    if control is not None:
        # Preserve the 20px content strut in a measured scroll child even when
        # only the 14px switch track and a single line of copy are present.
        right_slot = []
        if disabled and show_lock:
            right_slot.append(OreIcon(name="lockIcon", size=10.0, color=palette_color("secondary_grey")))
        right_slot.append(control)
        ctrl_name = getattr(getattr(control, "comp_type", None), "__name__", "")
        is_switch = ctrl_name in ("OreSwitch", "HardcoreSwitch")
        top_items.append(
            pr.Panel(
                style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, flexShrink=0,
                               height=20.0 if not description else None,
                               left=LAYOUT["switch_track_left"] if is_switch else None,
                               gap=4.0),
                children=right_slot,
            )
        )
    if not top_items:
        return None
    return pr.Panel(
        style=pr.Style(
            width="100%",
            flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center,
            justifyContent=pr.JustifyContent.space_between,
            gap=8.0,
        ),
        children=top_items,
    )


def _surface_edge(top):
    # Harness f6d6aa66f29a3c: white 10% / black 30% composited on #48494a.
    # The upper border is painted after the fixed shadow when the row meets the header.
    color = palette_color("white", 26.0 / 255.0) if top else pr.Color(50 / 255.0, 51 / 255.0, 52 / 255.0)
    return pr.Image(
        color=color,
        style=pr.Style(position=pr.Position.absolute, left=0, right=0, height=1.0,
                       top=0 if top else None, bottom=None if top else 0,
                       zIndex=LAYERS["top_shadow"] + 1 if top else 1),
    )


def _extract_switch_meta(control):
    if control is None or not isinstance(control, pr.Element):
        return None
    ctrl_name = getattr(getattr(control, "comp_type", None), "__name__", "")
    if ctrl_name not in ("OreSwitch", "HardcoreSwitch"):
        return None
    props = control.props if isinstance(control.props, dict) else {}
    return {
        "is_hc": (ctrl_name == "HardcoreSwitch") or bool(props.get("hardcore", False)),
        "checked": bool(props.get("checked", False)),
        "disabled": bool(props.get("disabled", False)),
        "vstate": props.get("visualState", None),
        "on_change": props.get("onChange", None),
        "props": props,
    }


def _clone_switch_with_bridge(control, bridge):
    if control is None or not isinstance(control, pr.Element):
        return control
    new_props = dict(control.props)
    new_props["rowHoverBridge"] = bridge
    return pr.Element(
        comp_type=control.comp_type,
        props=new_props,
        style=control.style,
        children=control.children,
        key=control.key,
        ref=control.ref,
    )


def _resolve_option_row_interaction(control, sw_meta, on_row_click, disabled, row_bridge):
    if sw_meta is not None:
        if disabled or sw_meta["disabled"] or sw_meta["vstate"] is not None:
            return (control, None)
        linked_ctrl = _clone_switch_with_bridge(control, row_bridge)
        click_cb = (
            on_row_click if callable(on_row_click)
            else partial(toggle_switch_cb, sw_meta["checked"], sw_meta["on_change"])
        )
        props = sw_meta["props"]
        row_btn = build_switch_row_backdrop(click_cb, row_bridge, {
            "sound": resolve_switch_sound(sw_meta["is_hc"], sw_meta["checked"], props),
            "hover_sound": props.get("hoverSound", props.get("soundEffectHovered", None)),
            "hc_press_sound": sw_meta["is_hc"] and (not sw_meta["checked"]),
        })
        return (linked_ctrl, row_btn)
    if callable(on_row_click) and not disabled:
        return (control, build_switch_row_backdrop(on_row_click, None, {"sound": "random.click"}))
    return (control, None)


@pr.Component
def OreOptionPanel(title="", control=None, style=None, children=None, **options):
    """Place both bevels inside the row, including at group boundaries."""
    row_bridge = use_switch_row_bridge()
    disabled = bool(options.get("disabled", False))
    show_divider = bool(options.get("showDivider", options.get("bottomDivider", True)))
    description = options.get("description", options.get("caption", None))
    pad_left, pad_right = float(options.get("paddingLeft", 12.0)), float(options.get("paddingRight", 12.0))
    eff_control, row_bg_btn = _resolve_option_row_interaction(
        control, _extract_switch_meta(control), options.get("onRowClick", None), disabled, row_bridge,
    )

    child_list = normalize_children_list(children)
    caption_below = bool(child_list) and not options.get("descriptionAbove", False)
    body_rows = []
    top_row = _build_option_top_row(
        title, None if caption_below else description, eff_control,
        disabled, bool(options.get("showLockIcon", False)),
    )
    if top_row is not None:
        body_rows.append(top_row)
    body_rows.extend(child_list)
    if caption_below and description:
        body_rows.append(OreCaption(content=description))

    row_style = pr.Style(
        width="100%", minHeight=32.0, paddingLeft=pad_left, paddingRight=pad_right,
        paddingTop=6.0, paddingBottom=6.0, flexDirection=pr.FlexDirection.column,
        justifyContent=pr.JustifyContent.center, flexShrink=0, gap=2.0,
        zIndex=2 if row_bg_btn is not None else None,
    )
    row = pr.Panel(style=merge_style(row_style, style), children=body_rows)
    if not show_divider and row_bg_btn is None:
        return row
    # Pyreact positions absolute children relative to the parent's padded content.
    layers = [row_bg_btn] if row_bg_btn is not None else []
    if show_divider:
        layers.extend([_surface_edge(True), _surface_edge(False)])
    layers.append(row)
    return pr.Panel(style=pr.Style(width="100%", flexShrink=0), children=layers)


@pr.Component
def OrePanelWithAction(title="", actionLabel=None, onAction=None, style=None, **options):
    """Elevated panel pairing title/description with a trailing or bottom `OreButton`."""
    action_slot = options.get("action", None)
    if action_slot is None and actionLabel:
        action_slot = OreButton(
            label=actionLabel,
            onClick=onAction,
            role=options.get("actionRole", "secondary"),
            icon=options.get("actionIcon", None),
            disabled=bool(options.get("actionDisabled", False)),
        )

    copy_items = []
    if title:
        copy_items.append(OreLabel(content=title))
    if options.get("description", None):
        copy_items.append(OreCaption(content=options["description"]))

    bottom_layout = options.get("actionPosition", "right") == "bottom"
    header_items = [
        pr.Panel(style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, gap=1.0), children=copy_items),
    ]
    if action_slot is not None and not bottom_layout:
        header_items.append(action_slot)

    rows = [
        pr.Panel(
            style=pr.Style(
                width="100%",
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                justifyContent=pr.JustifyContent.space_between,
                gap=8.0,
            ),
            children=header_items,
        ),
    ]
    rows.extend(normalize_children_list(options.get("children", None)))
    if action_slot is not None and bottom_layout:
        rows.append(action_slot)

    return NineSlicePanel(
        textureId="panel_elevated_dark",
        style=merge_style(
            pr.Style(width="100%", paddingHorizontal=12.0, paddingVertical=8.0, flexDirection=pr.FlexDirection.column, flexShrink=0, gap=6.0),
            style,
        ),
        children=rows,
    )


def _build_card_parts(title, children, options):
    sections = []
    media = options.get("media", None)
    if media is None and (options.get("mediaTextureId") or options.get("mediaSrc")):
        mh = float(options.get("mediaHeight", 56.0))
        media = NativeOreClipPanel(
            style=pr.Style(width="100%", height=mh, flexShrink=0),
            children=OreImage(src=options.get("mediaSrc", None), textureId=options.get("mediaTextureId", None), style=pr.Style(width="100%", height=mh)),
        )
    if media is not None:
        sections.append(media)

    body_items = []
    if title:
        body_items.append(OreLabel(content=title))
    if options.get("subtitle", None):
        body_items.append(OreCaption(content=options["subtitle"]))
    if options.get("description", None):
        body_items.append(OreText(content=options["description"], variant="body"))
    body_items.extend(normalize_children_list(children))
    if body_items:
        sections.append(pr.Panel(style=pr.Style(width="100%", padding=8.0, flexDirection=pr.FlexDirection.column, gap=4.0), children=body_items))

    footer_items = normalize_children_list(options.get("footer", None))
    if footer_items:
        sections.append(OreDivider())
        sections.append(
            pr.Panel(
                style=pr.Style(width="100%", paddingHorizontal=8.0, paddingVertical=6.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.flex_end, gap=4.0),
                children=footer_items,
            )
        )
    return sections


@pr.Component
def OreCard(title=None, style=None, children=None, **options):
    """Bedrock Ore UI 9-slice card (`panel_elevated_dark`) with clipped media, body & footer."""
    sections = _build_card_parts(title, children, options)
    card_style = merge_style(pr.Style(width="100%", flexDirection=pr.FlexDirection.column, flexShrink=0), style)
    on_click = options.get("onClick", None)
    if on_click is None:
        return NineSlicePanel(textureId="panel_elevated_dark", style=card_style, children=sections)

    return NativeOrePressable(
        skinPrefix="btn_neutral", disabled=bool(options.get("disabled", False)),
        pressOffset=2.0, sound="random.click", onClick=on_click, style=card_style,
        children=pr.Panel(style=pr.Style(width="100%", paddingBottom=2.0, flexDirection=pr.FlexDirection.column), children=sections),
    )


def _toggle_acc(is_open, set_open, on_change):
    nxt = not bool(is_open)
    set_open(nxt)
    if callable(on_change):
        on_change(nxt)


@pr.Component
def OreAccordion(title="", children=None, style=None, **options):
    """Collapsible Bedrock Ore UI accordion with 225ms overshoot expand & 100ms linear collapse."""
    internal_open, set_internal_open = pr.use_state(bool(options.get("defaultExpanded", False)))
    ctrl_open = options.get("expanded", None)
    is_open = internal_open if ctrl_open is None else bool(ctrl_open)
    disabled = bool(options.get("disabled", False))
    dark = bool(options.get("dark", False))
    hdr_h = float(options.get("headerHeight", LAYOUT["button_height_lg"]))
    ink = palette_color("secondary_grey" if disabled else "white")

    mounted, progress, _p2, is_anim = use_presence_transition(
        is_open, ACCORDION_EXPAND_MS, ACCORDION_COLLAPSE_MS,
        enter_easing=ACCORDION_SPRING, exit_easing=LINEAR,
    )
    content_ref = pr.use_ref(None)
    measured_h_ref = pr.use_ref(0.0)
    if content_ref.current is not None and hasattr(content_ref.current, "GetSize"):
        sz = content_ref.current.GetSize()
        if sz and float(sz[1]) > 1.0:
            measured_h_ref.current = float(sz[1])

    left_items = [OreIcon(name=options["icon"], size=12.0, color=ink)] if options.get("icon") else []
    left_items.append(OreText(content=title, variant="row_title", color=ink, singleLine=True))
    if options.get("count", None) is not None:
        left_items.append(OreText(content="(%s)" % str(options["count"]), variant="row_title", color=palette_color("text_dim"), singleLine=True))

    header = NativeOrePressable(
        key=options.get("headerTestId", "accordion-pressable"),
        skinPrefix="btn_dark" if dark else "btn_neutral", disabled=disabled, pressOffset=0.0 if dark else 2.0, sound="random.click",
        onClick=partial(_toggle_acc, is_open, set_internal_open, options.get("onChange", options.get("onToggle", None))),
        style=pr.Style(width="100%", height=hdr_h, flexShrink=0),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%", paddingLeft=10.0, paddingRight=11.0 if dark else 10.0, paddingBottom=0.0 if dark else 2.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.space_between, gap=4.0),
            children=[
                pr.Panel(style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0), children=left_items),
                OreImage(textureId="hbui/arrowupwhite" if is_open else "hbui/arrow-down_14x8", style=pr.Style(width=8.0, height=4.0, marginRight=-1.0) if is_open else pr.Style(width=7.0, height=4.0)),
            ],
        ),
    )
    parts = [header]
    if mounted:
        body_pb = float(options.get("bodyPaddingBottom", 5.0 if dark else 0.0))
        target_h = measured_h_ref.current
        clip_h = max(0.5, target_h * max(0.0, float(progress))) if is_anim else None
        parts.append(NativeOreClipPanel(
            key="acc_body_anim",
            style=pr.Style(width="100%", height=clip_h, flexDirection=pr.FlexDirection.column, flexShrink=0),
            children=pr.Panel(
                key=options.get("contentTestId", "accordion-content"),
                ref=content_ref,
                style=pr.Style(width="100%", paddingBottom=body_pb, flexDirection=pr.FlexDirection.column, flexShrink=0),
                children=normalize_children_list(children),
            ),
        ))
    return pr.Panel(style=merge_style(pr.Style(width="100%", flexDirection=pr.FlexDirection.column, flexShrink=0), style), children=parts)


@pr.Component
def OreScrollView(children=None, style=None, **options):
    """Genuine dual-mode `OreScrollContainer` (`scroll_mouse_only` PC / `scroll_touch_only` Touch)."""
    return OreScrollContainer(
        style=style,
        contentStyle=options.get("contentStyle", None),
        showScrollbar=bool(options.get("showScrollbar", True)),
        topShadow=bool(options.get("topShadow", False)),
        scrollResetKey=options.get("scrollResetKey", None),
        inputMode=options.get("inputMode", None),
        scrollRef=options.get("scrollRef", None),
        fadeOnMount=bool(options.get("fadeOnMount", False)),
        fadeActive=bool(options.get("fadeActive", True)),
        children=normalize_children_list(children),
    )


def _build_split_right_pane(content, wide, touch, vp_h, options):
    scrollable = bool(options.get("rightScrollable", False))
    reset_key = options.get("scrollResetKey", None)
    input_mode = options.get("inputMode", None)
    fade_on_mount = bool(options.get("fadeOnMount", False))
    fade_active = bool(options.get("fadeActive", True))

    if not wide:
        # The card ends with its content. Short tabs expose the screen backdrop.
        card = pr.Panel(
            style=pr.Style(width="100%", flexShrink=0, height=None if scrollable else "100%"),
            children=[
                pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                pr.Panel(style=pr.Style(width="100%", flexShrink=0, height=None if scrollable else "100%", zIndex=2), children=content),
            ],
        )
        inner = OreScrollView(
            style=pr.Style(width="100%", height="100%"),
            contentStyle=pr.Style(paddingBottom=options.get("scrollBottomGap", 0.0)),
            scrollResetKey=reset_key, inputMode=input_mode, scrollRef=options.get("scrollRef"),
            fadeOnMount=fade_on_mount, fadeActive=fade_active, children=card,
        ) if scrollable else card
        return pr.Panel(
            style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height="100%"),
            children=inner,
        )

    ext_gutter = 0.0 if touch else 8.0
    min_card_h = max(60.0, float(vp_h) - LAYOUT["header_height"] - 4.0)
    bordered_card = pr.Panel(
        style=pr.Style(width="100%", minHeight=min_card_h, marginTop=4.0, padding=1.0, flexDirection=pr.FlexDirection.column, flexShrink=0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1)),
            pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, zIndex=2), children=content),
        ],
    )
    wrapped = pr.Panel(style=pr.Style(width="100%", paddingRight=ext_gutter, flexShrink=0), children=bordered_card) if ext_gutter > 0.0 else bordered_card
    body = (
        OreScrollView(style=pr.Style(width="100%", height="100%"), scrollResetKey=reset_key,
                      inputMode=input_mode, scrollRef=options.get("scrollRef"),
                      fadeOnMount=fade_on_mount, fadeActive=fade_active, children=wrapped)
        if scrollable else pr.Panel(style=pr.Style(width="100%", height="100%"), children=wrapped)
    )
    return pr.Panel(
        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height="100%", paddingHorizontal=4.0, flexDirection=pr.FlexDirection.column),
        children=body,
    )


@pr.Component
def _CachedSplitPane(page, active, wide, touch, height, scrollBottomGap=4.0, fadeOnMount=True):
    ref = pr.use_ref(None)

    def _reset_scroll():
        if active and ref.current is not None:
            branch = "/scroll_touch/" if touch else "/scroll_mouse/"
            view = ref.current.GetChildByPath(branch + "scroll_view")
            pr.primitives.ScrollViewPrimitive.scroll_to(view, 0)

    pr.use_effect(_reset_scroll, (active, touch))
    return _build_split_right_pane(page, wide, touch, height, {
        "rightScrollable": True, "scrollRef": ref, "scrollBottomGap": float(scrollBottomGap),
        "fadeOnMount": bool(fadeOnMount), "fadeActive": bool(active),
    })


def _split_body(content, wide, touch, height, options):
    cache = options.get("pageCache")
    if cache is None:
        return _build_split_right_pane(content, wide, touch, height, options)
    bottom_gap = float(cache.get("scrollBottomGap", 4.0))

    def _viewport(page, active, fade_on_mount=True):
        return _CachedSplitPane(
            page=page, active=active, wide=wide, touch=touch, height=height,
            scrollBottomGap=bottom_gap, fadeOnMount=fade_on_mount,
        )

    _viewport._ore_accepts_fade = True

    return OrePageCache(
        activeKey=cache["activeKey"], renderPage=cache["renderPage"], maxCached=cache["maxCached"],
        preloadKeys=cache.get("preloadKeys"),
        visitedKeys=cache.get("visitedKeys"),
        strictMaxCached=bool(cache.get("strictMaxCached", False)),
        viewportKey=(wide, touch, height, bottom_gap),
        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, height="100%", width=None),
        renderViewport=_viewport,
    )


def _split_background(texture, vp):
    style = pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)
    flat_color = get_oracle_backdrop() if is_oracle_mode() else None
    if texture and flat_color is None:
        width, height = vp["safe_w"], vp["safe_h"]
        dimmed = cover_texture(texture, width, height)
        if dimmed:
            return [OreAssetImage(src=dimmed, width=width, height=height, style=style)]
        backdrop = OreAssetImage(src=texture, width=width, height=height, fit="cover", smooth=True, style=style)
    else:
        backdrop = pr.Image(color=coerce_color(flat_color, palette_color("bg_dark")), style=style)
    scrim = palette_color("black", 0.5) if texture else palette_color("scrim")
    return [backdrop, pr.Image(color=scrim, style=style.merge(pr.Style(zIndex=3)))]


@pr.Component
def OreTwoColumnLayout(header=None, sidebar=None, content=None, footer=None,
                       overlays=None, **options):
    """Official Bedrock 1.26.71 `33.333%` / `66.667%` two-column screen shell + `OrePortalHost`."""
    vp = use_viewport()
    live_mode = use_input_mode()
    touch = is_touch_mode(options.get("inputMode", live_mode))
    collapse = bool(options.get("collapseOnMobile", False)) and vp["compact"] and touch
    wide = (not collapse) and vp["safe_w"] >= BREAKPOINTS["desktop"] and bool(options.get("responsiveWide", True))

    column_width = min(vp["safe_w"] - 24.0, BREAKPOINTS["desktop"]) if wide else vp["safe_w"]
    sidebar_w = "100%" if collapse else options.get("sidebarWidth", column_width / 3.0)
    left_style = pr.Style(width=sidebar_w, height="100%", paddingHorizontal=4.0 if wide else 0.0, flexShrink=0)
    body_children = [pr.Panel(key="two_col_sidebar", _oreStaticShell=True, style=left_style, children=sidebar)]
    if not collapse:
        body_children.append(_split_body(content, wide, touch, vp["safe_h"], options))

    row_el = pr.Panel(
        style=pr.Style(
            width="100%",
            maxWidth=BREAKPOINTS["desktop"] if wide else None,
            flexGrow=1, flexShrink=1, flexBasis=0,
            flexDirection=pr.FlexDirection.row,
        ),
        children=body_children,
    )
    body_wrap = (
        pr.Panel(
            style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0, paddingHorizontal=12.0, alignItems=pr.AlignItems.center),
            children=row_el,
        )
        if wide else row_el
    )

    return pr.Panel(
        style=merge_style(pr.Style(width="100%", height="100%"), options.get("style", None)),
        children=_split_background(options.get("backdropTexture"), vp) + [
            pr.Panel(
                key="two_col_chrome",
                _oreStaticShell=True,
                style=pr.Style(
                    position=pr.Position.absolute,
                    left=0.0,
                    top=0.0,
                    width="100%",
                    height="100%",
                    flexDirection=pr.FlexDirection.column,
                    zIndex=4,
                ),
                children=[
                    pr.Panel(style=pr.Style(width="100%", zIndex=LAYERS["sticky"], flexShrink=0), children=header) if header is not None else None,
                    pr.Panel(
                        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
                        children=[
                            body_wrap,
                            pr.Image(
                                color=palette_color("black", 77.0 / 255.0),
                                style=pr.Style(position=pr.Position.absolute, left=0, right=0, top=0,
                                               height=1.0, zIndex=LAYERS["top_shadow"]),
                            ) if header is not None else None,
                        ],
                    ),
                    pr.Panel(style=pr.Style(width="100%", zIndex=LAYERS["sticky"], flexShrink=0), children=footer) if footer is not None else None,
                ],
            ),
        ] + normalize_children_list(overlays) + [
            OrePortalHost(),
            OreSkinPreloader(),
        ],
    )


@pr.Component
def OreCenteredPageLayout(header=None, children=None, footer=None, overlays=None,
                          **options):
    """Single-column / centered Ore UI screen shell with `OrePortalHost` & scroll support."""
    max_w = options.get("maxWidth", None)
    scrollable = bool(options.get("scrollable", True))
    gutter = get_scrollbar_gutter(is_touch_mode(options.get("inputMode", None))) if scrollable else 0.0

    inner_box = pr.Panel(
        style=pr.Style(
            width="100%",
            maxWidth=max_w,
            paddingHorizontal=float(options.get("paddingHorizontal", 10.0)),
            paddingRight=float(options.get("paddingHorizontal", 10.0)) + gutter,
            paddingVertical=float(options.get("paddingVertical", 8.0)),
            flexDirection=pr.FlexDirection.column,
            gap=float(options.get("gap", 6.0)),
        ),
        children=normalize_children_list(children),
    )
    body = (
        OreScrollContainer(
            topShadow=bool(options.get("topShadow", True)),
            inputMode=options.get("inputMode", None),
            contentStyle=pr.Style(width="100%", alignItems=pr.AlignItems.center),
            style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
            children=inner_box,
        )
        if scrollable else pr.Panel(
            style=pr.Style(width="100%", flexGrow=1, flexShrink=1, alignItems=pr.AlignItems.center),
            children=inner_box,
        )
    )

    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            pr.Image(
                color=coerce_color(options.get("backgroundColor", None), palette_color("bg_surface")),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Panel(
                style=pr.Style(width="100%", height="100%", flexDirection=pr.FlexDirection.column, zIndex=2),
                children=[
                    pr.Panel(style=pr.Style(width="100%", zIndex=LAYERS["sticky"], flexShrink=0), children=header) if header is not None else None,
                    body,
                    pr.Panel(style=pr.Style(width="100%", zIndex=LAYERS["sticky"], flexShrink=0), children=footer) if footer is not None else None,
                ],
            ),
        ] + normalize_children_list(overlays) + [
            OrePortalHost(),
            OreSkinPreloader(),
        ],
    )
