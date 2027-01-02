# -*- coding: utf-8 -*-
"""Three-layer decoupled Ore UI Input Primitives (Python 2.7, client-side only).

Implements Section 13 (R4) of `docs/STEP7_HEADLESS_EXECUTION_PLAN.md`:
  - Layer 1 (Input Capture): Offscreen native `ore_native_receiver` (`(-10000, -10000, 1, 1)`,
    `visible: False` while idle so Bedrock `FocusManager` never auto-focuses on open) paired
    with a self-verifying Post-IME guard pool (`U+FDD0..U+FDEF` x64 -> `U+200B` x64 -> space x64
    on PC; single space on Mobile). All text entry, CJK IME commits, Backspace, Enter, and
    native Ctrl+V paste flow strictly through Post-IME `diff_guard_buffer` + `BF_EditFinished`.
  - Layer 2 (Edit State): `OreTextEditor` sharing exact `oreui.tokens.typography` widths &
    wrapping for click-to-caret, double-click word select, PC/Touch drag select, horizontal/
    vertical scroll, undo/redo, `maxLength` rejection, and `OnKeyPressInGame` nav shortcuts
    (`Arrow*`, `Home`, `End`, `Delete`, `Ctrl+A/C/X/Z/Y` ONLY — never Backspace/Enter/Esc/Ctrl+V).
  - Layer 3 (Rendering): Permanently visible movable-type `NativeOreFieldText` (font never
    switches on focus), `1px` `#6cc349` blinking caret, `1px` outset `field_focused` ring, and
    pooled blue selection highlights.
  - Preserves `__class__.__name__ == "InputPrimitive"` on editable primitives and isolates
    read-only/disabled inputs as `PanelPrimitive` with zero `text_edit_box`.
"""

import math
import time

from ..tokens.typography import OreFont, text_value
from ._editor import OreTextEditor, diff_guard_buffer
from ._portal import blur_focused_input, clear_focused_input, register_focused_input
from ._text import OreFieldTextPrimitive, set_field_text_override
from .input_mode import is_touch_mode
from .metrics import get_gui_scale, snap_physical_px
from .pyreact_bridge import get_pyreact, is_runtime_event_ready
from .sound import play_sound

_PR = get_pyreact()
_NATIVE = _PR.native
_BaseInputPrimitive = _PR.primitives.InputPrimitive
_BasePanelPrimitive = _PR.primitives.PanelPrimitive

_UNICODE_TYPE = type(u"")
_STR_BYTES_TYPE = type(b"")
_BYTES_IS_STR = (_STR_BYTES_TYPE is str)

_SEL_RECT_TEMPLATE = "/root/ore_sel_rect_tmpl"
_RECEIVER_BINDING_NAME = "%OreUI.ore_input_receiver"
_INPUT_VERSION = object()

# NetEase Windows 3.11 C++ Backspace UTF-8 slicer rejects U+FDD0..U+FDEF noncharacters
# (wiping the entire buffer to "" on the first VK_BACK), while U+200B pops 1 char cleanly.
_PC_GUARD_CANDIDATES = (
    u"\u200b" * 64,
    u" " * 64,
)
_MOBILE_GUARD = u" "

_NAV_KEY_MAP = {
    "35": "End",
    "36": "Home",
    "37": "ArrowLeft",
    "38": "ArrowUp",
    "39": "ArrowRight",
    "40": "ArrowDown",
    "46": "Delete",
}
_CTRL_KEY_MAP = {
    "65": "a",
    "67": "c",
    "88": "x",
    "89": "y",
    "90": "z",
}
_REPEATABLE_KEYS = frozenset(("ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Delete"))
_KEY_REPEAT_DELAY = 0.32
_KEY_REPEAT_INTERVAL = 0.048
_DBLCLICK_WINDOW = 0.36
_DBLCLICK_DIST = 4.0
# Official Bedrock 1.26.71 Cohtml (`sub_1803D3368` / `sub_180456280`): symmetric 500ms blink.
_CARET_HOLD_S = 0.50
_CARET_BLINK_S = 0.50

_ROLE_DEFAULT_SPRITES = {
    "neutral80": "textures/pyreact_ore/skin/field_default",
    "neutral90": "textures/pyreact_ore/skin/field_recessed_default",
}
_ROLE_FOCUSED_SPRITES = {
    "neutral80": "textures/pyreact_ore/skin/field_focused",
    "neutral90": "textures/pyreact_ore/skin/field_recessed_focused",
}


def _is_pc_platform():
    api = getattr(_NATIVE, "clientApi", None)
    if api is None or (not hasattr(api, "GetPlatform")):
        return True
    return int(api.GetPlatform()) == 0


def _to_utf8_bytes(raw_val):
    """Convert text to UTF-8 `str` bytes on Py2.7 (or `str` on Py3 offline tests)."""
    if raw_val is None:
        return ""
    if isinstance(raw_val, _UNICODE_TYPE):
        return raw_val.encode("utf-8") if _BYTES_IS_STR else raw_val
    if isinstance(raw_val, _STR_BYTES_TYPE):
        return raw_val if _BYTES_IS_STR else raw_val.decode("utf-8", "replace")
    return str(raw_val)


def _get_game_comp(host):
    comp = getattr(host, "_ore_input_game_comp", None)
    if comp is not None:
        return comp
    api = getattr(_NATIVE, "clientApi", None)
    if api is None or (not hasattr(api, "GetEngineCompFactory")) or (not hasattr(api, "GetLevelId")):
        return None
    factory = api.GetEngineCompFactory()
    if factory is None or (not hasattr(factory, "CreateGame")):
        return None
    comp = factory.CreateGame(api.GetLevelId())
    host._ore_input_game_comp = comp
    return comp


def _read_clipboard(host):
    game = _get_game_comp(host)
    if game is None or (not hasattr(game, "GetClipboardContent")):
        return ""
    val = game.GetClipboardContent()
    return _to_utf8_bytes(val) if val is not None else ""


def _write_clipboard(host, utf8_str):
    game = _get_game_comp(host)
    if game is None or (not hasattr(game, "SetClipboardContent")):
        return False
    return bool(game.SetClipboardContent(_to_utf8_bytes(utf8_str)))


def _read_pc_mouse_pos(host):
    comp = getattr(host, "_ore_actor_motion_comp", None)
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
        host._ore_actor_motion_comp = comp
    pos = comp.GetMousePosition()
    if pos is None or len(pos) < 2:
        return None
    return (float(pos[0]), float(pos[1]))


