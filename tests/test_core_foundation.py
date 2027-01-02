# -*- coding: utf-8 -*-
"""Layer A Contract Suite: Ore UI v2 tokens, skins, 4-ch sound & all 16 core modules."""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.pyreact_harness import OfflineRenderSession, install_mock_modsdk

FORBIDDEN_PNG_CHUNKS = {b"gAMA", b"iCCP", b"sRGB", b"cHRM"}


def _read_png_chunks(path: Path) -> set[bytes]:
    raw = path.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    pos = 8
    chunks: set[bytes] = set()
    while pos + 8 <= len(raw):
        length = int.from_bytes(raw[pos:pos + 4], "big")
        ctype = raw[pos + 4:pos + 8]
        chunks.add(ctype)
        pos += 12 + length
        if ctype == b"IEND":
            break
    return chunks


def test_strict_py27_ast_and_no_unicode_literals():
    """Every file under oreui/ must parse as Python 2.7 and forbid unicode_literals outside typography."""
    oreui_dir = REPO_ROOT / "oreui"
    forbidden = {
        "AnnAssign", "JoinedStr", "FormattedValue", "AsyncFunctionDef",
        "AsyncFor", "AsyncWith", "Await", "NamedExpr", "Match", "TypeAlias",
        "Starred", "Nonlocal", "YieldFrom",
    }
    allowed_unicode_lit = {
        (oreui_dir / "tokens" / "typography.py").resolve(),
    }
    checked = 0
    for py_file in sorted(oreui_dir.rglob("*.py")):
        src = py_file.read_text(encoding="utf-8")
        assert src.startswith("# -*- coding: utf-8 -*-"), f"Missing utf-8 header: {py_file}"
        if "unicode_literals" in src:
            assert py_file.resolve() in allowed_unicode_lit, (
                f"Forbidden unicode_literals in component/core file: {py_file}"
            )
        tree = ast.parse(src, filename=str(py_file), feature_version=(3, 4))
        valid_call_starargs = set()
        for parent in ast.walk(tree):
            if isinstance(parent, ast.Call):
                starred = [i for i, a in enumerate(parent.args) if isinstance(a, ast.Starred)]
                if len(starred) == 1 and starred[0] == len(parent.args) - 1:
                    valid_call_starargs.add(parent.args[starred[0]])
        for node in ast.walk(tree):
            cname = type(node).__name__
            if cname == "Starred" and node in valid_call_starargs:
                continue
            assert cname not in forbidden, f"Py3-only {cname} in {py_file}:{getattr(node, 'lineno', '?')}"
            if isinstance(node, ast.FunctionDef):
                assert node.returns is None, f"Return annotation in {py_file}:{node.lineno}"
                assert not node.args.kwonlyargs, f"kwonlyargs in {py_file}:{node.lineno}"
                for a in node.args.args:
                    assert a.annotation is None, f"Arg annotation in {py_file}:{node.lineno}"
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id == "super" and len(node.args) == 0:
                    raise AssertionError(f"Zero-arg super() in {py_file}:{node.lineno}")
        checked += 1
    assert checked >= 25, f"Expected >= 25 oreui files, checked {checked}"
    print(f"  [PASS] test_strict_py27_ast_and_no_unicode_literals ({checked} files)")


def test_skins_mathematical_nineslice_and_clean_png_gate():
    """All 121 pre-composited skins must obey L+R<w, T+B<h and strip gAMA/iCCP/sRGB/cHRM."""
    install_mock_modsdk()
    from oreui.core import validate_skin_slices
    from oreui.tokens.skins_manifest import SKINS

    rp_root = REPO_ROOT / "resource_pack"
    assert len(SKINS) >= 120
    for name, spec in SKINS.items():
        assert validate_skin_slices(spec), f"Invalid 9-slice math on skin {name}: {spec}"
        png_path = rp_root / (spec["src"] + ".png")
        assert png_path.is_file(), f"Missing skin PNG for {name}: {png_path}"
        with Image.open(png_path) as im:
            assert im.size == (spec["width"], spec["height"]), (
                f"Skin {name} size mismatch: PNG={im.size} vs manifest={(spec['width'], spec['height'])}"
            )
        bad_chunks = _read_png_chunks(png_path) & FORBIDDEN_PNG_CHUNKS
        assert not bad_chunks, f"Skin {name} contains forbidden color chunks: {bad_chunks}"
    print(f"  [PASS] test_skins_mathematical_nineslice_and_clean_png_gate ({len(SKINS)} skins)")


