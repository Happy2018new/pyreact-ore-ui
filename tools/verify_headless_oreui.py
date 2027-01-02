# -*- coding: utf-8 -*-
"""Unified Python 2.7 L1 Headless Verifier for pyreact-ore-ui (backed by pyreact-headless-mcui).

Runs real PyreactMC + OreUI JsonUI templates (`PyreactBase.json` + `OreUI.json`)
inside the NetEase-3.11-calibrated Rust headless engine (`mcui_headless.dll`) in
seconds without launching Minecraft.

Checks per M0-M2 contract (`docs/STEP7_HEADLESS_EXECUTION_PLAN.md`):
  1. Per-control worst-case bbox visual diff (never whole-screen average alone)
  2. Interactive state integrity after Mouse/Touch hover/press/cancel/drag/wheel
  3. Exact `SoundEventRecorder` event names & counts (catches double sounds & cross-talk)
  4. Native control path identity across tab switches (catches `OrePageCache` rebuilds)

Usage (must run under 64-bit Python 2.7, e.g. `D:\\Program\\Python27\\python.exe`):
  D:\\Program\\Python27\\python.exe tools/verify_headless_oreui.py --suite m0_smoke
  D:\\Program\\Python27\\python.exe tools/verify_headless_oreui.py --board settings_acc --res 1920x1020@4 --out-dir .runtime/headless_check
"""

import argparse
import io
import json
import os
import shutil
import sys
import tempfile
import time


_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_OREUI_REPO = os.path.dirname(_THIS_DIR)
_GITHUB_ROOT = os.path.dirname(_OREUI_REPO)
_DEFAULT_HEADLESS_REPO = os.path.join(_GITHUB_ROOT, "pyreact-headless-mcui")
_DEFAULT_PYREACT_REPO = os.path.abspath(os.environ.get("PYREACTMC_ROOT") or os.path.join(_GITHUB_ROOT, "PyreactMC"))
_DEFAULT_GAME_DATA = r"D:\MCStudioDownload\game\MinecraftPE_Netease\3.11.0.499929\data"


def _to_unicode_path(p):
    if isinstance(p, unicode):
        return p
    enc = sys.getfilesystemencoding() or "mbcs"
    try:
        return p.decode("utf-8")
    except Exception:
        return p.decode(enc, "replace")


def _to_sys_path_str(p):
    u = _to_unicode_path(p)
    enc = sys.getfilesystemencoding() or "mbcs"
    return u.encode(enc)


def _ensure_dirs(path):
    u = _to_unicode_path(path)
    if u and not os.path.isdir(u):
        os.makedirs(u)


def _parse_res(spec):
    # Format: WxH@S (e.g. 1280x720@2, 1920x1020@4)
    s = str(spec).strip().lower()
    scale = None
    if "@" in s:
        s, sc = s.split("@", 1)
        scale = float(sc)
    w_str, h_str = s.split("x", 1)
    return {"phys_width": int(w_str), "phys_height": int(h_str), "gui_scale": scale}


def _stage_pyreact_base_pack(pyreact_root_u):
    tmp = _to_unicode_path(tempfile.mkdtemp(prefix="oreui_hl_pyreact_"))
    ui_dir = os.path.join(tmp, u"ui")
    os.makedirs(ui_dir)
    src = os.path.join(pyreact_root_u, u"jsonui", u"PyreactBase.json")
    if os.path.isfile(src):
        shutil.copy2(src, os.path.join(ui_dir, u"PyreactBase.json"))
    with io.open(os.path.join(ui_dir, u"_ui_defs.json"), "w", encoding="utf-8") as f:
        f.write(u'{"ui_defs": ["ui/PyreactBase.json"]}\n')
    return tmp


def _purge_modules(prefixes):
    for name in list(sys.modules.keys()):
        for p in prefixes:
            if name == p or name.startswith(p + "."):
                sys.modules.pop(name, None)
                break


def _walk_tree(node, out_list):
    if not isinstance(node, dict):
        return
    out_list.append(node)
    for ch in node.get("children") or ():
        _walk_tree(ch, out_list)


def _collect_all_nodes(tree_dict):
    nodes = []
    _walk_tree(tree_dict, nodes)
    return nodes


def _node_rect_logical(node):
    pos = node.get("global_pos") or node.get("pos") or [0.0, 0.0]
    size = node.get("size") or [0.0, 0.0]
    return (float(pos[0]), float(pos[1]), float(size[0]), float(size[1]))


def _is_effectively_visible(node):
    return bool(node.get("visible", True)) and bool(node.get("visible_tree", True))


