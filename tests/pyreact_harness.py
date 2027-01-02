# -*- coding: utf-8 -*-
"""Layer A Offline PyreactMC Harness (runs real PyreactMC reconciler + layout + hooks in <0.1s).

Injects a thin, faithful `mock mod.client.extraClientApi` so PyreactMC's OWN
`reconciler.py`, `layout.py`, `renderer.py`, `hooks.py`, `primitives.py`, and
`style.py` execute unmodified against an in-memory JsonUI control tree!

Supports asserting:
  - Exact computed `(x, y, w, h)` frames & `zIndex` / `alpha` / `visible`
  - Every `SetSprite` texture path (cross-checked against `oreui.tokens.TEXTURES` & `resource_pack/`)
  - Every `SetImageAdaptionType("originNineSlice", lrtb)` 9-slice tuple
  - Every `SetText`, `SetTextColor`, `SetTextFontSize`, `SetSpriteColor`
  - Interactive Button `click()`, Input `set_text()`, Slider `set_value()`, and state re-renders!
"""
from __future__ import annotations

import builtins
import importlib.abc
import importlib.machinery
import os
import re
import sys
import types
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
PYREACT_ROOT = Path(os.environ.get("PYREACTMC_ROOT") or REPO_ROOT.parent / "PyreactMC").resolve()

# Py2 -> Py3 compatibility shims ONLY for running PyreactMC (Py2.7 source) in host Python 3 unit tests
if not hasattr(builtins, "unicode"):
    builtins.unicode = str  # type: ignore[attr-defined]
if not hasattr(builtins, "basestring"):
    builtins.basestring = str  # type: ignore[attr-defined]
if not hasattr(builtins, "long"):
    builtins.long = int  # type: ignore[attr-defined]

_PY2_PRINT_LINE_RE = re.compile(r'^([ \t]*)print[ \t]+(?!\()(.+)$', re.M)


def _translate_py2_pyreact_source(src: str) -> str:
    """Minimal in-memory Py2->Py3 transform solely for loading unmodified PyreactMC under Py3 tests."""
    # Handle multi-line `print "..." % (\n ...\n)` statements cleanly
    lines = src.splitlines(keepends=True)
    out: List[str] = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        m = re.match(r'^([ \t]*)print[ \t]+(?!\()(.+?)(\r?\n?)$', ln)
        if m:
            indent, expr, nl = m.group(1), m.group(2), m.group(3)
            depth = expr.count("(") - expr.count(")")
            buf = [expr]
            while depth > 0 and i + 1 < len(lines):
                i += 1
                nxt = lines[i].rstrip("\r\n")
                depth += nxt.count("(") - nxt.count(")")
                buf.append(nxt)
            joined = "\n".join(buf)
            out.append(f"{indent}print({joined}){nl}")
        else:
            out.append(ln)
        i += 1
    res = "".join(out)
    res = res.replace(".iteritems()", ".items()").replace(".itervalues()", ".values()").replace(".iterkeys()", ".keys()")
    return res


class _PyreactPy2Loader(importlib.abc.SourceLoader):
    def __init__(self, fullname: str, path: str):
        self.fullname = fullname
        self.path = path

    def get_filename(self, fullname: str) -> str:
        return self.path

    def get_data(self, path: str) -> bytes:
        raw = Path(path).read_text(encoding="utf-8")
        return _translate_py2_pyreact_source(raw).encode("utf-8")


class _PyreactPy2Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname: str, path, target=None):
        if fullname != "pyreact" and not fullname.startswith("pyreact."):
            return None
        parts = fullname.split(".")
        base = PYREACT_ROOT.joinpath(*parts)
        init_py = base / "__init__.py"
        mod_py = base.with_suffix(".py")
        if init_py.is_file():
            loader = _PyreactPy2Loader(fullname, str(init_py))
            spec = importlib.machinery.ModuleSpec(fullname, loader, is_package=True)
            spec.submodule_search_locations = [str(base)]
            return spec
        if mod_py.is_file():
            loader = _PyreactPy2Loader(fullname, str(mod_py))
            return importlib.machinery.ModuleSpec(fullname, loader, is_package=False)
        return None


def _patch_pyreact_for_py3_host() -> None:
    """Install in-memory Py2 loader for `pyreact.*` without modifying PyreactMC files on disk."""
    if not any(isinstance(f, _PyreactPy2Finder) for f in sys.meta_path):
        sys.meta_path.insert(0, _PyreactPy2Finder())