def test_tokens_and_isolated_4ch_sound_engine():
    install_mock_modsdk()
    from oreui import tokens
    from oreui.core import play_semantic_sound, play_sound, set_sound_hook

    rp_root = REPO_ROOT / "resource_pack"
    sound_defs = json.loads((rp_root / "sounds" / "sound_definitions.json").read_text(encoding="utf-8"))["sound_definitions"]
    assert "random.click" not in sound_defs, "Must NOT pollute vanilla random.click!"
    assert "ui.reject" not in sound_defs, "Must NOT pollute vanilla ui.reject!"
    assert "pyreact_ore.random_click_0" in sound_defs
    assert "pyreact_ore.random_click_3" in sound_defs
    for k, entry in sound_defs.items():
        assert k.startswith("pyreact_ore."), f"Non-namespaced sound key: {k}"
        for snd in entry["sounds"]:
            assert float(snd["volume"]) == 1.0, f"Double-attenuation risk in {k}: JSON volume != 1.0"
            assert snd.get("stream") is False

    heard = []
    set_sound_hook(lambda sid, vol, pit: heard.append((sid, round(vol, 4), pit)))
    for _ in range(5):
        play_sound("random.click")
    play_semantic_sound("reject", "neutral")
    set_sound_hook(None)

    assert [h[0] for h in heard[:5]] == [
        "pyreact_ore.random_click_0",
        "pyreact_ore.random_click_1",
        "pyreact_ore.random_click_2",
        "pyreact_ore.random_click_3",
        "pyreact_ore.random_click_0",
    ]
    assert heard[0][1] == 0.2
    assert heard[5][0].startswith("pyreact_ore.ui_reject_")
    assert tokens.DDUI_PANEL_NINE_SLICE_LRTB == (4, 4, 4, 6)
    print("  [PASS] test_tokens_and_isolated_4ch_sound_engine")


def test_upstream_pyreact_classname_contracts():
    """Every custom Primitive MUST preserve exact upstream PyreactMC __class__.__name__."""
    install_mock_modsdk()
    from oreui.core import (
        NativeOreClipPanel,
        NativeOreFieldText,
        NativeOreInput,
        NativeOreJoinedRow,
        NativeOreMouseScrollView,
        NativeOreMultilineInput,
        NativeOreNavSelected,
        NativeOreNavUnselected,
        NativeOrePressable,
        NativeOreReadOnlyInput,
        NativeOreReadOnlyMultilineInput,
        NativeOreReadOnlySearchInput,
        NativeOreScrollView,
        NativeOreSearchInput,
        NativeOreSlider,
        NativeOreText,
        NativeOreTouchScrollView,
    )

    expected = [
        (NativeOreText, "LabelPrimitive"),
        (NativeOreFieldText, "LabelPrimitive"),
        (NativeOrePressable, "ButtonPrimitive"),
        (NativeOreNavUnselected, "ButtonPrimitive"),
        (NativeOreNavSelected, "ButtonPrimitive"),
        (NativeOreSlider, "SliderPrimitive"),
        (NativeOreInput, "InputPrimitive"),
        (NativeOreSearchInput, "InputPrimitive"),
        (NativeOreMultilineInput, "InputPrimitive"),
        (NativeOreReadOnlyInput, "PanelPrimitive"),
        (NativeOreReadOnlySearchInput, "PanelPrimitive"),
        (NativeOreReadOnlyMultilineInput, "PanelPrimitive"),
        (NativeOreClipPanel, "PanelPrimitive"),
        (NativeOreJoinedRow, "PanelPrimitive"),
        (NativeOreScrollView, "ScrollViewPrimitive"),
        (NativeOreMouseScrollView, "ScrollViewPrimitive"),
        (NativeOreTouchScrollView, "ScrollViewPrimitive"),
    ]
    for inst, cls_name in expected:
        assert inst.__class__.__name__ == cls_name, (
            f"{inst} broke PyreactMC class-name contract: {inst.__class__.__name__} != {cls_name}"
        )
    # Distinct types required for reconciler._same_type re-cloning!
    assert type(NativeOreMouseScrollView) is not type(NativeOreTouchScrollView)
    assert type(NativeOreNavSelected) is not type(NativeOreNavUnselected)
    print("  [PASS] test_upstream_pyreact_classname_contracts")


