# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Settings Special Widgets (KeybindRow, StorageGauge, ControlModePreview, Gamma, SeedPicker)."""

import time
from functools import partial

from ..core._button import NativeOrePressable
from ..core._clip import NativeOreClipPanel
from ..core._motion import EASE_IN_OUT, KEYBIND_CHEVRON_MS, eval_easing, mark_native_dirty
from ..core._protocol_visuals import OreAssetImage
from ..core._skins import skin_image
from ..core.metrics import are_animations_enabled
from ..core.pyreact_bridge import get_pyreact, is_runtime_event_ready
from ..core.theme import has_texture, palette_color, rgba_to_color
from ._utils import coerce_color, merge_style, to_text_str
from .button import OreButton, SquareIconButton
from .containers import OreOptionPanel
from .feedback import OreTag
from .inputs import OreSlider
from .lists_social import PlayerAvatar
from .media import BevelBox, NineSlicePanel, OreIcon, OreImage
from .typography import OreCaption, OreEllipsisText, OreHeading, OreText

pr = get_pyreact()

__all__ = [
    "KeybindRow",
    "StorageGauge",
    "ControlModePreview",
    "BuildInfoRow",
    "GamertagCard",
    "GammaCalibrationBar",
    "SeedPickerRow",
    "LanguageOptionRow",
]

_STORAGE_DEFAULT_SPECS = (
    ("worlds", "世界", (0.4235, 0.7647, 0.2863, 1.0)),
    ("templates", "世界模板", (0.5373, 0.8706, 0.9765, 1.0)),
    ("resourcePacks", "资源包", (0.5804, 0.4431, 0.8784, 1.0)),
    ("behaviorPacks", "行为包", (1.0, 0.7020, 0.4000, 1.0)),
    ("cache", "缓存数据", (0.2588, 0.8000, 0.8000, 1.0)),
)

_TOUCH_CONTROL_MODES = (
    {
        "id": "crosshair",
        "label": "摇杆与瞄准十字准星",
        "description": "虚拟摇杆移动，中心准星瞄准交互",
        "textureId": "hbui/control_mode_crosshair",
    },
    {
        "id": "touch",
        "label": "轻触",
        "description": "十字方向键配合点击屏幕交互",
        "textureId": "hbui/control_mode_dpad",
    },
    {
        "id": "joystick",
        "label": "摇杆与按钮",
        "description": "虚拟摇杆移动配合独立动作按钮",
        "textureId": "hbui/control_mode_joystick",
    },
)

_TOUCH_MODE_ALIASES = {
    "joystick_crosshair": "crosshair",
    "dpad_touch": "touch",
    "classic": "touch",
    "joystick_touch": "joystick",
    "joystick_button": "joystick",
}


def _format_mb(size_mb):
    val = max(0.0, float(size_mb))
    if val >= 1024.0:
        return "%.2f GB" % (val / 1024.0)
    return "%.1f MB" % val


# HBUI controller.inputGroup assets and logical extents.
_PAD_BINDINGS = {
    "right_trigger": ("gameplay-rt_36x48", 12, 16),
    "left_trigger": ("gameplay-lt_36x48", 12, 16),
    "face_button_down": ("a_36x36_105ad7f8", 12, 12),
    "face_button_right": ("b_36x36_b09c3342", 12, 12),
    "face_button_up": ("gameplay-y", 12, 12),
    "face_button_left": ("gameplay-x", 12, 12),
    "bumper_right": ("gameplay-rb_48x36", 16, 12),
    "bumper_left": ("gameplay-lb_48x36", 16, 12),
    "dpad_down": ("down", 16, 16),
    "dpad_right": ("gameplay-right", 16, 16),
    "dpad_up": ("gameplay-up", 16, 16),
    "start_button": ("gameplay-menu", 10, 10),
}