def _resolve_guard_pool(host, edit_box):
    """Verify and cache the screen's Post-IME guard string once per screen."""
    cached = getattr(host, "_ore_input_guard_cache", None)
    if cached is not None:
        return cached
    if not _is_pc_platform():
        host._ore_input_guard_cache = _MOBILE_GUARD
        return _MOBILE_GUARD
    if edit_box is not None and hasattr(edit_box, "SetEditText") and hasattr(edit_box, "GetEditText"):
        for cand in _PC_GUARD_CANDIDATES:
            cand_s = _to_utf8_bytes(cand)
            edit_box.SetEditText(cand_s)
            rt = _to_utf8_bytes(edit_box.GetEditText())
            if rt == cand_s:
                host._ore_input_guard_cache = cand
                return cand
    fallback = _PC_GUARD_CANDIDATES[-1]
    host._ore_input_guard_cache = fallback
    return fallback


def _get_receiver_box(host, rec):
    ctrl = _NATIVE.get_control(host, rec["recv_path"])
    if ctrl is None:
        return None, None
    eb = ctrl.asTextEditBox() if hasattr(ctrl, "asTextEditBox") else None
    return ctrl, eb


def _find_field_text_fiber(fiber):
    if fiber is None:
        return None
    stack = list(getattr(fiber, "child_fibers", ()))
    while stack:
        cf = stack.pop(0)
        if isinstance(getattr(cf, "comp_type", None), OreFieldTextPrimitive):
            return cf
        sub = getattr(cf, "child_fibers", None)
        if sub:
            stack.extend(sub)
    return None


def _resolve_text_top_offset(host, rec):
    _ = host
    field_fiber = _find_field_text_fiber(rec.get("fiber"))
    if field_fiber is not None:
        applied = field_fiber.primitive_state.get("_layout_applied")
        if applied is not None and len(applied) >= 4:
            return float(applied[3])
    if rec.get("multiline"):
        return 5.0
    lh = float(rec.get("line_height", 14.0))
    ch = float(rec.get("clip_h", 23.0))
    return max(0.0, (ch - lh) * 0.5)


def _sync_selection_rects(host, native_path, rec):
    fiber = rec.get("fiber")
    if fiber is None:
        return
    sel_parent = native_path + "/centering_panel/clipper_panel/selection_layer"
    rects = rec["editor"].selection_rects() if rec.get("focused") else []
    pool = fiber.primitive_state.setdefault("ore_sel_pool", [])
    needed = len(rects)
    while len(pool) < needed:
        name = "sel%d" % len(pool)
        _NATIVE.clone(host, _SEL_RECT_TEMPLATE, sel_parent, name)
        pool.append(_NATIVE.get_control(host, sel_parent + "/" + name))
    for idx, ctrl in enumerate(pool):
        if ctrl is None:
            continue
        shown = idx < needed
        ctrl.SetVisible(shown, False)
        if not shown:
            continue
        rx, ry, rw, rh = rects[idx]
        ctrl.SetPosition((rx, ry))
        ctrl.SetSize((rw, rh))


def _apply_input_clip_geometry(host, native_path, rec, pad_left, pad_right):
    """Apply `clipper_panel` / `selection_layer` / `text_layer` padding without scheduling layout."""
    frame_w = rec.get("frame_w")
    frame_h = rec.get("frame_h")
    if frame_w is None or frame_h is None:
        return False
    clip_w = max(1.0, float(frame_w) - float(pad_left) - float(pad_right))
    clip_h = max(1.0, float(frame_h) - 1.0)
    clip = _NATIVE.get_control(host, native_path + "/centering_panel/clipper_panel")
    if clip is not None:
        clip.SetSize((clip_w, clip_h))
        clip.SetPosition((float(pad_left), 1.0))
    sel_layer = _NATIVE.get_control(host, native_path + "/centering_panel/clipper_panel/selection_layer")
    if sel_layer is not None:
        sel_layer.SetSize((clip_w, clip_h))
        sel_layer.SetPosition((0.0, 0.0))
    txt_layer = _NATIVE.get_control(host, native_path + "/centering_panel/clipper_panel/text_layer")
    if txt_layer is not None:
        txt_layer.SetSize((clip_w, clip_h))
    rec["pad_left"] = float(pad_left)
    rec["pad_right"] = float(pad_right)
    rec["clip_w"] = clip_w
    rec["clip_h"] = clip_h
    rec["editor"].configure(
        clipper_w=clip_w,
        clipper_h=clip_h,
        text_top_offset=_resolve_text_top_offset(host, rec),
        gui_scale=get_gui_scale(),
    )
    return True


def _sync_caret(host, native_path, rec):
    caret_ctrl = _NATIVE.get_control(host, native_path + "/centering_panel/clipper_panel/caret")
    if caret_ctrl is None:
        return
    editor = rec["editor"]
    show = bool(rec.get("focused") and (not rec.get("disabled")) and (not editor.has_selection()) and rec.get("blink_lit", True))
    if show:
        scale = max(1.0, float(get_gui_scale()))
        cx, cy, ch = editor.caret_rect()
        caret_w = 1.001 / scale
        px_x = snap_physical_px(cx, scale)
        # Official Cohtml `sub_18034B724` (0x18034bf2d): when caret reaches the right edge
        # (`caret_x >= floor(content_w + scroll_x)`), shift left by 1 physical px so it never clips.
        right_edge_phys = math.floor(float(editor.clipper_w) * scale)
        if right_edge_phys >= 1.0 and (cx * scale) >= (right_edge_phys - 1e-3):
            px_x = max(0.0, (right_edge_phys - 1.0) / scale)
        caret_ctrl.SetPosition((px_x, snap_physical_px(cy, scale)))
        caret_ctrl.SetSize((caret_w, ch))
    if rec.get("_caret_visible") != show:
        rec["_caret_visible"] = show
        caret_ctrl.SetVisible(show, False)