def test_pressable_5state_and_gesture_cancellation():
    """Verify real child-node visualState, pressOffset sink, MoveOut cancel, and disabled lock."""
    sess = OfflineRenderSession(427.0, 240.0)
    pr = sess.pyreact
    from oreui.core import NativeOrePressable, NativeOreText, set_sound_hook

    clicks = [0]
    sounds = []
    set_sound_hook(lambda sid, _v, _p: sounds.append(sid))

    sess.mount(
        pr.Panel(
            style=pr.Style(width=300, height=120),
            children=[
                NativeOrePressable(
                    key="btn_live",
                    skinPrefix="btn_primary",
                    pressOffset=2.0,
                    onClick=lambda: clicks.__setitem__(0, clicks[0] + 1),
                    style=pr.Style(width=100, height=24),
                    children=NativeOreText(content="游戏", fontSize=10.0),
                ),
                NativeOrePressable(
                    key="btn_forced_pressed",
                    skinPrefix="btn_primary",
                    visualState="pressed",
                    pressOffset=2.0,
                    style=pr.Style(width=100, height=24),
                    children=NativeOreText(content="按下态", fontSize=8.0),
                ),
                NativeOrePressable(
                    key="btn_disabled",
                    skinPrefix="btn_secondary",
                    disabled=True,
                    onClick=lambda: clicks.__setitem__(0, clicks[0] + 100),
                    style=pr.Style(width=100, height=24),
                    children=NativeOreText(content="禁用", fontSize=8.0),
                ),
            ],
        )
    )
    sess.assert_ore_visual_invariants()
    btns = sess.find_buttons()
    b_live, b_forced, b_dis = btns[0], btns[1], btns[2]

    # 1. Forced visualState="pressed" uses REAL /pressed child + sinks /content by +2.0px
    assert b_forced.GetChildByPath("/default").visible is False
    assert b_forced.GetChildByPath("/hover").visible is False
    assert b_forced.GetChildByPath("/pressed").visible is True
    assert b_forced.GetChildByPath("/content").position == (0.0, 2.0)
    assert not b_forced.touch_enabled, "The engine can still change the preview state"
    for state in ("default", "hover", "pressed"):
        child = b_forced.GetChildByPath("/" + state)
        assert child.alpha == 1.0 and child.sprite.endswith("btn_primary_" + state)
    b_forced.touch_up_cb({"ButtonPath": b_forced.path})
    assert b_forced.GetChildByPath("/content").position == (0.0, 2.0)

    # 2. Press down -> MoveOut -> TouchUp outside MUST NOT fire click or sound!
    b_live.touch_down_cb({"ButtonPath": b_live.path})
    assert b_live.GetChildByPath("/content").position == (0.0, 2.0)
    b_live.touch_move_out_cb({"ButtonPath": b_live.path})
    assert b_live.GetChildByPath("/content").position == (0.0, 0.0)
    b_live.touch_up_cb({"ButtonPath": b_live.path})
    assert clicks[0] == 0 and len(sounds) == 0

    # 3. Valid Press down -> TouchUp inside fires click + sound once and resets /content
    b_live.touch_down_cb({"ButtonPath": b_live.path})
    b_live.touch_up_cb({"ButtonPath": b_live.path})
    assert clicks[0] == 1 and len(sounds) == 1
    assert b_live.GetChildByPath("/content").position == (0.0, 0.0)
    b_live.touch_up_cb({"ButtonPath": b_live.path})
    b_live.touch_down_cb({"ButtonPath": b_live.path})
    b_live.touch_cancel_cb({"ButtonPath": b_live.path})
    b_live.touch_up_cb({"ButtonPath": b_live.path})
    assert clicks[0] == 1 and len(sounds) == 1

    # 4. Disabled button uses pre-composited _disabled skin and never fires click/sound
    assert b_dis.GetChildByPath("/default").sprite.endswith("btn_secondary_disabled")
    assert b_dis.touch_enabled is False
    b_dis.touch_down_cb({"ButtonPath": b_dis.path})
    b_dis.touch_up_cb({"ButtonPath": b_dis.path})
    assert clicks[0] == 1 and len(sounds) == 1

    set_sound_hook(None)
    sess.unmount()
    assert sess.host._ore_press_states == {}
    print("  [PASS] test_pressable_5state_and_gesture_cancellation")