@pr.Component
def _CaptureChevronLabel(capturing=False):
    """Official Bedrock `Xme` (`cc5ff2` / `c99aca`) animated dual-chevron capture indicator.

    Matches official CSS: `animation-delay: 400ms; animation-duration: 800ms;
    animation-timing-function: steps(2); animation-direction: alternate; infinite`
    shifting left chevron `+1px -> -4px` (`+0.2rem -> -0.8rem`) and right `-1px -> +4px`.
    """
    left_ref = pr.use_ref(None)
    right_ref = pr.use_ref(None)
    start_ref = pr.use_ref(time.time())
    last_step_ref = pr.use_ref(None)
    active = bool(capturing) and are_animations_enabled() and is_runtime_event_ready()

    def _on_tick(now):
        elapsed_ms = (float(now) - start_ref.current) * 1000.0
        delay_ms = 400.0
        dur_ms = KEYBIND_CHEVRON_MS  # 800ms
        if elapsed_ms < delay_ms:
            p = 0.0
        else:
            t_adj = elapsed_ms - delay_ms
            cycle = int(t_adj // dur_ms)
            frac = (t_adj % dur_ms) / dur_ms
            # W3C CSS `steps(2, end)` + `animation-direction: alternate`:
            # Even cycle: frac in [0, 0.5) -> 0.0 (+1px), [0.5, 1.0) -> 0.5 (-1.5px).
            # Odd cycle reverses time (1 - frac): [0, 0.5) -> t_rev in (0.5, 1] -> 0.5 (-1.5px),
            # [0.5, 1.0) -> t_rev in (0, 0.5] -> 0.0 (+1px).
            if (cycle % 2) == 0:
                p = 0.0 if frac < 0.5 else 0.5
            else:
                p = 0.5 if frac < 0.5 else 0.0
        if last_step_ref.current == p:
            return
        last_step_ref.current = p
        lx = 1.0 - 5.0 * p
        rx = -1.0 + 5.0 * p
        lctrl = left_ref.current
        rctrl = right_ref.current
        if lctrl is not None and hasattr(lctrl, "SetPosition"):
            lctrl.SetPosition((lx, 0.0))
        if rctrl is not None and hasattr(rctrl, "SetPosition"):
            rctrl.SetPosition((rx, 0.0))
        mark_native_dirty()

    fn = getattr(pr, "use_animation_frame", None)
    if fn is None:
        fn = getattr(getattr(pr, "hooks", None), "use_animation_frame", None)
    if callable(fn):
        fn(_on_tick, active=active)

    init_lx = 1.0 if active else 0.0
    init_rx = -1.0 if active else 0.0
    return pr.Panel(
        key="kb_capture_chevrons",
        style=pr.Style(
            height=10.0, flexDirection=pr.FlexDirection.row,
            alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.center, gap=4.0,
        ),
        children=[
            pr.Panel(
                style=pr.Style(width=4.0, height=7.0, flexShrink=0),
                children=pr.Panel(
                    key="kb_chev_l", ref=left_ref,
                    style=pr.Style(position=pr.Position.absolute, left=init_lx, top=0.0, width=4.0, height=7.0),
                    children=skin_image("kb_chevron_right", style=pr.Style(width=4.0, height=7.0)),
                ),
            ),
            pr.Image(color=palette_color("white"), style=pr.Style(width=8.0, height=1.0, marginTop=11.0, flexShrink=0)),
            pr.Panel(
                style=pr.Style(width=4.0, height=7.0, flexShrink=0),
                children=pr.Panel(
                    key="kb_chev_r", ref=right_ref,
                    style=pr.Style(position=pr.Position.absolute, left=init_rx, top=0.0, width=4.0, height=7.0),
                    children=skin_image("kb_chevron_left", style=pr.Style(width=4.0, height=7.0)),
                ),
            ),
        ],
    )


def _binding_button(binding, capturing, disabled, on_rebind):
    icon = _PAD_BINDINGS.get(binding)
    if icon and not capturing:
        asset, width, height = icon
        content = OreAssetImage(src="hbui/" + asset, width=width, height=height, smooth=True)
    elif capturing:
        content = _CaptureChevronLabel(capturing=True)
    else:
        content = OreText(content=binding, variant="button", singleLine=True)
    bg_col = palette_color("bg_dark")
    return NativeOrePressable(
        skins={"default": "transparent", "hover": "transparent", "pressed": "transparent", "disabled": "transparent"},
        disabled=disabled, pressOffset=0.0, onClick=on_rebind,
        style=pr.Style(width=120.0, height=24.0),
        children=pr.Panel(
            style=pr.Style(width="100%", height="100%"),
            children=[
                pr.Image(color=pr.Color(0.0, 0.0, 0.0),
                         style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
                pr.Image(color=rgba_to_color((36.0 / 255.0, 36.0 / 255.0, 37.0 / 255.0, 1.0)),
                         style=pr.Style(position=pr.Position.absolute, left=1, top=1, right=1, height=2, zIndex=1)),
                pr.Image(color=bg_col,
                         style=pr.Style(position=pr.Position.absolute, left=1, top=3, right=1, bottom=1, zIndex=1)),
                pr.Panel(
                    style=pr.Style(width="100%", height="100%", alignItems=pr.AlignItems.center,
                                   justifyContent=pr.JustifyContent.center, zIndex=2),
                    children=content,
                ),
            ],
        ),
    )


@pr.Component
def KeybindRow(label="", binding="", onRebind=None, onReset=None, style=None, **options):
    """Settings -> Keyboard & Mouse continuous keybind row with keycap button & Reset button."""
    eff_label = label if label != "" else options.get("action", "")
    eff_binding = binding if binding != "" else options.get("keyLabel", "")
    disabled = bool(options.get("disabled", False))
    capturing = bool(options.get("capturing", False))
    default_val = options.get("defaultBinding", None)
    is_default = options.get("isDefault", default_val is not None and eff_binding == default_val)

    cap_text = "> _ <" if capturing else (to_text_str(eff_binding) if eff_binding else "未绑定")
    if options.get("recessed"):
        disabled = disabled or bool(options.get("controller"))
        controls = [_binding_button(eff_binding, capturing, disabled, onRebind)]
        style = merge_style(pr.Style(height=36.0), style)
    else:
        controls = [OreButton(
            label=cap_text,
            role="primary" if capturing else "secondary",
            size="compact",
            disabled=disabled,
            onClick=onRebind,
            style=pr.Style(minWidth=64.0),
        )]
    if bool(options.get("showReset", onReset is not None)):
        controls.append(
            OreButton(
                label="重置",
                role="secondary",
                size="compact",
                disabled=(disabled or bool(is_default)),
                onClick=onReset,
                style=pr.Style(minWidth=36.0),
            )
        )

    panel = OreOptionPanel(
        title=eff_label,
        description=options.get("description", None),
        disabled=disabled,
        showDivider=False if (capturing and options.get("recessed")) else bool(options.get("showDivider", True)),
        control=pr.Panel(
            style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0),
            children=controls,
        ),
        style=style,
    )
    if capturing and options.get("recessed"):
        return pr.Panel(
            style=pr.Style(width="100%", flexShrink=0),
            children=[
                pr.Image(color=rgba_to_color((105.0 / 255.0, 105.0 / 255.0, 107.0 / 255.0, 1.0)),
                         style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, height=1.0, zIndex=3)),
                pr.Image(color=rgba_to_color((88.0 / 255.0, 88.0 / 255.0, 90.0 / 255.0, 1.0)),
                         style=pr.Style(position=pr.Position.absolute, left=0, top=1, right=0, bottom=1, zIndex=1)),
                pr.Image(color=rgba_to_color((61.0 / 255.0, 61.0 / 255.0, 63.0 / 255.0, 1.0)),
                         style=pr.Style(position=pr.Position.absolute, left=0, right=0, bottom=0, height=1.0, zIndex=3)),
                pr.Panel(style=pr.Style(width="100%", zIndex=2), children=panel),
            ],
        )
    return panel