def _sync_input_visuals(host, native_path, rec, force_text=False):
    """Synchronize border, movable-type text layer, scroll offset, selection, and caret."""
    editor = rec["editor"]
    disabled = bool(rec.get("disabled"))
    focused = bool(rec.get("focused")) and (not disabled)
    # Official Bedrock 1.26.71 BaseTextField (`vg`): active mouse/touch editing (`W=true`)
    # keeps `--baseTextFieldFocusedBorderImageSource = baseTextField_default` (NO white ring);
    # the outset white ring (`baseTextField_focused`) is reserved strictly for pre-edit
    # gamepad/Tab selection (`B && !W`, represented by `rec["nav_selected"]`).
    show_nav_ring = bool(rec.get("nav_selected")) and (not focused) and (not disabled)

    def_ctrl = _NATIVE.get_control(host, native_path + "/default")
    foc_ctrl = _NATIVE.get_control(host, native_path + "/focused")
    role = rec.get("role", "neutral80")
    if role not in _ROLE_DEFAULT_SPRITES:
        role = "neutral80"
    if rec.get("_skin_role") != role:
        rec["_skin_role"] = role
        if def_ctrl is not None and hasattr(def_ctrl, "asImage"):
            d_img = def_ctrl.asImage()
            if d_img is not None and hasattr(d_img, "SetSprite"):
                d_img.SetSprite(_ROLE_DEFAULT_SPRITES[role])
        if foc_ctrl is not None and hasattr(foc_ctrl, "asImage"):
            f_img = foc_ctrl.asImage()
            if f_img is not None and hasattr(f_img, "SetSprite"):
                f_img.SetSprite(_ROLE_FOCUSED_SPRITES[role])

    if def_ctrl is not None:
        def_ctrl.SetVisible(not disabled, False)
    if foc_ctrl is not None:
        foc_ctrl.SetVisible(show_nav_ring, False)
    lck_ctrl = _NATIVE.get_control(host, native_path + "/locked")
    if lck_ctrl is not None:
        lck_ctrl.SetVisible(disabled, False)

    top_off = _resolve_text_top_offset(host, rec)
    editor.configure(
        clipper_w=rec.get("clip_w", 120.0),
        clipper_h=rec.get("clip_h", 23.0),
        text_top_offset=top_off,
        gui_scale=get_gui_scale(),
    )

    # Official Bedrock `vg` (`je = (value != "" || W) ? "none" : "flex"`): hide placeholder
    # while actively editing an empty field so only the tall thin `#6cc349` caret blinks.
    is_empty = (editor.value == u"")
    show_placeholder = is_empty and (not focused)
    top_row_y = 0.0
    if rec.get("multiline"):
        if is_empty:
            disp_u = rec.get("placeholder_u", u"") if show_placeholder else u""
            wrap_w = editor.clipper_w
        else:
            disp_u, top_row_y = editor.visible_slice_text()
            wrap_w = None
    else:
        disp_u = (rec.get("placeholder_u", u"") if show_placeholder else u"") if is_empty else editor.value
        wrap_w = editor.clipper_w

    text_layer = _NATIVE.get_control(host, native_path + "/centering_panel/clipper_panel/text_layer")
    if text_layer is not None:
        text_layer.SetPosition((-editor.scroll_x, top_row_y - editor.scroll_y))

    if force_text or focused or rec.get("has_edited"):
        field_fiber = _find_field_text_fiber(rec.get("fiber"))
        if field_fiber is not None:
            col = rec["placeholder_color"] if is_empty else rec["text_color"]
            set_field_text_override(
                host,
                field_fiber,
                {
                    "text": disp_u,
                    "color": col,
                    "ellipsis": (not focused) and (not rec.get("multiline")),
                    "single_line": not rec.get("multiline"),
                    "wrap_width": wrap_w,
                },
            )

    _sync_selection_rects(host, native_path, rec)
    _sync_caret(host, native_path, rec)
    host._commit_native_dirty = True


def _emit_editor_change(host, native_path, rec):
    utf8_val = rec["editor"].value_utf8()
    rec["has_edited"] = True
    if hasattr(host, "_input_values"):
        host._input_values[native_path] = utf8_val
    cb = rec.get("on_change")
    if callable(cb):
        cb(utf8_val)


def _emit_reject(rec):
    play_sound("ui.reject")
    cb = rec.get("on_reject")
    if callable(cb):
        cb()


def _refill_guard_if_needed(host, rec, eb, after_u, now):
    guard = rec.get("guard_str") or _MOBILE_GUARD
    is_mobile = (len(guard) <= 1)
    need_refill = False
    if is_mobile:
        if after_u == u"":
            need_refill = True
        elif len(after_u) > 512 and (now - float(rec.get("last_edit_time", now))) >= 0.5:
            need_refill = True
    else:
        if len(after_u) < 8:
            need_refill = True
        elif len(after_u) > 1024 and (now - float(rec.get("last_edit_time", now))) >= 0.5:
            need_refill = True
    if not need_refill:
        return
    eb.SetEditText(_to_utf8_bytes(guard))
    rec["guard_buf"] = guard


def _poll_receiver_buffer(host, native_path, rec, now, from_blur=False):
    """Read offscreen receiver text, diff against guard buffer, and apply Post-IME edits."""
    if not rec.get("focused"):
        return False
    _ctrl, eb = _get_receiver_box(host, rec)
    if eb is None or (not hasattr(eb, "GetEditText")):
        return False
    raw = eb.GetEditText()
    if raw is None:
        return False
    after_u = text_value(raw)
    before_u = rec.get("guard_buf", u"")
    if after_u == before_u:
        _refill_guard_if_needed(host, rec, eb, after_u, now)
        return False

    rec["guard_buf"] = after_u
    rec["last_edit_time"] = now
    guard_str = rec.get("guard_str") or u""
    # Real NetEase Windows 3.11 C++ TextEditComponent trims all leading `\u200b`/whitespace
    # characters on VK_RETURN right before BF_EditFinished (e.g. `64*'\u200b' + 'Z'` -> `'Z'`
    # or `64*'\u200b'` -> `''`). Strip the leading guard prefix from `before_u` before diffing
    # so C++ trim never masquerades as 64 Backspaces, while preserving any real trailing delta.
    if len(guard_str) >= 8 and before_u.startswith(guard_str[0] * 8) and (not after_u.startswith(guard_str[0])):
        gch = guard_str[0]
        g_end = 0
        n_b = len(before_u)
        while g_end < n_b and before_u[g_end] == gch:
            g_end += 1
        trimmed_before = before_u[g_end:]
        if after_u == u"" and trimmed_before == u"":
            if (not from_blur) and rec["editor"].has_selection():
                deleted, inserted = 1, u""
            else:
                deleted, inserted = 0, u""
        else:
            deleted, inserted = diff_guard_buffer(trimmed_before, after_u)
    else:
        deleted, inserted = diff_guard_buffer(before_u, after_u)
    changed = False
    rejected = False
    if deleted > 0 or inserted:
        changed, rejected = rec["editor"].apply_post_ime_diff(deleted, inserted)
        rec["blink_reset_time"] = now
        rec["blink_lit"] = True
        if rejected:
            _emit_reject(rec)
        if changed:
            _emit_editor_change(host, native_path, rec)
        _sync_input_visuals(host, native_path, rec, force_text=True)

    _refill_guard_if_needed(host, rec, eb, after_u, now)
    return changed


