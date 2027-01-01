# -*- coding: utf-8 -*-
"""Physical-pixel seam-locking JoinedRow Primitive & shared-border vertical helpers.

Implements Section 3.6.2 of `docs/STEP7_EXECUTION_PLAN.md`:
  - `NativeOreJoinedRow` (`__name__ == "PanelPrimitive"`) snaps every horizontal flow
    child's left and right boundaries onto the exact same physical pixel column via
    `snap_physical_px`, eliminating 1px fractional flex gaps or uneven height steps on
    `OreTabBar`, segmented controls, and `World Seed + Copy Seed` rows!
  - `joined_vertical_style(index, overlap_px=1.0)` collapses adjacent 1px dark borders
    into a single crisp shared border line.
"""

from .metrics import get_gui_scale, snap_physical_px
from .pyreact_bridge import get_pyreact

_PR = get_pyreact()
_BasePanelPrimitive = _PR.primitives.PanelPrimitive


def _snap_center_row_x(tab_node, scale):
    """Snap a tab's centered icon+label row onto an integer physical pixel column."""
    for face in tab_node.children:
        if face.position == _PR.Position.absolute or face.display_none:
            continue
        for inner in face.children:
            if inner.position == _PR.Position.absolute or inner.display_none:
                continue
            snapped = snap_physical_px(inner.frame_x, scale)
            dx = snapped - inner.frame_x
            if abs(dx) > 1e-6:
                _shift_subtree_x(inner, dx)
            break
        break


def _shift_subtree_x(node, dx):
    node.frame_x += dx
    for ch in node.children:
        _shift_subtree_x(ch, dx)


class _OreJoinedRowBase(_BasePanelPrimitive):
    def apply_children(self, host, node, apply_func):
        scale = get_gui_scale()
        flow = [
            c for c in node.children
            if c.position != _PR.Position.absolute and not c.display_none
        ]
        if len(flow) >= 2 and not node.column:
            snap_center = bool(node.fiber.props.get("snapCenter", False))
            for idx, child in enumerate(flow):
                rel_left = child.frame_x - node.frame_x
                rel_right = rel_left + child.frame_w
                # Flex items share a border. Blink allocates a half-pixel remainder
                # to the later item when the parent has a fractional column width.
                bias = node.fiber.props.get("seamRemainder", 0.0) / scale
                snapped_l = snap_physical_px(rel_left + bias, scale) if idx > 0 else rel_left
                snapped_r = snap_physical_px(rel_right + bias, scale) if idx + 1 < len(flow) else rel_right
                child.frame_x = node.frame_x + snapped_l
                child.frame_w = max(0.0, snapped_r - snapped_l)
                child.frame_h = snap_physical_px(child.frame_h, scale)
                if snap_center:
                    _snap_center_row_x(child, scale)
        for child in node.children:
            apply_func(
                child,
                host,
                node.frame_x,
                node.frame_y,
                node.visual_scale_x,
                node.visual_scale_y,
            )
        return True


OreJoinedRowPrimitive = type("PanelPrimitive", (_OreJoinedRowBase,), {})
NativeOreJoinedRow = OreJoinedRowPrimitive()


def joined_vertical_style(index, overlap_px=1.0):
    """Return `Style(marginTop=-overlap_px)` for `index > 0` to share a single 1px border."""
    if int(index) <= 0:
        return _PR.Style()
    return _PR.Style(marginTop=-float(overlap_px))
