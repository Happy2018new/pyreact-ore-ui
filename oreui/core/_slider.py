# -*- coding: utf-8 -*-
"""Full-Width, Zero-Split-Brain Bedrock 1.26.71 `Cme` NativeOreSlider Primitive (Python 2.7).

Implements Section 11 (P2, P3, P6):
  - Preserves `__class__.__name__ == "SliderPrimitive"` for `PyreactMC` & `simulate.py`.
  - Full-width `[0, W] x [0, 16]` hitbox matching the visual track with ZERO 8px dead zones;
    internal thumb travel maps `[8, W - 8]` cleanly to `[0.0, 1.0]` and clamps outside ends.
  - Dual transparent button sensors drive exact official Bedrock 1.26.71 `Cme` dynamics:
      * `ore_drag_sensor` (`layer: 8`, full-width): track click & drag ONLY (no track hover).
      * `ore_thumb_sensor` (`layer: 9`, `16x16`, synced to `(tx, 0)`): thumb-only hover & drag!
      * PC Track Click (`not hit_thumb`): immediately updates domain value + starts 300ms
        `cubic-bezier(0.39, 1.34, 0.66, 1.02)` spring with zero teleport and zero rewind.
      * PC Thumb Drag: `0ms` linear continuous tracking (even for stepped sliders!) with zero
        vertical-jitter abort, followed by a `300ms` spring snap to the nearest step on release.
      * Touch Drag: `300ms` spring chasing finger, yielding vertical swipes to ScrollView.
  - Atomic synchronization of native `SliderComponent`, `PropertyBag`, PyreactMC host caches,
    and visual layer prevents split-brain across pointer, `simulate.py`, and programmatic updates.
"""

import struct
import time

from ..tokens.spacing import LAYOUT
from . import _portal as _portal_mod
from ._motion import SLIDER_DURATION_MS, SLIDER_SPRING, eval_easing
from .input_mode import is_touch_mode
from .metrics import are_animations_enabled, get_gui_scale, snap_physical_px
from .pyreact_bridge import get_pyreact, is_runtime_event_ready
from .sound import play_sound

_PR = get_pyreact()
_NATIVE = _PR.native
_BaseSliderPrimitive = _PR.primitives.SliderPrimitive
_STEP_TEMPLATE = "/root/ore_step_tmpl"
_STEP_TEX = "textures/pyreact_ore/skin/step_inactive"
_STEP_TEX_DISABLED = "textures/pyreact_ore/skin/step_disabled"
_STEP_TEX_DISABLED_ACTIVE = "textures/pyreact_ore/skin/step_disabled_active"
_THUMB_TEX_DEFAULT = "textures/pyreact_ore/skin/thumb_default"
_THUMB_TEX_HOVER = "textures/pyreact_ore/skin/thumb_hover"
_THUMB_TEX_DISABLED = "textures/pyreact_ore/skin/slider_thumb_disabled"
_TRACK_TEX_DEFAULT = "textures/pyreact_ore/skin/track"
_TRACK_TEX_DISABLED = "textures/pyreact_ore/skin/track_disabled"
_PROG_TEX_DEFAULT = "textures/pyreact_ore/skin/progress"
_PROG_TEX_DISABLED = "textures/pyreact_ore/skin/progress_disabled"
_SLIDER_VERSION = object()


def _quantize_f32(val):
    """Match NetEase C++ `SliderComponent` IEEE-754 float32 round-trip precision."""
    return struct.unpack("f", struct.pack("f", float(val)))[0]


def _raw_to_norm(raw_val, rec):
    steps = rec["steps"]
    if steps > 1:
        return max(0.0, min(1.0, float(raw_val) / float(steps - 1)))
    return max(0.0, min(1.0, float(raw_val)))


def _raw_to_domain(raw_val, rec):
    ratio = _raw_to_norm(raw_val, rec)
    mn = rec["min"]
    mx = rec["max"]
    step = rec["step"]
    dom = mn + ratio * (mx - mn)
    if step and step > 0.0:
        dom = mn + round((dom - mn) / step) * step
    return max(mn, min(mx, dom))


def _domain_to_raw(domain_val, rec):
    steps = rec["steps"]
    mn = rec["min"]
    mx = rec["max"]
    span = mx - mn
    ratio = 0.0 if span <= 1e-9 else max(0.0, min(1.0, (float(domain_val) - mn) / span))
    if steps > 1:
        return float(int(round(ratio * (steps - 1))))
    return ratio


def _quantize_norm(n_raw, rec):
    n = max(0.0, min(1.0, float(n_raw)))
    steps = rec["steps"]
    if steps > 1:
        idx = max(0, min(steps - 1, int(round(n * float(steps - 1)))))
        raw_val = _quantize_f32(float(idx))
        return _raw_to_domain(raw_val, rec), raw_val, float(idx) / float(steps - 1)
    mn = rec["min"]
    mx = rec["max"]
    step = rec["step"]
    dom = mn + n * (mx - mn)
    if step and step > 0.0:
        dom = mn + round((dom - mn) / step) * step
    mapped = max(mn, min(mx, dom))
    raw_val = _quantize_f32(_domain_to_raw(mapped, rec))
    return mapped, raw_val, _raw_to_norm(raw_val, rec)


