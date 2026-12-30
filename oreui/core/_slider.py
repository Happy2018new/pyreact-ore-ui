# -*- coding: utf-8 -*-
"""Zero-Rewind Visual-Layer & Inset-Travel NativeOreSlider Primitive (Python 2.7).

Implements §8.2 of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md`:
  - Preserves `__class__.__name__ == "SliderPrimitive"` for `PyreactMC` & `simulate.py`.
  - Uses native `SliderComponent` strictly as an invisible pointer/drag input sensor while
    driving dedicated zero-relayout visual controls (`ore_vis_progress`, `ore_vis_progress_hover`,
    `ore_vis_thumb`, `ore_vis_thumb_hover`) directly at 60 Hz!
  - Eliminates native `mouse_down` visual teleport & `mouse_up` rewind completely, achieving
    1:1 physical trajectory equivalence with official Bedrock 1.26.71 `Cme`:
      * PC Track Click: immediately starts 300ms `cubic-bezier(0.39, 1.34, 0.66, 1.02)` spring
        from current `vis_norm -> target_norm` on `mouse_down` (0 teleport, 0 rewind on `mouse_up`).
      * PC Thumb Drag: `0ms` linear pointer tracking (matching official `.a039c6` class),
        zero phantom bounce on `mouse_up`.
      * Touch Drag: `300ms` spring interpolation chasing finger (matching official `Cme` without `.a039c6`).
      * Mid-Animation Interruption: seamlessly redirects from current `vis_norm(t_now)`.
      * Programmatic Value Change (e.g. Reset): `300ms` spring (or `0ms` when animations disabled).
"""

import struct
import time

from ..tokens.spacing import LAYOUT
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
_THUMB_TEX_PRESSED = "textures/pyreact_ore/skin/thumb_pressed"
_THUMB_TEX_DISABLED = "textures/pyreact_ore/skin/slider_thumb_disabled"
_TRACK_TEX_DEFAULT = "textures/pyreact_ore/skin/track"
_TRACK_TEX_DISABLED = "textures/pyreact_ore/skin/track_disabled"
_PROG_TEX_DEFAULT = "textures/pyreact_ore/skin/progress"
_PROG_TEX_DISABLED = "textures/pyreact_ore/skin/progress_disabled"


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


def _apply_slider_visual(host, path, control, rec, norm, width_override=None):
    """Write visual progress clip and thumb position directly to `ore_vis_*` (0 layout_tree!)."""
    n = max(0.0, min(1.0, float(norm)))
    rec["vis_norm"] = n
    clip = 1.0 - n

    disabled = bool(rec.get("disabled"))
    if rec.get("_bar_dis_state") != disabled:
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

    for rel in ("/slider_bar_default/ore_vis_progress", "/slider_bar_hover/ore_vis_progress_hover"):
        pctrl = host.GetBaseUIControl(path + rel)
        if pctrl is not None:
            img = pctrl.asImage()
            if img is not None and hasattr(img, "SetSpriteClipRatio"):
                img.SetSpriteClipRatio(clip)

    w = width_override
    if w is None and control is not None and hasattr(control, "GetSize"):
        sz = control.GetSize()
        if sz:
            w = float(sz[0])
    if w is None:
        applied = rec["fiber"].primitive_state.get("_layout_applied") if rec.get("fiber") is not None else None
        if applied:
            w = float(applied[0])
    if w is None or w <= 0.0:
        return

    tx = n * float(w)
    ty = -5.0
    disabled = bool(rec.get("disabled"))
    dragging = bool(rec.get("dragging"))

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


def _stop_slider_anim(host, rec):
    slot = rec.pop("anim_slot", None)
    if slot is not None:
        slot["active"] = False
        if hasattr(host, "pyreact_unregister_animation_frame"):
            host.pyreact_unregister_animation_frame(slot)
    rec["anim"] = None


