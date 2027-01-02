# -*- coding: utf-8 -*-
"""Py2.7 & Py3 unit tests for OreTextEditor, guard-buffer diff, _portal blur, _input hooks, and OreUI.json R2/R3/R4."""

import json
import os
import sys
import types

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

_GITHUB_DIR = os.path.dirname(REPO_ROOT)
_PYREACT_ROOT = os.path.join(_GITHUB_DIR, "PyreactMC")
if os.path.isdir(_PYREACT_ROOT) and _PYREACT_ROOT not in sys.path:
    sys.path.insert(0, _PYREACT_ROOT)


def _ensure_modsdk_stub():
    if "mod.client.extraClientApi" in sys.modules:
        return
    if sys.version_info[0] >= 3:
        from tests.pyreact_harness import install_mock_modsdk
        install_mock_modsdk()
        return
    # Minimal Python 2.7 stub for unit-testing oreui.core modules without engine DLL
    mod_pkg = types.ModuleType("mod")
    client_pkg = types.ModuleType("mod.client")
    api_mod = types.ModuleType("mod.client.extraClientApi")

    class _StubScreenNode(object):
        def __init__(self, namespace, name, param=None):
            self.namespace = namespace
            self.name = name
            self.screen_name = name

    class _StubViewBinder(object):
        BF_EditChanged = 1
        BF_EditFinished = 2
        BF_SliderChanged = 4
        BF_SliderFinished = 8

    class _StubViewRequest(object):
        Refresh = 1

    class _StubGame(object):
        def GetScreenSize(self):
            return (480.0, 270.0)

        def GetScreenViewInfo(self):
            return (1920.0, 1080.0, 0.0, 0.0)

    class _StubAudio(object):
        def PlayCustomUIMusic(self, _name, _vol=1.0, _pitch=1.0, _loop=False):
            return "0"

    class _StubFactory(object):
        def CreateGame(self, _lvl):
            return _StubGame()

        def CreateCustomAudio(self, _lvl):
            return _StubAudio()

    api_mod.GetScreenNodeCls = lambda: _StubScreenNode
    api_mod.GetViewBinderCls = lambda: _StubViewBinder
    api_mod.GetViewViewRequestCls = lambda: _StubViewRequest
    api_mod.GetEngineNamespace = lambda: "Minecraft"
    api_mod.GetEngineSystemName = lambda: "Engine"
    api_mod.GetLevelId = lambda: "test_level"
    api_mod.GetLocalPlayerId = lambda: "-1"
    api_mod.GetPlatform = lambda: 0
    api_mod.GetEngineCompFactory = lambda: _StubFactory()

    mod_pkg.client = client_pkg
    client_pkg.extraClientApi = api_mod
    sys.modules["mod"] = mod_pkg
    sys.modules["mod.client"] = client_pkg
    sys.modules["mod.client.extraClientApi"] = api_mod


_ensure_modsdk_stub()

from oreui.core._editor import (
    OreTextEditor,
    codepoint_len,
    diff_guard_buffer,
    fit_codepoints,
)
from oreui.core._input import (
    NativeOreInput,
    NativeOreMultilineInput,
    NativeOreSearchInput,
    _PC_GUARD_CANDIDATES,
    _resolve_guard_pool,
)
from oreui.core._portal import (
    blur_focused_input,
    clear_focused_input,
    get_focused_input_path,
    register_focused_input,
)
from oreui.tokens.typography import OreFont, layout_text

_BYTES_IS_STR = (type(b"") is str)


def _utf8(u_val):
    return u_val.encode("utf-8") if _BYTES_IS_STR else u_val