def _pointer_to_norm(touch_x, gx, gw):
    inset = float(LAYOUT["slider_inset"])
    travel = max(1.0, float(gw) - 2.0 * inset)
    return max(0.0, min(1.0, (float(touch_x) - (float(gx) + inset)) / travel))


def _measure_slider_span(control, fiber):
    gx = 0.0
    gw = 0.0
    if control is not None:
        if hasattr(control, "GetGlobalPosition"):
            pos = control.GetGlobalPosition()
            if pos:
                gx = float(pos[0])
        if hasattr(control, "GetSize"):
            sz = control.GetSize()
            if sz and float(sz[0]) > 0.0:
                gw = float(sz[0])
    if gw <= 0.0 and fiber is not None:
        applied = fiber.primitive_state.get("_layout_applied")
        if applied:
            gw = float(applied[0])
    return gx, gw


def _sync_slider_hover_visual(host, path, rec):
    show_hover = (not bool(rec.get("disabled"))) and (bool(rec.get("hovered")) or bool(rec.get("dragging")))
    def_bar = host.GetBaseUIControl(path + "/slider_bar_default")
    if def_bar is not None:
        def_bar.SetVisible(not show_hover, False)
    hov_bar = host.GetBaseUIControl(path + "/slider_bar_hover")
    if hov_bar is not None:
        hov_bar.SetVisible(show_hover, False)


def _sync_native_slider_atomic(host, path, rec, raw_val):
    """Atomically align native SliderComponent, PropertyBag, PyreactMC caches, and fiber state."""
    q_raw = _quantize_f32(raw_val)
    control = rec.get("control")
    fiber = rec.get("fiber")
    steps = max(1, int(rec.get("steps", 1)))
    if control is not None:
        bag = {}
        if hasattr(control, "GetPropertyBag"):
            cur_bag = control.GetPropertyBag()
            if isinstance(cur_bag, dict):
                bag = dict(cur_bag)
        bag["#slider_steps"] = steps
        bag["#slider_value"] = q_raw
        if hasattr(control, "SetPropertyBag"):
            control.SetPropertyBag(bag)
        slider = control.asSlider() if hasattr(control, "asSlider") else None
        if slider is not None and hasattr(slider, "SetSliderValue"):
            slider.SetSliderValue(q_raw)
    if hasattr(host, "_slider_values"):
        host._slider_values[path] = q_raw
    if hasattr(host, "_slider_controlled_values"):
        host._slider_controlled_values[path] = q_raw
    if fiber is not None:
        fiber.primitive_state["_ore_raw_val"] = q_raw
    _sync_slider_hover_visual(host, path, rec)
    return q_raw


def _sync_bar_sprites(host, path, rec, disabled):
    if rec.get("_bar_dis_state") == disabled:
        return
    rec["_bar_dis_state"] = disabled
    t_tex = _TRACK_TEX_DISABLED if disabled else _TRACK_TEX_DEFAULT
    p_tex = _PROG_TEX_DISABLED if disabled else _PROG_TEX_DEFAULT
    for rel in ("/slider_bar_default/slider_background", "/slider_bar_hover/slider_background_hover"):
        bctrl = host.GetBaseUIControl(path + rel)
        bimg = bctrl.asImage() if bctrl is not None else None
        if bimg is not None:
            bimg.SetSprite(t_tex)
    for rel in ("/slider_bar_default/ore_vis_progress", "/slider_bar_hover/ore_vis_progress_hover"):
        pctrl = host.GetBaseUIControl(path + rel)
        pimg = pctrl.asImage() if pctrl is not None else None
        if pimg is not None:
            pimg.SetSprite(p_tex)


def _apply_slider_visual(host, path, rec, norm, width_override=None):
    """Write visual progress clip and thumb position directly to `ore_vis_*` (0 layout_tree!)."""
    n = max(0.0, min(1.0, float(norm)))
    rec["vis_norm"] = n
    clip = 1.0 - n
    disabled = bool(rec.get("disabled"))
    _sync_bar_sprites(host, path, rec, disabled)

    for rel in ("/slider_bar_default/ore_vis_progress", "/slider_bar_hover/ore_vis_progress_hover"):
        pctrl = host.GetBaseUIControl(path + rel)
        pimg = pctrl.asImage() if pctrl is not None else None
        if pimg is not None and hasattr(pimg, "SetSpriteClipRatio"):
            pimg.SetSpriteClipRatio(clip)

    w = width_override
    if w is None:
        _gx, measured_w = _measure_slider_span(rec.get("control"), rec.get("fiber"))
        w = measured_w if measured_w > 0.0 else None
    if w is None or float(w) <= 0.0:
        return

    inset = float(LAYOUT["slider_inset"])
    travel = max(1.0, float(w) - 2.0 * inset)
    tx = n * travel
    ty = -5.0

    def_thumb = host.GetBaseUIControl(path + "/slider_bar_default/ore_vis_thumb")
    if def_thumb is not None:
        def_thumb.SetPosition((tx, ty))
        d_tex = _THUMB_TEX_DISABLED if disabled else _THUMB_TEX_DEFAULT
        if rec.get("_def_thumb_tex") != d_tex:
            rec["_def_thumb_tex"] = d_tex
            img = def_thumb.asImage()
            if img is not None:
                img.SetSprite(d_tex)

    hov_thumb = host.GetBaseUIControl(path + "/slider_bar_hover/ore_vis_thumb_hover")
    if hov_thumb is not None:
        hov_thumb.SetPosition((tx, ty))
        h_tex = _THUMB_TEX_DISABLED if disabled else _THUMB_TEX_HOVER
        if rec.get("_hov_thumb_tex") != h_tex:
            rec["_hov_thumb_tex"] = h_tex
            img = hov_thumb.asImage()
            if img is not None:
                img.SetSprite(h_tex)

    thumb_sensor = host.GetBaseUIControl(path + "/ore_thumb_sensor")
    if thumb_sensor is not None:
        thumb_sensor.SetPosition((tx, 0.0))