def _normalize_storage_segments(segments):
    if segments is None:
        return []
    if isinstance(segments, dict):
        out = []
        for key, lbl, rgba in _STORAGE_DEFAULT_SPECS:
            if key in segments:
                out.append({"key": key, "label": lbl, "sizeMB": max(0.0, float(segments[key])), "color": rgba_to_color(rgba)})
        return out
    color_by_key = dict((k, rgba_to_color(c)) for k, _l, c in _STORAGE_DEFAULT_SPECS)
    label_by_key = dict((k, l) for k, l, _c in _STORAGE_DEFAULT_SPECS)
    out = []
    for idx, item in enumerate(segments):
        k = item.get("key", "seg_%d" % idx)
        fb_rgba = _STORAGE_DEFAULT_SPECS[idx % len(_STORAGE_DEFAULT_SPECS)][2]
        col = coerce_color(item.get("color", None)) or color_by_key.get(k, rgba_to_color(fb_rgba))
        out.append({
            "key": k,
            "label": item.get("label", label_by_key.get(k, k)),
            "sizeMB": max(0.0, float(item.get("sizeMB", item.get("sizeMb", 0.0)))),
            "color": col,
        })
    return out


@pr.Component
def StorageGauge(segments=None, totalMB=8192.0, title="", style=None, **options):
    """Settings -> Storage multi-segment capacity bar + breakdown legend."""
    parsed = _normalize_storage_segments(segments)
    eff_total = float(options.get("totalMb", totalMB))
    used_mb = sum(seg["sizeMB"] for seg in parsed)
    denom = max(1.0, eff_total, used_mb)

    bar_slices = []
    legend_items = []
    for idx, seg in enumerate(parsed):
        pct = (seg["sizeMB"] / denom) * 100.0
        if pct > 0.0:
            bar_slices.append(
                pr.Image(key="bar_%d" % idx, color=seg["color"], style=pr.Style(width="%.2f%%" % pct, height="100%"))
            )
        legend_items.append(
            pr.Panel(
                key="leg_%d" % idx,
                style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=3.0),
                children=[
                    pr.Image(color=seg["color"], style=pr.Style(width=6.0, height=6.0)),
                    OreCaption(content="%s %s" % (seg["label"], _format_mb(seg["sizeMB"])), singleLine=True),
                ],
            )
        )

    heading = title if title else "本地已使用空间"
    usage_str = "%s / %s" % (_format_mb(used_mb), _format_mb(eff_total))

    return NineSlicePanel(
        textureId="panel_elevated_dark",
        style=merge_style(pr.Style(width="100%", padding=10.0, flexDirection=pr.FlexDirection.column, flexShrink=0, gap=6.0), style),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, justifyContent=pr.JustifyContent.space_between),
                children=[OreText(content=heading, variant="row_title"), OreCaption(content=usage_str)],
            ),
            NativeOreClipPanel(
                style=pr.Style(width="100%", height=8.0, flexDirection=pr.FlexDirection.row),
                children=[
                    pr.Image(color=palette_color("bg_darker"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0)),
                    pr.Panel(style=pr.Style(width="100%", height="100%", flexDirection=pr.FlexDirection.row), children=bar_slices),
                ],
            ),
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, flexWrap=pr.FlexWrap.wrap, alignItems=pr.AlignItems.center, gap=8.0),
                children=legend_items,
            ),
        ],
    )


