# -*- coding: utf-8 -*-
"""Inset-travel, drag-locked & discrete-tick NativeOreSlider Primitive (Python 2.7).

Implements Section 3.4.3 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Preserves `__class__.__name__ == "SliderPrimitive"` for `PyreactMC` & `simulate.py`.
  - Suspends controlled `value` overwrite while user is actively dragging (`BF_SliderChanged`),
    unlocking and firing `onChangeEnd` + single commit sound on `BF_SliderFinished`.
  - Divides the full rail into equal intervals. Only the thumb travels on the inset rail.
"""

import struct
import time

from ..tokens.spacing import LAYOUT
from ._motion import SLIDER_DURATION_MS, SLIDER_SPRING, eval_easing
from .metrics import are_animations_enabled, get_gui_scale, snap_physical_px
from .pyreact_bridge import get_pyreact, is_runtime_event_ready
from .sound import play_sound

_PR = get_pyreact()
_NATIVE = _PR.native
_BaseSliderPrimitive = _PR.primitives.SliderPrimitive
_STEP_TEMPLATE = "/root/ore_step_tmpl"
_STEP_TEX = "textures/pyreact_ore/skin/step_inactive"
_STEP_TEX_DISABLED = "textures/pyreact_ore/skin/step_disabled"


def _quantize_f32(val):
    """Match NetEase C++ `SliderComponent` IEEE-754 float32 round-trip precision."""
    return struct.unpack("f", struct.pack("f", float(val)))[0]


def _raw_to_domain(raw_val, rec):
    steps = rec["steps"]
    mn = rec["min"]
    mx = rec["max"]
    step = rec["step"]
    if steps > 1:
        ratio = max(0.0, min(1.0, float(raw_val) / float(steps - 1)))
    else:
        ratio = max(0.0, min(1.0, float(raw_val)))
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
        # The engine shares a single binder. Pyreact only calls the change
        # handler of sliders whose native values actually changed.
        orig_dispatch(self, value, is_finish)
        if is_finish:
            for path, rec in list(getattr(self, "_ore_slider_records", {}).items()):
                if not rec["dragging"]:
                    continue
                rec["dragging"] = False
                changes = int(rec.get("drag_changes", 0))
                pre_raw = rec.get("pre_drag_raw")
                end_raw = rec.get("last_raw")
                rec["drag_changes"] = 0
                rec["pre_drag_raw"] = None
                if rec["sound_id"]:
                    play_sound(rec["sound_id"])
                if callable(rec["on_change_end"]):
                    rec["on_change_end"](rec["last_emitted_domain"])
                # Official Bedrock 1.26.71: track-click / single-step jump (not multi-step drag)
                # springs smoothly over 300ms with cubic-bezier(0.39, 1.34, 0.66, 1.02).
                can_click_spring = (
                    changes <= 1
                    and pre_raw is not None
                    and end_raw is not None
                    and abs(float(end_raw) - float(pre_raw)) > 1e-4
                    and are_animations_enabled()
                    and is_runtime_event_ready()
                    and not rec.get("disabled")
                    and rec.get("fiber") is not None
                    and rec.get("control") is not None
                )
                if can_click_spring:
                    _start_slider_anim(self, rec["fiber"], rec["control"], rec, pre_raw, end_raw)
                elif path in self._slider_controlled_values:
                    self._slider_sync_pending = True

    def _wrapped_sync(self):
        recs = getattr(self, "_ore_slider_records", {})
        held = {}
        for path, rec in recs.items():
            if (rec.get("dragging") or rec.get("anim") is not None) and path in self._slider_controlled_values:
                held[path] = self._slider_controlled_values.pop(path)
        try:
            orig_sync(self)
        finally:
            self._slider_controlled_values.update(held)

    cls._pyreact_dispatch_slider_change = _wrapped_dispatch
    cls._pyreact_sync_controlled_sliders = _wrapped_sync
    cls._ore_slider_version = _SLIDER_VERSION


def _step_positions(span, count, scale, split_column):
    # Blink lays out flex cells in 1/64px units. In the Settings two-column
    # layout both the column origin and its available width lose one unit.
    origin = -1 if split_column else 0
    cell, remainder = divmod(int(round(span * scale * 64)) + origin, count)
    edges = []
    for index in range(1, count):
        # Alternate floor/ceil until one size is exhausted.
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
            img.SetSprite(_STEP_TEX_DISABLED if rec["disabled"] else _STEP_TEX)