def _stop_slider_anim(host, rec):
    slot = rec.pop("anim_slot", None)
    if slot is not None:
        slot["active"] = False
        if hasattr(host, "pyreact_unregister_animation_frame"):
            host.pyreact_unregister_animation_frame(slot)
    rec["anim"] = None


def _stop_touch_hold_timer(host, rec):
    slot = rec.pop("hold_slot", None)
    if slot is not None:
        slot["active"] = False
        if hasattr(host, "pyreact_unregister_animation_frame"):
            host.pyreact_unregister_animation_frame(slot)


def _stop_pc_drag_tracker(host, rec):
    slot = rec.pop("pc_drag_slot", None)
    if slot is not None:
        slot["active"] = False
        if hasattr(host, "pyreact_unregister_animation_frame"):
            host.pyreact_unregister_animation_frame(slot)


def _read_pc_mouse_pos(screen):
    """Query live UI-logical cursor `(x, y)` via official `ActorMotionComponent.GetMousePosition`."""
    comp = getattr(screen, "_ore_actor_motion_comp", None)
    if comp is None:
        api = getattr(_NATIVE, "clientApi", None)
        if api is None or (not hasattr(api, "GetEngineCompFactory")) or (not hasattr(api, "GetLocalPlayerId")):
            return None
        factory = api.GetEngineCompFactory()
        if factory is None or (not hasattr(factory, "CreateActorMotion")):
            return None
        comp = factory.CreateActorMotion(api.GetLocalPlayerId())
        if comp is None or (not hasattr(comp, "GetMousePosition")):
            return None
        screen._ore_actor_motion_comp = comp
    pos = comp.GetMousePosition()
    if pos is None or len(pos) < 2:
        return None
    return (float(pos[0]), float(pos[1]))


def _start_pc_drag_tracker(screen, path, rec):
    """Poll official `ActorMotionComponent.GetMousePosition()` each frame while PC mouse drags.

    Required on NetEase Windows 3.11 where C++ `GestureComponent::receive` (`0x147549250`)
    double-blocks `TouchMove (4)` in PC Mouse mode (`enable_multi_touch == 0` and
    `currentTouchId == -1`).
    """
    _stop_pc_drag_tracker(screen, rec)
    fiber = rec.get("fiber")
    if fiber is None or (not hasattr(screen, "pyreact_register_animation_frame")):
        return

    def _on_pc_drag_tick(_now):
        if (not fiber._mounted) or rec.get("disabled") or (not rec.get("dragging")) or is_touch_mode():
            _stop_pc_drag_tracker(screen, rec)
            return
        pos = _read_pc_mouse_pos(screen)
        if pos is None:
            return
        mx, my = pos
        last_x = float(rec.get("drag_last_x", mx))
        last_y = float(rec.get("drag_last_y", my))
        if abs(mx - last_x) <= 0.01 and abs(my - last_y) <= 0.01:
            return
        rec["drag_last_x"] = mx
        rec["drag_last_y"] = my
        _apply_slider_drag_move(screen, path, rec, mx, my)

    slot = {"type": "animation_frame", "fiber": fiber, "active": True, "callback": _on_pc_drag_tick}
    rec["pc_drag_slot"] = slot
    screen.pyreact_register_animation_frame(slot)


def _commit_track_click(screen, path, rec, touch_x, gx, gw):
    rec["drag_mode"] = "track_click"
    rec.pop("pending_track_x", None)
    _stop_touch_hold_timer(screen, rec)
    n_raw = _pointer_to_norm(touch_x, gx, gw)
    mapped, raw_val, snap_norm = _quantize_norm(n_raw, rec)
    rec["last_raw"] = raw_val
    rec["domain_value"] = mapped
    rec["last_emitted_domain"] = mapped
    _sync_native_slider_atomic(screen, path, rec, raw_val)
    _start_visual_spring(screen, path, rec, snap_norm)
    _sync_ticks_if_laid_out(screen, rec)
    cb = rec.get("on_change")
    if callable(cb):
        cb(mapped)
    return mapped


def _start_touch_hold_timer(screen, path, rec, touch_x, gx, gw):
    _stop_touch_hold_timer(screen, rec)
    fiber = rec.get("fiber")
    if fiber is None or (not hasattr(screen, "pyreact_register_animation_frame")):
        return
    start_t = time.time()

    def _on_hold_tick(now):
        if (not fiber._mounted) or (not rec.get("dragging")) or rec.get("drag_mode") != "touch_track_pending":
            _stop_touch_hold_timer(screen, rec)
            return
        if (float(now) - start_t) >= 0.045:
            px = rec.get("pending_track_x", touch_x)
            _commit_track_click(screen, path, rec, float(px), gx, gw)

    slot = {"type": "animation_frame", "fiber": fiber, "active": True, "callback": _on_hold_tick}
    rec["hold_slot"] = slot
    screen.pyreact_register_animation_frame(slot)