def _emit_mode(mode_id, on_change):
    if callable(on_change):
        on_change(mode_id)


@pr.Component
def ControlModePreview(value="crosshair", onChange=None, style=None, **options):
    """Settings -> Touch 3-mode visual selector cards (`Crosshair / Touch / Joystick`)."""
    disabled = bool(options.get("disabled", False))
    modes = options.get("modes", None) or _TOUCH_CONTROL_MODES
    norm_val = _TOUCH_MODE_ALIASES.get(value, value)

    cards = []
    for idx, mode in enumerate(modes):
        is_sel = (mode["id"] == value or mode["id"] == norm_val)
        tid = mode.get("textureId", "hbui/control_mode_crosshair")
        if not has_texture(tid):
            tid = "hbui/control_mode_crosshair"
        lip = 0.0 if is_sel else 2.0
        cards.append(
            NativeOrePressable(
                key="cm_%d" % idx,
                skinPrefix="btn_primary" if is_sel else "btn_neutral",
                disabled=disabled,
                pressOffset=lip,
                sound=None if is_sel else "random.click",
                onClick=partial(_emit_mode, mode["id"], onChange),
                style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0, minWidth=76.0),
                children=pr.Panel(
                    style=pr.Style(
                        width="100%",
                        padding=6.0,
                        paddingBottom=6.0 + lip,
                        flexDirection=pr.FlexDirection.column,
                        alignItems=pr.AlignItems.center,
                        gap=3.0,
                    ),
                    children=[
                        OreImage(textureId=tid, style=pr.Style(width=72.0, height=40.0)),
                        OreText(content=mode.get("label", mode["id"]), variant="button", color=palette_color("white"), align=pr.TextAlignment.center),
                        OreCaption(content=mode.get("description", ""), align=pr.TextAlignment.center) if mode.get("description") else None,
                    ],
                ),
            )
        )

    direction = pr.FlexDirection.column if options.get("vertical", False) else pr.FlexDirection.row
    return pr.Panel(
        style=merge_style(pr.Style(width="100%", flexDirection=direction, alignItems=pr.AlignItems.stretch, flexShrink=0, gap=6.0), style),
        children=cards,
    )


