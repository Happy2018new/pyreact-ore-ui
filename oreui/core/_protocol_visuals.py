# -*- coding: utf-8 -*-
"""Dual-mode adapter for all 9 Bedrock 1.26.71 custom URL protocols (Python 2.7).

Implements Section 3.7.2 of `docs/STEP7_EXECUTION_PLAN.md`:
  - Supports `geo-item://`, `paperdoll://`, `qr://`, `minimap://`, `structure://`,
    `profile-img://`, `pack://`, `id://`, and `ui://`.
  - Live ModSDK mode: renders genuine NetEase 3D `pr.Item` (`ItemRenderer`) and
    `pr.PaperDoll` (`netease_paper_doll_renderer`, automatically hidden while any
    Modal/Drawer suppresses 3D bleed!).
  - Protocol URI / Oracle parity mode (`is_oracle_mode() == True`): maps deterministically
    to the 75 same-source static PNGs in `oreui.tokens.protocol_fallbacks`.
"""

from ..tokens.cover_variants import COVER_VARIANTS
from ..tokens.protocol_fallbacks import PROTOCOL_FALLBACKS
from ._image import OreImage
from ._portal import use_paperdoll_suppressed
from .metrics import get_gui_scale, is_oracle_mode
from .pyreact_bridge import get_pyreact

_PR = get_pyreact()

_PROTOCOL_PREFIXES = (
    "geo-item://",
    "paperdoll://",
    "qr://",
    "minimap://",
    "structure://",
    "profile-img://",
    "pack://",
    "id://",
    "ui://",
)


def cover_texture(src, width, height):
    scale = get_gui_scale()
    return COVER_VARIANTS.get((src, int(round(width * scale)), int(round(height * scale))))


def is_protocol_uri(src):
    if not src:
        return False
    s = str(src)
    for pfx in _PROTOCOL_PREFIXES:
        if s.startswith(pfx):
            return True
    return False


def resolve_protocol_fallback(uri):
    """Resolve custom protocol `uri` to `(modsdk_tex_path, w, h)` or None."""
    if not uri:
        return None
    s = str(uri)
    if s in PROTOCOL_FALLBACKS:
        return PROTOCOL_FALLBACKS[s]
    if s.startswith("ui://"):
        stripped = s[len("ui://"):]
        for cand in (stripped, stripped.rsplit(".", 1)[0]):
            if cand:
                return (cand, None, None)
    base_no_query = s.split("?", 1)[0]
    for key, val in PROTOCOL_FALLBACKS.items():
        if key.split("?", 1)[0] == base_no_query:
            return val
    scheme = s.split("://", 1)[0] + "://"
    for key, val in PROTOCOL_FALLBACKS.items():
        if key.startswith(scheme):
            return val
    return None


@_PR.Component
def OreItemVisual(**props):
    """Render live NetEase `pr.Item` or same-source `geo-item://` fallback texture."""
    identifier = props.get("identifier")
    aux = props.get("aux", 0)
    enchant = props.get("enchant", False)
    itemDict = props.get("itemDict")
    protocolUri = props.get("protocolUri")
    size = props.get("size", 16.0)
    style = props.get("style")
    uri = protocolUri
    if uri is None and identifier and is_protocol_uri(identifier):
        uri = identifier

    if is_oracle_mode() or uri is not None or (not identifier and not itemDict):
        lookup = uri
        if lookup is None and identifier:
            short_name = str(identifier).split(":", 1)[-1]
            lookup = "geo-item://" + short_name
        fb = resolve_protocol_fallback(lookup or "geo-item://chest")
        tex_src = fb[0] if fb is not None else "textures/pyreact_ore/skin/transparent"
        return OreImage(
            src=tex_src,
            width=size,
            height=size,
            fit="contain",
            style=style,
        )

    return _PR.Item(
        identifier=identifier,
        aux=aux,
        enchant=enchant,
        itemDict=itemDict,
        style=_PR.Style(width=size, height=size, flexShrink=0).merge(style),
    )


@_PR.Component
def OrePaperDollVisual(**props):
    """Render live NetEase `pr.PaperDoll` (with Modal 3D suppression) or `paperdoll://` fallback."""
    entityId = props.get("entityId")
    entityIdentifier = props.get("entityIdentifier")
    protocolUri = props.get("protocolUri")
    width = props.get("width", 44.0)
    height = props.get("height", 58.0)
    scale = props.get("scale", 1.0)
    initRotY = props.get("initRotY", 0.0)
    style = props.get("style")
    suppressed = use_paperdoll_suppressed()
    base_style = _PR.Style(width=width, height=height, flexShrink=0).merge(style)

    if suppressed:
        return _PR.Panel(style=base_style)

    if is_oracle_mode() or protocolUri is not None or (not entityId and not entityIdentifier):
        fb = resolve_protocol_fallback(
            protocolUri or "paperdoll://AlexCrafter?width=222&height=294"
        )
        tex_src = fb[0] if fb is not None else "textures/pyreact_ore/skin/transparent"
        return OreImage(src=tex_src, width=width, height=height, fit="contain", style=base_style)

    return _PR.PaperDoll(
        entityId=entityId,
        entityIdentifier=entityIdentifier,
        scale=scale,
        initRotY=initRotY,
        style=base_style,
    )


@_PR.Component
def OreAssetImage(src, width=None, height=None, fit="fill", color=None, style=None, smooth=False):
    """Render any standard Ore UI texture OR any of the 9 custom protocol URIs seamlessly."""
    if fit in ("cover", "fill") and smooth and isinstance(width, (int, float)) and isinstance(height, (int, float)):
        filtered = cover_texture(src, width, height)
        if filtered:
            scale = float(get_gui_scale())
            snap_w = float(int(round(width * scale))) / scale
            snap_h = float(int(round(height * scale))) / scale
            return OreImage(src=filtered, width=snap_w, height=snap_h, color=color, style=style)
    if is_protocol_uri(src):
        fb = resolve_protocol_fallback(src)
        if fb is not None:
            return OreImage(
                src=fb[0],
                width=width if width is not None else fb[1],
                height=height if height is not None else fb[2],
                naturalSize=fb[1:3],
                smooth=smooth,
                fit=fit,
                color=color,
                style=style,
            )
    return OreImage(src=src, width=width, height=height, fit=fit, color=color, style=style, smooth=smooth)