class MockControl(object):
    """In-memory fake ModSDK BaseUIControl + Image/Label/Button/Input/Slider/ScrollView adapters."""

    def __init__(self, host: "MockScreenNode", path: str, kind: str = "panel"):
        self.host = host
        self.path = path
        self.kind = kind
        self.size: Tuple[float, float] = (0.0, 0.0)
        self.position: Tuple[float, float] = (0.0, 0.0)
        self.visible: bool = True
        self.alpha: float = 1.0
        self.layer: int = 1
        self.max_size: Tuple[float, float] = (0.0, 0.0)
        # Label state
        self.text: str = ""
        self.text_color: Tuple[float, float, float] = (1.0, 1.0, 1.0)
        self.font_scale: float = 1.0
        self.line_padding: float = 0.0
        self.text_alignment: str = "left"
        self.text_shadow: bool = False
        # Image state
        self.sprite: str = "textures/ui/white_bg"
        self.sprite_color: Tuple[float, float, float] = (1.0, 1.0, 1.0)
        self.uv: Optional[Tuple[float, float]] = None
        self.uv_size: Optional[Tuple[float, float]] = None
        self.rotate_pivot: Optional[Tuple[float, float]] = None
        self.rotate_angle: float = 0.0
        self.grayscale: bool = False
        self.clip_ratio: float = 0.0
        self.image_adaption: Optional[str] = None
        self.nine_slice_data: Optional[Tuple[float, float, float, float]] = None
        # Button state
        self.touch_up_cb: Optional[Callable] = None
        self.touch_down_cb: Optional[Callable] = None
        self.touch_cancel_cb: Optional[Callable] = None
        self.touch_move_cb: Optional[Callable] = None
        self.touch_move_in_cb: Optional[Callable] = None
        self.touch_move_out_cb: Optional[Callable] = None
        self.touch_enabled: bool = True
        self.touch_params: Dict[str, Any] = {}
        # Input state
        self.edit_text: str = ""
        # Slider state
        self.slider_value: float = 0.0
        self.property_bag: Dict[str, Any] = {}
        # ScrollView state
        self.scroll_pos: float = 0.0
        # Item / PaperDoll state
        self.item_args: Optional[Tuple] = None
        self.paper_doll_params: Optional[Dict[str, Any]] = None
        self.children_order: List[str] = []

    # ---- BaseUIControl ----
    def SetVisible(self, visible, force_update=True):
        self.visible = bool(visible)

    def GetVisible(self):
        return self.visible

    def SetAlpha(self, alpha):
        self.alpha = float(alpha)

    def SetLayer(self, layer, sync_refresh=False, force_update=False):
        self.layer = int(layer)

    def SetSize(self, size, resize_children=True):
        self.size = (float(size[0]), float(size[1]))

    def GetSize(self):
        return self.size

    def SetPosition(self, pos):
        self.position = (float(pos[0]), float(pos[1]))

    def GetPosition(self):
        return self.position

    def GetGlobalPosition(self):
        # Accumulate parent offsets
        x, y = self.position
        parts = self.path.strip("/").split("/")
        for depth in range(len(parts) - 1, 0, -1):
            p_path = "/" + "/".join(parts[:depth])
            parent = self.host.controls.get(p_path)
            if parent is not None:
                x += parent.position[0]
                y += parent.position[1]
        return (x, y)

    def SetMaxSize(self, size):
        self.max_size = (float(size[0]), float(size[1]))

    def SetPropertyBag(self, bag):
        self.property_bag.update(bag)

    def GetChildByPath(self, rel_path):
        rel = rel_path.lstrip("/")
        full = self.path.rstrip("/") + "/" + rel
        return self.host.controls.get(full)

    def GetChildren(self):
        return [self.host.controls[p] for p in self.children_order if p in self.host.controls]

    # ---- Adapters ----
    def asLabel(self):
        return self if self.kind in ("label", "measure_label") else None

    def asImage(self):
        return self if self.kind == "image" else None

    def asButton(self):
        return self if self.kind == "button" else None

    def asTextEditBox(self):
        return self if self.kind == "input" else None

    def asSlider(self):
        return self if self.kind == "slider" else None

    def asScrollView(self):
        return self if self.kind == "scroll_view" else None

    def asItemRenderer(self):
        return self if self.kind == "item" else None

    def asNeteasePaperDoll(self):
        return self if self.kind == "paper_doll" else None

    # ---- LabelUIControl ----
    def SetText(self, text, sync_size=False):
        if isinstance(text, bytes):
            text = text.decode("utf-8", errors="replace")
        self.text = str(text)
        if sync_size:
            self._recompute_text_size()

    def _recompute_text_size(self):
        if not self.text:
            self.size = (0.0, 0.0)
            return
        scale = max(0.1, float(self.font_scale))
        # Deterministic Bedrock glyph metric model (ASCII ~6px, CJK ~10px at scale=1.0)
        lines = self.text.split("\n")
        max_w = self.max_size[0] if self.max_size[0] > 0 else 0.0
        wrapped_lines: List[float] = []
        for ln in lines:
            w = 0.0
            for ch in ln:
                cw = (10.0 if ord(ch) > 127 else 6.0) * scale
                if max_w > 0 and w + cw > max_w and w > 0:
                    wrapped_lines.append(w)
                    w = cw
                else:
                    w += cw
            wrapped_lines.append(w)
        total_w = max(wrapped_lines) if wrapped_lines else 0.0
        line_h = 10.0 * scale
        n_lines = max(1, len(wrapped_lines))
        total_h = n_lines * line_h + max(0, n_lines - 1) * float(self.line_padding)
        if self.text_shadow:
            total_w += 1.0
            total_h += 1.0
        self.size = (round(total_w, 2), round(total_h, 2))

    def SetTextColor(self, rgb):
        self.text_color = (float(rgb[0]), float(rgb[1]), float(rgb[2]))

    def SetTextFontSize(self, scale):
        self.font_scale = float(scale)

    def SetTextLinePadding(self, pad):
        self.line_padding = float(pad)

    def SetTextAlignment(self, align):
        self.text_alignment = str(align)

    def EnableTextShadow(self):
        self.text_shadow = True

    def DisableTextShadow(self):
        self.text_shadow = False

    # ---- ImageUIControl ----
    def SetSprite(self, path):
        self.sprite = str(path)

    def SetSpriteColor(self, rgb):
        self.sprite_color = (float(rgb[0]), float(rgb[1]), float(rgb[2]))

    def SetSpriteUV(self, uv):
        self.uv = (float(uv[0]), float(uv[1]))

    def SetSpriteUVSize(self, uv_size):
        self.uv_size = (float(uv_size[0]), float(uv_size[1]))

    def SetRotatePivot(self, pivot):
        self.rotate_pivot = (float(pivot[0]), float(pivot[1]))

    def Rotate(self, delta):
        self.rotate_angle += float(delta)

    def SetSpriteGray(self, gray):
        self.grayscale = bool(gray)

    def SetSpriteClipRatio(self, ratio):
        self.clip_ratio = float(ratio)

    def SetImageAdaptionType(self, adaption_type, data=None):
        self.image_adaption = str(adaption_type)
        if data is not None:
            self.nine_slice_data = (float(data[0]), float(data[1]), float(data[2]), float(data[3]))
        else:
            self.nine_slice_data = None
        return True

    # ---- ButtonUIControl ----
    def SetTouchEnable(self, enabled):
        self.touch_enabled = bool(enabled)

    def AddTouchEventParams(self, params):
        self.touch_params.update(params or {})

    def SetButtonTouchUpCallback(self, cb):
        self.touch_up_cb = cb

    def SetButtonTouchDownCallback(self, cb):
        self.touch_down_cb = cb

    def SetButtonTouchCancelCallback(self, cb):
        self.touch_cancel_cb = cb

    def SetButtonTouchMoveCallback(self, cb):
        self.touch_move_cb = cb

    def SetButtonTouchMoveInCallback(self, cb):
        self.touch_move_in_cb = cb

    def SetButtonTouchMoveOutCallback(self, cb):
        self.touch_move_out_cb = cb

    # ---- Input / Slider / Scroll / Item / PaperDoll ----
    def GetEditText(self):
        return self.edit_text

    def SetEditText(self, text):
        self.edit_text = str(text)

    def GetSliderValue(self):
        return self.slider_value

    def SetSliderValue(self, val):
        self.slider_value = float(val)

    def SetScrollViewPos(self, pos):
        self.scroll_pos = float(pos)

    def SetScrollViewPercentValue(self, pct):
        self.scroll_pos = float(pct)

    def GetScrollViewPos(self):
        return self.scroll_pos

    def SetUiItem(self, item_name, aux, enchant, user_data):
        self.item_args = (item_name, aux, enchant, user_data)

    def RenderEntity(self, params):
        self.paper_doll_params = dict(params)

    def RenderSkeletonModel(self, params):
        self.paper_doll_params = dict(params)

    def RenderBlockGeometryModel(self, params):
        self.paper_doll_params = dict(params)


