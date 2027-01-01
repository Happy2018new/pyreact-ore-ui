# -*- coding: utf-8 -*-
"""Ore UI v2 Screen Templates package (Python 2.7, client-side)."""

from ._play_servers import AddServerFormTemplate
from .create_new_world import CreateNewWorldTemplate, SeedTemplatesTemplate
from .play_screen import PlayTemplate
from .settings_screen import SettingsTemplate
from .worlds_edit import EditWorldTemplate

__all__ = [
    "AddServerFormTemplate",
    "CreateNewWorldTemplate",
    "EditWorldTemplate",
    "PlayTemplate",
    "SeedTemplatesTemplate",
    "SettingsTemplate",
]