class OreUiHeadlessSession(object):
    """Managed Python 2.7 headless runtime for `pyreact-ore-ui`."""

    def __init__(self, res=None, touch_mode=False, locale="zh_CN",
                 animations_enabled=False, oracle_bg=True,
                 headless_repo=None, pyreact_repo=None, oreui_repo=None,
                 game_data_root=None, dll_path=None):
        self.res = res or {"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}
        self.touch_mode = bool(touch_mode)
        self.locale = str(locale)
        self.animations_enabled = bool(animations_enabled)
        self.oracle_bg = bool(oracle_bg)
        self.headless_repo = _to_unicode_path(headless_repo or _DEFAULT_HEADLESS_REPO)
        self.pyreact_repo = _to_unicode_path(pyreact_repo or _DEFAULT_PYREACT_REPO)
        self.oreui_repo = _to_unicode_path(oreui_repo or _OREUI_REPO)
        self.game_data_root = _to_unicode_path(game_data_root or _DEFAULT_GAME_DATA)
        self.dll_path = dll_path

        self._added_sys_paths = []
        self._tmp_pack = None
        self.session = None
        self.pyreact = None
        self.oreui = None
        self._real_time = None
        self._vclock = None
        self._gui_scale = float(self.res.get("gui_scale") or 2.0)

    def __enter__(self):
        hl_py27 = os.path.join(self.headless_repo, u"python27")
        showcase_bp = os.path.join(
            self.oreui_repo, u"examples", u"showcase_addon", u"behavior_pack"
        )
        for p in (hl_py27, showcase_bp, self.oreui_repo, self.pyreact_repo):
            ps = _to_sys_path_str(p)
            if ps not in sys.path:
                sys.path.insert(0, ps)
                self._added_sys_paths.append(ps)

        _purge_modules(("oreui", "oreui_showcase", "pyreact"))

        self._tmp_pack = _stage_pyreact_base_pack(self.pyreact_repo)
        oreui_rp = os.path.join(self.oreui_repo, u"resource_pack")

        from mcui_headless import HeadlessSession
        from mcui_headless.compat import to_fs_unicode_path, to_utf8_str

        cfg = {
            "game_data_root": to_utf8_str(self.game_data_root),
            "extra_packs": [to_utf8_str(oreui_rp), to_utf8_str(self._tmp_pack)],
            "phys_width": int(self.res["phys_width"]),
            "phys_height": int(self.res["phys_height"]),
            "locale": to_utf8_str(self.locale),
            "touch_mode": bool(self.touch_mode),
            "platform": 0,
            "safe_area_insets": [0.0, 0.0, 0.0, 0.0],
        }
        if self.res.get("gui_scale") is not None:
            cfg["gui_scale"] = float(self.res["gui_scale"])

        self.session = HeadlessSession(
            config=cfg,
            dll_path=self.dll_path,
            auto_install=True,
            touch_mode=self.touch_mode,
        )
        info = self.session.get_screen_info() or {}
        if info.get("gui_scale"):
            self._gui_scale = float(info["gui_scale"])

        # Virtual clock so animations / time.time() are 100% deterministic.
        self._real_time = time.time
        self._vclock = [1000.0]

        def _fake_time():
            return self._vclock[0]

        time.time = _fake_time

        import pyreact
        import oreui

        self.pyreact = pyreact
        self.oreui = oreui
        oreui.configure_pyreact(pyreact)

        from oreui.core import set_animations_frozen, set_input_mode, set_oracle_mode

        pyreact.runtime_init(self.session.client_system, debug=False)
        self.session.fire_ui_init_finished()
        self.step_frames(2)

        set_input_mode(1 if self.touch_mode else 2)
        set_animations_frozen(not self.animations_enabled)
        if self.oracle_bg:
            set_oracle_mode(True, (49.0 / 255.0, 50.0 / 255.0, 51.0 / 255.0, 1.0))
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if self._real_time is not None:
                time.time = self._real_time
                self._real_time = None
        finally:
            try:
                if self.session is not None:
                    self.session.close()
            finally:
                for ps in self._added_sys_paths:
                    if ps in sys.path:
                        sys.path.remove(ps)
                _purge_modules(("oreui", "oreui_showcase", "pyreact"))
                if self._tmp_pack:
                    shutil.rmtree(self._tmp_pack, ignore_errors=True)
        return False

    @property
    def gui_scale(self):
        return self._gui_scale

    def push_element(self, element, settle_frames=6):
        self.pyreact.navigator.push(element)
        self.step_frames(settle_frames)

    def push_board(self, board_id, props=None, settle_frames=6):
        from oreui_showcase import boards
        el = boards.build_board(str(board_id), props=props)
        self.push_element(el, settle_frames=settle_frames)

    def step_frames(self, frames=1, dt=1.0 / 60.0):
        events = []
        for _ in range(int(frames)):
            self._vclock[0] += float(dt)
            events.extend(self.session.step_frame(dt=dt))
        return events

    def advance_time(self, seconds, fps=60):
        dt = 1.0 / float(fps)
        n = max(1, int(round(float(seconds) * float(fps))))
        return self.step_frames(n, dt=dt)

    def dump_tree(self):
        return self.session.dump_tree()

    def all_nodes(self):
        return _collect_all_nodes(self.dump_tree())

    def find_nodes(self, predicate):
        return [n for n in self.all_nodes() if predicate(n)]

    def logical_to_phys(self, lx, ly):
        return (float(lx) * self._gui_scale, float(ly) * self._gui_scale)

    def node_center_phys(self, node):
        gx, gy, w, h = _node_rect_logical(node)
        return self.logical_to_phys(gx + w * 0.5, gy + h * 0.5)

    def node_by_path(self, path):
        for n in self.all_nodes():
            if n.get("path") == path:
                return n
        return None

    def clear_sounds(self):
        self.session.get_sound_log(clear=True)

    def sounds(self, clear=False):
        return self.session.get_sound_log(clear=clear) or []

    def hover_phys(self, px, py, settle_frames=1):
        ev = self.session.move_mouse(px, py)
        if settle_frames:
            ev.extend(self.step_frames(settle_frames))
        return ev

    def click_phys(self, px, py, settle_frames=2):
        ev = []
        ev.extend(self.session.move_mouse(px, py))
        ev.extend(self.session.mouse_down(px, py))
        ev.extend(self.step_frames(1))
        ev.extend(self.session.mouse_up(px, py))
        if settle_frames:
            ev.extend(self.step_frames(settle_frames))
        return ev

    def drag_phys(self, x0, y0, x1, y1, steps=6, settle_frames=2):
        ev = []
        ev.extend(self.session.move_mouse(x0, y0))
        ev.extend(self.session.mouse_down(x0, y0))
        ev.extend(self.step_frames(1))
        for i in range(1, int(steps) + 1):
            t = float(i) / float(steps)
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            ev.extend(self.session.move_mouse(cx, cy))
            ev.extend(self.step_frames(1))
        ev.extend(self.session.mouse_up(x1, y1))
        if settle_frames:
            ev.extend(self.step_frames(settle_frames))
        return ev

    def wheel_phys(self, px, py, delta_y, settle_frames=2):
        ev = self.session.move_mouse(px, py)
        ev.extend(self.session.wheel(px, py, delta_y))
        if settle_frames:
            ev.extend(self.step_frames(settle_frames))
        return ev

    def render_png(self, out_path):
        _ensure_dirs(os.path.dirname(os.path.abspath(out_path)))
        return self.session.render_png(out_path, draw_placeholders=False)


# ---------------------------------------------------------------------------
# Built-in M0 Smoke & M1/M2 Headless Interactive Checks
# ---------------------------------------------------------------------------

def _check_1_preview_hover_lock():
    """Verify moving mouse across `t1_5state_matrix` causes ZERO unintended pixel/state corruption."""
    tmp_dir = tempfile.mkdtemp(prefix="oreui_hl_chk1_")
    try:
        before_png = os.path.join(tmp_dir, "before.png")
        after_png = os.path.join(tmp_dir, "after.png")
        with OreUiHeadlessSession(res={"phys_width": 1920, "phys_height": 1020, "gui_scale": 4.0}) as hl:
            hl.push_board("t1_5state_matrix", settle_frames=6)
            hl.clear_sounds()
            hl.render_png(before_png)

            # Sweep mouse across multiple locked buttons & switches on the matrix
            buttons = hl.find_nodes(
                lambda n: n.get("type") == "button"
                and _is_effectively_visible(n)
                and (_node_rect_logical(n)[2] >= 20.0)
            )
            assert len(buttons) >= 10, "Expected >=10 visible buttons on t1_5state_matrix, got %d" % len(buttons)
            for b in buttons[:12]:
                cx, cy = hl.node_center_phys(b)
                hl.hover_phys(cx, cy, settle_frames=1)

            hl.render_png(after_png)
            diff = hl.session.diff_png(before_png, actual_png_path=after_png, threshold=1)
            snds = hl.sounds()
            glob = (diff or {}).get("global") or {}
            mismatch = int(glob.get("mismatch_pixels", -1))
            assert mismatch == 0, (
                "Hover sweep corrupted locked t1_5state_matrix: %d mismatch pixels (max_delta=%s)"
                % (mismatch, glob.get("max_channel_delta"))
            )
            assert len(snds) == 0, "Hover sweep on locked matrix emitted unexpected sounds: %r" % (snds,)
            return {"buttons_swept": min(12, len(buttons)), "mismatch_pixels": mismatch, "sounds": len(snds)}
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _check_2_button_press_cancel_and_single_sound():
    """Verify OreButton hover/press/move-out cancel (0 clicks, 0 click sounds) + valid click (1 click, 1 sound, NO double sound)."""
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        pr = hl.pyreact
        from oreui.components.button import OreButton

        clicks = []

        @pr.Component
        def TestBtnScreen():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=20, gap=12),
                children=[
                    OreButton(label="ClickMe", role="primary", onClick=lambda: clicks.append("primary")),
                    OreButton(label="DisabledMe", role="secondary", disabled=True, onClick=lambda: clicks.append("disabled")),
                ],
            )

        hl.push_element(TestBtnScreen(), settle_frames=6)
        btns = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[2] >= 30.0
        )
        assert len(btns) >= 2, "Expected 2 OreButtons, found %d" % len(btns)
        primary_btn, disabled_btn = btns[0], btns[1]
        px, py = hl.node_center_phys(primary_btn)
        dx, dy = hl.node_center_phys(disabled_btn)

        # 1. Press inside -> move far outside -> release outside => MUST cancel (0 clicks, 0 click sounds)
        hl.clear_sounds()
        hl.session.move_mouse(px, py)
        hl.session.mouse_down(px, py)
        hl.step_frames(1)
        hl.session.move_mouse(1200.0, 680.0)
        hl.step_frames(1)
        hl.session.mouse_up(1200.0, 680.0)
        hl.step_frames(2)
        assert len(clicks) == 0, "Move-out cancel wrongly fired onClick: %r" % (clicks,)
        cancel_sounds = [s for s in hl.sounds() if "click" in str(s.get("sound_name", ""))]
        assert len(cancel_sounds) == 0, "Move-out cancel fired click sound: %r" % (cancel_sounds,)

        # 2. Normal click inside => EXACTLY 1 onClick & EXACTLY 1 sound (no vanilla + custom double sound!)
        hl.clear_sounds()
        hl.click_phys(px, py, settle_frames=2)
        assert clicks == ["primary"], "Expected ['primary'], got %r" % (clicks,)
        snds = hl.sounds()
        assert len(snds) == 1, "Expected exactly 1 sound on OreButton click (no double sound), got %d: %r" % (len(snds), snds)

        # 3. Click disabled button => 0 clicks, 0 sounds
        hl.clear_sounds()
        hl.click_phys(dx, dy, settle_frames=2)
        assert clicks == ["primary"], "Disabled button wrongly fired onClick: %r" % (clicks,)
        dis_snds = hl.sounds()
        assert len(dis_snds) == 0, "Disabled button fired sounds: %r" % (dis_snds,)

        return {"clicks": list(clicks), "click_sound": snds[0].get("sound_name")}


