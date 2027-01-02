# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Layer 3 Final UI Screens for Bedrock 1.26.71 Main Menu & Global Overlays (Python 2.7)."""

from ..components import OreSnackbarHost, OreToastHost
from ..components._utils import normalize_children_list
from ..core import OrePortalHost, get_pyreact
from ..templates._global_overlays import (
    GlobalErrorModal,
    GlobalInputLegendHost,
    GlobalModalManager,
    GlobalServerJoinOverlay,
    GlobalTexturePreloader,
    IdleOverlayTemplate,
)
from ..templates.main_menu import MainMenuTemplate

pr = get_pyreact()


@pr.Component
def MainMenuScreen(**props):
    """Official `/main-menu` final route screen."""
    return MainMenuTemplate(**props)


@pr.Component
def IdleRouteScreen(**props):
    """Official `/idle-route` final route screen."""
    return IdleOverlayTemplate(**props)


@pr.Component
def GlobalOverlaysShell(
    children=None,
    modals=None,
    onDismissModal=None,
    errorModal=None,
    serverJoin=None,
    inputLegend=None,
    preloadTextures=None,
    services=None,
    **options
):
    """Top-level Bedrock `Dy` / `WDe` global overlays shell mounting `BDe`, `LE`, `U3`, `um`, `JS`."""
    layers = normalize_children_list(children)

    if bool(options.get("enablePreloader", True)):
        layers.append(
            GlobalTexturePreloader(
                textures=preloadTextures,
                keepFrames=int(options.get("preloadFrames", 2)),
                includeSkins=bool(options.get("includeSkins", True)),
            )
        )

    if isinstance(inputLegend, dict):
        layers.append(GlobalInputLegendHost(**inputLegend))
    elif inputLegend:
        layers.append(GlobalInputLegendHost(items=inputLegend))

    if isinstance(serverJoin, dict):
        sj_kwargs = dict(serverJoin)
        sj_kwargs.setdefault("services", services)
        layers.append(GlobalServerJoinOverlay(**sj_kwargs))

    layers.append(
        GlobalModalManager(
            modals=modals,
            onDismiss=onDismissModal,
            services=services,
        )
    )

    if isinstance(errorModal, dict):
        err_kwargs = dict(errorModal)
        err_kwargs.setdefault("services", services)
        layers.append(GlobalErrorModal(**err_kwargs))

    if bool(options.get("mountHosts", True)):
        layers.append(OreSnackbarHost())
        layers.append(OreToastHost())
        layers.append(OrePortalHost())

    return pr.Panel(
        key="global_overlays_shell",
        style=pr.Style(width="100%", height="100%"),
        children=layers,
    )


__all__ = [
    "GlobalOverlaysShell",
    "IdleRouteScreen",
    "MainMenuScreen",
]