def _is_pointer_inside_sensor(host, native_path):
    """Return True when the PC mouse cursor currently lies inside `ore_input_sensor`'s global rect."""
    if is_touch_mode():
        return False
    mpos = _read_pc_mouse_pos(host)
    if mpos is None:
        return False
    sensor = _NATIVE.get_control(host, native_path + "/ore_input_sensor")
    if sensor is None or (not hasattr(sensor, "GetGlobalPosition")) or (not hasattr(sensor, "GetSize")):
        return False
    gp = sensor.GetGlobalPosition()
    gs = sensor.GetSize()
    if (not gp) or (not gs):
        return False
    mx, my = float(mpos[0]), float(mpos[1])
    gx, gy = float(gp[0]), float(gp[1])
    gw, gh = float(gs[0]), float(gs[1])
    return (gx <= mx <= (gx + gw)) and (gy <= my <= (gy + gh))


def _uses_delayed_select_control(host):
    """Return True on real NetEase ModSDK where `ScreenNode.SetSelectControl` uses `AddTimer(0.05)`."""
    if getattr(host, "_bridge", None) is not None:
        return False
    fn = getattr(host, "SetSelectControl", None)
    if fn is None:
        return False
    func = getattr(fn, "__func__", fn)
    mod_name = getattr(func, "__module__", None) or ""
    return mod_name.startswith("client.") or mod_name.startswith("mod.")


def _reselect_receiver(host, rec, now=None):
    """Select the offscreen receiver and seed guard AFTER selection settles so C++ caret lands at 64."""
    recv_ctrl, eb = _get_receiver_box(host, rec)
    if recv_ctrl is not None:
        recv_ctrl.SetVisible(True, False)
    guard = rec.get("guard_str") or _resolve_guard_pool(host, eb)
    rec["guard_str"] = guard
    # NetEase ModSDK `mod/client/ui/screenNode.py:SetSelectControl` defers the actual C++
    # focus call via `gameComp.AddTimer(0.05, delayCall)` (finishes at ~50..100ms and resets
    # native mCaretPosition=0). Clearing to "" now and seeding `guard` at `now + 0.12s` on
    # NetEase (or next frame on synchronous Rust/mock hosts) guarantees mCaretPosition == 64!
    rec["guard_buf"] = u""
    if eb is not None and hasattr(eb, "SetEditText"):
        eb.SetEditText("")
    if hasattr(host, "SetSelectControl"):
        host.SetSelectControl(rec["recv_path"], True)
    slot = rec.get("frame_slot")
    if slot is not None and slot.get("active"):
        t = time.time() if now is None else float(now)
        rec["seed_guard_at"] = (t + 0.12) if _uses_delayed_select_control(host) else 0.0
    else:
        rec["guard_buf"] = guard
        if eb is not None and hasattr(eb, "SetEditText"):
            eb.SetEditText(_to_utf8_bytes(guard))


def _seed_receiver_guard(host, native_path, rec, now):
    """Seed the 64-char guard pool 1 frame after SetSelectControl(True), preserving any early chars."""
    _ctrl, eb = _get_receiver_box(host, rec)
    if eb is None or (not hasattr(eb, "SetEditText")):
        return
    guard = rec.get("guard_str") or _resolve_guard_pool(host, eb)
    rec["guard_str"] = guard
    if hasattr(eb, "GetEditText"):
        early = text_value(eb.GetEditText() or "")
        if early and early != guard:
            changed, rejected = rec["editor"].apply_post_ime_diff(0, early)
            rec["blink_reset_time"] = now
            rec["blink_lit"] = True
            if rejected:
                _emit_reject(rec)
            if changed:
                _emit_editor_change(host, native_path, rec)
            _sync_input_visuals(host, native_path, rec, force_text=True)
    rec["guard_buf"] = guard
    eb.SetEditText(_to_utf8_bytes(guard))


def _stop_input_frame_loop(host, rec):
    slot = rec.pop("frame_slot", None)
    if slot is not None:
        slot["active"] = False
        if hasattr(host, "pyreact_unregister_animation_frame"):
            host.pyreact_unregister_animation_frame(slot)


def _blur_input_rec(host, native_path, rec, trigger_submit=False, unmounting=False):
    """Flush pending IME diff, deselect & hide receiver, reset scroll, and notify callbacks."""
    if not rec.get("focused"):
        return
    now = time.time()
    # During screen replacement the host may already have cleared the native
    # receiver. Its empty buffer is not a new edit to the caller's data.
    if not unmounting:
        _poll_receiver_buffer(host, native_path, rec, now, from_blur=True)

    rec["focused"] = False
    rec["pointer_active"] = False
    rec["drag_selecting"] = False
    rec["reselect_pending"] = False
    rec["reselect_next_frame"] = False
    rec["seed_guard_at"] = None
    rec["pending_blur_submit"] = None
    rec["ptr_up_frame"] = -1
    rec["repeat_key"] = None
    _stop_input_frame_loop(host, rec)
    clear_focused_input(native_path)
    if getattr(host, "_ore_focused_input_path", None) == native_path:
        host._ore_focused_input_path = None
    keys_down = getattr(host, "_ore_input_keys_down", None)
    if keys_down is not None:
        keys_down.clear()

    recv_ctrl, eb = _get_receiver_box(host, rec)
    if hasattr(host, "SetSelectControl"):
        host.SetSelectControl(rec["recv_path"], False)
    if eb is not None and hasattr(eb, "SetEditText"):
        eb.SetEditText("")
    if recv_ctrl is not None:
        recv_ctrl.SetVisible(False, False)
    rec["guard_buf"] = u""

    if not rec.get("multiline"):
        rec["editor"].scroll_x = 0.0
    if not unmounting:
        _sync_input_visuals(host, native_path, rec, force_text=True)

    utf8_val = rec["editor"].value_utf8()
    if trigger_submit and (not rec.get("multiline")):
        on_submit = rec.get("on_submit")
        if callable(on_submit):
            on_submit(utf8_val)
    on_blur = rec.get("on_blur")
    if callable(on_blur):
        on_blur(utf8_val)


def _dispatch_nav_key_on_rec(host, native_path, rec, key_name, shift, ctrl, now):
    _poll_receiver_buffer(host, native_path, rec, now)
    if not rec.get("focused"):
        return
    handled, text_changed, rejected = rec["editor"].handle_nav_key(
        key_name,
        shift=shift,
        ctrl=ctrl,
        clipboard_get=lambda: _read_clipboard(host),
        clipboard_set=lambda val: _write_clipboard(host, val),
    )
    if not handled:
        return
    rec["blink_reset_time"] = now
    rec["blink_lit"] = True
    if rejected:
        _emit_reject(rec)
    if text_changed:
        _emit_editor_change(host, native_path, rec)
    _sync_input_visuals(host, native_path, rec, force_text=text_changed)