def _check_3_multi_slider_isolation_and_sound():
    """Verify dragging Slider A does NOT mark Slider B dragging or fire Slider B sound/onChangeEnd."""
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        pr = hl.pyreact
        from oreui.components.inputs import OreSlider

        events = []

        @pr.Component
        def TestSlidersScreen():
            v1, set_v1 = pr.use_state(20)
            v2, set_v2 = pr.use_state(60)
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=20, gap=16),
                children=[
                    OreSlider(
                        title="SliderA",
                        value=v1,
                        minValue=0,
                        maxValue=100,
                        step=10,
                        onChange=lambda v: (set_v1(v), events.append(("A_change", v))),
                        onChangeEnd=lambda v: events.append(("A_end", v)),
                    ),
                    OreSlider(
                        title="SliderB",
                        value=v2,
                        minValue=0,
                        maxValue=100,
                        step=10,
                        onChange=lambda v: (set_v2(v), events.append(("B_change", v))),
                        onChangeEnd=lambda v: events.append(("B_end", v)),
                    ),
                ],
            )

        hl.push_element(TestSlidersScreen(), settle_frames=6)
        sliders = hl.find_nodes(
            lambda n: n.get("type") == "slider" and _is_effectively_visible(n)
        )
        assert len(sliders) == 2, "Expected 2 native sliders, found %d" % len(sliders)
        sa = sliders[0]
        gx, gy, w, h = _node_rect_logical(sa)
        x_start, y_mid = hl.logical_to_phys(gx + w * 0.25, gy + h * 0.5)
        x_end, _ = hl.logical_to_phys(gx + w * 0.75, gy + h * 0.5)

        hl.clear_sounds()
        hl.drag_phys(x_start, y_mid, x_end, y_mid, steps=6, settle_frames=3)
        snds = hl.sounds()

        a_changes = [e for e in events if e[0] == "A_change"]
        a_ends = [e for e in events if e[0] == "A_end"]
        b_events = [e for e in events if e[0].startswith("B_")]
        assert len(a_changes) >= 1, "Expected Slider A onChange events, got %r" % (events,)
        assert len(a_ends) == 1, "Expected exactly 1 Slider A onChangeEnd, got %r" % (events,)
        assert len(b_events) == 0, "Slider B cross-talk detected: %r" % (b_events,)
        assert len(snds) == 1, "Expected exactly 1 commit sound on Slider A release, got %d: %r" % (len(snds), snds)
        return {"a_final": a_ends[-1][1], "sounds": len(snds)}


def _check_4_scroll_wheel_and_page_cache():
    """Verify Settings scroll wheel advances without resetting and tab switch keeps OrePageCache alive."""
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        hl.push_board("settings_acc", settle_frames=8)

        # Find visible scroll_view nodes (right content pane is wider than left sidebar)
        svs = hl.find_nodes(
            lambda n: n.get("type") == "scroll_view"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[2] >= 200.0
        )
        assert len(svs) >= 1, "Expected visible right-pane scroll_view on settings_acc"
        right_sv = sorted(svs, key=lambda n: -_node_rect_logical(n)[2])[0]
        sv_path = right_sv["path"]
        cx, cy = hl.node_center_phys(right_sv)

        top_scr = hl.session.context.get_top_screen()
        sv_ctrl = top_scr.GetBaseUIControl(sv_path).asScrollView()
        pos0 = sv_ctrl.GetScrollViewPos()

        # Wheel down twice; scroll pos MUST increase and NOT reset back to 0!
        hl.wheel_phys(cx, cy, -3.0, settle_frames=2)
        pos1 = sv_ctrl.GetScrollViewPos()
        hl.wheel_phys(cx, cy, -3.0, settle_frames=2)
        pos2 = sv_ctrl.GetScrollViewPos()
        assert pos1 > pos0, "Wheel down did not scroll right pane (pos0=%.2f, pos1=%.2f)" % (pos0, pos1)
        assert pos2 >= pos1, "Second wheel down regressed/reset scroll pos (pos1=%.2f, pos2=%.2f)" % (pos1, pos2)

        # Click another sidebar tab (e.g. second visible nav button on left half), then click back to first
        nav_btns = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[0] < 160.0
            and _node_rect_logical(n)[1] >= 24.0
            and _node_rect_logical(n)[2] >= 80.0
        )
        nav_btns.sort(key=lambda n: _node_rect_logical(n)[1])
        assert len(nav_btns) >= 2, "Expected >=2 sidebar nav buttons, found %d" % len(nav_btns)
        b0x, b0y = hl.node_center_phys(nav_btns[0])
        b1x, b1y = hl.node_center_phys(nav_btns[1])

        hl.click_phys(b1x, b1y, settle_frames=4)
        # Original accessibility scroll_view MUST still exist in tree (cached, NOT destroyed!)
        assert hl.node_by_path(sv_path) is not None, (
            "Tab switch destroyed cached scroll_view %s (OrePageCache broken!)" % sv_path
        )
        hl.click_phys(b0x, b0y, settle_frames=4)
        assert hl.node_by_path(sv_path) is not None, "Returning to original tab lost cached scroll_view"

        return {"sv_path": sv_path, "scroll_pos": [round(pos0, 2), round(pos1, 2), round(pos2, 2)]}