def _copy_val(val, set_copied, on_copy):
    set_copied(True)
    if callable(on_copy):
        on_copy(val)


@pr.Component
def BuildInfoRow(label="", value="", onCopy=None, style=None, **options):
    """Settings -> General / About copyable build/version info row."""
    local_copied, set_copied = pr.use_state(False)
    is_copied = bool(local_copied if options.get("copied") is None else options["copied"])
    btn = None
    if bool(options.get("showCopy", True)):
        btn = OreButton(
            label=options.get("copiedLabel", "已复制") if is_copied else options.get("copyLabel", "复制"),
            icon="checkmarkIconMedium" if is_copied else None,
            style=pr.Style(minWidth=70.0),
            skinPrefix=options.get("skinPrefix") if not is_copied else None,
            role="primary" if is_copied else "secondary",
            disabled=bool(options.get("disabled", False)),
            onClick=partial(_copy_val, value, set_copied, onCopy),
        )
    if label:
        return OreOptionPanel(
            title=label, description=to_text_str(value), control=btn,
            showDivider=bool(options.get("showDivider", True)), style=style,
        )
    clip_val = bool(options.get("clipValue", True))
    container = NativeOreClipPanel if clip_val else pr.Panel
    val_style = (
        pr.Style(width="50%" if btn else "100%", height=26.0, justifyContent=pr.JustifyContent.center)
        if clip_val else pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, marginRight=8.0 if btn else 0.0, height=26.0, justifyContent=pr.JustifyContent.center)
    )
    version = container(
        style=val_style,
        children=OreCaption(content=to_text_str(value), singleLine=True),
    )
    return OreOptionPanel(
        children=pr.Panel(
            style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center,
                           justifyContent=pr.JustifyContent.space_between),
            children=[version, btn],
        ),
        showDivider=bool(options.get("showDivider", True)),
        style=style,
    )