def _update_drag_selection(host, native_path, rec, px, py, now):
    clip = _NATIVE.get_control(host, native_path + "/centering_panel/clipper_panel")
    if clip is None or (not hasattr(clip, "GetGlobalPosition")):
        return
    pos = clip.GetGlobalPosition()
    if not pos:
        return
    lx = float(px) - float(pos[0])
    ly = float(py) - float(pos[1])
    idx = rec["editor"].point_to_index(lx, ly)
    if idx == rec["editor"].caret:
        return
    rec["editor"].move(idx, extend=True)
    rec["blink_reset_time"] = now
    rec["blink_lit"] = True
    _sync_input_visuals(host, native_path, rec)


def _start_input_frame_loop(host, native_path, rec):
    _stop_input_frame_loop(host, rec)
    fiber = rec.get("fiber")
    if fiber is None or (not hasattr(host, "pyreact_register_animation_frame")):
        return

    def _on_frame(now):
        if (not fiber._mounted) or (not rec.get("focused")):
            _stop_input_frame_loop(host, rec)
            return
        t = float(now)
        frame_seq = int(getattr(host, "_ore_input_frame_seq", 0)) + 1
        host._ore_input_frame_seq = frame_seq

        pending_blur = rec.get("pending_blur_submit")
        if (pending_blur is not None) and (not rec.get("pointer_active")):
            rec["pending_blur_submit"] = None
            _blur_input_rec(host, native_path, rec, trigger_submit=bool(pending_blur))
            return

        seed_at = rec.get("seed_guard_at")
        if (not rec.get("pointer_active")) and (seed_at is not None) and (t >= float(seed_at)):
            rec["seed_guard_at"] = None
            _seed_receiver_guard(host, native_path, rec, t)
        elif (not rec.get("pointer_active")) and rec.pop("reselect_next_frame", False):
            _reselect_receiver(host, rec, t)

        if rec.get("pointer_active") and rec.get("drag_selecting") and (not is_touch_mode()):
            mpos = _read_pc_mouse_pos(host)
            if mpos is not None:
                _update_drag_selection(host, native_path, rec, mpos[0], mpos[1], t)
        if (not rec.get("reselect_next_frame")) and (rec.get("seed_guard_at") is None):
            _poll_receiver_buffer(host, native_path, rec, t)
        if not rec.get("focused"):
            return

        rep = rec.get("repeat_key")
        if rep is not None and t >= float(rec.get("repeat_next_time", t + 1.0)):
            rec["repeat_next_time"] = t + _KEY_REPEAT_INTERVAL
            keys_down = getattr(host, "_ore_input_keys_down", set())
            _dispatch_nav_key_on_rec(
                host, native_path, rec, rep, ("16" in keys_down), ("17" in keys_down), t
            )
        editor = rec["editor"]
        if editor.has_selection():
            want_lit = False
        else:
            elapsed = max(0.0, t - float(rec.get("blink_reset_time", t)))
            if elapsed < _CARET_HOLD_S:
                want_lit = True
            else:
                want_lit = (int((elapsed - _CARET_HOLD_S) / _CARET_BLINK_S) % 2) == 1
        if rec.get("blink_lit") != want_lit:
            rec["blink_lit"] = want_lit
            _sync_caret(host, native_path, rec)
            host._commit_native_dirty = True

    _on_frame._ore_is_busy = lambda: bool(rec.get("focused"))
    _on_frame._ore_allow_prewarm = True
    slot = {"type": "animation_frame", "fiber": fiber, "active": True, "callback": _on_frame}
    rec["frame_slot"] = slot
    host.pyreact_register_animation_frame(slot)


def _focus_input_rec(host, native_path, rec, now):
    if rec.get("focused"):
        return
    rec["focused"] = True
    host._ore_focused_input_path = native_path
    register_focused_input(native_path, lambda: _blur_input_rec(host, native_path, rec, trigger_submit=False))

    recv_ctrl, eb = _get_receiver_box(host, rec)
    if recv_ctrl is not None:
        recv_ctrl.SetVisible(True, False)
    guard = _resolve_guard_pool(host, eb)
    rec["guard_str"] = guard
    rec["last_edit_time"] = now
    # Defer native SetSelectControl(True) + guard seed until pointer release settles on the next
    # frame so ScrollView WM_LBUTTONUP never fires a spurious BF_EditFinished and C++ places the
    # native caret at len(guard) == 64 (enabling immediate Backspace on pre-existing text).
    if rec.get("pointer_active"):
        if eb is not None and hasattr(eb, "SetEditText"):
            eb.SetEditText("")
        rec["guard_buf"] = u""
        rec["reselect_next_frame"] = True
        rec["seed_guard_at"] = None
        _start_input_frame_loop(host, native_path, rec)
    else:
        _start_input_frame_loop(host, native_path, rec)
        _reselect_receiver(host, rec, now)

    on_focus = rec.get("on_focus")
    if callable(on_focus):
        on_focus()


def _resolve_input_sensor(host, args):
    btn_path = args.get("ButtonPath") if isinstance(args, dict) else None
    if not btn_path:
        return None, None
    input_path = getattr(host, "_ore_input_sensors", {}).get(btn_path)
    if not input_path:
        return None, None
    rec = getattr(host, "_ore_input_records", {}).get(input_path)
    return input_path, rec