def _check_m1_1_button_states_and_hover_sound():
    """M1.1: Preview hover lock + move-out cancel + click 1 sound + hoverSound/onHoverChange + disabled."""
    r1 = _check_1_preview_hover_lock()
    r2 = _check_2_button_press_cancel_and_single_sound()
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        pr = hl.pyreact
        from oreui.components.button import OreButton
        hover_log = []

        @pr.Component
        def HoverBtnScreen():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=20),
                children=[
                    OreButton(
                        label="HoverAudio",
                        role="primary",
                        hoverSound="random.pop",
                        onHoverChange=lambda h: hover_log.append(bool(h)),
                        onClick=lambda: None,
                    ),
                ],
            )

        hl.push_element(HoverBtnScreen(), settle_frames=6)
        btns = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[2] >= 30.0
        )
        assert len(btns) >= 1
        cx, cy = hl.node_center_phys(btns[0])
        hl.clear_sounds()
        hl.hover_phys(cx, cy, settle_frames=1)
        snds = hl.sounds()
        assert hover_log == [True], "Expected hover-in True, got %r" % (hover_log,)
        assert len(snds) == 1 and "random_pop" in str(snds[0].get("sound_name", "")), (
            "Expected 1 hoverSound random_pop, got %r" % (snds,)
        )
        hl.hover_phys(1200.0, 680.0, settle_frames=1)
        assert hover_log == [True, False], "Expected hover-out False, got %r" % (hover_log,)
    return {"preview_lock": r1, "button_click": r2, "hover_log": hover_log}


def _check_m1_2_slider_f32_isolation_and_step_end():
    """M1.2: Real Settings Audio f32 isolation (1 sound, NOT 6!), unit '%' preserved, + OreStepSlider onChangeEnd."""
    r_iso = _check_3_multi_slider_isolation_and_sound()

    # 1. Settings Audio tab: multiple f32-sensitive sliders (100%, 70%, 85%, 80%)
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        hl.push_board("settings_acc", props={"initialCategory": "audio"}, settle_frames=8)
        top = hl.session.context.get_top_screen()
        sliders = hl.find_nodes(
            lambda n: n.get("type") == "slider"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[2] >= 40.0
            and _node_rect_logical(n)[1] >= 24.0
            and _node_rect_logical(n)[1] < 320.0
        )
        sliders.sort(key=lambda n: _node_rect_logical(n)[1])
        assert len(sliders) >= 3, "Expected >=3 visible audio sliders, got %d" % len(sliders)
        s0, s1 = sliders[0], sliders[1]
        s1_before = top._ore_slider_records[s1["path"]]["domain_value"]
        gx, gy, w, h = _node_rect_logical(s0)
        x75, ym = hl.logical_to_phys(gx + w * 0.75, gy + h * 0.5)
        x25, _ = hl.logical_to_phys(gx + w * 0.25, gy + h * 0.5)

        hl.clear_sounds()
        hl.drag_phys(x75, ym, x25, ym, steps=5, settle_frames=3)
        snds = hl.sounds()
        s0_after = top._ore_slider_records[s0["path"]]["domain_value"]
        s1_after = top._ore_slider_records[s1["path"]]["domain_value"]
        assert abs(s0_after - 100.0) > 10.0, "Master volume slider did not move: %r" % (s0_after,)
        assert abs(s1_after - s1_before) < 1e-3, "Sibling Music slider drifted: %r -> %r" % (s1_before, s1_after)
        assert len(snds) == 1, (
            "Expected EXACTLY 1 commit sound on Settings Audio drag (f32 guard!), got %d: %r"
            % (len(snds), snds)
        )
        # Verify `_format_setting_slider_value` preserved the '%' suffix!
        from oreui.templates.settings_screen import _format_setting_slider_value
        fmt_pct = _format_setting_slider_value(25.0, "100%")
        fmt_chunks = _format_setting_slider_value(8.0, "12 区块")
        assert fmt_pct == "25%", "Expected '25%%', got %r" % (fmt_pct,)
        assert fmt_chunks == "8 区块", "Expected '8 区块', got %r" % (fmt_chunks,)

    # 2. OreStepSlider forwards onChangeEnd with mapped domain value
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        pr = hl.pyreact
        from oreui.components.inputs import OreStepSlider
        step_ends = []

        @pr.Component
        def StepScreen():
            v, set_v = pr.use_state("low")
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=20),
                children=[
                    OreStepSlider(
                        title="Quality",
                        options=[("Low", "low"), ("Med", "med"), ("High", "high")],
                        value=v,
                        onChange=set_v,
                        onChangeEnd=lambda val: step_ends.append(val),
                    ),
                ],
            )

        hl.push_element(StepScreen(), settle_frames=6)
        sls = hl.find_nodes(lambda n: n.get("type") == "slider" and _is_effectively_visible(n))
        assert len(sls) == 1
        gx, gy, w, h = _node_rect_logical(sls[0])
        x0, ym = hl.logical_to_phys(gx + w * 0.1, gy + h * 0.5)
        x1, _ = hl.logical_to_phys(gx + w * 0.9, gy + h * 0.5)
        hl.drag_phys(x0, ym, x1, ym, steps=4, settle_frames=2)
        assert step_ends == ["high"], "OreStepSlider did not forward mapped onChangeEnd: %r" % (step_ends,)

    return {"iso": r_iso, "audio_master_after": s0_after, "audio_sounds": len(snds), "step_ends": step_ends}