def _start_visual_spring(host, fiber, control, rec, target_norm):
    """Animate visual layer from current `vis_norm` to `target_norm` via 300ms Bedrock spring."""
    tgt = max(0.0, min(1.0, float(target_norm)))
    rec["target_norm"] = tgt
    cur_vis = float(rec.get("vis_norm", tgt))
    if (
        (not are_animations_enabled())
        or (not is_runtime_event_ready())
        or bool(rec.get("disabled"))
        or abs(tgt - cur_vis) < 1e-4
    ):
        _stop_slider_anim(host, rec)
        _apply_slider_visual(host, fiber.native_path, control, rec, tgt)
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
    path = fiber.native_path
    # Keep visual at cur_vis on frame 0 (ZERO teleport!)
    _apply_slider_visual(host, path, control, rec, cur_vis)
    host._commit_native_dirty = True

    def _tick(now):
        cur_anim = rec.get("anim")
        if cur_anim is None or not fiber._mounted:
            _stop_slider_anim(host, rec)
            return
        dur = cur_anim["duration_s"]
        frac = 1.0 if dur <= 1e-6 else max(0.0, min(1.0, (float(now) - cur_anim["start_time"]) / dur))
        if frac >= 1.0 - 1e-6:
            _apply_slider_visual(host, path, control, rec, cur_anim["target"])
            host._commit_native_dirty = True
            _stop_slider_anim(host, rec)
            return
        eased = eval_easing(frac, SLIDER_SPRING)
        val = cur_anim["start"] + (cur_anim["target"] - cur_anim["start"]) * eased
        _apply_slider_visual(host, path, control, rec, val)
        host._commit_native_dirty = True

    slot = {"type": "animation_frame", "fiber": fiber, "active": True, "callback": _tick}
    rec["anim_slot"] = slot
    if hasattr(host, "pyreact_register_animation_frame"):
        host.pyreact_register_animation_frame(slot)


_SLIDER_VERSION = object()


def _install_host_slider_hooks(host):
    cls = host.__class__
    if not hasattr(host, "_ore_slider_records"):
        host._ore_slider_records = {}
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
                rec["drag_changes"] = 0
                rec["last_release_domain"] = rec.get("last_emitted_domain")
                # Restore hover thumb texture (no longer pressed), NEVER rewind vis_norm!
                if rec.get("control") is not None:
                    _apply_slider_visual(self, path, rec["control"], rec, rec.get("vis_norm", rec.get("target_norm", 0.0)))
                    self._commit_native_dirty = True
                if rec.get("sound_id"):
                    play_sound(rec["sound_id"])
                if callable(rec.get("on_change_end")):
                    rec["on_change_end"](rec["last_emitted_domain"])
                if path in self._slider_controlled_values:
                    self._slider_sync_pending = True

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
    cls._ore_slider_version = _SLIDER_VERSION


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

    inset = LAYOUT["slider_inset"]
    span = float(width) + 2.0 * inset
    tick_y = (float(height) - 4.0) * 0.5
    scale = get_gui_scale()
    edges = _step_positions(span, steps - 1, scale, rec["split_column"]) if needed else []

    thumb_x = float(rec.get("vis_norm", rec.get("target_norm", 0.0))) * float(width)
    for idx, ctrl in enumerate(pool):
        if ctrl is None:
            continue
        shown = idx < needed
        ctrl.SetVisible(shown, False)
        if not shown:
            continue
        tx = edges[idx] - inset - 1.0
        ctrl.SetPosition((tx, tick_y))
        ctrl.SetSize((1.0, 4.0))
        img = ctrl.asImage()
        if img is not None:
            if rec["disabled"]:
                step_tex = _STEP_TEX_DISABLED_ACTIVE if (tx <= thumb_x) else _STEP_TEX_DISABLED
            else:
                step_tex = _STEP_TEX
            img.SetSprite(step_tex)


def _slider_steps(explicit_steps, span, step):
    if explicit_steps is not None:
        return max(1, int(explicit_steps))
    if step <= 0.0 or span <= 0.0:
        return 1
    count = int(round(span / step)) + 1
    return count if 2 <= count <= 65 else 1


def _thumb_half_norm(control, fiber):
    w = 0.0
    if control is not None and hasattr(control, "GetSize"):
        sz = control.GetSize()
        if sz:
            w = float(sz[0])
    if w <= 0.0:
        applied = fiber.primitive_state.get("_layout_applied")
        if applied:
            w = float(applied[0])
    if w <= 1.0:
        return 0.06
    return min(0.18, max(0.03, 9.0 / w))