def _start_visual_spring(host, path, rec, target_norm):
    """Animate visual layer from current `vis_norm` to `target_norm` via 300ms Bedrock spring."""
    fiber = rec.get("fiber")
    tgt = max(0.0, min(1.0, float(target_norm)))
    rec["target_norm"] = tgt
    cur_vis = float(rec.get("vis_norm", tgt))
    if (
        (not are_animations_enabled())
        or (not is_runtime_event_ready())
        or bool(rec.get("disabled"))
        or fiber is None
        or abs(tgt - cur_vis) < 1e-4
    ):
        _stop_slider_anim(host, rec)
        _apply_slider_visual(host, path, rec, tgt)
        host._commit_native_dirty = True
        return

    _stop_slider_anim(host, rec)
    anim = {
        "start": cur_vis,
        "target": tgt,
        "start_time": time.time(),
        "duration_s": SLIDER_DURATION_MS / 1000.0,
    }
    rec["anim"] = anim
    # Keep visual at cur_vis on frame 0 (ZERO teleport!)
    _apply_slider_visual(host, path, rec, cur_vis)
    host._commit_native_dirty = True

    def _tick(now):
        cur_anim = rec.get("anim")
        if cur_anim is None or not fiber._mounted:
            _stop_slider_anim(host, rec)
            return
        dur = cur_anim["duration_s"]
        frac = 1.0 if dur <= 1e-6 else max(0.0, min(1.0, (float(now) - cur_anim["start_time"]) / dur))
        if frac >= 1.0 - 1e-6:
            _apply_slider_visual(host, path, rec, cur_anim["target"])
            host._commit_native_dirty = True
            _stop_slider_anim(host, rec)
            return
        eased = eval_easing(frac, SLIDER_SPRING)
        val = cur_anim["start"] + (cur_anim["target"] - cur_anim["start"]) * eased
        _apply_slider_visual(host, path, rec, val)
        host._commit_native_dirty = True

    slot = {"type": "animation_frame", "fiber": fiber, "active": True, "callback": _tick}
    rec["anim_slot"] = slot
    if hasattr(host, "pyreact_register_animation_frame"):
        host.pyreact_register_animation_frame(slot)