def _check_m1_3_dropdown_portal_and_inline():
    """M1.3: Hosted OrePortalHost dropdown (open/scrim-dismiss/select/initial-open) + inline scrim dismiss."""
    # 1. Hosted mode (with OrePortalHost) including initially-open mount-race check + 12-item scroll bound
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        pr = hl.pyreact
        from oreui.components.inputs import OreDropdown
        from oreui.core._portal import OrePortalHost, _PORTAL_ENTRIES
        picked = []

        opts_12 = [{"value": "v%d" % i, "label": "Opt %d" % i} for i in range(12)]

        @pr.Component
        def HostedDDScreen():
            val, set_val = pr.use_state("v0")
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=[
                    pr.Panel(
                        style=pr.Style(width="100%", height="100%", padding=30),
                        children=[
                            OreDropdown(
                                label="LongDD",
                                value=val,
                                defaultOpen=True,
                                options=opts_12,
                                onChange=lambda v: (set_val(v), picked.append(v)),
                            ),
                        ],
                    ),
                    OrePortalHost(),
                ],
            )

        hl.push_element(HostedDDScreen(), settle_frames=8)
        assert len(_PORTAL_ENTRIES) == 1, "Initially-open OreDropdown failed to teleport into OrePortalHost: %r" % (_PORTAL_ENTRIES,)
        dd_boxes = hl.find_nodes(lambda n: n.get("name", "").startswith("dd_box__") and _is_effectively_visible(n))
        assert len(dd_boxes) == 1, "Expected 1 visible dd_box, got %d" % len(dd_boxes)
        box_h = _node_rect_logical(dd_boxes[0])[3]
        assert box_h <= 150.5, "Long dropdown menu height %.1f exceeded 150px cap" % box_h

        # Click outside (top-left corner (10, 10) physical) -> MUST dismiss via dd_scrim!
        hl.click_phys(10.0, 10.0, settle_frames=3)
        assert len(_PORTAL_ENTRIES) == 0, "Outside click failed to dismiss hosted dropdown: %r" % (_PORTAL_ENTRIES,)

        # Re-open by clicking trigger, then click an option
        trig = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[2] >= 100.0
        )[0]
        tx, ty = hl.node_center_phys(trig)
        hl.click_phys(tx, ty, settle_frames=4)
        assert len(_PORTAL_ENTRIES) == 1, "Re-opening hosted dropdown failed"
        opt_btns = hl.find_nodes(
            lambda n: n.get("name", "").startswith("dd_opt_1__") and _is_effectively_visible(n)
        )
        assert len(opt_btns) == 1, "Expected dd_opt_1 inside portal menu"
        ox, oy = hl.node_center_phys(opt_btns[0])
        hl.clear_sounds()
        hl.click_phys(ox, oy, settle_frames=4)
        assert picked == ["v1"], "Selecting option 1 failed: %r" % (picked,)
        assert len(_PORTAL_ENTRIES) == 0, "Selecting option did not close dropdown"
        assert len(hl.sounds()) == 1, "Expected 1 sound on option select, got %r" % (hl.sounds(),)

    # 2. Unhosted inline fallback (NO OrePortalHost) -> outside click MUST STILL dismiss!
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        pr = hl.pyreact
        from oreui.components.inputs import OreDropdown

        @pr.Component
        def InlineDDScreen():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=40),
                children=[
                    OreDropdown(
                        label="InlineDD",
                        defaultValue="a",
                        options=[("A", "a"), ("B", "b")],
                    ),
                ],
            )

        hl.push_element(InlineDDScreen(), settle_frames=6)
        trig = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[2] >= 100.0
        )[0]
        tx, ty = hl.node_center_phys(trig)
        hl.click_phys(tx, ty, settle_frames=4)
        boxes_open = hl.find_nodes(lambda n: n.get("name", "").startswith("dd_box__") and _is_effectively_visible(n))
        assert len(boxes_open) == 1, "Inline dropdown did not open"
        # Click far outside trigger/menu at (10, 10) physical
        hl.click_phys(10.0, 10.0, settle_frames=4)
        boxes_closed = hl.find_nodes(lambda n: n.get("name", "").startswith("dd_box__") and _is_effectively_visible(n))
        assert len(boxes_closed) == 0, "Outside click failed to dismiss UNHOSTED inline dropdown!"

    return {"hosted_picked": picked, "long_box_h": box_h, "inline_dismiss": True}


def _check_m1_4_selection_controls():
    """M1.4: Switch, HardcoreSwitch sound, labelled Checkbox/Radio native hover, RadioGroup, Segmented."""
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        pr = hl.pyreact
        from oreui.components.selection import (
            HardcoreSwitch,
            OreCheckbox,
            OreRadioGroup,
            OreSegmentedControl,
            OreSwitch,
        )
        log = []

        @pr.Component
        def SelScreen():
            sw, set_sw = pr.use_state(False)
            hc, set_hc = pr.use_state(False)
            cb, set_cb = pr.use_state(False)
            rad, set_rad = pr.use_state("a")
            seg, set_seg = pr.use_state("s1")
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=16, gap=8),
                children=[
                    OreSwitch(checked=sw, onChange=lambda v: (set_sw(v), log.append(("sw", v)))),
                    HardcoreSwitch(checked=hc, onChange=lambda v: (set_hc(v), log.append(("hc", v)))),
                    OreCheckbox(checked=cb, label="CheckRow", onChange=lambda v: (set_cb(v), log.append(("cb", v)))),
                    OreRadioGroup(options=[("OptA", "a"), ("OptB", "b")], value=rad, onChange=lambda v: (set_rad(v), log.append(("rad", v)))),
                    OreSegmentedControl(options=[("S1", "s1"), ("S2", "s2")], value=seg, onChange=lambda v: (set_seg(v), log.append(("seg", v)))),
                ],
            )

        hl.push_element(SelScreen(), settle_frames=6)
        btns = hl.find_nodes(lambda n: n.get("type") == "button" and _is_effectively_visible(n) and _node_rect_logical(n)[2] >= 12.0)
        btns.sort(key=lambda n: (_node_rect_logical(n)[1], _node_rect_logical(n)[0]))
        # Order top-to-bottom: sw(0), hc(1), cb(2), radio_0(3), radio_1(4), seg_0(5), seg_1(6)
        assert len(btns) >= 7, "Expected >=7 selection buttons, got %d" % len(btns)
        sw_b, hc_b, cb_b, r0_b, r1_b, seg0_b, seg1_b = btns[:7]

        # 1. Switch toggle + 1 sound
        hl.clear_sounds()
        hl.click_phys(*hl.node_center_phys(sw_b), settle_frames=2)
        assert ("sw", True) in log and len(hl.sounds()) == 1

        # 2. HardcoreSwitch emits ui.hardcore_enable
        hl.clear_sounds()
        hl.click_phys(*hl.node_center_phys(hc_b), settle_frames=2)
        hc_snds = hl.sounds()
        assert ("hc", True) in log and len(hc_snds) == 1 and "hardcore_enable" in str(hc_snds[0].get("sound_name", "")), (
            "Expected hardcore_enable sound, got %r" % (hc_snds,)
        )

        # 3. Labelled Checkbox MUST switch native /hover sprite visible on hover (indicatorSize fix!)
        cb_cx, cb_cy = hl.node_center_phys(cb_b)
        hl.hover_phys(cb_cx, cb_cy, settle_frames=1)
        cb_hover_node = hl.node_by_path(cb_b["path"] + "/hover")
        assert cb_hover_node is not None and _is_effectively_visible(cb_hover_node), (
            "Labelled OreCheckbox did not activate native /hover indicator!"
        )
        hl.click_phys(cb_cx, cb_cy, settle_frames=2)
        assert ("cb", True) in log

        # 4. RadioGroup click option B
        r1_cx, r1_cy = hl.node_center_phys(r1_b)
        hl.hover_phys(r1_cx, r1_cy, settle_frames=1)
        r1_hover = hl.node_by_path(r1_b["path"] + "/hover")
        assert r1_hover is not None and _is_effectively_visible(r1_hover), (
            "Labelled OreRadio did not activate native /hover indicator!"
        )
        hl.click_phys(r1_cx, r1_cy, settle_frames=2)
        assert ("rad", "b") in log

        # 5. SegmentedControl: identify seg_0 (active S1) and seg_1 (inactive S2) by key prefix!
        # (Selected segment has marginTop=2 so its Y is 2px lower than unselected segment!)
        seg0_b = [b for b in btns if b.get("name", "").startswith("seg_0__")][0]
        seg1_b = [b for b in btns if b.get("name", "").startswith("seg_1__")][0]
        hl.clear_sounds()
        hl.click_phys(*hl.node_center_phys(seg0_b), settle_frames=2)
        assert len(hl.sounds()) == 0, "Clicking already-selected segment emitted sound: %r" % (hl.sounds(),)
        hl.click_phys(*hl.node_center_phys(seg1_b), settle_frames=2)
        assert ("seg", "s2") in log and len(hl.sounds()) == 1

        return {"events": log}


