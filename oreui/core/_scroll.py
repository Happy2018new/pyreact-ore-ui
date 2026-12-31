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
from .metrics import get_gui_scale
from .pyreact_bridge import get_pyreact, is_runtime_event_ready

_PR = get_pyreact()
_NATIVE = _PR.native
_BaseScrollViewPrimitive = _PR.primitives.ScrollViewPrimitive
_MOUSE_THUMB = "/stack_panel/bar_and_track/stack_panel/panel/centered_panel/scroll_box/box/mouse_box"
_TOUCH_SCROLL_LOCKS = {}
_TOUCH_SCROLL_BARS = {}


def _norm_scroll_lock_key(path):
    if not path:
        return ""
    s = str(path)
    if s.startswith("/root/"):
        return s[5:]
    return s


def _touch_scroll_view_key_from_descendant(control_path):
    if not control_path:
        return ""
    marker = "/scroll_touch/scroll_view/"
    s = str(control_path)
    idx = s.rfind(marker)
    if idx < 0:
        return ""
    return _norm_scroll_lock_key(s[:idx] + "/scroll_touch/scroll_view")


def _get_active_scroll_host():
    host_slot = getattr(getattr(_PR, "host", None), "_ACTIVE_HOST", None)
    if host_slot and len(host_slot) > 0:
        return host_slot[0]
    return None


def lock_touch_scroll_for_control(control_path):
    """Pin an ancestor Touch ScrollView at its current scroll_pos while a drag handle is active."""
    if not control_path:
        return None
    marker = "/scroll_touch/scroll_view/"
    idx = str(control_path).rfind(marker)
    if idx < 0:
        return None
    sv_view_path = str(control_path)[:idx] + "/scroll_touch/scroll_view"
    host = _get_active_scroll_host()
    if host is None:
        return None
    sv_ctrl = _NATIVE.get_control(host, sv_view_path)
    sv = sv_ctrl.asScrollView() if (sv_ctrl is not None and hasattr(sv_ctrl, "asScrollView")) else None
    if sv is None or (not hasattr(sv, "GetScrollViewPos")) or (not hasattr(sv, "SetScrollViewPos")):
        return None
    saved_pos = max(0.0, float(sv.GetScrollViewPos() or 0.0))
    lock_key = _norm_scroll_lock_key(sv_view_path)
    _TOUCH_SCROLL_LOCKS[lock_key] = {"sv": sv, "pos": saved_pos}
    return lock_key


def pin_touch_scroll_lock(lock_key):
    """Snap a locked Touch ScrollView back to its saved position during drag moves."""
    if not lock_key:
        return
    rec = _TOUCH_SCROLL_LOCKS.get(lock_key)
    if rec is None:
        return
    rec["sv"].SetScrollViewPos(rec["pos"])
    mark_native_dirty()


def unlock_touch_scroll_lock(lock_key):
    """Release a Touch ScrollView drag lock and clear residual inertia before drop hit-testing."""
    if not lock_key:
        return
    rec = _TOUCH_SCROLL_LOCKS.pop(lock_key, None)
    if rec is None:
        return
    rec["sv"].SetScrollViewPos(rec["pos"])
    mark_native_dirty()


def _thumb_height(viewport, content, scale, scroll_pos=0.0):
    # Official Mp computes the minimum in physical pixels. The source texture
    # also draws a one-logical-pixel shadow outside the handler's border box.
    # Match Chromium's exact [round(top_phys), round(bot_phys)) span at any scroll_pos,
    # subtracting 1e-3 phys px so Bedrock's ceil_vec2 never bumps integer heights by +1.
    minimum = (40.0 if viewport * scale > 52.0 else 16.0) / scale
    ideal_body = max(minimum, viewport * viewport / content - 8.0)
    max_scroll = max(0.0, content - viewport)
    ratio = min(1.0, max(0.0, float(scroll_pos) / max_scroll)) if max_scroll > 0.5 else 0.0
    raw_top = 4.0 + ratio * max(0.0, viewport - viewport * viewport / content)
    top_phys = math.floor(raw_top * scale + 0.5)
    bot_phys = math.floor((raw_top + ideal_body) * scale + 0.5)
    body_phys = max(1.0, bot_phys - top_phys)
    return (body_phys - 1e-3) / scale + 1.0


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
                    thumb.SetPosition((0.0, 4.0 + 0.5 / scale))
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

    def unmount(self, host, fiber):
        if fiber is not None and fiber.native_path:
            sv_key = _norm_scroll_lock_key(fiber.native_path + "/scroll_touch/scroll_view")
            _TOUCH_SCROLL_LOCKS.pop(sv_key, None)
            _TOUCH_SCROLL_BARS.pop(sv_key, None)
        _BaseScrollViewPrimitive.unmount(self, host, fiber)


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