@pr.Component
def GamertagCard(gamertag="", statusText="", signedIn=True, style=None, **options):
    """Settings -> Account profile card with avatar, gamertag, status & account buttons."""
    is_signed = bool(signedIn)
    presence = options.get("presenceStatus", "online" if is_signed else "offline")
    btns = []
    if options.get("onManage") is not None:
        btns.append(OreButton(label=options.get("manageLabel", "管理账户"), icon="externalLinkIcon", role="secondary", size="compact", onClick=options["onManage"]))
    sign_cb = options.get("onSignOut") if is_signed else options.get("onSignIn", options.get("onSignOut"))
    if sign_cb is not None:
        btns.append(OreButton(label=options.get("signOutLabel", "注销" if is_signed else "登录"), role="destructive" if is_signed else "primary", size="compact", onClick=sign_cb))

    return NineSlicePanel(
        textureId="panel_elevated_dark",
        style=merge_style(pr.Style(width="100%", padding=10.0, flexDirection=pr.FlexDirection.column, flexShrink=0, gap=6.0), style),
        children=[
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=8.0),
                children=[
                    PlayerAvatar(textureId=options.get("avatarTextureId", None), fallback=options.get("fallbackAvatar", "steve"), size=28.0, status=presence),
                    pr.Panel(
                        style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, gap=2.0),
                        children=[
                            pr.Panel(
                                style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=5.0),
                                children=[
                                    OreHeading(content=gamertag, level=4, singleLine=True),
                                    OreTag(text=options.get("badgeText", "已登录" if is_signed else "未登录"), role="primary" if is_signed else "neutral"),
                                ],
                            ),
                            OreCaption(content=statusText, singleLine=True) if statusText else None,
                        ],
                    ),
                ],
            ),
            pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, justifyContent=pr.JustifyContent.flex_end, gap=6.0), children=btns) if btns else None,
        ],
    )


def _reset_gamma(default_v, on_change, on_reset):
    if callable(on_change):
        on_change(default_v)
    if callable(on_reset):
        on_reset()


@pr.Component
def GammaCalibrationBar(value=50, minValue=0, maxValue=100, onChange=None, style=None, **options):
    """Settings -> Video -> Brightness / Gamma Creeper calibration card + `OreSlider`."""
    min_v = float(minValue)
    max_v = float(maxValue) if float(maxValue) > min_v else min_v + 100.0
    cur = max(min_v, min(max_v, float(value)))
    norm = (cur - min_v) / (max_v - min_v)
    disabled = bool(options.get("disabled", False))

    targets = (
        ("不可见", max(0.03, round(0.03 + 0.14 * norm, 3))),
        ("勉强可见", max(0.08, round(0.08 + 0.35 * norm, 3))),
        ("清晰可见", max(0.22, round(0.22 + 0.78 * norm, 3))),
    )
    cards = []
    for idx, (lbl, op) in enumerate(targets):
        cards.append(
            BevelBox(
                key="gm_%d" % idx,
                role="neutral100", borderWidth=1.0, bevelWidth=0.0,
                backgroundColor=rgba_to_color((0.05, 0.05, 0.055, 1.0)),
                borderColor=palette_color("border_dark"),
                style=pr.Style(flexGrow=1, flexShrink=0, flexBasis=0, padding=8.0, flexDirection=pr.FlexDirection.column, alignItems=pr.AlignItems.center, gap=4.0),
                children=[
                    OreImage(textureId="hbui/creeper_gamma", style=pr.Style(width=44.0, height=16.0, opacity=op)),
                    OreCaption(content=lbl, align=pr.TextAlignment.center),
                ],
            )
        )

    rows = [
        pr.Panel(style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, gap=6.0), children=cards),
        OreSlider(
            title=options.get("title", "亮度"),
            value=cur, minValue=min_v, maxValue=max_v,
            step=float(options.get("step", 1.0)),
            valueText="Gamma %d%%" % int(round(cur)),
            disabled=disabled, onChange=onChange,
        ),
    ]
    if options.get("onReset") is not None:
        def_v = options.get("defaultValue", 50)
        rows.append(
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, justifyContent=pr.JustifyContent.flex_end),
                children=OreButton(label="重置", role="secondary", size="compact", disabled=disabled, onClick=partial(_reset_gamma, def_v, onChange, options["onReset"])),
            )
        )
    return NineSlicePanel(
        textureId="panel_elevated_dark",
        style=merge_style(pr.Style(width="100%", padding=10.0, flexDirection=pr.FlexDirection.column, flexShrink=0, gap=8.0), style),
        children=rows,
    )