def test_diff_guard_buffer_all_pools_and_cjk():
    guard_fdd0 = _PC_GUARD_CANDIDATES[0]
    assert len(guard_fdd0) == 64

    # Normal ASCII + CJK IME insert
    assert diff_guard_buffer(guard_fdd0, guard_fdd0 + u"hello") == (0, u"hello")
    assert diff_guard_buffer(guard_fdd0, guard_fdd0 + u"我的世界") == (0, u"我的世界")

    # Single & burst Backspace into U+FDD0 guard pool
    assert diff_guard_buffer(guard_fdd0, guard_fdd0[:-1]) == (1, u"")
    assert diff_guard_buffer(guard_fdd0, guard_fdd0[:-4]) == (4, u"")

    # Zero-width space fallback pool
    guard_zwsp = _PC_GUARD_CANDIDATES[1]
    assert diff_guard_buffer(guard_zwsp, guard_zwsp + u"红石") == (0, u"红石")
    assert diff_guard_buffer(guard_zwsp, guard_zwsp[:-2]) == (2, u"")

    # Mobile single-space sentinel
    assert diff_guard_buffer(u" ", u"") == (1, u"")
    assert diff_guard_buffer(u" ", u" 你好") == (0, u"你好")

    # IME composition replacement (delete 2 pinyin, insert 2 CJK)
    assert diff_guard_buffer(guard_fdd0 + u"ni", guard_fdd0 + u"你好") == (2, u"你好")

    # Mid-buffer prefix+suffix diff (real NetEase 3.11 VK_LEFT mid-text insert/delete)
    assert diff_guard_buffer(guard_zwsp + u"hello42", guard_zwsp + u"helloX42") == (0, u"X")
    assert diff_guard_buffer(guard_zwsp + u"helloX42", guard_zwsp + u"hello42") == (1, u"")
    assert diff_guard_buffer(u"hello42" + guard_zwsp, u"helloX42" + guard_zwsp) == (0, u"X")
    assert diff_guard_buffer(u"helloX42" + guard_zwsp, u"hello42" + guard_zwsp) == (1, u"")

    # Astral emoji (surrogate pair on narrow Py2.7 Windows builds)
    emoji = u"\U0001f600"
    assert codepoint_len(emoji) == 1
    assert diff_guard_buffer(guard_fdd0 + emoji, guard_fdd0) == (1, u"")
    assert diff_guard_buffer(guard_fdd0, guard_fdd0 + emoji) == (0, emoji)
    assert fit_codepoints(u"A" + emoji + u"B", 2) == u"A" + emoji


def test_self_verifying_guard_pool_fallback():
    class _Host(object):
        pass

    class _BoxAllOk(object):
        def __init__(self):
            self.text = ""

        def SetEditText(self, t):
            self.text = t

        def GetEditText(self):
            return self.text

    class _BoxStripNonChar(object):
        def __init__(self):
            self.text = ""

        def SetEditText(self, t):
            # Simulate an engine stripping U+200B zero-width space guards
            u = t.decode("utf-8") if isinstance(t, bytes) else t
            if u"\u200b" in u:
                self.text = ""
            else:
                self.text = t

        def GetEditText(self):
            return self.text

    h1 = _Host()
    assert _resolve_guard_pool(h1, _BoxAllOk()) == _PC_GUARD_CANDIDATES[0]

    h2 = _Host()
    assert _resolve_guard_pool(h2, _BoxStripNonChar()) == _PC_GUARD_CANDIDATES[1]


def test_editor_mid_text_click_insert_delete_and_metrics_parity():
    ed = OreTextEditor(
        value=u"Hello世界!",
        multiline=False,
        max_length=12,
        font_size=8.0,
        line_height=14.0,
        letter_spacing=0.0,
        font_family=OreFont.pixel,
        gui_scale=2.0,
        clipper_w=200.0,
        clipper_h=23.0,
        text_top_offset=5.0,
    )
    # Exact width parity with typography.layout_text!
    _pieces, widths = layout_text(
        u"Hello世界!", 8.0, width=None, spacing=0.0,
        font_family=OreFont.pixel, bold=False, gui_scale=2.0, single_line=True, ellipsis=False,
    )
    assert abs(ed.lines[0].widths[-1] - widths[0]) < 1e-4

    # Click right between "Hello" (index 5) and "世" (index 6)
    x_seam_5 = ed.lines[0].offset(5)
    assert ed.point_to_index(x_seam_5, 10.0) == 5
    ed.move(5, extend=False)
    assert ed.caret == 5 and ed.anchor == 5

    # Insert CJK in middle
    changed, rejected = ed.apply_post_ime_diff(0, u"新")
    assert changed is True and rejected is False
    assert ed.value == u"Hello新世界!"
    assert ed.caret == 6

    # Backspace deletes "新"
    changed, rejected = ed.apply_post_ime_diff(1, u"")
    assert changed is True and rejected is False
    assert ed.value == u"Hello世界!"
    assert ed.caret == 5

    # Selection + 1 Backspace deletes ONLY selection (not selection + extra char)
    ed.anchor = 2
    ed.caret = 5  # selects "llo"
    changed, rejected = ed.apply_post_ime_diff(1, u"")
    assert changed is True and rejected is False
    assert ed.value == u"He世界!"
    assert ed.caret == 2 and ed.anchor == 2

    # Selection + 2 Backspace deletes selection + 1 char before selection
    ed.anchor = 1
    ed.caret = 2  # selects "e"
    changed, rejected = ed.apply_post_ime_diff(2, u"")
    assert changed is True and rejected is False
    assert ed.value == u"世界!"
    assert ed.caret == 0

    # MaxLength overflow triggers rejected=True and clamps cleanly
    changed, rejected = ed.apply_post_ime_diff(0, u"1234567890ABCDEF")
    assert changed is True and rejected is True
    assert codepoint_len(ed.value) == 12
    # Additional insert when full returns changed=False, rejected=True
    changed, rejected = ed.apply_post_ime_diff(0, u"Z")
    assert changed is False and rejected is True