def _use_pc_scrollbar_snap(scroll_ref, active):
    """Keep PC 3D thumb height locked to Chromium's [round(top), round(bot)) span as scroll_pos changes."""
    last_pos_ref = _PR.use_ref(None)

    def _on_tick(_now):
        sctrl = scroll_ref.current
        if sctrl is None or not hasattr(sctrl, "GetChildByPath"):
            return
        sv_ctrl = sctrl.GetChildByPath("/scroll_mouse/scroll_view")
        sv = sv_ctrl.asScrollView() if sv_ctrl is not None and hasattr(sv_ctrl, "asScrollView") else None
        if sv is None or not hasattr(sv, "GetScrollViewPos"):
            return
        pos = float(sv.GetScrollViewPos() or 0.0)
        if last_pos_ref.current is not None and abs(pos - last_pos_ref.current) <= 0.05:
            return
        last_pos_ref.current = pos
        vp_sz = sctrl.GetSize() if hasattr(sctrl, "GetSize") else None
        vp_h = float(vp_sz[1]) if vp_sz and vp_sz[1] else 0.0
        c_ctrl = sctrl.GetChildByPath(
            "/scroll_mouse/scroll_view/stack_panel/background_and_viewport/scrolling_view_port/scrolling_content"
        )
        c_sz = c_ctrl.GetSize() if (c_ctrl is not None and hasattr(c_ctrl, "GetSize")) else None
        c_h = float(c_sz[1]) if c_sz and c_sz[1] else 0.0
        if vp_h <= 8.0 or c_h <= vp_h + 0.5:
            return
        thumb = sctrl.GetChildByPath("/scroll_mouse/scroll_view" + _MOUSE_THUMB)
        if thumb is None:
            return
        scale = float(get_gui_scale())
        height = _thumb_height(vp_h, c_h, scale, scroll_pos=pos)
        _NATIVE.set_size(thumb, (LAYOUT["scrollbar_width_pc"], height))
        thumb.SetPosition((0.0, 4.0 + 0.5 / scale))
        mark_native_dirty()

    _on_tick._ore_passive_watcher = True
    fn = getattr(_PR, "use_animation_frame", None)
    if fn is None:
        fn = getattr(getattr(_PR, "hooks", None), "use_animation_frame", None)
    if callable(fn):
        fn(_on_tick, active=bool(active and is_runtime_event_ready()))


def _apply_touch_scroll_lock(sv_ctrl, sv, bar_ref, st):
    sv_key = _norm_scroll_lock_key(sv_ctrl.GetPath() if hasattr(sv_ctrl, "GetPath") else "")
    lock_rec = _TOUCH_SCROLL_LOCKS.get(sv_key) if sv_key else None
    if lock_rec is None:
        return False
    sv.SetScrollViewPos(lock_rec["pos"])
    st["last_pos"] = lock_rec["pos"]
    st["visible_phase"] = False
    bctrl = bar_ref.current
    if bctrl is not None and st["alpha"] != 0.0:
        st["alpha"] = 0.0
        if hasattr(bctrl, "SetAlpha"):
            bctrl.SetAlpha(0.0)
    mark_native_dirty()
    return True


def _scroll_touch_dims(sctrl):
    vp_sz = sctrl.GetSize() if hasattr(sctrl, "GetSize") else None
    vp_w = float(vp_sz[0]) if vp_sz and vp_sz[0] else 0.0
    vp_h = float(vp_sz[1]) if vp_sz and vp_sz[1] else 0.0
    c_ctrl = (
        sctrl.GetChildByPath(
            "/scroll_touch/scroll_view/panel/background_and_viewport/scrolling_view_port/scrolling_content"
        )
        if hasattr(sctrl, "GetChildByPath") else None
    )
    c_sz = c_ctrl.GetSize() if (c_ctrl is not None and hasattr(c_ctrl, "GetSize")) else None
    c_h = float(c_sz[1]) if c_sz and c_sz[1] else 0.0
    return (vp_w, vp_h, c_h)


