# -*- coding: utf-8 -*-
"""Layer 3 Final UI Screens for Bedrock 1.26.71 CreateNewWorld (`/create-new-world/*`, Python 2.7)."""

from ..core.pyreact_bridge import get_pyreact
from ..templates import CreateNewWorldTemplate, SeedTemplatesTemplate

pr = get_pyreact()


@pr.Component
def CreateNewWorldScreen(initialTab="general", onBack=None, onCreate=None, onCreateRealm=None, **options):
    """Official `/create-new-world/:tab` final route screen."""
    return CreateNewWorldTemplate(
        initialTab=initialTab,
        onBack=onBack,
        onCreate=onCreate,
        onCreateRealm=onCreateRealm,
        **options
    )


@pr.Component
def SeedTemplatesScreen(onBack=None, onSelect=None, **options):
    """Official `/create-new-world/seed-templates` final route screen."""
    return SeedTemplatesTemplate(
        onBack=onBack,
        onSelect=onSelect,
        **options
    )