def _ore_input_touch_down(screen, args):
    path, rec = _resolve_input_sensor(screen, args)
    if rec is None or rec.get("disabled"):
        return
    now = time.time()
    was_focused = bool(rec.get("focused"))
    blur_focused_input(except_path=path)
    keys_down = getattr(screen, "_ore_input_keys_down", None)
    if (not was_focused) and keys_down is not None:
        keys_down.clear()
    if was_focused:
        _poll_receiver_buffer(screen, path, rec, now)

    editor = rec["editor"]
    top_off = _resolve_text_top_offset(screen, rec)
    editor.configure(
        clipper_w=rec.get("clip_w", 120.0),
        clipper_h=rec.get("clip_h", 23.0),
        text_top_offset=top_off,
        gui_scale=get_gui_scale(),
    )

    clip = _NATIVE.get_control(screen, path + "/centering_panel/clipper_panel")
    cx, cy = (0.0, 0.0)
    if clip is not None and hasattr(clip, "GetGlobalPosition"):
        pos = clip.GetGlobalPosition()
        if pos:
            cx, cy = float(pos[0]), float(pos[1])
    tx = float(args.get("TouchPosX", cx)) if isinstance(args, dict) else cx
    ty = float(args.get("TouchPosY", cy)) if isinstance(args, dict) else cy
    idx = editor.point_to_index(tx - cx, ty - cy)

    is_dbl = (
        (now - float(rec.get("last_click_time", 0.0))) <= _DBLCLICK_WINDOW
        and abs(tx - float(rec.get("last_click_x", -999.0))) <= _DBLCLICK_DIST
        and abs(ty - float(rec.get("last_click_y", -999.0))) <= _DBLCLICK_DIST
    )
    rec["last_click_x"] = tx
    rec["last_click_y"] = ty
    if is_dbl:
        rec["last_click_time"] = 0.0
        editor.select_word_at(idx)
        rec["drag_selecting"] = False
    else:
        rec["last_click_time"] = now
        shift = bool(keys_down is not None and ("16" in keys_down))
        editor.move(idx, extend=shift)
        rec["drag_selecting"] = True

    had_pending_blur = (rec.get("pending_blur_submit") is not None)
    rec["pending_blur_submit"] = None
    rec["pointer_active"] = True
    rec["reselect_pending"] = True
    rec["reselect_next_frame"] = bool(had_pending_blur)
    rec["seed_guard_at"] = None
    rec["ptr_up_frame"] = -1
    rec["blink_reset_time"] = now
    rec["blink_lit"] = True
    _focus_input_rec(screen, path, rec, now)
    _sync_input_visuals(screen, path, rec, force_text=True)


def _ore_input_touch_move(screen, args):
    path, rec = _resolve_input_sensor(screen, args)
    if rec is None or (not rec.get("pointer_active")) or (not rec.get("drag_selecting")):
        return
    if not isinstance(args, dict) or ("TouchPosX" not in args):
        return
    _update_drag_selection(screen, path, rec, float(args["TouchPosX"]), float(args.get("TouchPosY", 0.0)), time.time())


def _finish_input_pointer(screen, args):
    path, rec = _resolve_input_sensor(screen, args)
    if rec is None:
        return
    rec["pointer_active"] = False
    rec["drag_selecting"] = False
    rec["ptr_up_frame"] = int(getattr(screen, "_ore_input_frame_seq", 0))
    need_reselect = rec.pop("reselect_pending", False)
    saw_fin = rec.pop("_saw_edit_finished_during_ptr", False)
    # On real NetEase 3.11 inside ScrollView, releasing WM_LBUTTONUP on ore_input_sensor
    # can fire BF_EditFinished on the exact same C++ event pass right after TouchUp!
    # Defer any re-select to the next animation frame once WM_LBUTTONUP has finished.
    if rec.get("focused") and need_reselect and saw_fin:
        rec["reselect_next_frame"] = True


def _ore_input_touch_up(screen, args):
    _finish_input_pointer(screen, args)


def _ore_input_touch_cancel(screen, args):
    _finish_input_pointer(screen, args)


def _ore_input_on_edit_changed(host, args=None):
    path = getattr(host, "_ore_focused_input_path", None)
    if not path:
        return
    rec = getattr(host, "_ore_input_records", {}).get(path)
    if rec is None or (not rec.get("focused")):
        return
    if rec.get("reselect_next_frame") or (rec.get("seed_guard_at") is not None):
        return
    # NetEase Windows 3.11 streams mid-buffer rewrites as an intra-frame burst
    # ('\b'... + rewritten tail) with `TextCharEventResult`; defer to `_on_frame`
    # when the animation frame loop is active so the burst coalesces into 1 diff.
    slot = rec.get("frame_slot")
    if isinstance(args, dict) and ("TextCharEventResult" in args) and slot is not None and slot.get("active"):
        return
    _poll_receiver_buffer(host, path, rec, time.time())


def _ore_input_on_edit_finished(host, args=None):
    path = getattr(host, "_ore_focused_input_path", None)
    if not path:
        return
    rec = getattr(host, "_ore_input_records", {}).get(path)
    if rec is None or (not rec.get("focused")):
        return
    if rec.get("reselect_next_frame") or (rec.get("seed_guard_at") is not None):
        return
    if isinstance(args, dict):
        cpath = args.get("controlPath")
        if cpath and str(cpath) != rec["recv_path"]:
            return
    if rec.get("pointer_active"):
        rec["_saw_edit_finished_during_ptr"] = True
        return
    keys_down = getattr(host, "_ore_input_keys_down", ())
    enter_or_esc = ("13" in keys_down) or ("27" in keys_down)
    same_ptr_up = (
        rec.get("ptr_up_frame") is not None
        and int(rec.get("ptr_up_frame", -1)) == int(getattr(host, "_ore_input_frame_seq", 0))
    )
    if same_ptr_up and (not enter_or_esc):
        rec["reselect_next_frame"] = True
        return
    is_submit = False
    if not rec.get("multiline"):
        if isinstance(args, dict):
            is_submit = bool(args.get("Finish")) or (str(args.get("Mode", "")) == "Finished")
        else:
            is_submit = True
    # On real NetEase 3.11, a 2nd click inside the already-focused input box delivers
    # WM_LBUTTONDOWN to offscreen `ore_native_receiver` 10us BEFORE `ore_input_sensor`'s
    # TouchDown. Latch a 1-frame pending blur while the cursor is inside our sensor (or in
    # touch mode): a 2nd click cancels the latch 10us later with zero spurious blur/submit,
    # whereas Enter/Escape pressed while hovering over the input still blurs on the next tick.
    slot = rec.get("frame_slot")
    if (not enter_or_esc) and slot is not None and slot.get("active") and (
        _is_pointer_inside_sensor(host, path) or is_touch_mode()
    ):
        rec["pending_blur_submit"] = is_submit
        return
    _blur_input_rec(host, path, rec, trigger_submit=is_submit)


class _ScreenKeyListener(object):
    """Single screen-level `OnKeyPressInGame` dispatcher forwarding nav/edit keys only."""

    def __init__(self, host):
        self._host = host

    def dispatch(self, args):
        if not isinstance(args, dict):
            return
        host = self._host
        code = str(args.get("key"))
        is_down = (str(args.get("isDown")) == "1")
        keys_down = host._ore_input_keys_down

        if is_down:
            keys_down.add(code)
        else:
            keys_down.discard(code)

        path = getattr(host, "_ore_focused_input_path", None)
        if not path:
            return
        rec = host._ore_input_records.get(path)
        if rec is None or (not rec.get("focused")):
            return

        if not is_down:
            if rec.get("repeat_code") == code:
                rec["repeat_key"] = None
                rec["repeat_code"] = None
            return

        if code in ("16", "17", "18"):
            return
        rec["repeat_key"] = None
        rec["repeat_code"] = None

        ctrl = ("17" in keys_down) and ("18" not in keys_down)
        shift = ("16" in keys_down)
        key_name = _CTRL_KEY_MAP.get(code) if ctrl else None
        if key_name is None:
            key_name = _NAV_KEY_MAP.get(code)
        if key_name is None:
            return

        now = time.time()
        if key_name in _REPEATABLE_KEYS:
            rec["repeat_key"] = key_name
            rec["repeat_code"] = code
            rec["repeat_next_time"] = now + _KEY_REPEAT_DELAY
        _dispatch_nav_key_on_rec(host, path, rec, key_name, shift, ctrl, now)