class _MockBaseScreenNode(object):
    def __init__(self, namespace="test", name="test", param=None):
        self.namespace = namespace
        self.name = name
        self.param = param
        self.controls: Dict[str, MockControl] = {}
        self.screen_updates: int = 0
        self._init_root_templates(427.0, 240.0)

    def _register_ctrl(self, path: str, kind: str) -> MockControl:
        c = MockControl(self, path, kind)
        self.controls[path] = c
        parent_path = "/" + "/".join(path.strip("/").split("/")[:-1])
        if parent_path in self.controls and parent_path != path:
            if path not in self.controls[parent_path].children_order:
                self.controls[parent_path].children_order.append(path)
        return c

    def _init_root_templates(self, width: float, height: float) -> None:
        root = self._register_ctrl("/root", "panel")
        root.size = (float(width), float(height))
        self._register_ctrl("/root/measure_lbl", "measure_label")

    def GetBaseUIControl(self, path):
        return self.controls.get(path)

    def Clone(self, template_path, parent_path, name, sync_refresh=False, force_update=False):
        target_path = parent_path.rstrip("/") + "/" + name
        if template_path.endswith(("/panel_tmpl", "/ore_clip_panel_tmpl", "/ore_prop_alpha_panel_tmpl")):
            self._register_ctrl(target_path, "panel")
        elif template_path.endswith(("/label_tmpl", "/ore_field_text_tmpl")):
            self._register_ctrl(target_path, "label")
        elif template_path.endswith((
            "/image_tmpl",
            "/ore_smooth_image_tmpl",
            "/ore_glyph_tmpl",
            "/ore_pixel_glyph_tmpl",
            "/ore_smooth_glyph_tmpl",
            "/ore_step_tmpl",
        )):
            c = self._register_ctrl(target_path, "image")
            if template_path.endswith("/ore_pixel_glyph_tmpl"):
                c.sprite = "textures/pyreact_ore/type/seven_v2_000"
            elif template_path.endswith(("/ore_smooth_glyph_tmpl", "/ore_glyph_tmpl")):
                c.sprite = "textures/pyreact_ore/type/cjk32_reg_000"
            elif template_path.endswith("/ore_step_tmpl"):
                c.sprite = "textures/pyreact_ore/skin/step_inactive"
        elif template_path.endswith("/button_tmpl"):
            self._register_ctrl(target_path, "button")
            for st in ("default", "hover", "pressed"):
                self._register_ctrl(target_path + "/" + st, "image")
        elif template_path.endswith("/ore_pressable_tmpl"):
            self._register_ctrl(target_path, "button")
            for st in ("default", "hover", "pressed"):
                ch = self._register_ctrl(target_path + "/" + st, "image")
                ch.sprite = "textures/pyreact_ore/skin/btn_secondary_" + st
            self._register_ctrl(target_path + "/content", "panel")
        elif template_path.endswith(("/ore_nav_unsel_tmpl", "/ore_nav_sel_tmpl")):
            self._register_ctrl(target_path, "button")
            for st in ("default", "hover", "pressed"):
                self._register_ctrl(target_path + "/" + st, "panel")
                for part in ("top_bevel", "mid_fill", "bot_bevel"):
                    if st == "default" and template_path.endswith("/ore_nav_unsel_tmpl") and part != "mid_fill":
                        continue
                    self._register_ctrl(target_path + "/" + st + "/" + part, "image")
            self._register_ctrl(target_path + "/content", "panel")
        elif template_path.endswith((
            "/input_tmpl",
            "/ore_input_tmpl",
            "/ore_search_input_tmpl",
            "/ore_multiline_input_tmpl",
        )):
            self._register_ctrl(target_path, "input")
            self._register_ctrl(target_path + "/centering_panel", "panel")
            self._register_ctrl(target_path + "/centering_panel/clipper_panel", "panel")
            self._register_ctrl(target_path + "/centering_panel/clipper_panel/display_text", "label")
            if template_path.endswith("/ore_search_input_tmpl"):
                ic = self._register_ctrl(target_path + "/centering_panel/search_icon", "image")
                ic.sprite = "textures/pyreact_ore/hbui/magnifying-glass_0_5x_icon-941c198c21242dfff5f5885019680016"
            for st, sp in (("default", "field_default"), ("hover", "field_hover"), ("pressed", "field_focused"), ("locked", "field_disabled")):
                bg = self._register_ctrl(target_path + "/" + st, "image")
                bg.sprite = "textures/pyreact_ore/skin/" + sp
        elif template_path.endswith((
            "/ore_readonly_input_tmpl",
            "/ore_readonly_search_input_tmpl",
            "/ore_readonly_multiline_input_tmpl",
        )):
            self._register_ctrl(target_path, "panel")
            bg = self._register_ctrl(target_path + "/background", "image")
            bg.sprite = "textures/pyreact_ore/skin/field_disabled"
            self._register_ctrl(target_path + "/centering_panel", "panel")
            self._register_ctrl(target_path + "/centering_panel/clipper_panel", "panel")
            if template_path.endswith("/ore_readonly_search_input_tmpl"):
                ic = self._register_ctrl(target_path + "/centering_panel/search_icon", "image")
                ic.sprite = "textures/pyreact_ore/hbui/magnifying-glass_0_5x_icon-941c198c21242dfff5f5885019680016"
        elif template_path.endswith(("/slider_tmpl", "/ore_slider_tmpl")):
            self._register_ctrl(target_path, "slider")
        elif template_path.endswith("/item_tmpl"):
            self._register_ctrl(target_path, "item")
        elif template_path.endswith("/paper_doll_tmpl"):
            self._register_ctrl(target_path, "paper_doll")
        elif template_path.endswith(("/scroll_tmpl", "/ore_scroll_tmpl", "/ore_scroll_mouse_tmpl", "/ore_scroll_touch_tmpl")):
            self._register_ctrl(target_path, "scroll_view")
            if template_path.endswith("/ore_scroll_mouse_tmpl"):
                branches = (("scroll_mouse", "stack_panel"),)
            elif template_path.endswith("/ore_scroll_touch_tmpl"):
                branches = (("scroll_touch", "panel"),)
            else:
                branches = (("scroll_mouse", "stack_panel"), ("scroll_touch", "panel"))
            for branch, mid in branches:
                b = target_path + "/" + branch
                sv = b + "/scroll_view"
                m = sv + "/" + mid
                bg = m + "/background_and_viewport"
                vp = bg + "/scrolling_view_port"
                self._register_ctrl(b, "panel")
                self._register_ctrl(sv, "scroll_view")
                self._register_ctrl(m, "panel")
                self._register_ctrl(m + "/bar_and_track", "panel")
                if branch == "scroll_mouse":
                    trk = self._register_ctrl(m + "/bar_and_track/scroll_track", "image")
                    trk.sprite = "textures/pyreact_ore/skin/scroll_track"
                    thb = self._register_ctrl(m + "/bar_and_track/stack_panel/panel/centered_panel/scroll_box/box/mouse_box", "image")
                    thb.sprite = "textures/pyreact_ore/skin/scroll_thumb_default"
                self._register_ctrl(bg, "panel")
                self._register_ctrl(vp, "panel")
                self._register_ctrl(vp + "/scrolling_content", "panel")
        else:
            self._register_ctrl(target_path, "panel")
        return True

    def RemoveChildControl(self, control):
        if control is None:
            return False
        prefix = control.path
        to_del = [p for p in list(self.controls.keys()) if p == prefix or p.startswith(prefix + "/")]
        for p in to_del:
            self.controls.pop(p, None)
        return True

    def UpdateScreen(self, force_update=True):
        self.screen_updates += 1


