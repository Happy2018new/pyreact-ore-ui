# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Wave 2.2 Live T1 5-State Matrix (`default / hover / pressed / disabled / selected`) (Python 2.7).

Every cell on this `480.0 x 255.0` (`1920x1020` @ exact `4.0000x` GUI scale) board is positioned
at exact `0.25` logical-pixel (`1` physical px @ `4x`) coordinates matching 1:1 unscaled Official
`/harness/` DOM bounding boxes so `tools/verify_t1_5state_matrix.py` performs a zero-cheat
same-resolution 3-Up pixel comparison across all core `menus` T1 interactive controls & states.
"""

import pyreact as pr
from oreui.components import (
    OreButton,
    OreDropdown,
    OreNavigationBar,
    OreSegmentedControl,
    OreSwitch,
    OreTextField,
    OreTextFieldWithButton,
)
from oreui.components.media import OreHighlightIcon
from oreui.components.typography import OreEllipsisText
from oreui.tokens.spacing import LAYOUT
from oreui.core import (
    NativeOreNavSelected,
    NativeOreNavUnselected,
    NativeOreSlider,
    palette_color,
)


def _abs_box(lx, ly, lw, lh, child):
    return pr.Panel(
        style=pr.Style(
            position=pr.Position.absolute,
            left=float(lx),
            top=float(ly),
            width=float(lw),
            height=float(lh),
        ),
        children=child,
    )


def _sidemenu_matrix_row(key_id, label, icon_tid, selected, vstate=None):
    prim = NativeOreNavSelected if selected else NativeOreNavUnselected
    return prim(
        key=key_id,
        visualState=vstate,
        pressOffset=0.0,
        sound=None,
        style=pr.Style(width=148.0, height=24.0),
        children=pr.Panel(
            style=pr.Style(
                width="100%",
                height="100%",
                paddingHorizontal=8.0,
                flexDirection=pr.FlexDirection.row,
                alignItems=pr.AlignItems.center,
                gap=4.0,
            ),
            children=[
                OreHighlightIcon(name=icon_tid, size=12.0, selected=selected),
                OreEllipsisText(
                    content=label,
                    variant="row_title",
                    color=palette_color("white"),
                    style=pr.Style(flexGrow=1, flexShrink=1),
                ),
            ],
        ),
    )


def _build_left_5state_column():
    return pr.Panel(
        style=pr.Style(position=pr.Position.absolute, left=0.0, top=24.0, width=160.0, height=231.0),
        children=[
            pr.Image(
                color=palette_color("border_dark"),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            pr.Image(
                color=palette_color("bg_dark"),
                style=pr.Style(position=pr.Position.absolute, left=1.0, top=1.0, right=1.0, bottom=1.0, zIndex=1),
            ),
            _abs_box(9.0, 4.0, 142.0, 24.0, OreButton(label="游戏", role="primary", size="lg", fullWidth=True)),
            _abs_box(9.0, 31.0, 142.0, 24.0, OreButton(label="游戏", role="primary", size="lg", visualState="hover", fullWidth=True)),
            _abs_box(9.0, 58.0, 142.0, 24.0, OreButton(label="游戏", role="primary", size="lg", visualState="pressed", fullWidth=True)),
            _abs_box(9.0, 86.0, 142.0, 24.0, OreButton(label="在 Realms 上开始游戏", role="realms", size="md", fullWidth=True)),
            _abs_box(9.0, 113.0, 142.0, 24.0, OreButton(label="在 Realms 上开始游戏", role="realms", size="md", visualState="hover", fullWidth=True)),
            _abs_box(9.0, 140.0, 142.0, 24.0, OreButton(label="在 Realms 上开始游戏", role="realms", size="md", visualState="pressed", fullWidth=True)),
            _abs_box(1.0, 170.0, 148.0, 24.0, _sidemenu_matrix_row("m_sm_hover", "通用", "hbui/general-icon", False, "hover")),
            _abs_box(1.0, 196.0, 148.0, 24.0, _sidemenu_matrix_row("m_sm_sel", "高级", "hbui/advanced-icon", True, None)),
        ],
    )


def _build_switches_7state_strip():
    specs = (
        (False, False, None),
        (False, False, "hover"),
        (False, False, "pressed"),
        (False, True, None),
        (True, False, None),
        (True, False, "hover"),
        (True, False, "pressed"),
    )
    items = []
    for idx, (is_on, is_dis, vst) in enumerate(specs):
        items.append(
            _abs_box(
                # Cells are anchored at the painted bounds, including the thumb.
                idx * 35.25 - LAYOUT["switch_track_left"],
                LAYOUT["switch_height"] - LAYOUT["switch_track_height"],
                LAYOUT["switch_width"],
                LAYOUT["switch_track_height"],
                OreSwitch(key="m_sw_" + str(idx), checked=is_on, disabled=is_dis, visualState=vst),
            )
        )
    return pr.Panel(style=pr.Style(width=242.75, height=16.0), children=items)


def _build_secondary_3state_strip():
    specs = ((0.0, None), (81.25, "hover"), (162.5, "pressed"))
    btns = []
    for idx, (lx, vst) in enumerate(specs):
        btns.append(
            _abs_box(
                lx,
                0.0,
                80.0,
                24.0,
                OreButton(
                    key="m_sec_" + str(idx),
                    label="复制种子",
                    role="secondary",
                    visualState=vst,
                    style=pr.Style(width=80.0, minWidth=80.0, height=24.0),
                ),
            )
        )
    return pr.Panel(style=pr.Style(width=242.75, height=24.0), children=btns)


def _build_slider_strip():
    return pr.Panel(
        style=pr.Style(width=296.0, height=16.0, paddingHorizontal=8.0),
        children=NativeOreSlider(
            min=0.0, max=100.0, value=100.0, showTicks=False,
            style=pr.Style(width="100%", height=16.0),
        ),
    )


def _build_right_5state_pane():
    seg_opts = [
        {"label": "生存", "value": "survival", "visualState": "hover"},
        {"label": "创造", "value": "creative"},
        {"label": "冒险", "value": "adventure"},
    ]
    return pr.Panel(
        style=pr.Style(position=pr.Position.absolute, left=160.0, top=24.0, width=320.0, height=231.0),
        children=[
            pr.Image(
                color=palette_color("bg_surface"),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1),
            ),
            _abs_box(
                12.0,
                6.0,
                296.0,
                24.0,
                OreTextFieldWithButton(
                    value="-142857963",
                    readOnly=True,
                    buttonLabel="复制种子",
                    buttonWidth=80.0,
                    style=pr.Style(width=296.0),
                ),
            ),
            _abs_box(
                12.0,
                35.0,
                296.0,
                24.0,
                OreTextField(value="红石机械工坊", style=pr.Style(width=296.0)),
            ),
            _abs_box(
                12.0,
                64.0,
                296.0,
                30.0,
                OreSegmentedControl(options=seg_opts, value="creative", style=pr.Style(width=296.0)),
            ),
            _abs_box(
                12.0,
                99.0,
                296.0,
                25.0,
                OreDropdown(
                    options=[("8 个区块", 8), ("10 个区块", 10)],
                    value=8,
                    visualState="hover",
                    style=pr.Style(width=296.0),
                ),
            ),
            _abs_box(12.0, 130.0, 242.75, 16.0, _build_switches_7state_strip()),
            _abs_box(12.0, 152.0, 242.75, 24.0, _build_secondary_3state_strip()),
            _abs_box(12.0, 184.0, 296.0, 16.0, _build_slider_strip()),
        ],
    )


@pr.Component
def T1FiveStateMatrixBoard():
    """`480.0 x 255.0` (`1920x1020` @ exact `4x`) T1 5-State Live Pixel Audit Matrix."""
    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            pr.Image(
                color=palette_color("bg_dark"),
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0),
            ),
            _abs_box(
                0.0,
                0.0,
                480.0,
                24.0,
                OreNavigationBar(title="编辑世界", showBack=True, socialLabel="社交 (2)"),
            ),
            _build_left_5state_column(),
            _build_right_5state_pane(),
        ],
    )
