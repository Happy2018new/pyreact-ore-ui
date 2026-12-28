# -*- coding: utf-8 -*-
"""Inset-travel, drag-locked & discrete-tick NativeOreSlider Primitive (Python 2.7).

Implements Section 3.4.3 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Preserves `__class__.__name__ == "SliderPrimitive"` for `PyreactMC` & `simulate.py`.
  - Suspends controlled `value` overwrite while user is actively dragging (`BF_SliderChanged`),
    unlocking and firing `onChangeEnd` + single commit sound on `BF_SliderFinished`.
  - Places discrete step tick sprites (`/root/ore_step_tmpl`, `2x4` logical px) across the
    inset travel `[8.0, width - 8.0]` (`thumb_w / 2 = 8.0`) without calling `SetLayer`.
"""

from ..tokens.spacing import LAYOUT
from .pyreact_bridge import get_pyreact
from .sound import play_sound

_PR = get_pyreact()
_NATIVE = _PR.native
_BaseSliderPrimitive = _PR.primitives.SliderPrimitive
_STEP_TEMPLATE = "/root/ore_step_tmpl"
_STEP_TEX_ACTIVE = "textures/pyreact_ore/skin/step_active"
_STEP_TEX_INACTIVE = "textures/pyreact_ore/skin/step_inactive"
_STEP_TEX_DISABLED = "textures/pyreact_ore/skin/step_disabled"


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


def _install_host_slider_hooks(host):
    cls = host.__class__
    if getattr(cls, "_ore_slider_hooked", False):
        if not hasattr(host, "_ore_slider_records"):
            host._ore_slider_records = {}
        return
    orig_dispatch = cls._pyreact_dispatch_slider_change
    orig_sync = cls._pyreact_sync_controlled_sliders

    def _wrapped_dispatch(self, value=None, is_finish=False):
        recs = getattr(self, "_ore_slider_records", {})
        for rec in recs.values():
            if not rec["disabled"]:
                rec["dragging"] = not bool(is_finish)
        orig_dispatch(self, value, is_finish)
        if is_finish:
            for path, rec in list(recs.items()):
                rec["dragging"] = False
                if rec["disabled"]:
                    continue
                last_dom = rec.get("last_emitted_domain")
                if last_dom is not None:
                    if rec["sound_id"]:
                        play_sound(rec["sound_id"])
                    if callable(rec["on_change_end"]):
                        rec["on_change_end"](last_dom)
                if path in self._slider_controlled_values:
                    self._slider_sync_pending = True

    def _wrapped_sync(self):
        recs = getattr(self, "_ore_slider_records", {})
        held = {}
        for path, rec in recs.items():
            if rec.get("dragging") and path in self._slider_controlled_values:
                held[path] = self._slider_controlled_values.pop(path)
        orig_sync(self)
        if held:
            self._slider_controlled_values.update(held)

    cls._pyreact_dispatch_slider_change = _wrapped_dispatch
    cls._pyreact_sync_controlled_sliders = _wrapped_sync
    cls._ore_slider_hooked = True
    if not hasattr(host, "_ore_slider_records"):
        host._ore_slider_records = {}


def _sync_step_ticks(host, fiber, width, height, rec):
    steps = rec["steps"]
    show_ticks = bool(rec["show_ticks"] and steps > 1 and steps <= 33 and width > 20.0)
    pool = fiber.primitive_state.setdefault("ore_step_pool", [])
    needed = steps if show_ticks else 0
    while len(pool) < needed:
        name = "stk%d" % len(pool)
        _NATIVE.clone(host, _STEP_TEMPLATE, fiber.native_path, name)
        pool.append(host.GetBaseUIControl(fiber.native_path + "/" + name))

    span = max(0.0, float(width))
    tick_y = (float(height) - 4.0) * 0.5
    raw_cur = _domain_to_raw(rec["domain_value"], rec)

    for idx, ctrl in enumerate(pool):
        if ctrl is None:
            continue
        shown = idx < needed
        ctrl.SetVisible(shown, False)
        if not shown:
            continue
        tx = (span * float(idx) / float(steps - 1)) - 1.0
        ctrl.SetPosition((tx, tick_y))
        ctrl.SetSize((2.0, 4.0))
        img = ctrl.asImage()
        if img is not None:
            if rec["disabled"]:
                img.SetSprite(_STEP_TEX_DISABLED)
            elif float(idx) <= raw_cur + 0.01:
                img.SetSprite(_STEP_TEX_ACTIVE)
            else:
                img.SetSprite(_STEP_TEX_INACTIVE)


class _OreSliderBase(_BaseSliderPrimitive):
    template_path = "/root/ore_slider_tmpl"

    def apply_props(self, host, fiber, control, prev_props, next_props):
        if control is None:
            return
        _install_host_slider_hooks(host)
        mn = float(next_props.get("min", 0.0))
        mx = float(next_props.get("max", 1.0))
        step = float(next_props.get("step", 0.0) or 0.0)
        steps = next_props.get("steps")
        if steps is None:
            if step > 0.0 and mx > mn:
                cnt = int(round((mx - mn) / step)) + 1
                steps = cnt if 2 <= cnt <= 65 else 1
            else:
                steps = 1
        steps = max(1, int(steps))
        disabled = bool(next_props.get("disabled", False))
        dom_val = float(next_props.get("value", mn) if next_props.get("value") is not None else mn)

        rec = host._ore_slider_records.setdefault(fiber.native_path, {"dragging": False})
        rec.update({
            "min": mn,
            "max": mx,
            "step": step,
            "steps": steps,
            "disabled": disabled,
            "domain_value": dom_val,
            "show_ticks": bool(next_props.get("showTicks", steps > 1)),
            "on_change": next_props.get("onChange"),
            "on_change_end": next_props.get("onChangeEnd"),
            "sound_id": next_props.get("sound"),
        })

        raw_val = _domain_to_raw(dom_val, rec)
        user_cb = next_props.get("onChange")

        def _on_raw_change(raw_v):
            if rec["disabled"]:
                return
            mapped = _raw_to_domain(raw_v, rec)
            rec["domain_value"] = mapped
            rec["last_emitted_domain"] = mapped
            applied = fiber.primitive_state.get("_layout_applied")
            if applied:
                _sync_step_ticks(host, fiber, applied[0], applied[1], rec)
            if callable(user_cb):
                user_cb(mapped)

        if rec.get("dragging"):
            host.pyreact_register_slider(fiber.native_path, _on_raw_change)
            return

        mapped_prev = dict(prev_props, value=fiber.primitive_state.get("_ore_raw_val"), steps=steps) if prev_props else None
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
            host._ore_slider_records.pop(fiber.native_path, None)
        _BaseSliderPrimitive.unmount(self, host, fiber)


OreSliderPrimitive = type("SliderPrimitive", (_OreSliderBase,), {})
NativeOreSlider = OreSliderPrimitive()