def _register_view_binder(host, suffix, flag_bit, handler_fn):
    screen_name = getattr(host, "screen_name", None)
    if (not screen_name) or (not hasattr(host, "_process_default")):
        return None
    method_name = "__ore_input_%s_%s" % (suffix, str(id(host)))

    def _bound_cb(_screen, args=None):
        handler_fn(host, args)

    _bound_cb.__name__ = method_name
    _bound_cb.binding_flags = flag_bit
    _bound_cb.binding_name = _RECEIVER_BINDING_NAME
    setattr(host.__class__, method_name, _bound_cb)
    bound = getattr(host, method_name)
    host._process_default(bound, screen_name)
    return method_name


def _ensure_host_input_hooks(host):
    cls = host.__class__
    if not hasattr(host, "_ore_input_records"):
        host._ore_input_records = {}
    if not hasattr(host, "_ore_input_sensors"):
        host._ore_input_sensors = {}
    if not hasattr(host, "_ore_input_keys_down"):
        host._ore_input_keys_down = set()
    if not hasattr(host, "_ore_focused_input_path"):
        host._ore_focused_input_path = None
    if not hasattr(host, "_ore_input_frame_seq"):
        host._ore_input_frame_seq = 0

    if getattr(cls, "_ore_input_version", None) is not _INPUT_VERSION:
        cls._ore_input_touch_down = _ore_input_touch_down
        cls._ore_input_touch_move = _ore_input_touch_move
        cls._ore_input_touch_up = _ore_input_touch_up
        cls._ore_input_touch_cancel = _ore_input_touch_cancel
        cls._ore_input_version = _INPUT_VERSION

    if getattr(host, "_ore_input_key_unsub", None) is None:
        if is_runtime_event_ready() and hasattr(host, "pyreact_listen_engine_event"):
            listener = _ScreenKeyListener(host)
            host._ore_input_key_unsub = host.pyreact_listen_engine_event("OnKeyPressInGame", listener, 0)

    if not getattr(host, "_ore_input_vb_methods", None):
        vb = getattr(_NATIVE, "ViewBinder", None)
        if vb is not None and hasattr(vb, "BF_EditChanged") and hasattr(vb, "BF_EditFinished"):
            m_chg = _register_view_binder(host, "chg", vb.BF_EditChanged, _ore_input_on_edit_changed)
            m_fin = _register_view_binder(host, "fin", vb.BF_EditFinished, _ore_input_on_edit_finished)
            host._ore_input_vb_methods = [m for m in (m_chg, m_fin) if m]


def _teardown_host_input_hooks_if_empty(host):
    recs = getattr(host, "_ore_input_records", None)
    if recs:
        return
    unsub = getattr(host, "_ore_input_key_unsub", None)
    if callable(unsub):
        host._ore_input_key_unsub = None
        unsub()
    vb_methods = getattr(host, "_ore_input_vb_methods", None)
    if vb_methods:
        host._ore_input_vb_methods = []
        screen_name = getattr(host, "screen_name", None)
        cls = host.__class__
        for mname in vb_methods:
            if screen_name and hasattr(host, "_process_default_unregister") and hasattr(host, mname):
                host._process_default_unregister(getattr(host, mname), screen_name)
            if mname in cls.__dict__:
                delattr(cls, mname)


def _bind_input_sensor(host, fiber, disabled):
    sensor_path = fiber.native_path + "/ore_input_sensor"
    ctrl = _NATIVE.get_control(host, sensor_path)
    btn = ctrl.asButton() if ctrl is not None else None
    if btn is None:
        return
    host._ore_input_sensors[sensor_path] = fiber.native_path
    if not fiber.primitive_state.get("_ore_input_sensor_bound"):
        btn.AddTouchEventParams({"isSwallow": True})
        if hasattr(btn, "SetButtonTouchDownCallback"):
            btn.SetButtonTouchDownCallback(host._ore_input_touch_down)
        if hasattr(btn, "SetButtonTouchMoveCallback"):
            btn.SetButtonTouchMoveCallback(host._ore_input_touch_move)
        if hasattr(btn, "SetButtonTouchUpCallback"):
            btn.SetButtonTouchUpCallback(host._ore_input_touch_up)
        if hasattr(btn, "SetButtonTouchCancelCallback"):
            btn.SetButtonTouchCancelCallback(host._ore_input_touch_cancel)
        fiber.primitive_state["_ore_input_sensor_bound"] = True
    btn.SetTouchEnable(not disabled)


