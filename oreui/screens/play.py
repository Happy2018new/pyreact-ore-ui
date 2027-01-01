# -*- coding: utf-8 -*-
"""Layer 3 Final UI Screens for Bedrock 1.26.71 Play (`/play/*`, Python 2.7)."""

from ..core.pyreact_bridge import get_pyreact
from ..templates import AddServerFormTemplate, PlayTemplate

pr = get_pyreact()


@pr.Component
def PlayScreen(initialTab="all", initialViewMode="grid", onBack=None, **options):
    """Official `/play/all`, `/play/realms`, `/play/servers` final route screen."""
    return PlayTemplate(
        initialTab=initialTab,
        initialViewMode=initialViewMode,
        onBack=onBack,
        **options
    )


@pr.Component
def AddServerScreen(onBack=None, onAdd=None, onAddAndPlay=None, **options):
    """Official `/play/servers/add` final route screen."""
    return AddServerFormTemplate(
        onBack=onBack,
        onAdd=onAdd,
        onAddAndPlay=onAddAndPlay,
        **options
    )