def test_slider_inset_ticks_and_drag_lock():
    sess = OfflineRenderSession(427.0, 240.0)
    pr = sess.pyreact
    from oreui.core import NativeOreSlider

    ended = []
    sess.mount(
        pr.Panel(
            style=pr.Style(width="100%", height="100%"),
            children=pr.Panel(
                style=pr.Style(width=116, height=40),
                children=NativeOreSlider(
                    min=4,
                    max=16,
                    step=4,
                    value=8,
                    onChangeEnd=lambda v: ended.append(v),
                    style=pr.Style(width="100%", height=16),
                ),
            ),
        )
    )
    sliders = [c for c in sess.all_controls() if c.kind == "slider"]
    assert len(sliders) == 1
    sl = sliders[0]
    ticks = [c for c in sl.GetChildren() if c.kind == "image" and c.visible]
    # The two internal dividers are right borders of thirds of the full 116px rail.
    assert len(ticks) == 2
    from oreui.core.metrics import get_gui_scale
    scale = get_gui_scale()
    for index, tick in enumerate(ticks, 1):
        assert tick.position[0] + 1 == round(scale * 116.0 * index / 3) / scale
        assert tuple(tick.GetSize()) == (1.0, 4.0)

    # Simulate drag start -> external sync lock -> drag finish
    sl.SetSliderValue(2.0)  # index 2 -> value 12
    sess.host._pyreact_dispatch_slider_change(2.0, False)
    rec = sess.host._ore_slider_records[sl.path]
    assert rec["dragging"] is True
    sess.host._pyreact_dispatch_slider_change(2.0, True)
    assert rec["dragging"] is False
    assert ended == [12.0]
    sess.unmount()
    assert sess.host._ore_slider_records == {}
    print("  [PASS] test_slider_inset_ticks_and_drag_lock")


def test_slider_drag_isolation_and_single_finish():
    sess = OfflineRenderSession()
    pr = sess.pyreact
    from oreui.components import OreSlider
    from oreui.core import _slider

    ended = []
    sounds = []
    original_sound = _slider.play_sound
    _slider.play_sound = sounds.append
    try:
        sess.mount(pr.Panel(style=pr.Style(width=180), children=[
            OreSlider(defaultValue=25, onChangeEnd=lambda value: ended.append(("first", value))),
            OreSlider(defaultValue=50, step=25, onChangeEnd=lambda value: ended.append(("second", value))),
        ]))
        first, second = [c for c in sess.all_controls() if c.kind == "slider"]
        host = sess.host
        first.SetSliderValue(0.75)
        host._pyreact_dispatch_slider_change(0.75, False)
        assert host._ore_slider_records[first.path]["dragging"]
        assert not host._ore_slider_records[second.path]["dragging"]
        sess.flush()
        host._pyreact_dispatch_slider_change(0.75, True)
        host._pyreact_dispatch_slider_change(0.75, True)
        sess.flush()
        assert first.GetSliderValue() == 0.75
        assert ended == [("first", 75)]
        second.SetSliderValue(4.0)
        host._pyreact_dispatch_slider_change(4.0, True)
        sess.flush()
        assert ended == [("first", 75), ("second", 100)]
        assert sounds == ["random.click", "random.click"]
    finally:
        _slider.play_sound = original_sound
        sess.unmount()


