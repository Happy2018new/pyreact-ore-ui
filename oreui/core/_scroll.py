# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""PC 3D MouseScrollbar & Touch gesture ScrollView Primitives for Ore UI v2 (Python 2.7).

Implements Section 3.4.5 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Preserves `__class__.__name__ == "ScrollViewPrimitive"` on ALL three distinct classes
    (`NativeOreScrollView`, `NativeOreMouseScrollView`, `NativeOreTouchScrollView`) via
    `type("ScrollViewPrimitive", ...)` so `PyreactMC/pyreact/layout.py` & `simulate.py`
    work seamlessly while `reconciler._same_type` re-clones cleanly on PC <-> Touch switch!
  - Keeps the PC track at full height, with 4px insets on the rail and thumb.
  - Prevents nested scroll views from inflating outer scroll `content_h` and cleans
    `_scroll_path_cache` on `unmount`.
"""

import math
import time

from ..tokens.spacing import LAYERS, LAYOUT
from ._motion import EASE, SCROLL_FADEIN_MS, SCROLLBAR_FADE_MS, eval_easing, mark_native_dirty, use_first_mount_fade_in
from ._skins import skin_image
from .input_mode import is_touch_mode, use_input_mode
from .metrics import are_animations_enabled, get_gui_scale
from .pyreact_bridge import get_pyreact, is_runtime_event_ready

_PR = get_pyreact()
_NATIVE = _PR.native
_BaseScrollViewPrimitive = _PR.primitives.ScrollViewPrimitive
_MOUSE_THUMB = "/stack_panel/bar_and_track/stack_panel/panel/centered_panel/scroll_box/box/mouse_box"


def _thumb_height(viewport, content, scale):
    # Official Mp computes the minimum in physical pixels. The source texture
    # also draws a one-logical-pixel shadow outside the handler's border box.
    minimum = 40.0 if viewport * scale > 52.0 else 16.0
    physical = max(minimum, (viewport * viewport / content - 8.0) * scale)
    return math.floor(physical + 0.5) / scale + 1.0


class _OreScrollBase(_BaseScrollViewPrimitive):
    template_path = "/root/ore_scroll_tmpl"
    branch_mode = "both"  # "both" | "mouse" | "touch"

    def props_affect_layout(self, prev_props, next_props, style):
        return prev_props is None or prev_props.get("scrollResetKey") != next_props.get("scrollResetKey")

    def apply_layout(self, host, node):
        _BaseScrollViewPrimitive.apply_layout(self, host, node)
        fiber = node.fiber
        state = fiber.primitive_state
        if self.branch_mode != "touch" and node.content_h > node.frame_h:
            view_path = self._real_scroll_view_path(fiber.native_path, host)
            if "/scroll_mouse/" in view_path:
                thumb = _NATIVE.get_control(host, view_path + _MOUSE_THUMB)
                if thumb is not None:
                    scale = float(get_gui_scale())
                    height = _thumb_height(node.frame_h, node.content_h, scale)
                    _NATIVE.set_size(thumb, (LAYOUT["scrollbar_width_pc"], height))
                    # Compensate sub-pixel downward rounding of the thumb body so
                    # bottom-aligned scrolling lands flush with the 4px track inset
                    # without disturbing the 4px top inset at scroll_pos == 0.
                    ideal_body = node.frame_h * node.frame_h / node.content_h - 8.0
                    body_err = ideal_body - (height - 1.0)
                    y_off = 4.0 + min(0.5 / scale, max(0.0, body_err))
                    thumb.SetPosition((0.0, y_off))
        reset_key = fiber.props.get("scrollResetKey")
        if state.get("ore_scroll_key", reset_key) != reset_key:
            path = self._real_scroll_view_path(fiber.native_path, host)
            if not self.scroll_to(_NATIVE.get_control(host, path), 0):
                return
        state["ore_scroll_key"] = reset_key

    def fill_children(self, native_path):
        items = []
        if self.branch_mode in ("both", "touch"):
            tv = _NATIVE.join_path(_NATIVE.join_path(native_path, "scroll_touch"), "scroll_view")
            items.extend([
                _NATIVE.join_path(native_path, "scroll_touch"),
                tv,
                tv + "/panel",
                tv + "/panel/bar_and_track",
                tv + "/panel/background_and_viewport",
                tv + "/panel/background_and_viewport/scrolling_view_port",
            ])
        if self.branch_mode in ("both", "mouse"):
            mv = _NATIVE.join_path(_NATIVE.join_path(native_path, "scroll_mouse"), "scroll_view")
            items.extend([
                _NATIVE.join_path(native_path, "scroll_mouse"),
                mv,
                mv + "/stack_panel",
                mv + "/stack_panel/bar_and_track",
                mv + "/stack_panel/background_and_viewport",
                mv + "/stack_panel/background_and_viewport/scrolling_view_port",
            ])
        return items

    def _sync_scroll_branches(self, host, native_path, width, height):
        names = []
        if self.branch_mode in ("both", "touch"):
            names.append("scroll_touch")
        if self.branch_mode in ("both", "mouse"):
            names.append("scroll_mouse")
        for bname in names:
            ctrl = _NATIVE.get_control(host, _NATIVE.join_path(native_path, bname))
            if ctrl is not None:
                _NATIVE.set_visible(ctrl, True)
                _NATIVE.set_size(ctrl, (width, height))
                ctrl.SetPosition((0.0, 0.0))

    def _sync_all_scroll_internals(self, host, native_path, width, height, show_scrollbar):
        if self.branch_mode in ("both", "touch"):
            tv = _NATIVE.join_path(_NATIVE.join_path(native_path, "scroll_touch"), "scroll_view")
            self._sync_scroll_view_branch(host, tv, True, width, height, show_scrollbar)
        if self.branch_mode in ("both", "mouse"):
            mv = _NATIVE.join_path(_NATIVE.join_path(native_path, "scroll_mouse"), "scroll_view")
            self._sync_scroll_view_branch(host, mv, False, width, height, show_scrollbar)

    def _sync_scroll_view_branch(self, host, scroll_view_path, is_touch, width, height, show_scrollbar):
        scroll_view = _NATIVE.get_control(host, scroll_view_path)
        if scroll_view is not None:
            _NATIVE.set_visible(scroll_view, True)
            _NATIVE.set_size(scroll_view, (width, height))
            scroll_view.SetPosition((0.0, 0.0))

        body_path = scroll_view_path + ("/panel" if is_touch else "/stack_panel")
        track_path = body_path + "/bar_and_track"
        body = _NATIVE.get_control(host, body_path)
        if body is not None:
            _NATIVE.set_visible(body, True)
            _NATIVE.set_size(body, (width, height))
            body.SetPosition((0.0, 0.0))

        for path in (body_path + "/background_and_viewport", body_path + "/background_and_viewport/scrolling_view_port"):
            ctrl = _NATIVE.get_control(host, path)
            if ctrl is not None:
                _NATIVE.set_visible(ctrl, True)
                _NATIVE.set_size(ctrl, (width, height))
                ctrl.SetPosition((0.0, 0.0))

        track = _NATIVE.get_control(host, track_path)
        if track is not None:
            if is_touch:
                # Touch mode uses our zero-relayout `ore_touch_scrollbar` overlay (0s show, 2s fade-out)
                # matching Bedrock 1.26.71 `nf` (`.c5ead43212c3b0359be9 { opacity: 0 }` at rest).
                _NATIVE.set_visible(track, False)
            else:
                _NATIVE.set_visible(track, show_scrollbar)
                bw = LAYOUT["scrollbar_width_pc"]
                inset = LAYOUT["scrollbar_inset_pc"]
                # Official Mp: thumb height = viewport² / content - 2 * inset.
                # Apply the vertical insets to the images, after native sizing.
                _NATIVE.set_size(track, (bw, height))
                track.SetPosition((max(0.0, width - bw - inset), 0.0))
                track.SetLayer(LAYERS["scrollbar"], False)

    def _child_bounds(self, child, origin_x, origin_y):
        if child.display_none:
            return (0.0, 0.0)
        right = (child.frame_x - origin_x) + child.frame_w
        bottom = (child.frame_y - origin_y) + child.frame_h
        # Never propagate a nested ScrollView's inner content_h into the outer ScrollView!
        if child.fiber.comp_type.__class__.__name__ == "ScrollViewPrimitive":
            return (right, bottom)
        if getattr(child, "content_w", 0.0) > child.frame_w:
            right = (child.frame_x - origin_x) + child.content_w
        if getattr(child, "content_h", 0.0) > child.frame_h:
            bottom = (child.frame_y - origin_y) + child.content_h
        for grand in child.children:
            gr, gb = self._child_bounds(grand, origin_x, origin_y)
            if gr > right:
                right = gr
            if gb > bottom:
                bottom = gb
        return (right, bottom)


OreScrollViewPrimitive = type("ScrollViewPrimitive", (_OreScrollBase,), {
    "template_path": "/root/ore_scroll_tmpl",
    "branch_mode": "both",
})
OreMouseScrollViewPrimitive = type("ScrollViewPrimitive", (_OreScrollBase,), {
    "template_path": "/root/ore_scroll_mouse_tmpl",
    "branch_mode": "mouse",
})
OreTouchScrollViewPrimitive = type("ScrollViewPrimitive", (_OreScrollBase,), {
    "template_path": "/root/ore_scroll_touch_tmpl",
    "branch_mode": "touch",
})

NativeOreScrollView = OreScrollViewPrimitive()
NativeOreMouseScrollView = OreMouseScrollViewPrimitive()
NativeOreTouchScrollView = OreTouchScrollViewPrimitive()


def get_scrollbar_gutter(touch=None):
    """Return right padding clearance needed so PC 3D scrollbar never overlaps controls."""
    use_touch = is_touch_mode() if touch is None else bool(touch)
    return 0.0 if use_touch else LAYOUT["scrollbar_gutter_pc"]


def _use_touch_scrollbar_fade(scroll_ref, bar_ref, active):
    """Official Bedrock 1.26.71 Touch Scrollbar (`nf`): 0s snap to alpha=0.9 on scroll, 2s fade to 0."""
    st_ref = _PR.use_ref(None)
    if st_ref.current is None:
        st_ref.current = {
            "last_pos": None,
            "last_move_at": 0.0,
            "alpha": 0.0,
            "visible_phase": False,
        }
    st = st_ref.current

    def _on_tick(now):
        sctrl = scroll_ref.current
        bctrl = bar_ref.current
        if sctrl is None or bctrl is None:
            return
        sv_ctrl = sctrl.GetChildByPath("/scroll_touch/scroll_view") if hasattr(sctrl, "GetChildByPath") else None
        sv = sv_ctrl.asScrollView() if sv_ctrl is not None and hasattr(sv_ctrl, "asScrollView") else None
        if sv is None or not hasattr(sv, "GetScrollViewPos"):
            return
        pos = float(sv.GetScrollViewPos() or 0.0)
        if st["last_pos"] is None:
            st["last_pos"] = pos
            return
        moved = abs(pos - st["last_pos"]) > 0.25
        if moved:
            st["last_pos"] = pos
            st["last_move_at"] = float(now)
            st["visible_phase"] = True
            # Position & size slim 4px indicator proportionally inside viewport
            vp_sz = sctrl.GetSize() if hasattr(sctrl, "GetSize") else None
            vp_h = float(vp_sz[1]) if vp_sz and vp_sz[1] else 0.0
            if vp_h > 8.0:
                pct = float(sv.GetScrollViewPercentValue() or 0.0) / 100.0
                pct = max(0.0, min(1.0, pct))
                bar_h = max(16.0, min(vp_h * 0.45, vp_h * 0.30))
                bar_y = pct * max(0.0, vp_h - bar_h - 4.0) + 2.0
                if hasattr(bctrl, "SetSize"):
                    bctrl.SetSize((4.0, bar_h))
                if hasattr(bctrl, "SetPosition"):
                    vp_w = float(vp_sz[0]) if vp_sz else 0.0
                    bctrl.SetPosition((max(0.0, vp_w - 6.0), bar_y))
            if st["alpha"] != 0.9:
                st["alpha"] = 0.9
                if hasattr(bctrl, "SetAlpha"):
                    bctrl.SetAlpha(0.9)
                mark_native_dirty()
        elif st["visible_phase"]:
            elapsed = float(now) - st["last_move_at"]
            dur = (SCROLLBAR_FADE_MS / 1000.0) if are_animations_enabled() else 0.05
            if elapsed >= dur:
                st["alpha"] = 0.0
                st["visible_phase"] = False
                if hasattr(bctrl, "SetAlpha"):
                    bctrl.SetAlpha(0.0)
                mark_native_dirty()
            elif elapsed > 0.0:
                frac = min(1.0, max(0.0, elapsed / max(0.01, dur)))
                na = round(0.9 * (1.0 - eval_easing(frac, EASE)), 3)
                if abs(na - st["alpha"]) > 0.004:
                    st["alpha"] = na
                    if hasattr(bctrl, "SetAlpha"):
                        bctrl.SetAlpha(na)
                    mark_native_dirty()

    fn = getattr(_PR, "use_animation_frame", None)
    if fn is None:
        fn = getattr(getattr(_PR, "hooks", None), "use_animation_frame", None)
    if callable(fn):
        fn(_on_tick, active=bool(active and is_runtime_event_ready()))


@_PR.Component
def OreScrollContainer(**props):
    """Dual-mode PC (`scroll_mouse_only`) / Touch (`scroll_touch_only`) scroll container."""
    style = props.get("style")
    contentStyle = props.get("contentStyle")
    showScrollbar = props.get("showScrollbar", True)
    topShadow = props.get("topShadow", False)
    scrollResetKey = props.get("scrollResetKey")
    inputMode = props.get("inputMode")
    scrollRef = props.get("scrollRef")
    fadeOnMount = bool(props.get("fadeOnMount", False))
    fadeActive = bool(props.get("fadeActive", True))
    fadeColor = props.get("fadeColor", None)
    children = props.get("children")
    live_mode = use_input_mode()
    use_touch = is_touch_mode(live_mode if inputMode is None else inputMode)
    prim = NativeOreTouchScrollView if use_touch else NativeOreMouseScrollView

    inner_scroll_ref = _PR.use_ref(None)
    touch_bar_ref = _PR.use_ref(None)
    veil_ref = _PR.use_ref(None)

    def _bind_scroll_ref(ctrl):
        inner_scroll_ref.current = ctrl
        if scrollRef is not None:
            if callable(scrollRef):
                scrollRef(ctrl)
            else:
                scrollRef.current = ctrl

    veil_alpha = use_first_mount_fade_in(veil_ref, SCROLL_FADEIN_MS, enabled=fadeOnMount, active=fadeActive)
    _use_touch_scrollbar_fade(inner_scroll_ref, touch_bar_ref, active=(use_touch and bool(showScrollbar) and fadeActive))

    inner_style = _PR.Style(width="100%", flexShrink=0).merge(contentStyle)
    scroll_el = prim(
        # Changing the key here would destroy the entire page cache on every tab switch.
        key="sv_touch" if use_touch else "sv_pc",
        scrollResetKey=scrollResetKey,
        ref=_bind_scroll_ref,
        showScrollbar=showScrollbar,
        style=_PR.Style(width="100%", height="100%"),
        children=_PR.Panel(style=inner_style, children=children),
    )

    overlay_parts = [scroll_el]
    if fadeOnMount:
        # Solid backdrop veil (`#48494A` default) fading 1.0 -> 0.0 over 500ms ease-out.
        # Keep React props/style strictly constant so finishing the fade NEVER triggers `layout_tree()`;
        # native `SetAlpha` / `SetVisible` is managed imperatively by `use_first_mount_fade_in`.
        bg_col = fadeColor if fadeColor is not None else _PR.Color(72.0 / 255.0, 73.0 / 255.0, 74.0 / 255.0)
        overlay_parts.append(
            _PR.Image(
                key="sv_fade_veil",
                ref=veil_ref,
                color=bg_col,
                style=_PR.Style(
                    position=_PR.Position.absolute,
                    left=0,
                    top=0,
                    right=0,
                    bottom=0,
                    zIndex=max(1, LAYERS["top_shadow"] - 1),
                ),
            )
        )
    if use_touch and bool(showScrollbar):
        overlay_parts.append(
            _PR.Image(
                key="ore_touch_scrollbar",
                ref=touch_bar_ref,
                color=_PR.Color(170.0 / 255.0, 170.0 / 255.0, 170.0 / 255.0),
                style=_PR.Style(
                    position=_PR.Position.absolute,
                    right=2.0,
                    top=2.0,
                    width=4.0,
                    height=24.0,
                    opacity=0.0,
                    zIndex=LAYERS["scrollbar"],
                ),
            )
        )
    if topShadow:
        overlay_parts.append(
            skin_image(
                "content_top_shadow",
                style=_PR.Style(
                    position=_PR.Position.absolute,
                    left=0,
                    top=0,
                    width="100%",
                    height=2.0,
                    zIndex=LAYERS["top_shadow"],
                ),
            )
        )

    return _PR.Panel(
        style=_PR.Style(flexGrow=1, flexShrink=0).merge(style),
        children=overlay_parts if len(overlay_parts) > 1 else scroll_el,
    )
