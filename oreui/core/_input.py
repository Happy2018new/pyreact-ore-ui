# -*- coding: utf-8 -*-
"""Single-line, Search, Multiline & ReadOnly Ore UI Input Primitives (Python 2.7).

Implements Section 3.4.4 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Editable classes (`NativeOreInput`, `NativeOreSearchInput`, `NativeOreMultilineInput`)
    preserve `__class__.__name__ == "InputPrimitive"` for `PyreactMC` & `simulate.py`.
  - Read-only / disabled classes (`NativeOreReadOnlyInput`, `NativeOreReadOnlySearchInput`,
    `NativeOreReadOnlyMultilineInput`) subclass `PanelPrimitive` (`__name__ == "PanelPrimitive"`)
    with ZERO `text_edit_box` control, completely avoiding NetEase's `SetTouchEnable(False)`
    focus-stealing / placeholder-swallowing engine bug!
  - `children_path` mounts children inside `/centering_panel/clipper_panel` so movable-type
    `NativeOreFieldText` sits directly beside `display_text` (`resolve_sibling_scope: true`).
"""

from ._portal import clear_focused_input, register_focused_input
from .pyreact_bridge import get_pyreact
from .sound import play_sound

_PR = get_pyreact()
_NATIVE = _PR.native
_BaseInputPrimitive = _PR.primitives.InputPrimitive
_BasePanelPrimitive = _PR.primitives.PanelPrimitive


def _sync_display_label(host, native_path, next_props, vscale_y):
    disp = _NATIVE.get_control(
        host, native_path + "/centering_panel/clipper_panel/display_text"
    )
    if disp is None:
        return
    lbl = disp.asLabel()
    if lbl is None:
        return
    font_px = float(next_props.get("fontSize", 8.0))
    lbl.SetTextFontSize((font_px * 0.1) * abs(float(vscale_y)))
    col = next_props.get("textColor")
    if col is not None and hasattr(col, "to_rgb_tuple"):
        lbl.SetTextColor(col.to_rgb_tuple())


class _OreEditableInputBase(_BaseInputPrimitive):
    template_path = "/root/ore_input_tmpl"
    is_search = False

    def props_affect_layout(self, prev_props, next_props, style):
        return False

    def children_path(self, native_path, host=None):
        _ = host
        return native_path + "/centering_panel/clipper_panel"

    def fill_children(self, native_path):
        return [
            native_path + "/default",
            native_path + "/hover",
            native_path + "/pressed",
            native_path + "/locked",
            native_path + "/centering_panel",
        ]

    def apply_props(self, host, fiber, control, prev_props, next_props):
        user_change = next_props.get("onChange")
        native_path = fiber.native_path

        max_len = next_props.get("maxLength")

        def _blur_self():
            ctrl = _NATIVE.get_control(host, native_path)
            if ctrl is not None and hasattr(ctrl, "SetTouchEnable"):
                ctrl.SetTouchEnable(False)
                ctrl.SetTouchEnable(True)

        def _tracked_change(val):
            register_focused_input(native_path, _blur_self)
            out_val = val
            if max_len is not None and int(max_len) > 0 and val is not None:
                is_bytes = isinstance(val, bytes)
                utxt = val.decode("utf-8", "replace") if is_bytes else val
                if len(utxt) > int(max_len):
                    play_sound("ui.reject")
                    clamped_u = utxt[:int(max_len)]
                    clamped_b = clamped_u.encode("utf-8") if is_bytes else clamped_u
                    ctrl_cur = _NATIVE.get_control(host, native_path)
                    eb_cur = ctrl_cur.asTextEditBox() if ctrl_cur is not None else None
                    if eb_cur is not None and hasattr(eb_cur, "SetEditText"):
                        eb_cur.SetEditText(clamped_b)
                    if hasattr(host, "_input_values"):
                        host._input_values[native_path] = clamped_b
                    out_val = clamped_b
            if callable(user_change):
                user_change(out_val)

        wrapped_next = dict(next_props, onChange=_tracked_change)
        _BaseInputPrimitive.apply_props(self, host, fiber, control, prev_props, wrapped_next)
        if max_len is not None and (prev_props is None or prev_props.get("maxLength") != max_len):
            eb = control.asTextEditBox() if control is not None else None
            if eb is not None and hasattr(eb, "SetEditTextMaxLength"):
                # Allow 1 overflow character through the native box so `_tracked_change`
                # can catch the rejection edge, emit `ui.reject`, and clamp back cleanly.
                eb.SetEditTextMaxLength(int(max_len) + 1 if int(max_len) > 0 else 0)
        if prev_props is None:
            for st in ("default", "hover", "pressed", "locked"):
                sc = _NATIVE.get_control(host, native_path + "/" + st)
                if sc is not None:
                    sc.SetVisible(st == "default", False)
        vscale = fiber.primitive_state.get("_visual_scale", (1.0, 1.0))
        _sync_display_label(host, native_path, next_props, vscale[1])

    def apply_layout(self, host, node):
        clip = _NATIVE.get_control(
            host, node.fiber.native_path + "/centering_panel/clipper_panel"
        )
        if clip is not None:
            pad_x = 26.0 if self.is_search else 14.0
            clip.SetSize((max(0.0, node.frame_w - pad_x), max(0.0, node.frame_h - 1.0)))
            clip.SetPosition((7.0, 1.0))

    def unmount(self, host, fiber):
        clear_focused_input(fiber.native_path)
        _BaseInputPrimitive.unmount(self, host, fiber)