def test_editor_nav_keys_clipboard_undo_and_post_ime_boundary():
    ed = OreTextEditor(value=u"alpha beta gamma", multiline=False, clipper_w=60.0)
    clip = [""]

    def _get_clip():
        return clip[0]

    def _set_clip(val):
        clip[0] = val

    # NEVER handles Backspace, Enter, Escape, or Ctrl+V (Post-IME only!)
    for forbidden_key, ctrl in (
        ("Backspace", False),
        ("Enter", False),
        ("Escape", False),
        ("v", True),
        ("V", True),
    ):
        assert ed.handle_nav_key(forbidden_key, False, ctrl, _get_clip, _set_clip) == (False, False, False)

    # Ctrl+A selects all
    assert ed.handle_nav_key("a", False, True, _get_clip, _set_clip) == (True, False, False)
    assert ed.bounds() == (0, len(ed.value))

    # Ctrl+C copies selection
    assert ed.handle_nav_key("c", False, True, _get_clip, _set_clip) == (True, False, False)
    assert clip[0] == _utf8(u"alpha beta gamma")

    # Home + Shift+Ctrl+ArrowRight selects first word + space, Ctrl+X cuts it
    assert ed.handle_nav_key("Home", False, False, _get_clip, _set_clip) == (True, False, False)
    assert ed.caret == 0
    assert ed.handle_nav_key("ArrowRight", True, True, _get_clip, _set_clip) == (True, False, False)
    assert ed.selected_text() == u"alpha "
    assert ed.handle_nav_key("x", False, True, _get_clip, _set_clip) == (True, True, False)
    assert ed.value == u"beta gamma"
    assert clip[0] == _utf8(u"alpha ")

    # Delete forward
    assert ed.handle_nav_key("Delete", False, False, _get_clip, _set_clip) == (True, True, False)
    assert ed.value == u"eta gamma"

    # Ctrl+Z undo twice, Ctrl+Y redo once
    assert ed.handle_nav_key("z", False, True, _get_clip, _set_clip) == (True, True, False)
    assert ed.value == u"beta gamma"
    assert ed.handle_nav_key("z", False, True, _get_clip, _set_clip) == (True, True, False)
    assert ed.value == u"alpha beta gamma"
    assert ed.handle_nav_key("y", False, True, _get_clip, _set_clip) == (True, True, False)
    assert ed.value == u"beta gamma"

    # Double-click word selection
    ed.select_word_at(2)
    assert ed.selected_text() == u"beta"

    # Horizontal scroll follow on narrow clipper_w=60
    ed.set_value(u"ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
    ed.move(len(ed.value), extend=False)
    cx, _cy, ch = ed.caret_rect()
    assert ed.scroll_x > 0.0
    assert 0.0 <= cx <= ed.clipper_w
    assert ch >= 8.0


def test_editor_multiline_wrap_selection_and_visible_slicing():
    lines_src = [u"Line %02d hello world testing wrap" % i for i in range(20)]
    ed = OreTextEditor(
        value=u"\n".join(lines_src),
        multiline=True,
        font_size=8.0,
        line_height=10.0,
        letter_spacing=0.0,
        clipper_w=70.0,
        clipper_h=30.0,
        text_top_offset=2.0,
    )
    assert len(ed.lines) > 20  # wrapped!

    # Jump to top -> visible_slice_text returns only visible rows + 1 buffer (<= 5 rows)
    ed.move(0, extend=False)
    slice_top, top_y = ed.visible_slice_text()
    assert top_y == 0.0
    assert len(slice_top.split(u"\n")) <= 5

    # ArrowDown moves row by row, preserving wish_x
    ed.handle_nav_key("ArrowRight", False, False)
    ed.handle_nav_key("ArrowRight", False, False)
    ed.handle_nav_key("ArrowDown", False, False)
    assert ed.line_index() == 1

    # Jump to bottom -> scrolls down and slices bottom window with non-zero top_row_offset_y
    ed.move(len(ed.value), extend=False)
    slice_bot, bot_y = ed.visible_slice_text()
    assert ed.scroll_y > 0.0
    assert bot_y > 0.0
    assert len(slice_bot.split(u"\n")) <= 5

    # Multi-line selection produces multiple rects inside viewport
    first_vis_start = ed.lines[max(0, int(ed.scroll_y // 10.0))].start
    ed.anchor = first_vis_start
    ed.caret = len(ed.value)
    rects = ed.selection_rects()
    assert len(rects) >= 2
    for rx, _ry, rw, rh in rects:
        assert 0.0 <= rx <= ed.clipper_w
        assert rw > 0.0 and rh >= 8.0


def test_oreui_json_and_pyreactbase_contracts():
    ore_path = os.path.join(REPO_ROOT, "resource_pack", "ui", "OreUI.json")
    base_path = os.path.join(REPO_ROOT, "resource_pack", "ui", "PyreactBase.json")
    with open(ore_path, "rb") as f:
        ore_txt = f.read().decode("utf-8")
    with open(base_path, "rb") as f:
        base_txt = f.read().decode("utf-8")

    # R3: ZERO "hover_enabled": false anywhere!
    assert u'"hover_enabled": false' not in ore_txt.lower()
    assert u'"hover_enabled": false' not in base_txt.lower()

    ore = json.loads(ore_txt)
    base = json.loads(base_txt)

    # R2 + R3: slider_box & ore_thumb_sensor
    s_ctrls = ore["slider@PyreactBase.slider"]["controls"]
    sbox = [c["slider_box@common.slider_box"] for c in s_ctrls if "slider_box@common.slider_box" in c][0]
    assert "hover_enabled" not in sbox
    assert sbox["layer"] == 0
    assert sbox["consume_hover_events"] is False
    assert any("ore_thumb_sensor@OreUI.slider_thumb_sensor" in c for c in s_ctrls)
    assert ore["slider_thumb_sensor@PyreactBase.button"]["size"] == [16, 16]
    assert ore["slider_thumb_sensor@PyreactBase.button"]["layer"] == 9

    # R4: field_text, receivers, hosts, sel_rect
    assert ore["field_text"]["visible"] is True
    assert "bindings" not in ore["field_text"]
    assert ore["input_receiver@PyreactBase.input"]["visible"] is False
    assert ore["input_receiver@PyreactBase.input"]["focus_enabled"] is True
    assert ore["input_receiver@PyreactBase.input"]["enabled_newline"] is False
    assert ore["multiline_input_receiver@PyreactBase.input"]["visible"] is False
    assert ore["multiline_input_receiver@PyreactBase.input"]["enabled_newline"] is True
    sel_col = ore["input_sel_rect"]["color"]
    assert len(sel_col) == 3
    assert abs(sel_col[0] - 69.0 / 255.0) < 1e-6
    assert abs(sel_col[1] - 143.0 / 255.0) < 1e-6
    assert abs(sel_col[2] - 249.0 / 255.0) < 1e-6
    assert ore["input_sel_rect"]["alpha"] == 1.0

    from oreui.tokens.skins_manifest import SKINS
    assert "field_recessed_default" in SKINS
    assert "field_recessed_focused" in SKINS

    for host_key in ("input@PyreactBase.panel", "search_input@PyreactBase.panel", "multiline_input@PyreactBase.panel"):
        ctrls = ore[host_key]["controls"]
        keys = [list(c.keys())[0] for c in ctrls]
        assert "default" in keys and "focused" in keys and "locked" in keys
        assert "ore_input_sensor@OreUI.input_sensor" in keys
        assert any(k.startswith("ore_native_receiver@") for k in keys)

    root_keys = [list(c.keys())[0] for c in base["rootBase"]["controls"]]
    assert "ore_sel_rect_tmpl@OreUI.input_sel_rect" in root_keys

    # Editable primitive class-name contract
    assert NativeOreInput.__class__.__name__ == "InputPrimitive"
    assert NativeOreSearchInput.__class__.__name__ == "InputPrimitive"
    assert NativeOreMultilineInput.__class__.__name__ == "InputPrimitive"


def test_portal_blur_focused_input():
    calls = []
    register_focused_input("/root/inp_a", lambda: calls.append("a"))
    assert get_focused_input_path() == "/root/inp_a"
    # Same path should NOT blur
    assert blur_focused_input(except_path="/root/inp_a") is False
    assert calls == []
    assert get_focused_input_path() == "/root/inp_a"
    # Different path MUST blur
    assert blur_focused_input(except_path="/root/inp_b") is True
    assert calls == ["a"]
    assert get_focused_input_path() is None
    clear_focused_input()


def test_input_primitive_full_lifecycle_and_paired_unlisten():
    """End-to-end mock-host verification of NativeOreInput focus, Post-IME, nav keys, blur & teardown."""
    from oreui.core import _input as inp_mod
    from oreui.core._input import NativeOreInput, _PC_GUARD_CANDIDATES

    class _MockCtrl(object):
        def __init__(self, path, kind="panel"):
            self.path = path
            self.kind = kind
            self.visible = True
            self.pos = (0.0, 0.0)
            self.gpos = (0.0, 0.0)
            self.size = (0.0, 0.0)
            self.text = ""
            self.sprite = None
            self.touch_enabled = True
            self.callbacks = {}

        def SetVisible(self, v, _fu=False):
            self.visible = bool(v)

        def SetPosition(self, p):
            self.pos = (float(p[0]), float(p[1]))

        def GetPosition(self):
            return self.pos

        def GetGlobalPosition(self):
            return self.gpos

        def SetSize(self, s, _rc=True):
            self.size = (float(s[0]), float(s[1]))

        def GetSize(self):
            return self.size

        def SetTouchEnable(self, e):
            self.touch_enabled = bool(e)

        def SetSprite(self, sp):
            self.sprite = sp

        def asImage(self):
            return self if self.kind == "image" else None

        def asButton(self):
            return self if self.kind == "button" else None

        def asTextEditBox(self):
            return self if self.kind == "edit_box" else None

        def AddTouchEventParams(self, _p=None):
            pass

        def SetButtonTouchDownCallback(self, cb):
            self.callbacks["down"] = cb

        def SetButtonTouchMoveCallback(self, cb):
            self.callbacks["move"] = cb

        def SetButtonTouchUpCallback(self, cb):
            self.callbacks["up"] = cb

        def SetButtonTouchCancelCallback(self, cb):
            self.callbacks["cancel"] = cb

        def SetEditText(self, t):
            self.text = t

        def GetEditText(self):
            return self.text

    class _MockHost(object):
        def __init__(self):
            self.screen_name = "test_screen"
            self._commit_native_dirty = False
            self._input_values = {}
            self._controls = {}
            self._selected = []
            self._anim_slots = {}
            self._key_listeners = []
            self._vb_registered = []
            self._vb_unregistered = []

        def add_input_tree(self, base):
            self._controls[base] = _MockCtrl(base, "panel")
            self._controls[base + "/default"] = _MockCtrl(base + "/default", "image")
            foc = _MockCtrl(base + "/focused", "image")
            foc.visible = False
            self._controls[base + "/focused"] = foc
            lck = _MockCtrl(base + "/locked", "image")
            lck.visible = False
            self._controls[base + "/locked"] = lck
            self._controls[base + "/centering_panel"] = _MockCtrl(base + "/centering_panel", "panel")
            clip = _MockCtrl(base + "/centering_panel/clipper_panel", "panel")
            clip.gpos = (10.0, 20.0)
            self._controls[base + "/centering_panel/clipper_panel"] = clip
            self._controls[base + "/centering_panel/clipper_panel/selection_layer"] = _MockCtrl(
                base + "/centering_panel/clipper_panel/selection_layer", "panel"
            )
            self._controls[base + "/centering_panel/clipper_panel/text_layer"] = _MockCtrl(
                base + "/centering_panel/clipper_panel/text_layer", "panel"
            )
            crt = _MockCtrl(base + "/centering_panel/clipper_panel/caret", "image")
            crt.visible = False
            self._controls[base + "/centering_panel/clipper_panel/caret"] = crt
            self._controls[base + "/ore_input_sensor"] = _MockCtrl(base + "/ore_input_sensor", "button")
            recv = _MockCtrl(base + "/ore_native_receiver", "edit_box")
            recv.visible = False
            self._controls[base + "/ore_native_receiver"] = recv

        def GetBaseUIControl(self, path):
            return self._controls.get(path)

        def Clone(self, _tmpl, parent_path, name, _sr=False, _fu=False):
            p = parent_path + "/" + name
            self._controls[p] = _MockCtrl(p, "image")
            return True

        def SetSelectControl(self, path, enable):
            self._selected.append((path, bool(enable)))

        def pyreact_register_animation_frame(self, slot):
            self._anim_slots[id(slot)] = slot

        def pyreact_unregister_animation_frame(self, slot):
            self._anim_slots.pop(id(slot), None)

        def tick_frames(self, count=1, t=100.0):
            for idx in range(int(count)):
                for sl in list(self._anim_slots.values()):
                    if sl.get("active") and callable(sl.get("callback")):
                        sl["callback"](float(t) + idx * (1.0 / 60.0))

        def pyreact_listen_engine_event(self, event_name, listener, _prio=0):
            entry = (event_name, listener)
            self._key_listeners.append(entry)

            def _unsub():
                if entry in self._key_listeners:
                    self._key_listeners.remove(entry)

            return _unsub

        def _process_default(self, bound, sname):
            self._vb_registered.append((bound.__name__, getattr(bound, "binding_flags", 0), sname))

        def _process_default_unregister(self, bound, sname):
            self._vb_unregistered.append((bound.__name__, sname))

    class _MockFiber(object):
        def __init__(self, path, props):
            self.native_path = path
            self.props = props
            self.primitive_state = {}
            self.child_fibers = []
            self._mounted = True

    class _MockNode(object):
        def __init__(self, fiber, w, h):
            self.fiber = fiber
            self.frame_w = w
            self.frame_h = h

    orig_ready = inp_mod.is_runtime_event_ready
    inp_mod.is_runtime_event_ready = lambda: True
    try:
        host = _MockHost()
        path = "/root/tf0"
        host.add_input_tree(path)

        events = {"changes": [], "focus": 0, "blur": [], "submit": [], "reject": 0}
        props = {
            "value": _utf8(u"Hi世界"),
            "maxLength": 6,
            "fontSize": 8.0,
            "lineHeight": 14.0,
            "onChange": lambda v: events["changes"].append(v),
            "onFocus": lambda: events.__setitem__("focus", events["focus"] + 1),
            "onBlur": lambda v: events["blur"].append(v),
            "onSubmit": lambda v: events["submit"].append(v),
            "onReject": lambda: events.__setitem__("reject", events["reject"] + 1),
        }
        fiber = _MockFiber(path, props)
        NativeOreInput.apply_props(host, fiber, host.GetBaseUIControl(path), None, props)
        NativeOreInput.apply_layout(host, _MockNode(fiber, 160.0, 24.0))

        # Idle state: receiver invisible, focused border hidden, caret hidden, 1 key listener, 2 VB handlers
        assert host.GetBaseUIControl(path + "/ore_native_receiver").visible is False
        assert host.GetBaseUIControl(path + "/focused").visible is False
        assert host.GetBaseUIControl(path + "/centering_panel/clipper_panel/caret").visible is False
        assert len(host._key_listeners) == 1
        assert len(host._vb_registered) == 2
        assert host.GetBaseUIControl(path + "/focused").pos == (-1.0, -1.0)
        assert host.GetBaseUIControl(path + "/focused").size == (162.0, 26.0)

        # Click middle between "Hi" (index 2) and "世界"
        rec = host._ore_input_records[path]
        x_mid = rec["editor"].lines[0].offset(2)
        sensor = host.GetBaseUIControl(path + "/ore_input_sensor")
        sensor.callbacks["down"]({
            "ButtonPath": path + "/ore_input_sensor",
            "TouchPosX": 10.0 + x_mid,
            "TouchPosY": 28.0,
        })
        # Simulate real 50ms mouse hold (~3 animation frames while pointer_active=True)
        host.tick_frames(3)
        sensor.callbacks["up"]({"ButtonPath": path + "/ore_input_sensor"})
        # Simulate real NetEase 3.11 ScrollView same-frame WM_LBUTTONUP BF_EditFinished race:
        # must NOT blur on same-frame sensor release, and MUST select receiver on next tick!
        inp_mod._ore_input_on_edit_finished(host, {"Finish": True, "Mode": "Finished"})
        assert rec["focused"] is True
        # Frame 1 selects receiver (clearing text to ""); Frame 2 seeds 64-char guard so C++ places caret at 64!
        host.tick_frames(1)
        assert (path + "/ore_native_receiver", True) in host._selected
        assert host.GetBaseUIControl(path + "/ore_native_receiver").GetEditText() == ""
        host.tick_frames(1)

        assert rec["focused"] is True
        assert events["focus"] == 1
        # Official Bedrock 1.26.71 BaseTextField (`vg`): mouse-click edit keeps default border (NO white ring!)
        assert host.GetBaseUIControl(path + "/focused").visible is False
        caret_ctrl = host.GetBaseUIControl(path + "/centering_panel/clipper_panel/caret")
        assert caret_ctrl.visible is True
        assert caret_ctrl.size is not None and caret_ctrl.size[0] <= 0.6 and caret_ctrl.size[1] >= 13.5
        assert host.GetBaseUIControl(path + "/ore_native_receiver").visible is True
        assert (path + "/ore_native_receiver", True) in host._selected
        assert rec["editor"].caret == 2
        assert rec["guard_buf"] == _PC_GUARD_CANDIDATES[0]

        # 2nd single-click inside already-focused box where C++ fires BF_EditFinished 10us BEFORE TouchDown
        # (with PC cursor inside sensor rect) -> ZERO spurious blur/submit/focus, AND reselects on next tick!
        rec["last_click_time"] = 0.0
        sensor.gpos = (10.0, 20.0)
        sensor.size = (160.0, 24.0)
        orig_mouse = inp_mod._read_pc_mouse_pos
        inp_mod._read_pc_mouse_pos = lambda _h: (10.0 + x_mid, 28.0)
        try:
            sel_before_reclick = len(host._selected)
            inp_mod._ore_input_on_edit_finished(host, {"Finish": True, "Mode": "Finished"})
            assert rec["focused"] is True
            assert len(events["blur"]) == 0 and len(events["submit"]) == 0
            sensor.callbacks["down"]({
                "ButtonPath": path + "/ore_input_sensor",
                "TouchPosX": 10.0 + x_mid,
                "TouchPosY": 28.0,
            })
            host.tick_frames(2)
            sensor.callbacks["up"]({"ButtonPath": path + "/ore_input_sensor"})
            inp_mod._ore_input_on_edit_finished(host, {"Finish": True, "Mode": "Finished"})
            assert rec["focused"] is True
            host.tick_frames(2)
            assert rec["focused"] is True
            assert events["focus"] == 1 and len(events["blur"]) == 0 and len(events["submit"]) == 0
            assert len(host._selected) == sel_before_reclick + 1 and host._selected[-1] == (path + "/ore_native_receiver", True)
            assert rec["guard_buf"] == _PC_GUARD_CANDIDATES[0]
        finally:
            inp_mod._read_pc_mouse_pos = orig_mouse

        # Official Cohtml 500ms symmetric blink constants
        assert inp_mod._CARET_HOLD_S == 0.50 and inp_mod._CARET_BLINK_S == 0.50

        # Official Cohtml sub_18034B724 right-edge -1 physical px caret clamp
        import math
        from oreui.core.metrics import get_gui_scale
        orig_clip_w = rec["editor"].clipper_w
        rec["editor"].set_value(u"WWWW", reset_history=False)
        exact_w = float(rec["editor"].lines[0].offset(4))
        rec["editor"].configure(clipper_w=exact_w)
        rec["editor"].scroll_x = 0.0
        rec["editor"].caret = 4
        rec["editor"].anchor = 4
        inp_mod._sync_caret(host, path, rec)
        sc_now = max(1.0, float(get_gui_scale()))
        exp_x = (math.floor(exact_w * sc_now) - 1.0) / sc_now
        assert abs(caret_ctrl.pos[0] - exp_x) <= 1e-4 and (caret_ctrl.pos[0] + caret_ctrl.size[0]) <= exact_w + 0.01, (
            "Expected right-edge -1 phys px clamp %.4f (scale=%.1f), got %r" % (exp_x, sc_now, caret_ctrl.pos)
        )
        rec["editor"].configure(clipper_w=orig_clip_w)
        rec["editor"].set_value(u"Hi世界", reset_history=True)
        rec["editor"].caret = 2
        rec["editor"].anchor = 2

        # Official neutral90 recessed role skin switch
        props_n90 = dict(props, role="neutral90")
        NativeOreInput.apply_props(host, fiber, host.GetBaseUIControl(path), props, props_n90)
        assert host.GetBaseUIControl(path + "/default").sprite == "textures/pyreact_ore/skin/field_recessed_default"
        assert host.GetBaseUIControl(path + "/focused").sprite == "textures/pyreact_ore/skin/field_recessed_focused"
        NativeOreInput.apply_props(host, fiber, host.GetBaseUIControl(path), props_n90, props)
        assert host.GetBaseUIControl(path + "/default").sprite == "textures/pyreact_ore/skin/field_default"

        # Simulate Post-IME CJK commit ("中") via receiver + BF_EditChanged
        recv = host.GetBaseUIControl(path + "/ore_native_receiver")
        recv.SetEditText(_utf8(rec["guard_buf"] + u"中"))
        inp_mod._ore_input_on_edit_changed(host, {})
        assert rec["editor"].value == u"Hi中世界"
        assert events["changes"][-1] == _utf8(u"Hi中世界")

        # Simulate maxLength=6 overflow (currently len=5, paste "AB" -> clamps to "A" + reject!)
        recv.SetEditText(_utf8(rec["guard_buf"] + u"AB"))
        inp_mod._ore_input_on_edit_changed(host, {})
        assert rec["editor"].value == u"Hi中A世界"
        assert events["reject"] == 1

        # Simulate OnKeyPressInGame: ArrowLeft moves caret; Backspace/Enter/Esc/Ctrl+V ignored!
        key_listener = host._key_listeners[0][1]
        key_listener.dispatch({"key": "37", "isDown": "1"})  # ArrowLeft
        key_listener.dispatch({"key": "37", "isDown": "0"})
        assert rec["editor"].caret == 3
        for ignored_code in ("8", "13", "27"):
            key_listener.dispatch({"key": ignored_code, "isDown": "1"})
            key_listener.dispatch({"key": ignored_code, "isDown": "0"})
        assert rec["focused"] is True
        assert rec["editor"].value == u"Hi中A世界"

        # Simulate BF_EditFinished (single-line Enter where real NetEase 3.11 C++ trims all
        # leading `\u200b` guards from `64*'\u200b' + '中AB'` -> `'中AB'` before callback!)
        # Must NOT treat the 64 stripped guard chars as 64 Backspaces; full text must survive!
        recv.SetEditText(_utf8(u"中AB"))
        inp_mod._ore_input_on_edit_finished(host, {"Finish": True, "Mode": "Finished"})
        assert rec["focused"] is False
        assert rec["editor"].value == u"Hi中A世界"
        assert host.GetBaseUIControl(path + "/focused").visible is False
        assert host.GetBaseUIControl(path + "/centering_panel/clipper_panel/caret").visible is False
        assert host.GetBaseUIControl(path + "/ore_native_receiver").visible is False
        assert (path + "/ore_native_receiver", False) in host._selected
        assert events["submit"] == [_utf8(u"Hi中A世界")]
        assert events["blur"] == [_utf8(u"Hi中A世界")]
        assert len(host._anim_slots) == 0

        # Screen replacement can clear the receiver before the Fiber is unmounted.
        # This must not write an empty name back into the outgoing world.
        inp_mod._focus_input_rec(host, path, rec, 103.0)
        rec["guard_buf"] = u"Hi中A世界"
        recv.SetEditText("")
        changes_before_unmount = list(events["changes"])
        NativeOreInput.unmount(host, fiber)
        assert events["changes"] == changes_before_unmount
        assert events["blur"][-1] == _utf8(u"Hi中A世界")
        assert len(host._key_listeners) == 0
        assert len(host._vb_unregistered) == 2
        assert len(host._ore_input_records) == 0
    finally:
        inp_mod.is_runtime_event_ready = orig_ready


def run_all():
    test_diff_guard_buffer_all_pools_and_cjk()
    test_self_verifying_guard_pool_fallback()
    test_editor_mid_text_click_insert_delete_and_metrics_parity()
    test_editor_nav_keys_clipboard_undo_and_post_ime_boundary()
    test_editor_multiline_wrap_selection_and_visible_slicing()
    test_oreui_json_and_pyreactbase_contracts()
    test_portal_blur_focused_input()
    test_input_primitive_full_lifecycle_and_paired_unlisten()
    print("=== test_ore_text_editor: ALL 8 SUITES PASS ===")


if __name__ == "__main__":
    run_all()