class _OreEditableInputBase(_BaseInputPrimitive):
    template_path = "/root/ore_input_tmpl"
    is_search = False
    is_multiline = False

    def props_affect_layout(self, prev_props, next_props, style):
        return False

    def children_path(self, native_path, host=None):
        layer_path = native_path + "/centering_panel/clipper_panel/text_layer"
        if host is not None and _NATIVE.get_control(host, layer_path) is None:
            return native_path + "/centering_panel/clipper_panel"
        return layer_path

    def fill_children(self, native_path):
        return [
            native_path + "/default",
            native_path + "/locked",
            native_path + "/centering_panel",
            native_path + "/ore_input_sensor",
        ]

    def apply_props(self, host, fiber, control, prev_props, next_props):
        _ = control
        _ensure_host_input_hooks(host)
        native_path = fiber.native_path
        disabled = bool(next_props.get("disabled", False))
        font_sz = float(next_props.get("fontSize", 8.0))
        line_h = float(next_props.get("lineHeight", 8.0 if self.is_multiline else 14.0))
        letter_sp = float(next_props.get("letterSpacing", 0.0))
        font_fam = next_props.get("fontFamily", OreFont.pixel)
        max_len = next_props.get("maxLength")
        role = next_props.get("role", "neutral80") or "neutral80"
        pad_left = float(next_props.get("padLeft", 7.0))
        pad_right = float(next_props.get("padRight", 19.0 if self.is_search else 7.0))
        placeholder_u = text_value(next_props.get("placeholder", u""))
        text_color = next_props.get("textColor") or _PR.Color(1.0, 1.0, 1.0, 1.0)
        ph_color = next_props.get("placeholderColor") or _PR.Color(177.0 / 255.0, 178.0 / 255.0, 181.0 / 255.0, 1.0)

        rec = host._ore_input_records.get(native_path)
        if rec is None:
            init_val = next_props.get("value")
            editor = OreTextEditor(
                value=u"" if init_val is None else init_val,
                multiline=self.is_multiline,
                max_length=max_len,
                font_size=font_sz,
                line_height=line_h,
                letter_spacing=letter_sp,
                font_family=font_fam,
                gui_scale=get_gui_scale(),
            )
            rec = {
                "fiber": fiber,
                "editor": editor,
                "recv_path": native_path + "/ore_native_receiver",
                "multiline": self.is_multiline,
                "focused": False,
                "disabled": disabled,
                "role": role,
                "_skin_role": "neutral80",
                "pointer_active": False,
                "drag_selecting": False,
                "reselect_pending": False,
                "has_edited": False,
                "blink_lit": True,
                "blink_reset_time": 0.0,
                "last_click_time": 0.0,
                "last_click_x": -999.0,
                "last_click_y": -999.0,
                "guard_buf": u"",
                "guard_str": _MOBILE_GUARD,
                "pad_left": pad_left,
                "pad_right": pad_right,
                "clip_w": 120.0,
                "clip_h": 23.0,
                "line_height": line_h,
            }
            host._ore_input_records[native_path] = rec
            recv_ctrl = _NATIVE.get_control(host, rec["recv_path"])
            if recv_ctrl is not None:
                recv_ctrl.SetVisible(False, False)

        rec["fiber"] = fiber
        rec["disabled"] = disabled
        role_changed = (rec.get("role") != role)
        rec["role"] = role
        rec["line_height"] = line_h
        rec["placeholder_u"] = placeholder_u
        rec["text_color"] = text_color
        rec["placeholder_color"] = ph_color
        rec["on_change"] = next_props.get("onChange")
        rec["on_focus"] = next_props.get("onFocus")
        rec["on_blur"] = next_props.get("onBlur")
        rec["on_submit"] = next_props.get("onSubmit")
        rec["on_reject"] = next_props.get("onReject")
        rec["editor"].configure(
            font_size=font_sz,
            line_height=line_h,
            letter_spacing=letter_sp,
            font_family=font_fam,
            gui_scale=get_gui_scale(),
            max_length=max_len,
            update_max_length=True,
        )

        if disabled and rec.get("focused"):
            _blur_input_rec(host, native_path, rec, trigger_submit=False)

        pad_changed = (
            abs(float(rec.get("pad_left", pad_left)) - pad_left) > 1e-4
            or abs(float(rec.get("pad_right", pad_right)) - pad_right) > 1e-4
        )
        if pad_changed:
            _apply_input_clip_geometry(host, native_path, rec, pad_left, pad_right)

        val_prop = next_props.get("value")
        val_changed = False
        if val_prop is not None:
            val_changed = rec["editor"].set_value(val_prop, reset_history=True)
        if hasattr(host, "_input_values"):
            host._input_values[native_path] = rec["editor"].value_utf8()

        _bind_input_sensor(host, fiber, disabled)
        if prev_props is None or val_changed or pad_changed or role_changed or rec.get("focused") or disabled:
            _sync_input_visuals(host, native_path, rec, force_text=(val_changed or pad_changed))

    def apply_layout(self, host, node):
        native_path = node.fiber.native_path
        props = node.fiber.props or {}
        pad_left = float(props.get("padLeft", 7.0))
        pad_right = float(props.get("padRight", 19.0 if self.is_search else 7.0))

        foc_ctrl = _NATIVE.get_control(host, native_path + "/focused")
        if foc_ctrl is not None:
            foc_ctrl.SetPosition((-1.0, -1.0))
            foc_ctrl.SetSize((float(node.frame_w) + 2.0, float(node.frame_h) + 2.0))

        rec = getattr(host, "_ore_input_records", {}).get(native_path)
        if rec is not None:
            rec["frame_w"] = float(node.frame_w)
            rec["frame_h"] = float(node.frame_h)
            _apply_input_clip_geometry(host, native_path, rec, pad_left, pad_right)
            txt_layer = _NATIVE.get_control(host, native_path + "/centering_panel/clipper_panel/text_layer")
            if rec.get("focused") or rec.get("has_edited"):
                _sync_input_visuals(host, native_path, rec)
            elif txt_layer is not None:
                txt_layer.SetPosition((0.0, 0.0))
        else:
            clip_w = max(1.0, float(node.frame_w) - pad_left - pad_right)
            clip_h = max(1.0, float(node.frame_h) - 1.0)
            clip = _NATIVE.get_control(host, native_path + "/centering_panel/clipper_panel")
            if clip is not None:
                clip.SetSize((clip_w, clip_h))
                clip.SetPosition((pad_left, 1.0))

    def unmount(self, host, fiber):
        native_path = fiber.native_path
        recs = getattr(host, "_ore_input_records", None)
        rec = recs.pop(native_path, None) if recs is not None else None
        if rec is not None:
            if rec.get("focused"):
                _blur_input_rec(host, native_path, rec, unmounting=True)
            else:
                _stop_input_frame_loop(host, rec)
        clear_focused_input(native_path)
        sensors = getattr(host, "_ore_input_sensors", None)
        if sensors is not None:
            sensors.pop(native_path + "/ore_input_sensor", None)
        if hasattr(host, "_input_values"):
            host._input_values.pop(native_path, None)
        _teardown_host_input_hooks_if_empty(host)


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
            pad_left = float((node.fiber.props or {}).get("padLeft", 7.0))
            pad_right = float((node.fiber.props or {}).get("padRight", 19.0 if self.is_search else 7.0))
            clip.SetSize((max(0.0, node.frame_w - pad_left - pad_right), max(0.0, node.frame_h - 1.0)))
            clip.SetPosition((pad_left, 1.0))


OreInputPrimitive = type("InputPrimitive", (_OreEditableInputBase,), {
    "template_path": "/root/ore_input_tmpl",
    "is_search": False,
    "is_multiline": False,
})
OreSearchInputPrimitive = type("InputPrimitive", (_OreEditableInputBase,), {
    "template_path": "/root/ore_search_input_tmpl",
    "is_search": True,
    "is_multiline": False,
})
OreMultilineInputPrimitive = type("InputPrimitive", (_OreEditableInputBase,), {
    "template_path": "/root/ore_multiline_input_tmpl",
    "is_search": False,
    "is_multiline": True,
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