def _check_m1_5_textfield_searchbar_readonly():
    """M1.5: OreTextField maxLength + readOnly/disabled zero-edit_box + OreSearchBar clear button."""
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        pr = hl.pyreact
        from oreui.components.inputs import OreSearchBar, OreTextField
        cleared = []

        @pr.Component
        def InputScreen():
            t1, set_t1 = pr.use_state("")
            q, set_q = pr.use_state("abc")
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=16, gap=10),
                children=[
                    OreTextField(value=t1, maxLength=5, placeholder="max5", onChange=set_t1),
                    OreTextField(value="locked", disabled=True),
                    OreTextField(value="readonly", readOnly=True),
                    OreSearchBar(value=q, onChange=set_q, onClear=lambda: cleared.append(True)),
                ],
            )

        hl.push_element(InputScreen(), settle_frames=6)
        edit_boxes = hl.find_nodes(lambda n: n.get("type") == "edit_box" and _is_effectively_visible(n))
        # Only 2 editable inputs (OreTextField #1 + OreSearchBar); disabled & readOnly MUST NOT mount edit_box!
        assert len(edit_boxes) == 2, "Expected exactly 2 visible edit_box controls (readonly/disabled isolated), got %d" % len(edit_boxes)
        edit_boxes.sort(key=lambda n: _node_rect_logical(n)[1])
        tf1 = edit_boxes[0]
        cx, cy = hl.node_center_phys(tf1)
        hl.click_phys(cx, cy, settle_frames=1)
        for ch in "ABCDEFG":
            hl.session.key_press(ord(ch), True, text=ch)
            hl.session.key_press(ord(ch), False)
        hl.step_frames(2)
        top = hl.session.context.get_top_screen()
        typed = top.GetBaseUIControl(tf1["path"]).asTextEditBox().GetEditText()
        assert typed == "ABCDE", "maxLength=5 failed: got %r" % (typed,)

        # Click OreSearchBar Clear button (rightmost small button near search bar)
        search_eb = edit_boxes[1]
        sy = _node_rect_logical(search_eb)[1]
        clr_btns = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and abs(_node_rect_logical(n)[1] - sy) <= 8.0
            and _node_rect_logical(n)[2] <= 20.0
        )
        assert len(clr_btns) == 1, "Expected 1 clear button on non-empty OreSearchBar, got %d" % len(clr_btns)
        hl.click_phys(*hl.node_center_phys(clr_btns[0]), settle_frames=3)
        assert cleared == [True], "OreSearchBar onClear did not fire"
        return {"typed": typed, "cleared": True}


def _check_m1_6_scroll_pc_and_touch():
    """M1.6: PC scroll wheel + OrePageCache + Touch mode branch & zero passive hover."""
    r_pc = _check_4_scroll_wheel_and_page_cache()
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}, touch_mode=True) as hl:
        hl.push_board("settings_acc", settle_frames=8)
        touch_svs = hl.find_nodes(
            lambda n: n.get("type") == "scroll_view"
            and _is_effectively_visible(n)
            and "/scroll_touch/" in n.get("path", "")
        )
        assert len(touch_svs) >= 1, "Touch mode did not mount /scroll_touch/scroll_view!"
        # Hovering a button in Touch mode MUST NOT activate /hover sprite
        btns = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[2] >= 60.0
            and _node_rect_logical(n)[1] >= 30.0
        )
        assert len(btns) >= 1
        bx, by = hl.node_center_phys(btns[0])
        hl.hover_phys(bx, by, settle_frames=1)
        hnode = hl.node_by_path(btns[0]["path"] + "/hover")
        assert hnode is None or not _is_effectively_visible(hnode), (
            "Touch mode wrongly activated passive /hover on pointer move!"
        )
    return {"pc": r_pc, "touch_sv_count": len(touch_svs)}


def _check_m1_7_overlays_blocking_drawer_esc():
    """M1.7: Modal touch-shield blocks background button + Drawer audio/disableSound + 5-tier Esc."""
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        pr = hl.pyreact
        from oreui.components.button import OreButton
        from oreui.components.overlays import OreDrawer, OreModal
        from oreui.core._portal import OrePortalHost, use_navigation_stack

        bg_clicks = []
        modal_closed = []
        drawer_closed = []

        @pr.Component
        def OverlayScreen():
            use_navigation_stack(allow_navigator_pop=False)
            m_open, set_m = pr.use_state(True)
            d_open, set_d = pr.use_state(False)
            return pr.Panel(
                style=pr.Style(width="100%", height="100%"),
                children=[
                    OreButton(
                        label="BgDanger",
                        role="destructive",
                        onClick=lambda: bg_clicks.append("bg"),
                        style=pr.Style(position=pr.Position.absolute, left=10, top=10, width=100, height=30),
                    ),
                    OreButton(
                        label="OpenDrawer",
                        role="primary",
                        onClick=lambda: set_d(True),
                        style=pr.Style(position=pr.Position.absolute, left=10, top=60, width=100, height=30),
                    ),
                    OreModal(
                        open=m_open,
                        title="BlockTest",
                        closeOnScrim=False,
                        onClose=lambda: (set_m(False), modal_closed.append("esc")),
                        usePortal=True,
                        inline=False,
                    ),
                    OreDrawer(
                        open=d_open,
                        title="SideDrawer",
                        onClose=lambda: (set_d(False), drawer_closed.append("closed")),
                        usePortal=True,
                        inline=False,
                    ),
                    OrePortalHost(),
                ],
            )

        hl.push_element(OverlayScreen(), settle_frames=8)
        # Click directly on top of BgDanger (logical (60, 25) -> phys (120, 50)) while modal is open
        hl.click_phys(120.0, 50.0, settle_frames=3)
        assert bg_clicks == [], "Modal scrim leaked click through to background button!"
        assert modal_closed == [], "closeOnScrim=False modal closed on scrim click!"

        # Press Esc (release edge) -> closes modal via 5-tier stack!
        hl.session.key_press(27, True)
        hl.session.key_press(27, False)
        hl.step_frames(3)
        assert modal_closed == ["esc"], "Esc did not dismiss modal: %r" % (modal_closed,)

        # Click OpenDrawer -> emits ui.drawer_open; click scrim -> emits ui.drawer_close
        hl.clear_sounds()
        hl.click_phys(120.0, 150.0, settle_frames=4)
        open_snds = [str(s.get("sound_name", "")) for s in hl.sounds()]
        assert any("drawer_open" in s for s in open_snds), "Expected drawer_open sound, got %r" % (open_snds,)
        hl.clear_sounds()
        hl.click_phys(40.0, 300.0, settle_frames=4)
        close_snds = [str(s.get("sound_name", "")) for s in hl.sounds()]
        assert drawer_closed == ["closed"], "Drawer scrim click did not close drawer"
        assert any("drawer_close" in s for s in close_snds), "Expected drawer_close sound, got %r" % (close_snds,)

    return {"bg_clicks": bg_clicks, "modal_closed": modal_closed, "drawer_closed": drawer_closed}