_INSTALLED = False


def install_mock_modsdk(screen_size: Tuple[float, float] = (427.0, 240.0), gui_scale: int = 3):
    """Install mock `mod.client.extraClientApi` and bind real `PyreactMC`."""
    global _INSTALLED
    if not _INSTALLED:
        mod_pkg = types.ModuleType("mod")
        client_pkg = types.ModuleType("mod.client")
        extra_api = types.ModuleType("mod.client.extraClientApi")

        class _ViewBinder(object):
            @staticmethod
            def binding(*args, **kwargs):
                def _dec(fn):
                    return fn
                return _dec

            @staticmethod
            def binding_collection(*args, **kwargs):
                def _dec(fn):
                    return fn
                return _dec

            BF_EditChanged = 1
            BF_EditFinished = 2
            BF_SliderChanged = 3
            BF_SliderFinished = 4

        class _ViewRequest(object):
            Refresh = 1

        class _MockGameComp(object):
            def GetScreenSize(self):
                return extra_api.screen_size

            def GetScreenViewInfo(self):
                w, h = extra_api.screen_size
                return (int(w * extra_api.gui_scale), int(h * extra_api.gui_scale), 0, 0)

            def IsTouchWithMouse(self):
                return False

        class _MockAudioComp(object):
            def PlayCustomUIMusic(self, name, volume, pitch, loop):
                return "mock-audio-1"

        class _MockCompFactory(object):
            def CreateGame(self, level_id):
                return _MockGameComp()

            def CreateCustomAudio(self, level_id):
                return _MockAudioComp()

        extra_api.GetScreenNodeCls = lambda: _MockBaseScreenNode
        extra_api.GetViewBinderCls = lambda: _ViewBinder
        extra_api.GetViewViewRequestCls = lambda: _ViewRequest
        extra_api.GetEngineCompFactory = lambda: _MockCompFactory()
        extra_api.GetLevelId = lambda: "mock-level"
        extra_api.GetEngineNamespace = lambda: "Minecraft"
        extra_api.GetEngineSystemName = lambda: "Engine"
        extra_api.RegisterUI = lambda *a, **kw: True
        extra_api.CreateUI = lambda *a, **kw: None
        extra_api.PushScreen = lambda *a, **kw: None
        extra_api.PopTopUI = lambda: True
        extra_api.GetTopUI = lambda: ""
        extra_api.GetTopScreen = lambda: None
        extra_api.GetPlatform = lambda: 0
        extra_api.HideHudGUI = lambda hide: True

        sys.modules["mod"] = mod_pkg
        sys.modules["mod.client"] = client_pkg
        sys.modules["mod.client.extraClientApi"] = extra_api
        extra_api.screen_size = screen_size
        extra_api.gui_scale = gui_scale

        if str(PYREACT_ROOT) not in sys.path:
            sys.path.insert(0, str(PYREACT_ROOT))
        if str(REPO_ROOT) not in sys.path:
            sys.path.insert(0, str(REPO_ROOT))

        _patch_pyreact_for_py3_host()
        import pyreact
        import oreui
        oreui.configure_pyreact(pyreact)
        _INSTALLED = True
    else:
        extra_api = sys.modules["mod.client.extraClientApi"]
        extra_api.screen_size = screen_size
        extra_api.gui_scale = gui_scale

    import pyreact
    return pyreact