def _slider_steps(explicit_steps, span, step):
    if explicit_steps is not None:
        return max(1, int(explicit_steps))
    if step <= 0.0 or span <= 0.0:
        return 1
    count = int(round(span / step)) + 1
    return count if 2 <= count <= 65 else 1


def _stop_slider_anim(host, rec):
    slot = rec.pop("anim_slot", None)
    if slot is not None:
        slot["active"] = False
        if hasattr(host, "pyreact_unregister_animation_frame"):
            host.pyreact_unregister_animation_frame(slot)
    rec["anim"] = None


def _apply_stepped_slider_visual(host, path, control, norm):
    n = max(0.0, min(1.0, float(norm)))
    clip = 1.0 - n
    for rel in ("/slider_bar_default/slider_progress", "/slider_bar_hover/slider_progress_hover"):
        pctrl = host.GetBaseUIControl(path + rel)
        if pctrl is not None:
            img = pctrl.asImage()
            if img is not None and hasattr(img, "SetSpriteClipRatio"):
                img.SetSpriteClipRatio(clip)
    bctrl = host.GetBaseUIControl(path + "/slider_box")
    if bctrl is not None and control is not None and hasattr(control, "GetSize"):
        tsize = control.GetSize()
        bsize = bctrl.GetSize() if hasattr(bctrl, "GetSize") else (16.0, 16.0)
        if tsize and bsize:
            bx = n * float(tsize[0]) - float(bsize[0]) * 0.5
            by = (float(tsize[1]) - float(bsize[1])) * 0.5
            bctrl.SetPosition((bx, by))