def _sync_touch_scrollbar_geom(sctrl, bctrl, sv, st):
    # Official Bedrock 1.26.71 `nf` + `Mp`: slim 4px `#aaaaaa` thumb, right=1px, top/bottom=2px,
    # min height 40 phys px when viewport > 52 phys px else 16 phys px, opacity=0.9 (0s show).
    vp_w, vp_h, c_h = _scroll_touch_dims(sctrl)
    if vp_h > 8.0:
        pct = max(0.0, min(1.0, float(sv.GetScrollViewPercentValue() or 0.0) / 100.0))
        scale = float(get_gui_scale())
        if c_h > vp_h + 0.5:
            min_phys = 40.0 if (vp_h * scale) > 52.0 else 16.0
            phys_h = max(min_phys, (vp_h * vp_h / c_h - 4.0) * scale)
            bar_h = math.floor(phys_h + 0.5) / scale
        else:
            bar_h = max(16.0, min(vp_h * 0.45, vp_h * 0.30))
        bar_y = pct * max(0.0, vp_h - bar_h - 4.0) + 2.0
        if hasattr(bctrl, "SetSize"):
            bctrl.SetSize((4.0, bar_h))
        if hasattr(bctrl, "SetPosition"):
            bctrl.SetPosition((max(0.0, vp_w - 5.0), bar_y))
    if st["alpha"] != 0.9:
        st["alpha"] = 0.9
        if hasattr(bctrl, "SetAlpha"):
            bctrl.SetAlpha(0.9)
        mark_native_dirty()


def notify_touch_scroll_press(control_path, active):
    """Official Bedrock `nf` (`af` touchstart/touchend): snap Touch scrollbar visible on touchDown."""
    if not control_path or not is_touch_mode():
        return
    sv_key = _touch_scroll_view_key_from_descendant(control_path)
    if not sv_key or sv_key in _TOUCH_SCROLL_LOCKS:
        return
    entry = _TOUCH_SCROLL_BARS.get(sv_key)
    if entry is None:
        return
    sctrl = entry["scroll_ref"].current
    bctrl = entry["bar_ref"].current
    st = entry["st"]
    if sctrl is None or bctrl is None:
        return
    if not active:
        st["touch_count"] = max(0, st["touch_count"] - 1)
        if st["touch_count"] == 0:
            st["touching"] = False
            st["last_move_at"] = float(time.time())
        return
    sv_ctrl = sctrl.GetChildByPath("/scroll_touch/scroll_view") if hasattr(sctrl, "GetChildByPath") else None
    sv = sv_ctrl.asScrollView() if sv_ctrl is not None and hasattr(sv_ctrl, "asScrollView") else None
    if sv is None:
        return
    _vp_w, vp_h, c_h = _scroll_touch_dims(sctrl)
    if vp_h <= 8.0 or c_h <= vp_h + 0.5:
        return
    st["touch_count"] += 1
    st["touching"] = True
    st["visible_phase"] = True
    st["last_move_at"] = float(time.time())
    _sync_touch_scrollbar_geom(sctrl, bctrl, sv, st)


def _step_touch_scrollbar_fade(bctrl, st, now):
    elapsed = float(now) - st["last_move_at"]
    dur = SCROLLBAR_FADE_MS / 1000.0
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


def _register_touch_bar_entry(scroll_ref, bar_ref, st, reg_key_ref):
    sctrl = scroll_ref.current
    if sctrl is None or not hasattr(sctrl, "GetChildByPath"):
        return
    sv_ctrl = sctrl.GetChildByPath("/scroll_touch/scroll_view")
    if sv_ctrl is None or not hasattr(sv_ctrl, "GetPath"):
        return
    sv_key = _norm_scroll_lock_key(sv_ctrl.GetPath())
    if not sv_key:
        return
    prev = reg_key_ref.current
    if prev and prev != sv_key:
        _TOUCH_SCROLL_BARS.pop(prev, None)
    reg_key_ref.current = sv_key
    _TOUCH_SCROLL_BARS[sv_key] = {"scroll_ref": scroll_ref, "bar_ref": bar_ref, "st": st}


