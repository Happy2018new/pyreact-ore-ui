# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Rectangle-difference touch-swallowing Shield that leaves exact holes around live Inputs.

Implements Section 3.5.2 of `docs/STEP7_EXECUTION_PLAN.md`:
  - `subtract_rectangles(bounds, holes)` splits `bounds` `(x, y, w, h)` around every
    `(hx, hy, hw, hh)` input hole into non-overlapping guard shards.
  - `OreTouchShield` mounts transparent `NativeOrePressable` guards on each shard so
    underlying Sliders/Buttons cannot be clicked through a Modal/Backdrop while any
    enabled `NativeOreInput` inside the Modal remains 100% clickable!
"""

from ._button import NativeOrePressable
from .pyreact_bridge import get_pyreact

_PR = get_pyreact()
_TRANSPARENT_SKINS = {
    "default": "transparent",
    "hover": "transparent",
    "pressed": "transparent",
    "disabled": "transparent",
}


def _split_rect_by_hole(rect, hole):
    rx, ry, rw, rh = rect
    hx, hy, hw, hh = hole
    rx2, ry2 = rx + rw, ry + rh
    hx2, hy2 = hx + hw, hy + hh

    ix1 = max(rx, hx)
    iy1 = max(ry, hy)
    ix2 = min(rx2, hx2)
    iy2 = min(ry2, hy2)
    if ix1 >= ix2 or iy1 >= iy2:
        return [rect]

    shards = []
    if iy1 > ry:
        shards.append((rx, ry, rw, iy1 - ry))
    if iy2 < ry2:
        shards.append((rx, iy2, rw, ry2 - iy2))
    mid_h = iy2 - iy1
    if mid_h > 0:
        if ix1 > rx:
            shards.append((rx, iy1, ix1 - rx, mid_h))
        if ix2 < rx2:
            shards.append((ix2, iy1, rx2 - ix2, mid_h))
    return shards


def subtract_rectangles(bounds, holes):
    """Return list of non-overlapping `(x, y, w, h)` rects covering `bounds` minus `holes`."""
    bx, by, bw, bh = bounds
    if bw <= 0 or bh <= 0:
        return []
    rects = [(float(bx), float(by), float(bw), float(bh))]
    for hole in holes or ():
        if hole is None or len(hole) < 4 or hole[2] <= 0 or hole[3] <= 0:
            continue
        h_norm = (float(hole[0]), float(hole[1]), float(hole[2]), float(hole[3]))
        next_rects = []
        for r in rects:
            next_rects.extend(_split_rect_by_hole(r, h_norm))
        rects = next_rects
    return rects


@_PR.Component
def OreTouchShield(bounds, holes=None, onPress=None, zIndex=1):
    """Render transparent touch-swallowing button shards covering `bounds` minus `holes`."""
    shards = subtract_rectangles(bounds, holes)
    btns = []
    for idx, (sx, sy, sw, sh) in enumerate(shards):
        btns.append(
            NativeOrePressable(
                key="shield_shard_%d" % idx,
                skins=_TRANSPARENT_SKINS,
                pressOffset=0.0,
                sound=None,
                onClick=onPress,
                style=_PR.Style(
                    position=_PR.Position.absolute,
                    left=sx,
                    top=sy,
                    width=sw,
                    height=sh,
                    zIndex=zIndex,
                ),
            )
        )
    return _PR.Panel(
        style=_PR.Style(
            position=_PR.Position.absolute,
            left=0,
            top=0,
            width="100%",
            height="100%",
            zIndex=zIndex,
        ),
        children=btns,
    )