def test_shield_hole_cutting_portal_5tier_esc_and_joined_row():
    install_mock_modsdk()
    from oreui.core import (
        InputMode,
        NativeOreInput,
        NativeOreJoinedRow,
        NativeOreReadOnlyInput,
        NativeOreText,
        OrePageCache,
        OreScrollContainer,
        dispatch_escape_or_back,
        is_paperdoll_suppressed,
        pop_modal_dismiss,
        push_dropdown_dismiss,
        push_modal_dismiss,
        push_subroute_back,
        register_focused_input,
        reset_portal_registries,
        set_gui_scale_override,
        set_input_mode,
        subtract_rectangles,
    )

    # 1. Shield rectangle difference exactness
    shards = subtract_rectangles((0, 0, 400, 240), [(100, 80, 120, 24)])
    shard_area = sum(w * h for (_x, _y, w, h) in shards)
    assert abs(shard_area + (120 * 24) - (400 * 240)) < 1e-6
    for sx, sy, sw, sh in shards:
        ix1, iy1 = max(sx, 100), max(sy, 80)
        ix2, iy2 = min(sx + sw, 220), min(sy + sh, 104)
        assert ix1 >= ix2 or iy1 >= iy2, "Shield shard overlapped Input hole!"

    # 2. 5-tier Escape / Back stack + PaperDoll suppression
    reset_portal_registries()
    events = []
    register_focused_input("/root/inp0", lambda: events.append("blur"))
    push_dropdown_dismiss(lambda: events.append("dd"))
    mtok = push_modal_dismiss(lambda: (events.append("modal"), pop_modal_dismiss(mtok)))
    push_subroute_back(lambda: (events.append("sub"), True)[1])
    assert is_paperdoll_suppressed() is True

    assert dispatch_escape_or_back(False) == "input_blur"
    assert dispatch_escape_or_back(False) == "dropdown"
    assert dispatch_escape_or_back(False) == "modal"
    assert is_paperdoll_suppressed() is False
    assert dispatch_escape_or_back(False) == "subroute"
    reset_portal_registries()

    # 3. NativeOreJoinedRow physical-pixel seam lock + ReadOnlyInput + Scroll PC/Touch + PageCache
    set_gui_scale_override(3.0)
    set_input_mode(InputMode.mouse)
    sess = OfflineRenderSession(427.0, 240.0)
    pr = sess.pyreact
    row_holder = [None]

    sess.mount(
        pr.Panel(
            style=pr.Style(width=427, height=240),
            children=[
                NativeOreJoinedRow(
                    ref=lambda ctrl: row_holder.__setitem__(0, ctrl),
                    style=pr.Style(width=427, height=24, flexDirection=pr.FlexDirection.row),
                    children=[
                        pr.Panel(key="tab0", style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0, height=24)),
                        pr.Panel(key="tab1", style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0, height=24)),
                        pr.Panel(key="tab2", style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0, height=24)),
                    ],
                ),
                NativeOreReadOnlyInput(
                    style=pr.Style(width=120, height=24),
                    children=NativeOreText(content="-142857963", fontSize=8.0),
                ),
                NativeOreInput(value="hello", style=pr.Style(width=120, height=24)),
                OrePageCache(
                    activeKey="accessibility",
                    renderPage=lambda k: OreScrollContainer(
                        scrollResetKey=k,
                        style=pr.Style(width=200, height=100),
                        children=NativeOreText(content="设置内容", fontSize=8.0),
                    ),
                ),
            ],
        )
    )
    # Verify all control native_paths are strictly ASCII str
    for p in sess.host.controls.keys():
        p.encode("ascii")
    # Verify ReadOnlyInput did NOT create any `input` kind control (only editable NativeOreInput did!)
    assert len([c for c in sess.all_controls() if c.kind == "input"]) == 1
    # Verify JoinedRow snapped 427/3 = 142.3333 boundaries to exact 1/3 physical grid with 0 gap
    row_ctrl = row_holder[0]
    assert row_ctrl is not None
    t0, t1, t2 = row_ctrl.GetChildren()
    assert abs((t0.position[0] + t0.size[0]) - t1.position[0]) < 1e-6
    assert abs((t1.position[0] + t1.size[0]) - t2.position[0]) < 1e-6

    sess.unmount()
    set_gui_scale_override(None)
    print("  [PASS] test_shield_hole_cutting_portal_5tier_esc_and_joined_row")