def _use_touch_scrollbar_fade(scroll_ref, bar_ref, active, enabled=True):
    """Official Bedrock 1.26.71 Touch Scrollbar (`nf`): 0s snap to alpha=0.9 on touch/scroll, 2s fade."""
    st_ref = _PR.use_ref(None)
    if st_ref.current is None:
        st_ref.current = {
            "last_pos": None, "last_move_at": 0.0, "alpha": 0.0,
            "visible_phase": False, "touching": False, "touch_count": 0,
        }
    st = st_ref.current
    reg_key_ref = _PR.use_ref("")

    def _sync_registration():
        if not enabled:
            return None
        _register_touch_bar_entry(scroll_ref, bar_ref, st, reg_key_ref)

        def _cleanup():
            key = reg_key_ref.current
            reg_key_ref.current = ""
            if key:
                _TOUCH_SCROLL_BARS.pop(key, None)
            st["touching"] = False
            st["touch_count"] = 0

        return _cleanup

    _PR.use_effect(_sync_registration, (bool(enabled),))

    def _on_tick(now):
        sctrl = scroll_ref.current
        if sctrl is None:
            return
        if not reg_key_ref.current and enabled:
            _register_touch_bar_entry(scroll_ref, bar_ref, st, reg_key_ref)
        sv_ctrl = sctrl.GetChildByPath("/scroll_touch/scroll_view") if hasattr(sctrl, "GetChildByPath") else None
        sv = sv_ctrl.asScrollView() if sv_ctrl is not None and hasattr(sv_ctrl, "asScrollView") else None
        if sv is None or not hasattr(sv, "GetScrollViewPos"):
            return
        if _apply_touch_scroll_lock(sv_ctrl, sv, bar_ref, st):
            return
        bctrl = bar_ref.current
        if bctrl is None:
            return
        pos = float(sv.GetScrollViewPos() or 0.0)
        if st["last_pos"] is None:
            st["last_pos"] = pos
            if st["touching"]:
                st["last_move_at"] = float(now)
                _sync_touch_scrollbar_geom(sctrl, bctrl, sv, st)
            return
        if abs(pos - st["last_pos"]) > 0.25:
            st["last_pos"] = pos
            st["last_move_at"] = float(now)
            st["visible_phase"] = True
            _sync_touch_scrollbar_geom(sctrl, bctrl, sv, st)
        elif st["touching"]:
            st["last_move_at"] = float(now)
            _sync_touch_scrollbar_geom(sctrl, bctrl, sv, st)
        elif st["visible_phase"]:
            _step_touch_scrollbar_fade(bctrl, st, now)

    _on_tick._ore_is_busy = lambda: bool(st["visible_phase"] or st["touching"])
    fn = getattr(_PR, "use_animation_frame", None)
    if fn is None:
        fn = getattr(getattr(_PR, "hooks", None), "use_animation_frame", None)
    if callable(fn):
        fn(_on_tick, active=bool(active and is_runtime_event_ready()))


def _build_scroll_overlays(scroll_el, cfg, refs):
    parts = [scroll_el]
    if cfg["fade_on_mount"]:
        bg_col = cfg["fade_color"] if cfg["fade_color"] is not None else _PR.Color(72.0 / 255.0, 73.0 / 255.0, 74.0 / 255.0)
        parts.append(
            _PR.Image(
                key="sv_fade_veil", ref=refs["veil"], color=bg_col,
                style=_PR.Style(
                    position=_PR.Position.absolute, left=0, top=0, right=0, bottom=0,
                    zIndex=max(1, LAYERS["top_shadow"] - 1),
                ),
            )
        )
    if cfg["use_touch"] and cfg["show_scrollbar"]:
        parts.append(
            _PR.Image(
                key="ore_touch_scrollbar", ref=refs["touch_bar"],
                color=_PR.Color(170.0 / 255.0, 170.0 / 255.0, 170.0 / 255.0),
                style=_PR.Style(
                    position=_PR.Position.absolute, right=1.0, top=2.0, width=4.0, height=24.0,
                    opacity=0.0, zIndex=LAYERS["scrollbar"],
                ),
            )
        )
    if cfg["top_shadow"]:
        parts.append(
            skin_image(
                "content_top_shadow",
                style=_PR.Style(
                    position=_PR.Position.absolute, left=0, top=0, width="100%", height=2.0,
                    zIndex=LAYERS["top_shadow"],
                ),
            )
        )
    return parts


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
    refs = {"touch_bar": _PR.use_ref(None), "veil": _PR.use_ref(None)}

    def _bind_scroll_ref(ctrl):
        inner_scroll_ref.current = ctrl
        if scrollRef is not None:
            if callable(scrollRef):
                scrollRef(ctrl)
            else:
                scrollRef.current = ctrl

    use_first_mount_fade_in(refs["veil"], SCROLL_FADEIN_MS, enabled=fadeOnMount, active=fadeActive)
    _use_pc_scrollbar_snap(inner_scroll_ref, active=((not use_touch) and bool(showScrollbar) and fadeActive))
    _use_touch_scrollbar_fade(
        inner_scroll_ref,
        refs["touch_bar"],
        active=(use_touch and bool(showScrollbar) and fadeActive),
        enabled=(use_touch and bool(showScrollbar)),
    )

    inner_style = _PR.Style(width="100%", flexShrink=0).merge(contentStyle)
    scroll_el = prim(
        key="sv_touch" if use_touch else "sv_pc",
        scrollResetKey=scrollResetKey,
        ref=_bind_scroll_ref,
        showScrollbar=showScrollbar,
        style=_PR.Style(width="100%", height="100%"),
        children=_PR.Panel(style=inner_style, children=children),
    )
    overlay_parts = _build_scroll_overlays(
        scroll_el,
        {"fade_on_mount": fadeOnMount, "fade_color": fadeColor, "use_touch": use_touch, "show_scrollbar": bool(showScrollbar), "top_shadow": topShadow},
        refs,
    )
    return _PR.Panel(
        style=_PR.Style(flexGrow=1, flexShrink=0).merge(style),
        children=overlay_parts if len(overlay_parts) > 1 else scroll_el,
    )
