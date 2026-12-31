# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Visual Property Propagation Probe Strip (`M_prop`) for `PrimitiveParityBoard` (Python 2.7).

Client-side only. Mounts a compact, non-overlapping probe strip inside `x=[16..426], y=[232..258]`
(fitting safely inside both 442x267 NetEase 3.11 and 640x360 Rust Headless viewports) over the
solid `#313233` backdrop to measure real pixel parity across:
  - P1: `Panel[propagate_alpha=false].SetAlpha(0.35)` -> child regular `Image`, native `Label`, `oldNineSlice` `Image`
  - P2: `Panel[propagate_alpha=true].SetAlpha(0.35)` -> child regular `Image`, native `Label` (Unicode & ASCII), `OreText` (`NativeOreText`), `oldNineSlice` `Image`
  - P3: Direct `Image.SetAlpha(0.35)` & direct native `Label.SetAlpha(0.35)` (Unicode & ASCII)
  - P4: `Panel.SetVisible(False)` -> child `Image` & native `Label`
  - P5: `Panel[clips_children=true]` -> child `Image` extending past parent right bound (`clip_in` vs `clip_out`)
"""

import pyreact

from oreui.components import OreText
from oreui.core import NativeOreClipPanel, palette_color

_BLOCK_PAIR = "\xe2\x96\x88\xe2\x96\x88"  # UTF-8 str for U+2588 FULL BLOCK x2 (solid white in UnicodeFont)
_PROBE_ALPHA = 0.35
_WHITE = pyreact.Color(1.0, 1.0, 1.0, 1.0)
_BG_REF_RECT = {"x": 408.0, "y": 16.0, "w": 24.0, "h": 24.0}


class _PropAlphaPanelBase(pyreact.primitives.PanelPrimitive):
    template_path = "/root/ore_prop_alpha_panel_tmpl"


_PropAlphaPanelPrimitive = type("PanelPrimitive", (_PropAlphaPanelBase,), {})
_PropAlphaPanel = _PropAlphaPanelPrimitive()

_PROP_KEYS = (
    "pp_prop_strip",
    "pp_p1_panel",
    "pp_p1_img",
    "pp_p1_lbl",
    "pp_p1_old9",
    "pp_p2_panel",
    "pp_p2_img",
    "pp_p2_lbl",
    "pp_p2_lbl_ascii",
    "pp_p2_oretext",
    "pp_p2_old9",
    "pp_p3_img",
    "pp_p3_lbl",
    "pp_p3_lbl_ascii",
    "pp_p4_panel",
    "pp_p4_img",
    "pp_p4_lbl",
    "pp_p5_clip",
    "pp_p5_img",
)


def _get_active_host():
    host = pyreact.host._ACTIVE_HOST[0]
    if host is None and pyreact.navigator.top is not None:
        host = pyreact.navigator.top._host
    return host


def _find_fiber_by_key(fiber, key_name):
    if fiber is None:
        return None
    if getattr(fiber, "key", None) == key_name:
        return fiber
    for ch in getattr(fiber, "child_fibers", None) or ():
        found = _find_fiber_by_key(ch, key_name)
        if found is not None:
            return found
    return None


def _find_first_native_fiber(fiber):
    if fiber is None:
        return None
    if getattr(fiber, "native_path", None):
        return fiber
    for ch in getattr(fiber, "child_fibers", None) or ():
        found = _find_first_native_fiber(ch)
        if found is not None:
            return found
    return None


def _resolve_prop_paths(host):
    root_fiber = host._root_fiber if host is not None else None
    if root_fiber is None:
        return {}
    out = {}
    for k in _PROP_KEYS:
        base = _find_fiber_by_key(root_fiber, k)
        target = _find_first_native_fiber(base) if base is not None else None
        if target is not None and getattr(target, "native_path", None):
            out[k] = target.native_path
    return out


def read_control_rect(host, path):
    if host is None or not path:
        return None
    ctrl = host.GetBaseUIControl(path)
    if ctrl is None:
        return None
    pos = ctrl.GetGlobalPosition()
    sz = ctrl.GetSize()
    if not pos or not sz:
        return None
    return {
        "x": round(float(pos[0]), 2),
        "y": round(float(pos[1]), 2),
        "w": round(float(sz[0]), 2),
        "h": round(float(sz[1]), 2),
    }


def _solid_white_img(key, rect, old_nine_slice=False, z_index=None):
    left, top, width, height = rect
    style_kwargs = {
        "position": pyreact.Position.absolute,
        "left": left,
        "top": top,
        "width": width,
        "height": height,
    }
    if z_index is not None:
        style_kwargs["zIndex"] = z_index
    kwargs = {
        "key": key,
        "color": _WHITE,
        "style": pyreact.Style(**style_kwargs),
    }
    if old_nine_slice:
        kwargs["imageAdaption"] = "oldNineSlice"
        kwargs["nineSliceData"] = (1.0, 1.0, 1.0, 1.0)
    return pyreact.Image(**kwargs)


def _solid_white_lbl(key, content, rect, font_size=12):
    left, top, width, height = rect
    return pyreact.Label(
        key=key,
        content=content,
        color=_WHITE,
        fontSize=font_size,
        shadow=False,
        style=pyreact.Style(
            position=pyreact.Position.absolute,
            left=left,
            top=top,
            width=width,
            height=height,
        ),
    )


def _build_p2_panel():
    return _PropAlphaPanel(
        key="pp_p2_panel",
        style=pyreact.Style(position=pyreact.Position.absolute, left=88.0, top=2.0, width=148.0, height=22.0),
        children=[
            # Order `pp_p2_old9` (zIndex=0) BEFORE `pp_p2_img` (zIndex=1): on Windows NetEase 3.11
            # (`ScreenRenderBatch::_findOrCreateBatch` 0x14163f040 + `sub_14B9BC330` 0x14b9bccdf),
            # cross-layer batch merging can append an `oldNineSlice` sharing the same
            # (alpha, color, texture) into an earlier regular sprite's batch and prematurely flush
            # it with `owner->mAlpha`. Placing `pp_p2_old9` first flushes only itself cleanly.
            _solid_white_img("pp_p2_old9", (122.0, 1.0, 22.0, 20.0), old_nine_slice=True),
            _solid_white_img("pp_p2_img", (0.0, 1.0, 22.0, 20.0), z_index=1),
            _solid_white_lbl("pp_p2_lbl", _BLOCK_PAIR, (28.0, 1.0, 24.0, 20.0), font_size=12),
            _solid_white_lbl("pp_p2_lbl_ascii", "M", (58.0, 1.0, 24.0, 20.0), font_size=20),
            OreText(
                key="pp_p2_oretext",
                content="MM",
                variant="header1",
                color=palette_color("white"),
                singleLine=True,
                shadow=False,
                style=pyreact.Style(position=pyreact.Position.absolute, left=88.0, top=1.0, width=28.0, height=20.0),
            ),
        ],
    )


def build_prop_strip():
    """Return the mounted `pp_prop_strip` Element covering P1..P5 visual propagation probes."""
    p1_panel = pyreact.Panel(
        key="pp_p1_panel",
        style=pyreact.Style(position=pyreact.Position.absolute, left=0.0, top=2.0, width=82.0, height=22.0),
        children=[
            _solid_white_img("pp_p1_img", (0.0, 1.0, 22.0, 20.0)),
            _solid_white_lbl("pp_p1_lbl", _BLOCK_PAIR, (28.0, 1.0, 24.0, 20.0), font_size=12),
            _solid_white_img("pp_p1_old9", (58.0, 1.0, 22.0, 20.0), old_nine_slice=True),
        ],
    )
    p4_panel = pyreact.Panel(
        key="pp_p4_panel",
        style=pyreact.Style(position=pyreact.Position.absolute, left=330.0, top=2.0, width=38.0, height=22.0),
        children=[
            _solid_white_img("pp_p4_img", (0.0, 1.0, 16.0, 20.0)),
            _solid_white_lbl("pp_p4_lbl", _BLOCK_PAIR, (20.0, 1.0, 18.0, 20.0), font_size=12),
        ],
    )
    p5_clip = NativeOreClipPanel(
        key="pp_p5_clip",
        style=pyreact.Style(position=pyreact.Position.absolute, left=374.0, top=3.0, width=18.0, height=20.0),
        children=[
            _solid_white_img("pp_p5_img", (0.0, 0.0, 36.0, 20.0)),
        ],
    )
    return pyreact.Panel(
        key="pp_prop_strip",
        style=pyreact.Style(
            position=pyreact.Position.absolute,
            left=16.0,
            top=232.0,
            width=410.0,
            height=26.0,
            zIndex=2,
        ),
        children=[
            p1_panel,
            _build_p2_panel(),
            _solid_white_img("pp_p3_img", (242.0, 3.0, 22.0, 20.0)),
            _solid_white_lbl("pp_p3_lbl", _BLOCK_PAIR, (270.0, 3.0, 24.0, 20.0), font_size=12),
            _solid_white_lbl("pp_p3_lbl_ascii", "M", (300.0, 3.0, 24.0, 20.0), font_size=20),
            p4_panel,
            p5_clip,
        ],
    )


def get_prop_rects():
    """Return logical rects for every M_prop probe patch and background reference."""
    host = _get_active_host()
    paths = _resolve_prop_paths(host)
    rects = {"bg_ref": dict(_BG_REF_RECT)}
    key_map = (
        ("p1_img", "pp_p1_img"),
        ("p1_lbl", "pp_p1_lbl"),
        ("p1_old9", "pp_p1_old9"),
        ("p2_img", "pp_p2_img"),
        ("p2_lbl", "pp_p2_lbl"),
        ("p2_lbl_ascii", "pp_p2_lbl_ascii"),
        ("p2_oretext", "pp_p2_oretext"),
        ("p2_old9", "pp_p2_old9"),
        ("p3_img", "pp_p3_img"),
        ("p3_lbl", "pp_p3_lbl"),
        ("p3_lbl_ascii", "pp_p3_lbl_ascii"),
        ("p4_img", "pp_p4_img"),
        ("p4_lbl", "pp_p4_lbl"),
    )
    for out_name, key_name in key_map:
        rect = read_control_rect(host, paths.get(key_name))
        if rect is not None:
            rects[out_name] = rect
    clip_rect = read_control_rect(host, paths.get("pp_p5_clip"))
    img_rect = read_control_rect(host, paths.get("pp_p5_img"))
    if clip_rect is not None and img_rect is not None:
        rects["p5_clip_in"] = {
            "x": clip_rect["x"],
            "y": clip_rect["y"],
            "w": clip_rect["w"],
            "h": clip_rect["h"],
        }
        out_w = round(max(0.0, float(img_rect["w"]) - float(clip_rect["w"])), 2)
        rects["p5_clip_out"] = {
            "x": round(float(clip_rect["x"]) + float(clip_rect["w"]), 2),
            "y": clip_rect["y"],
            "w": out_w,
            "h": clip_rect["h"],
        }
    return {"rects": rects, "paths": paths}


def apply_prop_probe(mode="probe", alpha=_PROBE_ALPHA):
    """Apply M_prop visual properties (`mode`: 'probe' or 'reset') directly to mounted native controls."""
    host = _get_active_host()
    if host is None:
        return {"ok": False, "error": "no_active_host"}
    paths = _resolve_prop_paths(host)
    if not paths:
        return {"ok": False, "error": "prop_strip_not_mounted"}

    is_probe = (str(mode) == "probe")
    target_alpha = float(alpha) if is_probe else 1.0
    p4_visible = (not is_probe)

    alpha_keys = ("pp_p1_panel", "pp_p2_panel", "pp_p3_img", "pp_p3_lbl", "pp_p3_lbl_ascii")
    applied = []
    for key_name in alpha_keys:
        path = paths.get(key_name)
        ctrl = host.GetBaseUIControl(path) if path else None
        if ctrl is not None:
            ctrl.SetAlpha(target_alpha)
            applied.append(key_name)

    p4_path = paths.get("pp_p4_panel")
    p4_ctrl = host.GetBaseUIControl(p4_path) if p4_path else None
    if p4_ctrl is not None:
        p4_ctrl.SetVisible(p4_visible, False)
        applied.append("pp_p4_panel")

    host._commit_native_dirty = True
    pyreact.native.update_screen(host, True)
    info = get_prop_rects()
    return {
        "ok": True,
        "mode": str(mode),
        "alpha": target_alpha,
        "p4_visible": p4_visible,
        "applied": applied,
        "rects": info["rects"],
        "paths": info["paths"],
    }