class OfflineRenderSession(object):
    """Mounts any Ore UI component on real PyreactMC reconciler + layout engine offline."""

    def __init__(self, width: float = 427.0, height: float = 240.0, gui_scale: int = 3):
        self.pyreact = install_mock_modsdk((width, height), gui_scale)
        self.width = float(width)
        self.height = float(height)
        self.host = self.pyreact.ScreenNode("test_ns", "test_screen", {})
        self.host.controls["/root"].size = (self.width, self.height)
        # Keep safe area synced with test viewport
        import pyreact.host as host_mod
        host_mod._SAFE_AREA_SIZE[0] = (self.width, self.height)
        host_mod._SAFE_AREA_INSETS[0] = self.pyreact.SafeAreaInsets(0, 0, 0, 0)
        self.root = None

    def mount(self, element) -> "OfflineRenderSession":
        import pyreact.host as host_mod
        host_mod._ACTIVE_HOST[0] = self.host
        self.root = self.pyreact.create_root(element)
        ok = self.root.render("/root")
        assert ok is True and self.host._root_fiber is not None, "PyreactMC root.render('/root') failed! Check traceback above."
        self.flush()
        return self

    def flush(self, ticks: int = 3) -> None:
        for _ in range(ticks):
            self.host.Update()

    def unmount(self) -> None:
        self.host.Destroy()

    def all_controls(self) -> List[MockControl]:
        return [c for p, c in self.host.controls.items() if p != "/root" and p != "/root/measure_lbl"]

    def _ore_label_text_map(self) -> Dict[str, str]:
        """Collect movable-type OreText string contents from mounted PyreactMC fibers."""
        mapping: Dict[str, str] = {}
        root_fiber = getattr(self.host, "_root_fiber", None)
        stack = [root_fiber] if root_fiber is not None else []
        while stack:
            f = stack.pop()
            if f is None:
                continue
            pstate = getattr(f, "primitive_state", None)
            npath = getattr(f, "native_path", None)
            if pstate and npath and "ore_text_content" in pstate:
                mapping[npath] = str(pstate["ore_text_content"])
            for ch in getattr(f, "child_fibers", None) or ():
                stack.append(ch)
        return mapping

    def find_labels(self, text_contains: Optional[str] = None) -> List[MockControl]:
        ore_map = self._ore_label_text_map()
        out = [c for c in self.all_controls() if c.kind == "label"]
        if text_contains is not None:
            out = [
                c for c in out
                if (text_contains in c.text) or (text_contains in ore_map.get(c.path, ""))
            ]
        return out

    def find_buttons(self) -> List[MockControl]:
        return [c for c in self.all_controls() if c.kind == "button"]

    def find_images(self) -> List[MockControl]:
        return [c for c in self.all_controls() if c.kind == "image"]

    def click_button(self, btn_control: MockControl) -> None:
        if not btn_control.touch_enabled:
            return
        if btn_control.touch_down_cb is not None:
            btn_control.touch_down_cb({"ButtonPath": btn_control.path})
        if btn_control.touch_up_cb is not None:
            btn_control.touch_up_cb({"ButtonPath": btn_control.path})
        else:
            self.host._pyreact_dispatch_touch_up({"ButtonPath": btn_control.path})
        self.flush()

    def click_button_with_label(self, text_contains: str) -> MockControl:
        for lbl in self.find_labels(text_contains):
            parts = lbl.path.strip("/").split("/")
            for depth in range(len(parts) - 1, 0, -1):
                cand = self.host.controls.get("/" + "/".join(parts[:depth]))
                if cand is not None and cand.kind == "button":
                    self.click_button(cand)
                    return cand
        raise AssertionError(f"No button found containing label {text_contains!r}")

    def assert_all_sprites_exist_in_rp(self) -> List[str]:
        """Verify every rendered Image.sprite maps to an actual PNG in resource_pack/."""
        rp_root = REPO_ROOT / "resource_pack"
        missing: List[str] = []
        for img in self.find_images():
            sp = img.sprite
            if not sp or sp.startswith("textures/ui/button_borderless"):
                continue
            png_path = rp_root / (sp + ".png")
            if not png_path.is_file():
                missing.append(sp)
        return missing

    def assert_ore_visual_invariants(self, allow_vanilla_buttons: bool = False) -> None:
        """Automated self-check gates catching missing sprites, grey fallback buttons, and blank OreText."""
        missing = self.assert_all_sprites_exist_in_rp()
        assert missing == [], f"Missing sprites in resource_pack/: {missing}"

        if not allow_vanilla_buttons:
            bad_btns = []
            for btn in self.find_buttons():
                for st in ("default", "hover", "pressed"):
                    ch = btn.GetChildByPath("/" + st)
                    if ch is not None and ch.sprite.startswith("textures/ui/button_borderless"):
                        bad_btns.append((btn.path, st, ch.sprite))
            assert bad_btns == [], f"Buttons fell back to vanilla button_borderless_light: {bad_btns[:5]}"

        # Verify every non-empty OreText rendered at least 1 visible movable-type glyph sprite
        ore_map = self._ore_label_text_map()
        empty_glyph_labels = []
        for path, text in ore_map.items():
            if not text or not text.strip():
                continue
            ctrl = self.host.controls.get(path)
            if ctrl is None or not ctrl.visible:
                continue
            glyphs = [
                c for c in ctrl.GetChildren()
                if c.kind == "image" and c.visible and c.sprite.startswith("textures/pyreact_ore/type/")
            ]
            if not glyphs:
                empty_glyph_labels.append((path, text))
        assert empty_glyph_labels == [], f"Non-empty OreText rendered 0 glyphs: {empty_glyph_labels[:5]}"