def _check_m1_8_unmount_zero_leaks():
    """M1.8: Screen teardown leaves zero dangling button/slider/portal/modal/dropdown entries."""
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        pr = hl.pyreact
        from oreui.components.button import OreButton
        from oreui.components.inputs import OreDropdown, OreSlider
        from oreui.components.overlays import OreModal
        from oreui.core._portal import (
            OrePortalHost,
            _DROPDOWN_STACK,
            _MODAL_STACK,
            _PORTAL_ENTRIES,
        )

        @pr.Component
        def BaseScreen():
            return pr.Panel(style=pr.Style(width="100%", height="100%"))

        @pr.Component
        def LeakCheckScreen():
            return pr.Panel(
                style=pr.Style(width="100%", height="100%", padding=12, gap=8),
                children=[
                    OreButton(label="B", onClick=lambda: None),
                    OreSlider(title="S", value=50, minValue=0, maxValue=100),
                    OreDropdown(defaultOpen=True, options=[("A", "a"), ("B", "b")]),
                    OreModal(open=True, title="M", onClose=lambda: None, usePortal=True, inline=False),
                    OrePortalHost(),
                ],
            )

        hl.push_element(BaseScreen(), settle_frames=4)
        hl.push_element(LeakCheckScreen(), settle_frames=6)
        assert len(_PORTAL_ENTRIES) >= 1 and len(_MODAL_STACK) >= 1 and len(_DROPDOWN_STACK) >= 1

        pr.navigator.pop()
        hl.step_frames(6)
        assert len(_PORTAL_ENTRIES) == 0, "Leaked _PORTAL_ENTRIES after pop: %r" % (_PORTAL_ENTRIES,)
        assert len(_MODAL_STACK) == 0, "Leaked _MODAL_STACK after pop: %r" % (_MODAL_STACK,)
        assert len(_DROPDOWN_STACK) == 0, "Leaked _DROPDOWN_STACK after pop: %r" % (_DROPDOWN_STACK,)
    return {"leaks": 0}


def _check_m2_1_settings_flows():
    """M2.1: Settings Accessibility reset confirmation modal (cancel & confirm) + in-game tabs."""
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        hl.push_board("settings_acc", props={"initialCategory": "accessibility"}, settle_frames=8)
        from oreui.core._portal import _MODAL_STACK

        # Scroll down to reach Reset button at bottom of Accessibility tab
        svs = hl.find_nodes(
            lambda n: n.get("type") == "scroll_view"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[2] >= 200.0
        )
        right_sv = sorted(svs, key=lambda n: -_node_rect_logical(n)[2])[0]
        top = hl.session.context.get_top_screen()
        top.GetBaseUIControl(right_sv["path"]).asScrollView().SetScrollViewPercentValue(100.0)
        hl.step_frames(3)

        # Locate the Reset action button at the very bottom of Accessibility scroll content
        # (exclude SegmentedControl `seg_` buttons; Reset is a standard 24px OreButton at max Y)
        reset_btns = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and not n.get("name", "").startswith("seg_")
            and _node_rect_logical(n)[0] >= 210.0
            and _node_rect_logical(n)[2] >= 65.0
            and 22.0 <= _node_rect_logical(n)[3] <= 26.0
            and 24.0 <= _node_rect_logical(n)[1] <= 345.0
        )
        reset_btns.sort(key=lambda n: -_node_rect_logical(n)[1])
        assert len(reset_btns) >= 1, "Could not locate Reset button at bottom of Settings Accessibility"
        hl.click_phys(*hl.node_center_phys(reset_btns[0]), settle_frames=4)
        assert len(_MODAL_STACK) >= 1, (
            "Clicking Reset (%s @ %r) did not open confirmation modal!"
            % (reset_btns[0].get("path"), _node_rect_logical(reset_btns[0]))
        )
        # Dismiss with Esc
        hl.session.key_press(27, True)
        hl.session.key_press(27, False)
        hl.step_frames(3)
        assert len(_MODAL_STACK) == 0, "Esc did not close Settings reset confirmation modal"

    # In-game Settings boot & tab switching
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        hl.push_board("settings_ingame", settle_frames=8)
        navs = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[0] < 180.0
            and _node_rect_logical(n)[1] >= 24.0
            and _node_rect_logical(n)[2] >= 80.0
        )
        navs.sort(key=lambda n: _node_rect_logical(n)[1])
        assert len(navs) >= 4, "Expected >=4 in-game sidebar tabs, got %d" % len(navs)
        for nb in navs[1:4]:
            hl.click_phys(*hl.node_center_phys(nb), settle_frames=3)
    return {"reset_modal": True, "ingame_tabs_switched": 3}


def _check_m2_2_edit_world_flows():
    """M2.2: EditWorld Advanced switches + General tab + ResourcePacks tab switching."""
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        hl.push_board("edit_world_adv", settle_frames=8)
        # Toggle a visible switch on EditWorld Advanced (width == 30, height == 16)
        switches = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and abs(_node_rect_logical(n)[2] - 30.0) <= 1.0
            and abs(_node_rect_logical(n)[3] - 16.0) <= 1.0
            and _node_rect_logical(n)[1] >= 40.0
            and _node_rect_logical(n)[1] <= 320.0
        )
        assert len(switches) >= 2, "Expected >=2 visible switches on EditWorld Advanced, got %d" % len(switches)
        hl.clear_sounds()
        hl.click_phys(*hl.node_center_phys(switches[0]), settle_frames=3)
        assert len(hl.sounds()) == 1, "Expected 1 sound toggling EditWorld switch, got %r" % (hl.sounds(),)

        # Switch sidebar tab inside EditWorld
        navs = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and n.get("name", "").startswith("sm_item_")
        )
        assert len(navs) >= 2, "Expected >=2 EditWorld sidebar sm_item_ tabs, got %d" % len(navs)
        hl.click_phys(*hl.node_center_phys(navs[0]), settle_frames=4)

    # EditWorld General tab: scroll to bottom and trigger Delete World destructive confirm modal
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        hl.push_board("edit_world_gen", settle_frames=8)
        from oreui.core._portal import _MODAL_STACK
        svs = hl.find_nodes(
            lambda n: n.get("type") == "scroll_view"
            and _is_effectively_visible(n)
            and _node_rect_logical(n)[2] >= 200.0
        )
        assert len(svs) >= 1, "Expected right-pane scroll_view on EditWorld General"
        top = hl.session.context.get_top_screen()
        top.GetBaseUIControl(svs[0]["path"]).asScrollView().SetScrollViewPercentValue(100.0)
        hl.step_frames(3)
        del_btns = hl.find_nodes(
            lambda n: n.get("type") == "button"
            and _is_effectively_visible(n)
            and any(
                "btn_destructive" in str(ch.get("texture", ""))
                for ch in (n.get("children") or ())
            )
        )
        assert len(del_btns) >= 1, "Could not locate destructive Delete World button on EditWorld General"
        hl.click_phys(*hl.node_center_phys(del_btns[0]), settle_frames=4)
        assert len(_MODAL_STACK) >= 1, "Clicking Delete World did not open OreConfirmModal!"
        hl.session.key_press(27, True)
        hl.session.key_press(27, False)
        hl.step_frames(3)
        assert len(_MODAL_STACK) == 0, "Esc did not dismiss Delete World confirmation modal"

    # Resource packs tab mounts cleanly and switches Active / Available tabs
    with OreUiHeadlessSession(res={"phys_width": 1280, "phys_height": 720, "gui_scale": 2.0}) as hl:
        hl.push_board("edit_world_packs", settle_frames=8)
        tabs = hl.find_nodes(
            lambda n: n.get("name", "").startswith("tab_")
            and n.get("type") == "button"
            and _is_effectively_visible(n)
        )
        assert len(tabs) >= 2, "Expected >=2 pack tabs on edit_world_packs, got %d" % len(tabs)
        hl.clear_sounds()
        hl.click_phys(*hl.node_center_phys(tabs[1]), settle_frames=3)
        assert len(hl.sounds()) == 1, "Expected 1 sound switching pack tab, got %r" % (hl.sounds(),)
    return {"adv_switch_ok": True, "packs_tab_switch_ok": True}