class _OreReadOnlyInputBase(_BasePanelPrimitive):
    template_path = "/root/ore_readonly_input_tmpl"
    is_search = False

    def children_path(self, native_path, host=None):
        _ = host
        return native_path + "/centering_panel/clipper_panel"

    def fill_children(self, native_path):
        return [
            native_path + "/background",
            native_path + "/centering_panel",
        ]

    def apply_layout(self, host, node):
        clip = _NATIVE.get_control(
            host, node.fiber.native_path + "/centering_panel/clipper_panel"
        )
        if clip is not None:
            pad_x = 26.0 if self.is_search else 14.0
            clip.SetSize((max(0.0, node.frame_w - pad_x), max(0.0, node.frame_h - 1.0)))
            clip.SetPosition((7.0, 1.0))


OreInputPrimitive = type("InputPrimitive", (_OreEditableInputBase,), {
    "template_path": "/root/ore_input_tmpl",
    "is_search": False,
})
OreSearchInputPrimitive = type("InputPrimitive", (_OreEditableInputBase,), {
    "template_path": "/root/ore_search_input_tmpl",
    "is_search": True,
})
OreMultilineInputPrimitive = type("InputPrimitive", (_OreEditableInputBase,), {
    "template_path": "/root/ore_multiline_input_tmpl",
    "is_search": False,
})

OreReadOnlyInputPrimitive = type("PanelPrimitive", (_OreReadOnlyInputBase,), {
    "template_path": "/root/ore_readonly_input_tmpl",
    "is_search": False,
})
OreReadOnlySearchInputPrimitive = type("PanelPrimitive", (_OreReadOnlyInputBase,), {
    "template_path": "/root/ore_readonly_search_input_tmpl",
    "is_search": True,
})
OreReadOnlyMultilineInputPrimitive = type("PanelPrimitive", (_OreReadOnlyInputBase,), {
    "template_path": "/root/ore_readonly_multiline_input_tmpl",
    "is_search": False,
})

NativeOreInput = OreInputPrimitive()
NativeOreSearchInput = OreSearchInputPrimitive()
NativeOreMultilineInput = OreMultilineInputPrimitive()
NativeOreReadOnlyInput = OreReadOnlyInputPrimitive()
NativeOreReadOnlySearchInput = OreReadOnlySearchInputPrimitive()
NativeOreReadOnlyMultilineInput = OreReadOnlyMultilineInputPrimitive()