def _copy_seed_cb(seed_val, on_copy):
    if callable(on_copy):
        on_copy(to_text_str(seed_val))


@pr.Component
def SeedPickerRow(name="", seed="", onSelect=None, style=None, **options):
    """Create/Edit World seed row (supports preset template row OR seed input + Template/Copy actions)."""
    disabled = bool(options.get("disabled", False))
    on_copy = options.get("onCopy", None)
    on_pick = options.get("onPickTemplate", None)
    if on_copy is not None or on_pick is not None:
        btns = []
        if on_pick is not None:
            btns.append(OreButton(label=options.get("templateLabel", "模板"), role="secondary", size="compact", disabled=disabled, onClick=on_pick))
        if on_copy is not None:
            btns.append(SquareIconButton(icon="copyIcon", size=20.0, disabled=disabled, onClick=partial(_copy_seed_cb, seed, on_copy)))
        return OreOptionPanel(
            title=name if name else options.get("label", "世界种子"),
            description=to_text_str(seed),
            disabled=disabled,
            showDivider=bool(options.get("showDivider", True)),
            control=pr.Panel(style=pr.Style(flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=4.0), children=btns),
            style=style,
        )

    tid = options.get("textureId", "hbui/world-preview-default-fancy")
    if not has_texture(tid):
        tid = "hbui/world-preview-default-fancy"
    return NativeOrePressable(
        skinPrefix="btn_neutral", disabled=disabled, pressOffset=2.0, sound="random.click", onClick=onSelect,
        style=merge_style(pr.Style(width="100%", minHeight=34.0, flexShrink=0), style),
        children=pr.Panel(
            style=pr.Style(width="100%", paddingHorizontal=8.0, paddingVertical=4.0, paddingBottom=6.0, flexDirection=pr.FlexDirection.row, alignItems=pr.AlignItems.center, gap=8.0),
            children=[
                NativeOreClipPanel(
                    style=pr.Style(width=44.0, height=25.0, flexShrink=0),
                    children=OreImage(src=options.get("src", None), textureId=None if options.get("src") else tid, style=pr.Style(width=44.0, height=25.0)),
                ),
                pr.Panel(
                    style=pr.Style(flexGrow=1, flexShrink=1, flexDirection=pr.FlexDirection.column, gap=1.0),
                    children=[
                        OreEllipsisText(content=name, variant="row_title", color=palette_color("white")),
                        OreCaption(content="种子: %s" % to_text_str(seed), singleLine=True),
                    ],
                ),
                OreIcon(name="chevronRightIconSmall", size=8.0, small=True, color=palette_color("white")),
            ],
        ),
    )


def _emit_lang(lang_code, on_select):
    if callable(on_select):
        on_select(lang_code)


@pr.Component
def LanguageOptionRow(label="", code="", selected=False, onSelect=None, style=None, **options):
    """Settings -> Language radio selection row."""
    from .selection import OreRadio

    disabled = bool(options.get("disabled", False))
    eff_code = code if code != "" else options.get("localeCode", "")
    eff_label = label if label != "" else options.get("nativeName", eff_code)
    desc = options.get("englishName", eff_code if bool(options.get("showCode", False)) else None)
    sel_cb = partial(_emit_lang, eff_code, onSelect) if callable(onSelect) else None

    row = OreOptionPanel(
        title=eff_label,
        description=desc,
        disabled=disabled,
        showDivider=bool(options.get("showDivider", True)),
        control=OreRadio(selected=selected, onSelect=sel_cb, disabled=disabled),
        style=style,
    )
    if sel_cb is None:
        return row
    return NativeOrePressable(
        skins={"default": "transparent", "hover": "transparent", "pressed": "transparent", "disabled": "transparent"},
        disabled=disabled,
        pressOffset=0.0,
        sound="random.click",
        onClick=sel_cb,
        style=pr.Style(width="100%", flexShrink=0),
        children=row,
    )