SUITES = {
    "m0_smoke": [
        ("1_preview_hover_lock", _check_1_preview_hover_lock),
        ("2_button_press_cancel_sound", _check_2_button_press_cancel_and_single_sound),
        ("3_multi_slider_isolation_sound", _check_3_multi_slider_isolation_and_sound),
        ("4_scroll_wheel_and_page_cache", _check_4_scroll_wheel_and_page_cache),
    ],
    "m1_core": [
        ("m1_1_button_states_hover_sound", _check_m1_1_button_states_and_hover_sound),
        ("m1_2_slider_f32_iso_step_end", _check_m1_2_slider_f32_isolation_and_step_end),
        ("m1_3_dropdown_portal_inline", _check_m1_3_dropdown_portal_and_inline),
        ("m1_4_selection_controls", _check_m1_4_selection_controls),
        ("m1_5_textfield_searchbar_ro", _check_m1_5_textfield_searchbar_readonly),
        ("m1_6_scroll_pc_and_touch", _check_m1_6_scroll_pc_and_touch),
        ("m1_7_overlays_blocking_esc", _check_m1_7_overlays_blocking_drawer_esc),
        ("m1_8_unmount_zero_leaks", _check_m1_8_unmount_zero_leaks),
    ],
    "m2_flows": [
        ("m2_1_settings_flows", _check_m2_1_settings_flows),
        ("m2_2_edit_world_flows", _check_m2_2_edit_world_flows),
    ],
}
SUITES["all"] = SUITES["m1_core"] + SUITES["m2_flows"]


def _run_board_inspect(args):
    res = _parse_res(args.res)
    out_dir = args.out_dir
    _ensure_dirs(out_dir)
    with OreUiHeadlessSession(
        res=res,
        touch_mode=args.touch,
        animations_enabled=args.animations,
        headless_repo=args.headless_repo,
        pyreact_repo=args.pyreact_repo,
        game_data_root=args.game_data_root,
    ) as hl:
        hl.push_board(args.board, settle_frames=args.settle_frames)
        png_path = os.path.join(out_dir, "%s.png" % args.board)
        tree_path = os.path.join(out_dir, "%s_tree.json" % args.board)
        sounds_path = os.path.join(out_dir, "%s_sounds.json" % args.board)

        hl.render_png(png_path)
        tree = hl.dump_tree()
        with io.open(tree_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(tree, ensure_ascii=False, indent=2).decode("utf-8"))
        snds = hl.sounds()
        with io.open(sounds_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(snds, ensure_ascii=False, indent=2).decode("utf-8"))

        report = {
            "board": args.board,
            "res": res,
            "png": png_path,
            "sounds": len(snds),
        }
        if args.ref_png:
            from mcui_headless.compat import to_utf8_str
            montage = os.path.join(out_dir, "%s_diff_montage.png" % args.board)
            diff = hl.session.diff_png(
                to_utf8_str(_to_unicode_path(args.ref_png)),
                montage_out_path=to_utf8_str(_to_unicode_path(montage)),
                actual_png_path=to_utf8_str(_to_unicode_path(png_path)),
                threshold=int(args.threshold),
            )
            report["diff_global"] = (diff or {}).get("global")
            report["worst_controls"] = ((diff or {}).get("per_control") or [])[:5]
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Python 2.7 L1 headless verifier for pyreact-ore-ui (backed by pyreact-headless-mcui)"
    )
    parser.add_argument("--suite", default="", help="Built-in suite: m0_smoke")
    parser.add_argument("--board", default="", help="Ad-hoc showcase board ID to render/inspect")
    parser.add_argument("--res", default="1280x720@2", help="Resolution WxH@S (default 1280x720@2)")
    parser.add_argument("--touch", action="store_true", help="Run in touch input mode")
    parser.add_argument("--animations", action="store_true", help="Enable animations")
    parser.add_argument("--settle-frames", type=int, default=8)
    parser.add_argument("--out-dir", default=os.path.join(_OREUI_REPO, ".runtime", "headless_verify"))
    parser.add_argument("--ref-png", default="", help="Optional reference PNG for strict diff")
    parser.add_argument("--threshold", type=int, default=2)
    parser.add_argument("--headless-repo", default=_DEFAULT_HEADLESS_REPO)
    parser.add_argument("--pyreact-repo", default=_DEFAULT_PYREACT_REPO)
    parser.add_argument("--game-data-root", default=_DEFAULT_GAME_DATA)
    args = parser.parse_args(argv)

    if args.board:
        return _run_board_inspect(args)

    suite_name = args.suite or "m0_smoke"
    checks = SUITES.get(suite_name)
    if not checks:
        sys.stderr.write("Unknown suite %r (available: %r)\n" % (suite_name, sorted(SUITES.keys())))
        return 2

    passed = 0
    failed = 0
    for name, fn in checks:
        t0 = time.time()
        try:
            detail = fn()
            dt_ms = (time.time() - t0) * 1000.0
            print("[PASS] %-36s (%6.1f ms) %s" % (name, dt_ms, json.dumps(detail, ensure_ascii=False)))
            passed += 1
        except Exception as exc:
            dt_ms = (time.time() - t0) * 1000.0
            import traceback
            print("[FAIL] %-36s (%6.1f ms) %s" % (name, dt_ms, exc))
            traceback.print_exc()
            failed += 1

    print("Summary: %d passed, %d failed" % (passed, failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