def _start_slider_anim(host, fiber, control, rec, start_raw, target_raw):
    _stop_slider_anim(host, rec)
    anim = {
        "start": float(start_raw),
        "target": float(target_raw),
        "start_time": time.time(),
        "duration_s": SLIDER_DURATION_MS / 1000.0,
    }
    rec["anim"] = anim
    path = fiber.native_path
    is_stepped = rec["steps"] > 1
    max_raw = float(rec["steps"] - 1) if is_stepped else 1.0
    # Rewind immediately to start_raw so the very first frame shows the spring beginning
    start_clamped = max(0.0, min(max_raw, float(start_raw)))
    start_q = _quantize_f32(start_clamped)
    fiber.primitive_state["_ore_raw_val"] = start_q
    if hasattr(host, "pyreact_set_slider_controlled_value"):
        host.pyreact_set_slider_controlled_value(path, start_q)
    init_slider = control.asSlider() if control is not None else None
    if is_stepped:
        _apply_stepped_slider_visual(host, path, control, start_clamped / max_raw)
    elif init_slider is not None:
        init_slider.SetSliderValue(start_q)
    host._commit_native_dirty = True

    def _tick(now):
        cur_anim = rec.get("anim")
        if cur_anim is None or rec.get("dragging") or not fiber._mounted:
            _stop_slider_anim(host, rec)
            return
        dur = cur_anim["duration_s"]
        frac = 1.0 if dur <= 1e-6 else max(0.0, min(1.0, (float(now) - cur_anim["start_time"]) / dur))
        eased = eval_easing(frac, SLIDER_SPRING)
        val = cur_anim["start"] + (cur_anim["target"] - cur_anim["start"]) * eased
        val = max(0.0, min(max_raw, val))
        slider_ctrl = control.asSlider() if control is not None else None
        if frac >= 1.0 - 1e-6:
            final_q = _quantize_f32(cur_anim["target"])
            fiber.primitive_state["_ore_raw_val"] = final_q
            if hasattr(host, "pyreact_set_slider_controlled_value"):
                host.pyreact_set_slider_controlled_value(path, final_q)
            if slider_ctrl is not None:
                slider_ctrl.SetSliderValue(final_q)
            if is_stepped:
                _apply_stepped_slider_visual(host, path, control, float(cur_anim["target"]) / max_raw)
            host._commit_native_dirty = True
            _stop_slider_anim(host, rec)
            return

        if is_stepped:
            _apply_stepped_slider_visual(host, path, control, val / max_raw)
        else:
            qval = _quantize_f32(val)
            fiber.primitive_state["_ore_raw_val"] = qval
            if hasattr(host, "pyreact_set_slider_controlled_value"):
                host.pyreact_set_slider_controlled_value(path, qval)
            if slider_ctrl is not None:
                slider_ctrl.SetSliderValue(qval)
        host._commit_native_dirty = True

    slot = {"type": "animation_frame", "fiber": fiber, "active": True, "callback": _tick}
    rec["anim_slot"] = slot
    if hasattr(host, "pyreact_register_animation_frame"):
        host.pyreact_register_animation_frame(slot)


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

        rec = host._ore_slider_records.setdefault(fiber.native_path, {"dragging": False})
        previous_steps = rec.get("steps")
        if disabled or previous_steps != steps:
            rec["dragging"] = False
        rec.update({
            "min": mn,
            "max": mx,
            "step": step,
            "steps": steps,
            "disabled": disabled,
            "domain_value": dom_val,
            "show_ticks": bool(next_props.get("showTicks", steps > 1)),
            "split_column": bool(next_props.get("splitColumn")),
            "on_change_end": next_props.get("onChangeEnd"),
            "sound_id": next_props.get("sound"),
            "fiber": fiber,
            "control": control,
        })

        raw_val = _quantize_f32(_domain_to_raw(dom_val, rec))
        user_cb = next_props.get("onChange")

        def _on_raw_change(raw_v):
            if rec["disabled"]:
                return
            raw_f = float(raw_v)
            prev_raw = fiber.primitive_state.get("_ore_raw_val")
            mapped = _raw_to_domain(raw_f, rec)
            # Guard against NetEase C++ float32 vs Python float64 quantization noise
            # (e.g. 0.7_f64 vs 0.699999988_f32) on untouched sibling sliders sharing
            # the single ScreenNode slider binder!
            if (not rec["dragging"]) and prev_raw is not None:
                if abs(raw_f - float(prev_raw)) < 1e-5 or abs(mapped - rec["domain_value"]) < 1e-4:
                    fiber.primitive_state["_ore_raw_val"] = raw_f
                    return
            _stop_slider_anim(host, rec)
            if not rec["dragging"]:
                rec["pre_drag_raw"] = prev_raw
                rec["drag_changes"] = 1
            else:
                rec["drag_changes"] = int(rec.get("drag_changes", 0)) + 1
            rec["last_raw"] = raw_f
            rec["dragging"] = True
            rec["domain_value"] = mapped
            rec["last_emitted_domain"] = mapped
            fiber.primitive_state["_ore_raw_val"] = raw_f
            applied = fiber.primitive_state.get("_layout_applied")
            if applied:
                _sync_step_ticks(host, fiber, applied[0], applied[1], rec)
            if callable(user_cb):
                user_cb(mapped)

        if rec["dragging"]:
            # Keep the accepted value for release without moving the native
            # thumb under the pointer while the drag is still in progress.
            host.pyreact_register_slider(fiber.native_path, _on_raw_change)
            host.pyreact_set_slider_controlled_value(fiber.native_path, raw_val)
            fiber.primitive_state["_ore_raw_val"] = raw_val
            return

        prev_raw = fiber.primitive_state.get("_ore_raw_val")
        can_spring = (
            are_animations_enabled()
            and is_runtime_event_ready()
            and not disabled
            and prev_props is not None
            and prev_raw is not None
            and previous_steps == steps
            and abs(float(raw_val) - float(prev_raw)) > 1e-4
        )
        if can_spring:
            host.pyreact_register_slider(fiber.native_path, _on_raw_change)
            _start_slider_anim(host, fiber, control, rec, prev_raw, raw_val)
            if hasattr(control, "SetTouchEnable"):
                control.SetTouchEnable(not disabled)
            return

        _stop_slider_anim(host, rec)
        mapped_prev = dict(prev_props, value=prev_raw, steps=previous_steps) if prev_props else None
        mapped_next = dict(next_props, value=raw_val, steps=steps, onChange=_on_raw_change)
        fiber.primitive_state["_ore_raw_val"] = raw_val
        _BaseSliderPrimitive.apply_props(self, host, fiber, control, mapped_prev, mapped_next)
        if hasattr(control, "SetTouchEnable"):
            control.SetTouchEnable(not disabled)

    def apply_layout(self, host, node):
        rec = getattr(host, "_ore_slider_records", {}).get(node.fiber.native_path)
        if rec is not None:
            _sync_step_ticks(host, node.fiber, node.frame_w, node.frame_h, rec)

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