def _make_slider_raw_change_handler(host, fiber, control, rec, user_cb):
    def _on_raw_change(raw_v):
        if rec["disabled"]:
            return
        raw_f = float(raw_v)
        prev_raw = fiber.primitive_state.get("_ore_raw_val")
        mapped = _raw_to_domain(raw_f, rec)
        if (not rec["dragging"]) and prev_raw is not None:
            if abs(raw_f - float(prev_raw)) < 1e-5 or abs(mapped - rec["domain_value"]) < 1e-4:
                fiber.primitive_state["_ore_raw_val"] = raw_f
                return

        next_norm = _raw_to_norm(raw_f, rec)
        cur_vis = float(rec.get("vis_norm", next_norm))
        if not rec["dragging"]:
            rec["dragging"] = True
            rec["drag_changes"] = 1
            hit_thumb = abs(next_norm - cur_vis) <= _thumb_half_norm(control, fiber)
            rec["drag_mode"] = "thumb_drag" if hit_thumb else "track_click"
        else:
            rec["drag_changes"] = int(rec.get("drag_changes", 0)) + 1
            rec["drag_mode"] = "thumb_drag"

        rec["last_raw"] = raw_f
        rec["domain_value"] = mapped
        rec["last_emitted_domain"] = mapped
        rec["target_norm"] = next_norm
        fiber.primitive_state["_ore_raw_val"] = raw_f

        if rec["drag_mode"] == "track_click" or is_touch_mode():
            _start_visual_spring(host, fiber, control, rec, next_norm)
        else:
            _stop_slider_anim(host, rec)
            _apply_slider_visual(host, fiber.native_path, control, rec, next_norm)
            host._commit_native_dirty = True

        applied = fiber.primitive_state.get("_layout_applied")
        if applied:
            _sync_step_ticks(host, fiber, applied[0], applied[1], rec)
        if callable(user_cb):
            user_cb(mapped)

    return _on_raw_change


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

        rec = host._ore_slider_records.setdefault(fiber.native_path, {"dragging": False, "drag_mode": "none"})
        previous_steps = rec.get("steps")
        if disabled or previous_steps != steps:
            rec["dragging"] = False
            rec["drag_mode"] = "none"
        rec.update({
            "min": mn, "max": mx, "step": step, "steps": steps,
            "disabled": disabled, "domain_value": dom_val,
            "show_ticks": bool(next_props.get("showTicks", steps > 1)),
            "split_column": bool(next_props.get("splitColumn")),
            "on_change_end": next_props.get("onChangeEnd"),
            "sound_id": next_props.get("sound"),
            "fiber": fiber, "control": control,
        })

        raw_val = _quantize_f32(_domain_to_raw(dom_val, rec))
        target_norm = _raw_to_norm(raw_val, rec)
        if "vis_norm" not in rec:
            rec["vis_norm"] = target_norm
            rec["target_norm"] = target_norm
        on_raw_change = _make_slider_raw_change_handler(host, fiber, control, rec, next_props.get("onChange"))

        if rec["dragging"]:
            host.pyreact_register_slider(fiber.native_path, on_raw_change)
            host.pyreact_set_slider_controlled_value(fiber.native_path, raw_val)
            fiber.primitive_state["_ore_raw_val"] = raw_val
            return

        prev_raw = fiber.primitive_state.get("_ore_raw_val")
        rel_dom = rec.pop("last_release_domain", None)
        is_release_echo = (rel_dom is not None and abs(dom_val - float(rel_dom)) < 1e-3)
        prev_target_norm = float(rec.get("target_norm", target_norm))

        mapped_prev = dict(prev_props, value=prev_raw, steps=previous_steps) if prev_props else None
        mapped_next = dict(next_props, value=raw_val, steps=steps, onChange=on_raw_change)
        fiber.primitive_state["_ore_raw_val"] = raw_val
        _BaseSliderPrimitive.apply_props(self, host, fiber, control, mapped_prev, mapped_next)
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
            _start_visual_spring(host, fiber, control, rec, target_norm)
        elif rec.get("anim") is None:
            rec["target_norm"] = target_norm
            _apply_slider_visual(host, fiber.native_path, control, rec, target_norm)

    def apply_layout(self, host, node):
        rec = getattr(host, "_ore_slider_records", {}).get(node.fiber.native_path)
        if rec is not None:
            _sync_step_ticks(host, node.fiber, node.frame_w, node.frame_h, rec)
            ctrl = host.GetBaseUIControl(node.fiber.native_path)
            _apply_slider_visual(
                host, node.fiber.native_path, ctrl, rec,
                rec.get("vis_norm", rec.get("target_norm", 0.0)),
                width_override=node.frame_w,
            )

    def unmount(self, host, fiber):
        if hasattr(host, "_ore_slider_records"):
            rec = host._ore_slider_records.pop(fiber.native_path, None)
            if rec is not None:
                _stop_slider_anim(host, rec)
                rec["fiber"] = None
                rec["control"] = None
        _BaseSliderPrimitive.unmount(self, host, fiber)


OreSliderPrimitive = type("SliderPrimitive", (_OreSliderBase,), {})
NativeOreSlider = OreSliderPrimitive()
