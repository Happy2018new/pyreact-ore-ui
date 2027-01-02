# -*- coding: utf-8 -*-
"""Ore UI v2 Screen Templates package (Python 2.7, client-side)."""

from ._play_prompts import (
    JoinExperienceTemplate,
    MobileDataBlockedTemplate,
    OnlinePlayWarningTemplate,
    RenderDistanceWarningTemplate,
    TouchControlSelectionTemplate,
)
from ._play_servers import AddServerFormTemplate
from ._play_subpages import (
    EditServerFormTemplate,
    SavedServersTemplate,
    ServerExperienceDetailsTemplate,
)
from ._world_companions import (
    EditRealmWorldTemplate,
    EditWorldThumbnailTemplate,
    ExportWorldTemplate,
    StartFromTemplateTemplate,
)
from .create_new_world import CreateNewWorldTemplate, SeedTemplatesTemplate
from .play_screen import PlayTemplate
from .settings_screen import SettingsTemplate
from .worlds_edit import EditWorldTemplate
from ..template_services import TemplateServices

__all__ = [
    "AddServerFormTemplate",
    "CreateNewWorldTemplate",
    "EditRealmWorldTemplate",
    "EditServerFormTemplate",
    "EditWorldTemplate",
    "EditWorldThumbnailTemplate",
    "ExportWorldTemplate",
    "JoinExperienceTemplate",
    "MobileDataBlockedTemplate",
    "OnlinePlayWarningTemplate",
    "PlayTemplate",
    "RenderDistanceWarningTemplate",
    "SavedServersTemplate",
    "SeedTemplatesTemplate",
    "ServerExperienceDetailsTemplate",
    "SettingsTemplate",
    "StartFromTemplateTemplate",
    "TouchControlSelectionTemplate",
    "TemplateServices",
]