def _step_positions(span, count, scale, split_column):
    origin = -1 if split_column else 0
    cell, remainder = divmod(int(round(span * scale * 64)) + origin, count)
    edges = []
    for index in range(1, count):
        extra = max(index - (count - remainder), min(index // 2, remainder))
        edge = origin + index * cell + extra
        edges.append(snap_physical_px(edge / (64.0 * scale), scale))
    return edges


def _sync_step_ticks(host, fiber, width, height, rec):
    steps = rec["steps"]
    show_ticks = bool(rec["show_ticks"] and 2 < steps <= 65 and width > 20.0)
    pool = fiber.primitive_state.setdefault("ore_step_pool", [])
    needed = steps - 2 if show_ticks else 0
    while len(pool) < needed:
        name = "stk%d" % len(pool)
        _NATIVE.clone(host, _STEP_TEMPLATE, fiber.native_path, name)
        pool.append(host.GetBaseUIControl(fiber.native_path + "/" + name))

    inset = float(LAYOUT["slider_inset"])
    span = float(width)
    travel = max(1.0, span - 2.0 * inset)
    tick_y = (float(height) - 4.0) * 0.5
    scale = get_gui_scale()
    edges = _step_positions(span, steps - 1, scale, rec["split_column"]) if needed else []

    thumb_center_x = inset + float(rec.get("vis_norm", rec.get("target_norm", 0.0))) * travel
    for idx, ctrl in enumerate(pool):
        if ctrl is None:
            continue
        shown = idx < needed
        ctrl.SetVisible(shown, False)
        if not shown:
            continue
        tx = edges[idx] - 1.0
        ctrl.SetPosition((tx, tick_y))
        ctrl.SetSize((1.0, 4.0))
        img = ctrl.asImage()
        if img is not None:
            if rec["disabled"]:
                step_tex = _STEP_TEX_DISABLED_ACTIVE if (tx <= thumb_center_x) else _STEP_TEX_DISABLED
            else:
                step_tex = _STEP_TEX
            img.SetSprite(step_tex)


def _sync_ticks_if_laid_out(host, rec):
    fiber = rec.get("fiber")
    if fiber is None:
        return
    applied = fiber.primitive_state.get("_layout_applied")
    if applied:
        _sync_step_ticks(host, fiber, applied[0], applied[1], rec)


def _slider_steps(explicit_steps, span, step):
    if explicit_steps is not None:
        return max(1, int(explicit_steps))
    if step <= 0.0 or span <= 0.0:
        return 1
    count = int(round(span / step)) + 1
    return count if 2 <= count <= 65 else 1


def _resolve_sensor_rec(screen, args):
    btn_path = args.get("ButtonPath") if isinstance(args, dict) else None
    if not btn_path:
        return None, None
    slider_path = getattr(screen, "_ore_slider_sensors", {}).get(btn_path)
    if not slider_path:
        return None, None
    rec = getattr(screen, "_ore_slider_records", {}).get(slider_path)
    return slider_path, rec


def _ore_slider_hover_in(screen, args):
    path, rec = _resolve_sensor_rec(screen, args)
    if rec is None or rec.get("disabled"):
        return
    rec["hovered"] = True
    _sync_slider_hover_visual(screen, path, rec)
    screen._commit_native_dirty = True


def _ore_slider_hover_out(screen, args):
    path, rec = _resolve_sensor_rec(screen, args)
    if rec is None:
        return
    rec["hovered"] = False
    _sync_slider_hover_visual(screen, path, rec)
    screen._commit_native_dirty = True


def _ore_slider_touch_down(screen, args):
    path, rec = _resolve_sensor_rec(screen, args)
    if rec is None or rec.get("disabled"):
        return
    blur_fn = getattr(_portal_mod, "blur_focused_input", None)
    if callable(blur_fn):
        blur_fn()
    gx, gw = _measure_slider_span(rec.get("control"), rec.get("fiber"))
    if gw <= 0.0:
        return
    btn_path = args.get("ButtonPath") if isinstance(args, dict) else None
    touch_x = float(args.get("TouchPosX", gx))
    touch_y = float(args.get("TouchPosY", 0.0))
    inset = float(LAYOUT["slider_inset"])
    travel = max(1.0, gw - 2.0 * inset)
    cur_vis = float(rec.get("vis_norm", rec.get("target_norm", 0.0)))
    thumb_center_x = gx + inset + cur_vis * travel
    hit_thumb = (btn_path == path + "/ore_thumb_sensor") or (abs(touch_x - thumb_center_x) <= 9.0)

    rec["dragging"] = True
    rec["drag_start_x"] = touch_x
    rec["drag_start_y"] = touch_y
    rec["drag_last_x"] = touch_x
    rec["drag_last_y"] = touch_y
    rec["drag_gx"] = gx
    rec["drag_gw"] = gw
    rec["drag_moved"] = False
    rec["hit_thumb"] = hit_thumb

    if not is_touch_mode():
        _start_pc_drag_tracker(screen, path, rec)

    if hit_thumb:
        _stop_touch_hold_timer(screen, rec)
        rec["drag_mode"] = "thumb_drag"
        rec.pop("pending_track_x", None)
        _sync_slider_hover_visual(screen, path, rec)
        screen._commit_native_dirty = True
        return

    if is_touch_mode():
        # In Touch mode, defer track_click for 45ms (or until tap release / horizontal drag)
        # so a vertical scroll swipe over the track never hijacks the slider value.
        rec["drag_mode"] = "touch_track_pending"
        rec["pending_track_x"] = touch_x
        _start_touch_hold_timer(screen, path, rec, touch_x, gx, gw)
        return

    # Official Bedrock 1.26.71 Cme Slider: PC track click commits on mouseup (stationary
    # during hold) unless the pointer moves >= 0.5px to enter continuous drag.
    rec["drag_mode"] = "pc_track_pending"
    rec["pending_track_x"] = touch_x


def _apply_slider_drag_move(screen, path, rec, touch_x, touch_y):
    if rec is None or rec.get("disabled") or (not rec.get("dragging")):
        return
    gx = float(rec.get("drag_gx", 0.0))
    gw = float(rec.get("drag_gw", 0.0))
    if gw <= 0.0:
        return

    if not rec.get("drag_moved"):
        dx = abs(touch_x - float(rec.get("drag_start_x", touch_x)))
        dy = abs(touch_y - float(rec.get("drag_start_y", touch_y)))
        if is_touch_mode() and (not rec.get("hit_thumb")) and dy > 3.0 and dy > dx * 1.5:
            _stop_touch_hold_timer(screen, rec)
            _stop_pc_drag_tracker(screen, rec)
            rec["dragging"] = False
            rec["drag_mode"] = "none"
            rec.pop("pending_track_x", None)
            _sync_slider_hover_visual(screen, path, rec)
            screen._commit_native_dirty = True
            return
        if is_touch_mode() and rec.get("drag_mode") == "touch_track_pending" and dx < 3.0:
            return
        if dx < 0.5:
            return
        _stop_touch_hold_timer(screen, rec)
        rec["drag_moved"] = True
        rec["drag_mode"] = "thumb_drag"
        rec.pop("pending_track_x", None)

    n_raw = _pointer_to_norm(touch_x, gx, gw)
    mapped, raw_val, _snap_norm = _quantize_norm(n_raw, rec)
    if is_touch_mode():
        _start_visual_spring(screen, path, rec, n_raw)
    else:
        _stop_slider_anim(screen, rec)
        rec["target_norm"] = n_raw
        _apply_slider_visual(screen, path, rec, n_raw)
        screen._commit_native_dirty = True

    if abs(mapped - float(rec.get("domain_value", mapped))) > 1e-4 or rec.get("last_raw") != raw_val:
        rec["last_raw"] = raw_val
        rec["domain_value"] = mapped
        rec["last_emitted_domain"] = mapped
        _sync_native_slider_atomic(screen, path, rec, raw_val)
        _sync_ticks_if_laid_out(screen, rec)
        cb = rec.get("on_change")
        if callable(cb):
            cb(mapped)


def _ore_slider_touch_move(screen, args):
    path, rec = _resolve_sensor_rec(screen, args)
    if rec is None or rec.get("disabled") or (not rec.get("dragging")):
        return
    gx = float(rec.get("drag_gx", 0.0))
    touch_x = float(args.get("TouchPosX", rec.get("drag_start_x", gx)))
    touch_y = float(args.get("TouchPosY", rec.get("drag_start_y", 0.0)))
    rec["drag_last_x"] = touch_x
    rec["drag_last_y"] = touch_y
    _apply_slider_drag_move(screen, path, rec, touch_x, touch_y)


def _finish_sensor_drag(screen, args, is_cancel):
    path, rec = _resolve_sensor_rec(screen, args)
    if rec is None or (not rec.get("dragging")):
        return
    _stop_pc_drag_tracker(screen, rec)
    if (not is_touch_mode()) and (not rec.get("disabled")):
        end_x = args.get("TouchPosX") if isinstance(args, dict) else None
        end_y = args.get("TouchPosY") if isinstance(args, dict) else None
        if end_x is None:
            pos = _read_pc_mouse_pos(screen)
            if pos is not None:
                end_x, end_y = pos
        if end_x is not None:
            fx = float(end_x)
            fy = float(end_y) if end_y is not None else float(rec.get("drag_last_y", 0.0))
            if abs(fx - float(rec.get("drag_last_x", fx))) > 0.5:
                rec["drag_last_x"] = fx
                rec["drag_last_y"] = fy
                _apply_slider_drag_move(screen, path, rec, fx, fy)
    was_pending_track = rec.get("drag_mode") in ("touch_track_pending", "pc_track_pending")
    pending_x = rec.pop("pending_track_x", None)
    _stop_touch_hold_timer(screen, rec)
    rec["dragging"] = False
    rec["drag_mode"] = "none"
    rec["drag_moved"] = False
    if is_cancel or is_touch_mode():
        rec["hovered"] = False

    if was_pending_track:
        if is_cancel or pending_x is None:
            _sync_slider_hover_visual(screen, path, rec)
            screen._commit_native_dirty = True
            return
        gx = float(rec.get("drag_gx", 0.0))
        gw = float(rec.get("drag_gw", 0.0))
        if gw > 0.0:
            n_raw = _pointer_to_norm(float(pending_x), gx, gw)
            mapped, raw_val, snap_norm = _quantize_norm(n_raw, rec)
            rec["last_raw"] = raw_val
            rec["domain_value"] = mapped
            rec["last_emitted_domain"] = mapped
            rec["last_release_domain"] = mapped
            _sync_native_slider_atomic(screen, path, rec, raw_val)
            _start_visual_spring(screen, path, rec, snap_norm)
            _sync_ticks_if_laid_out(screen, rec)
            cb = rec.get("on_change")
            if callable(cb):
                cb(mapped)
            _sync_slider_hover_visual(screen, path, rec)
            screen._commit_native_dirty = True
            if rec.get("sound_id"):
                play_sound(rec["sound_id"])
            on_end = rec.get("on_change_end")
            if callable(on_end):
                on_end(mapped)
            return

    dom_val = float(rec.get("domain_value", rec["min"]))
    raw_val = _quantize_f32(_domain_to_raw(dom_val, rec))
    snap_norm = _raw_to_norm(raw_val, rec)
    rec["last_release_domain"] = dom_val
    _sync_native_slider_atomic(screen, path, rec, raw_val)

    cur_anim = rec.get("anim")
    same_target = (
        cur_anim is not None
        and abs(float(cur_anim.get("target", -1.0)) - snap_norm) <= 1e-4
    )
    if (not same_target) and abs(float(rec.get("vis_norm", snap_norm)) - snap_norm) > 1e-4:
        _start_visual_spring(screen, path, rec, snap_norm)
    elif cur_anim is None:
        rec["target_norm"] = snap_norm
        _apply_slider_visual(screen, path, rec, snap_norm)

    _sync_slider_hover_visual(screen, path, rec)
    screen._commit_native_dirty = True
    if rec.get("sound_id"):
        play_sound(rec["sound_id"])
    on_end = rec.get("on_change_end")
    if callable(on_end):
        on_end(dom_val)


def _ore_slider_touch_up(screen, args):
    _finish_sensor_drag(screen, args, False)


def _ore_slider_touch_cancel(screen, args):
    _finish_sensor_drag(screen, args, True)


def _install_host_slider_hooks(host):
    cls = host.__class__
    if not hasattr(host, "_ore_slider_records"):
        host._ore_slider_records = {}
    if not hasattr(host, "_ore_slider_sensors"):
        host._ore_slider_sensors = {}
    if getattr(cls, "_ore_slider_version", None) is _SLIDER_VERSION:
        return
    if not hasattr(cls, "_ore_original_slider_handlers"):
        cls._ore_original_slider_handlers = (cls._pyreact_dispatch_slider_change, cls._pyreact_sync_controlled_sliders)
    orig_dispatch, orig_sync = cls._ore_original_slider_handlers

    def _wrapped_dispatch(self, value=None, is_finish=False):
        orig_dispatch(self, value, is_finish)
        if is_finish:
            for path, rec in list(getattr(self, "_ore_slider_records", {}).items()):
                if not rec.get("dragging"):
                    continue
                rec["dragging"] = False
                rec["drag_mode"] = "none"
                dom_val = rec.get("last_emitted_domain", rec.get("domain_value"))
                rec["last_release_domain"] = dom_val
                raw_val = _quantize_f32(_domain_to_raw(dom_val, rec))
                snap_norm = _raw_to_norm(raw_val, rec)
                _sync_native_slider_atomic(self, path, rec, raw_val)
                if rec.get("anim") is None:
                    _apply_slider_visual(self, path, rec, snap_norm)
                self._commit_native_dirty = True
                if rec.get("sound_id"):
                    play_sound(rec["sound_id"])
                if callable(rec.get("on_change_end")):
                    rec["on_change_end"](dom_val)

    def _wrapped_sync(self):
        recs = getattr(self, "_ore_slider_records", {})
        held = {}
        for path, rec in recs.items():
            if rec.get("dragging") and path in self._slider_controlled_values:
                held[path] = self._slider_controlled_values.pop(path)
        try:
            orig_sync(self)
        finally:
            self._slider_controlled_values.update(held)

    cls._pyreact_dispatch_slider_change = _wrapped_dispatch
    cls._pyreact_sync_controlled_sliders = _wrapped_sync
    cls._ore_slider_touch_down = _ore_slider_touch_down
    cls._ore_slider_touch_move = _ore_slider_touch_move
    cls._ore_slider_touch_up = _ore_slider_touch_up
    cls._ore_slider_touch_cancel = _ore_slider_touch_cancel
    cls._ore_slider_hover_in = _ore_slider_hover_in
    cls._ore_slider_hover_out = _ore_slider_hover_out
    cls._ore_slider_version = _SLIDER_VERSION


def _make_slider_raw_change_handler(host, path, rec):
    """Fallback handler for native SliderComponent / `simulate.py slider` / unit test dispatch."""
    def _on_raw_change(raw_v):
        if rec["disabled"]:
            return
        fiber = rec.get("fiber")
        raw_f = _quantize_f32(float(raw_v))
        prev_raw = fiber.primitive_state.get("_ore_raw_val") if fiber is not None else None
        mapped = _raw_to_domain(raw_f, rec)
        if (not rec["dragging"]) and prev_raw is not None:
            if abs(raw_f - float(prev_raw)) < 1e-5 or abs(mapped - rec["domain_value"]) < 1e-4:
                if fiber is not None:
                    fiber.primitive_state["_ore_raw_val"] = raw_f
                return

        next_norm = _raw_to_norm(raw_f, rec)
        rec["dragging"] = True
        rec["drag_mode"] = "track_click"
        rec["last_raw"] = raw_f
        rec["domain_value"] = mapped
        rec["last_emitted_domain"] = mapped
        rec["target_norm"] = next_norm
        _sync_native_slider_atomic(host, path, rec, raw_f)
        _start_visual_spring(host, path, rec, next_norm)
        _sync_ticks_if_laid_out(host, rec)
        cb = rec.get("on_change")
        if callable(cb):
            cb(mapped)

    return _on_raw_change


def _bind_sensor_touch_events(host, sensor_btn):
    sensor_btn.AddTouchEventParams({"isSwallow": True})
    if hasattr(sensor_btn, "SetButtonTouchDownCallback"):
        sensor_btn.SetButtonTouchDownCallback(host._ore_slider_touch_down)
    if hasattr(sensor_btn, "SetButtonTouchMoveCallback"):
        sensor_btn.SetButtonTouchMoveCallback(host._ore_slider_touch_move)
    if hasattr(sensor_btn, "SetButtonTouchUpCallback"):
        sensor_btn.SetButtonTouchUpCallback(host._ore_slider_touch_up)
    if hasattr(sensor_btn, "SetButtonTouchCancelCallback"):
        sensor_btn.SetButtonTouchCancelCallback(host._ore_slider_touch_cancel)


def _bind_drag_sensor(host, fiber, rec, disabled):
    drag_path = fiber.native_path + "/ore_drag_sensor"
    drag_ctrl = host.GetBaseUIControl(drag_path)
    drag_btn = drag_ctrl.asButton() if drag_ctrl is not None else None
    if drag_btn is not None:
        host._ore_slider_sensors[drag_path] = fiber.native_path
        if not fiber.primitive_state.get("_ore_sensor_bound"):
            _bind_sensor_touch_events(host, drag_btn)
            fiber.primitive_state["_ore_sensor_bound"] = True
        if rec.get("_drag_sensor_disabled") != disabled:
            rec["_drag_sensor_disabled"] = disabled
            drag_btn.SetTouchEnable(not disabled)

    thumb_path = fiber.native_path + "/ore_thumb_sensor"
    thumb_ctrl = host.GetBaseUIControl(thumb_path)
    thumb_btn = thumb_ctrl.asButton() if thumb_ctrl is not None else None
    if thumb_btn is None:
        return
    host._ore_slider_sensors[thumb_path] = fiber.native_path
    if not fiber.primitive_state.get("_ore_thumb_sensor_bound"):
        _bind_sensor_touch_events(host, thumb_btn)
        if hasattr(thumb_btn, "AddHoverEventParams"):
            thumb_btn.AddHoverEventParams()
        if hasattr(thumb_btn, "SetButtonHoverInCallback"):
            thumb_btn.SetButtonHoverInCallback(host._ore_slider_hover_in)
        if hasattr(thumb_btn, "SetButtonHoverOutCallback"):
            thumb_btn.SetButtonHoverOutCallback(host._ore_slider_hover_out)
        fiber.primitive_state["_ore_thumb_sensor_bound"] = True
    if rec.get("_thumb_sensor_disabled") != disabled:
        rec["_thumb_sensor_disabled"] = disabled
        thumb_btn.SetTouchEnable(not disabled)


class _OreSliderBase(_BaseSliderPrimitive):
    template_path = "/root/ore_slider_tmpl"

    def apply_props(self, host, fiber, control, prev_props, next_props):
        if control is None:
            return
        _install_host_slider_hooks(host)
        mn = float(next_props.get("min", 0.0))
        mx = float(next_props.get("max", 1.0))
        step = float(next_props.get("step", 0.0) or 0.0)
        steps = _slider_steps(next_props.get("steps"), mx - mn, step)
        disabled = bool(next_props.get("disabled", False))
        dom_val = float(next_props.get("value", mn) if next_props.get("value") is not None else mn)
        path = fiber.native_path

        rec = host._ore_slider_records.setdefault(path, {"dragging": False, "drag_mode": "none", "hovered": False})
        previous_steps = rec.get("steps")
        if disabled or previous_steps != steps:
            _stop_pc_drag_tracker(host, rec)
            _stop_touch_hold_timer(host, rec)
            rec["dragging"] = False
            rec["drag_mode"] = "none"
            if disabled:
                rec["hovered"] = False
        rec.update({
            "min": mn, "max": mx, "step": step, "steps": steps,
            "disabled": disabled, "domain_value": dom_val,
            "show_ticks": bool(next_props.get("showTicks", steps > 1)),
            "split_column": bool(next_props.get("splitColumn")),
            "on_change": next_props.get("onChange"),
            "on_change_end": next_props.get("onChangeEnd"),
            "sound_id": next_props.get("sound"),
            "fiber": fiber, "control": control,
        })
        _bind_drag_sensor(host, fiber, rec, disabled)

        raw_val = _quantize_f32(_domain_to_raw(dom_val, rec))
        target_norm = _raw_to_norm(raw_val, rec)
        if "vis_norm" not in rec:
            rec["vis_norm"] = target_norm
            rec["target_norm"] = target_norm
        on_raw_change = _make_slider_raw_change_handler(host, path, rec)

        if rec["dragging"]:
            host.pyreact_register_slider(path, on_raw_change)
            _sync_native_slider_atomic(host, path, rec, raw_val)
            return

        prev_raw = fiber.primitive_state.get("_ore_raw_val")
        rel_dom = rec.pop("last_release_domain", None)
        is_release_echo = (rel_dom is not None and abs(dom_val - float(rel_dom)) < 1e-3)
        prev_target_norm = float(rec.get("target_norm", target_norm))

        host.pyreact_register_slider(path, on_raw_change)
        _sync_native_slider_atomic(host, path, rec, raw_val)
        if rec.get("_ctrl_disabled") != disabled:
            rec["_ctrl_disabled"] = disabled
            if hasattr(control, "SetTouchEnable"):
                control.SetTouchEnable(not disabled)

        can_spring = (
            (not is_release_echo)
            and prev_props is not None
            and prev_raw is not None
            and previous_steps == steps
            and abs(target_norm - prev_target_norm) > 1e-4
        )
        if can_spring:
            _start_visual_spring(host, path, rec, target_norm)
        elif rec.get("anim") is None:
            rec["target_norm"] = target_norm
            _apply_slider_visual(host, path, rec, target_norm)

    def apply_layout(self, host, node):
        path = node.fiber.native_path
        rec = getattr(host, "_ore_slider_records", {}).get(path)
        if rec is not None:
            _sync_step_ticks(host, node.fiber, node.frame_w, node.frame_h, rec)
            _apply_slider_visual(
                host, path, rec,
                rec.get("vis_norm", rec.get("target_norm", 0.0)),
                width_override=node.frame_w,
            )
            _sync_slider_hover_visual(host, path, rec)

    def unmount(self, host, fiber):
        path = fiber.native_path
        if hasattr(host, "_ore_slider_sensors"):
            host._ore_slider_sensors.pop(path + "/ore_drag_sensor", None)
            host._ore_slider_sensors.pop(path + "/ore_thumb_sensor", None)
        if hasattr(host, "_ore_slider_records"):
            rec = host._ore_slider_records.pop(path, None)
            if rec is not None:
                _stop_pc_drag_tracker(host, rec)
                _stop_touch_hold_timer(host, rec)
                _stop_slider_anim(host, rec)
                rec["fiber"] = None
                rec["control"] = None
        _BaseSliderPrimitive.unmount(self, host, fiber)


OreSliderPrimitive = type("SliderPrimitive", (_OreSliderBase,), {})
NativeOreSlider = OreSliderPrimitive()