def test_jsonui_sound_and_template_contract():
    rp = REPO_ROOT / "resource_pack"
    ui_defs = json.loads((rp / "ui" / "_ui_defs.json").read_text(encoding="utf-8"))
    assert "ui/PyreactBase.json" in ui_defs["ui_defs"]
    assert "ui/OreUI.json" in ui_defs["ui_defs"]

    pyreact_base = json.loads((rp / "ui" / "PyreactBase.json").read_text(encoding="utf-8"))
    controls = pyreact_base["rootBase"]["controls"]
    keys = [k for entry in controls for k in entry.keys()]
    for expected_tmpl in (
        "ore_pixel_glyph_tmpl@OreUI.pixel_glyph",
        "ore_smooth_glyph_tmpl@OreUI.smooth_glyph",
        "ore_smooth_image_tmpl@OreUI.smooth_image",
        "ore_clip_panel_tmpl@OreUI.clip_panel",
        "ore_pressable_tmpl@OreUI.pressable",
        "ore_scroll_mouse_tmpl@OreUI.scroll_mouse_only",
        "ore_scroll_touch_tmpl@OreUI.scroll_touch_only",
        "ore_multiline_input_tmpl@OreUI.multiline_input",
        "ore_readonly_input_tmpl@OreUI.readonly_input",
    ):
        assert expected_tmpl in keys, f"Missing root template: {expected_tmpl}"

    btn_def = pyreact_base["button@common.button"]
    assert float(btn_def.get("sound_volume", 1.0)) == 0.0
    assert btn_def.get("$focus_enabled") is False
    ore = json.loads((rp / "ui" / "OreUI.json").read_text(encoding="utf-8"))
    # M4 static gate: ZERO `"hover_enabled": false` anywhere in OreUI.json (prevents C++ 0x6fd7b20 hover leak!)
    def _find_hover_disabled(obj, path=""):
        hits = []
        if isinstance(obj, dict):
            if obj.get("hover_enabled") is False:
                hits.append(path or "<root>")
            for k, v in obj.items():
                hits.extend(_find_hover_disabled(v, (path + "." + k) if path else k))
        elif isinstance(obj, list):
            for idx, v in enumerate(obj):
                hits.extend(_find_hover_disabled(v, "%s[%d]" % (path, idx)))
        return hits

    hover_disabled_hits = _find_hover_disabled(ore)
    assert hover_disabled_hits == [], f"M4 static gate violation: hover_enabled=false at {hover_disabled_hits}"

    # R2 + R3 slider template contracts
    slider_ctrls = ore["slider@PyreactBase.slider"]["controls"]
    slider_box_entry = next(c["slider_box@common.slider_box"] for c in slider_ctrls if "slider_box@common.slider_box" in c)
    assert slider_box_entry.get("hover_enabled") is not False
    assert slider_box_entry.get("layer") == 0
    assert any("ore_thumb_sensor@OreUI.slider_thumb_sensor" in c for c in slider_ctrls)
    assert ore["slider_thumb_sensor@PyreactBase.button"]["size"] == [16, 16]
    assert ore["slider_thumb_sensor@PyreactBase.button"]["layer"] == 9

    # R4 three-layer input template contracts
    for name in ("input", "search_input", "multiline_input"):
        host_def = ore[name + "@PyreactBase.panel"]
        ctrl_names = [next(iter(c.keys())) for c in host_def["controls"]]
        assert any(n.startswith("ore_input_sensor@") for n in ctrl_names), f"{name} missing ore_input_sensor"
        assert any(n.startswith("ore_native_receiver@") for n in ctrl_names), f"{name} missing ore_native_receiver"
        assert "focused" in ctrl_names, f"{name} missing focused border"
    for recv_name in ("input_receiver@PyreactBase.input", "multiline_input_receiver@PyreactBase.input"):
        recv_def = ore[recv_name]
        assert recv_def.get("focus_enabled") is True
        assert recv_def.get("hover_enabled") is True
        assert recv_def.get("visible") is False
        assert recv_def.get("layer") == 0
    assert ore["field_text"].get("visible") is True
    assert ore["smooth_image@PyreactBase.image"]["bilinear"] is True
    print("  [PASS] test_jsonui_sound_and_template_contract")


if __name__ == "__main__":
    test_strict_py27_ast_and_no_unicode_literals()
    test_skins_mathematical_nineslice_and_clean_png_gate()
    test_jsonui_sound_and_template_contract()
    test_tokens_and_isolated_4ch_sound_engine()
    test_upstream_pyreact_classname_contracts()
    test_pressable_5state_and_gesture_cancellation()
    test_slider_inset_ticks_and_drag_lock()
    test_slider_drag_isolation_and_single_finish()
    test_shield_hole_cutting_portal_5tier_esc_and_joined_row()
    print("=== LAYER A CORE FOUNDATION SUITE: ALL GATES PASS ===")
