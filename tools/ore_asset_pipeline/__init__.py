"""Deterministic Bedrock 1.26.71 Ore UI -> NetEase ModSDK asset pipeline.

Modules:
  - `brarchive`: Verified Bedrock `.brarchive` binary archive reader (`magic=0x267052A0B125277D`, v1).
  - `extract_textures`: Full `hbui` (disk + atlas) + `editor` + `vanilla` texture/GIF/font extractor.
  - `nineslice`: CSS `border-image` & DDUI 9-slice parser, CSS->ModSDK `(L, R, T, B)` converter & validator.
  - `bake_gradients`: W3C CSS Images L3 premultiplied-alpha RGBA PNG gradient baker.
  - `cli`: End-to-end runner, `manifest.json` writer, and Python 2.7 catalog emitter.
"""
from .bake_gradients import bake_all_gradients, parse_css_gradient, render_gradient_image
from .brarchive import (
    BRARCHIVE_MAGIC,
    BRARCHIVE_VERSION,
    BrarchiveEntry,
    BrarchiveError,
    BrarchiveReader,
    load_pack_virtual_files,
    read_brarchive,
)
from .extract_textures import (
    DEFAULT_MODSDK_PREFIX,
    GIF_ZERO_DURATION_FALLBACK_MS,
    MAX_SPRITESHEET_DIM,
    convert_gif_to_spritesheets,
    convert_raster_to_rgba_image,
    extract_all_textures,
    extract_fonts_metadata,
)
from .nineslice import (
    build_nineslice_catalog,
    css_trbl_to_modsdk_lrtb,
    ddui_slice_to_width_rem,
    parse_border_image_slice,
    validate_nineslice_bounds,
)

_CLI_EXPORTS = frozenset({"emit_py27_catalog", "run_pipeline", "validate_py27_syntax"})


def __getattr__(name: str):
    """Lazily expose CLI helpers without triggering runpy double-import warnings."""
    if name in _CLI_EXPORTS:
        from . import cli

        return getattr(cli, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "BRARCHIVE_MAGIC",
    "BRARCHIVE_VERSION",
    "BrarchiveEntry",
    "BrarchiveError",
    "BrarchiveReader",
    "DEFAULT_MODSDK_PREFIX",
    "GIF_ZERO_DURATION_FALLBACK_MS",
    "MAX_SPRITESHEET_DIM",
    "bake_all_gradients",
    "build_nineslice_catalog",
    "convert_gif_to_spritesheets",
    "convert_raster_to_rgba_image",
    "css_trbl_to_modsdk_lrtb",
    "ddui_slice_to_width_rem",
    "emit_py27_catalog",
    "extract_all_textures",
    "extract_fonts_metadata",
    "load_pack_virtual_files",
    "parse_border_image_slice",
    "parse_css_gradient",
    "read_brarchive",
    "render_gradient_image",
    "run_pipeline",
    "validate_nineslice_bounds",
    "validate_py27_syntax",
]
