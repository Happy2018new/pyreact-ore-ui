# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""PC 3D MouseScrollbar & Touch gesture ScrollView Primitives for Ore UI v2 (Python 2.7).

Implements Section 3.4.5 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Preserves `__class__.__name__ == "ScrollViewPrimitive"` on ALL three distinct classes
    (`NativeOreScrollView`, `NativeOreMouseScrollView`, `NativeOreTouchScrollView`) via
    `type("ScrollViewPrimitive", ...)` so `PyreactMC/pyreact/layout.py` & `simulate.py`
    work seamlessly while `reconciler._same_type` re-clones cleanly on PC <-> Touch switch!
  - Positions PC `bar_and_track` at `(width - 8.0, 2.0)` with `(6.0, height - 4.0)` (`6px`
    3D thumb over centered `2px` `#58585a` rail, `2px` right inset — 0-pixel Official Harness match).
  - Prevents nested scroll views from inflating outer scroll `content_h` and cleans
    `_scroll_path_cache` on `unmount`.
"""

from ..tokens.spacing import LAYERS, LAYOUT
from ._skins import skin_image
from .input_mode import is_touch_mode, use_input_mode
from .pyreact_bridge import get_pyreact

_PR = get_pyreact()
_NATIVE = _PR.native
_BaseScrollViewPrimitive = _PR.primitives.ScrollViewPrimitive


class _OreScrollBase(_BaseScrollViewPrimitive):
    template_path = "/root/ore_scroll_tmpl"
    branch_mode = "both"  # "both" | "mouse" | "touch"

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
            _NATIVE.set_visible(track, show_scrollbar)
            if is_touch:
                bw = LAYOUT["scrollbar_width_touch"]
                _NATIVE.set_size(track, (bw, height))
                track.SetPosition((max(0.0, width - bw - 1.0), 0.0))
            else:
                bw = LAYOUT["scrollbar_width_pc"]
                inset = LAYOUT["scrollbar_inset_pc"]
                _NATIVE.set_size(track, (bw, max(0.0, height - 4.0)))
                track.SetPosition((max(0.0, width - bw - inset), 2.0))

    def _reset_scroll_top(self, host, native_path):
        branches = []
        if self.branch_mode in ("both", "touch"):
            branches.append(_NATIVE.join_path(_NATIVE.join_path(native_path, "scroll_touch"), "scroll_view"))
        if self.branch_mode in ("both", "mouse"):
            branches.append(_NATIVE.join_path(_NATIVE.join_path(native_path, "scroll_mouse"), "scroll_view"))
        for sv_path in branches:
            ctrl = _NATIVE.get_control(host, sv_path)
            if ctrl is not None and hasattr(ctrl, "asScrollView"):
                sv = ctrl.asScrollView()
                if sv is not None and hasattr(sv, "SetScrollViewPercentValue"):
                    sv.SetScrollViewPercentValue(0)

    def apply_layout(self, host, node):
        _BaseScrollViewPrimitive.apply_layout(self, host, node)
        if not node.fiber.primitive_state.get("_ore_scroll_top_inited"):
            node.fiber.primitive_state["_ore_scroll_top_inited"] = True
            self._reset_scroll_top(host, node.fiber.native_path)

    def _child_bounds(self, child, origin_x, origin_y):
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
    children = props.get("children")
    live_mode = use_input_mode()
    use_touch = is_touch_mode(live_mode if inputMode is None else inputMode)
    prim = NativeOreTouchScrollView if use_touch else NativeOreMouseScrollView
    s_key = "sv_" + ("touch_" if use_touch else "pc_") + str(scrollResetKey or "main")

    inner_style = _PR.Style(width="100%", flexShrink=0).merge(contentStyle)
    scroll_el = prim(
        key=s_key,
        ref=scrollRef,
        showScrollbar=showScrollbar,
        style=_PR.Style(width="100%", height="100%"),
        children=_PR.Panel(style=inner_style, children=children),
    )
    if not topShadow:
        return _PR.Panel(style=_PR.Style(flexGrow=1, flexShrink=0).merge(style), children=scroll_el)

    shadow_el = skin_image(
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
    return _PR.Panel(
        style=_PR.Style(flexGrow=1, flexShrink=0).merge(style),
        children=[scroll_el, shadow_el],
    )
