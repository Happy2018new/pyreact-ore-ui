# -*- coding: utf-8 -*-
"""Overflow-clipping container Primitive (`ore_clip_panel_tmpl`, `clips_children: true`).

Fills PyreactMC `Style`'s missing `overflow: "hidden"` capability while preserving
`__class__.__name__ == "PanelPrimitive"` for PyreactMC layout fast-paths.
"""

from .pyreact_bridge import get_pyreact

_PR = get_pyreact()
_BasePanelPrimitive = _PR.primitives.PanelPrimitive


class _OreClipPanelBase(_BasePanelPrimitive):
    template_path = "/root/ore_clip_panel_tmpl"


OreClipPanelPrimitive = type("PanelPrimitive", (_OreClipPanelBase,), {})
NativeOreClipPanel = OreClipPanelPrimitive()
