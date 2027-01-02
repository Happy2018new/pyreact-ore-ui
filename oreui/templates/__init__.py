# -*- coding: utf-8 -*-
"""Ore UI v2 Screen Templates package (Python 2.7, client-side)."""

from ._global_overlays import (
    GlobalErrorModal,
    GlobalInputLegendHost,
    GlobalModalManager,
    GlobalServerJoinOverlay,
    GlobalTexturePreloader,
    IdleOverlayTemplate,
)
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
from .account_sign_in import (
    AccountSummaryTemplate,
    AccountUnlinkTemplate,
    FirstTimeSignInTemplate,
    MsaProfileTemplate,
    SignInOfferTemplate,
)
from .create_new_world import CreateNewWorldTemplate, SeedTemplatesTemplate
from .errors_and_reports import (
    DisconnectedDetailsTemplate,
    DisconnectedTemplate,
    ErrorDecisionTemplate,
    ErrorDetailsTemplate,
    PlayerBannedModalTemplate,
    PlayerReportTemplate,
)
from .main_menu import MainMenuTemplate
from .new_player_path import (
    NewPlayerPathCharacterSelectorTemplate,
    NewPlayerPathModeTemplate,
    NewPlayerPathRedirectTemplate,
    NewPlayerPathSignInTemplate,
    NewPlayerPathSummaryTemplate,
    NewPlayerPathSurvivalDifficultyTemplate,
    NewPlayerPathTouchControlSelectionTemplate,
    NewPlayerPathTutorialTemplate,
)
from .play_screen import PlayTemplate
from .pre_start import (
    CloudSyncTemplate,
    PreStartAccessibilitySettingsTemplate,
    PreStartAutoSaveTemplate,
    PreStartBrandMomentTemplate,
    PreStartFirstTimeSignInTemplate,
    PreStartMsaProfileTemplate,
    PreStartPlatformSignInTemplate,
    PreStartScreenSizeTemplate,
    PreStartTemplate,
)
from .settings_screen import SettingsTemplate
from .storage_manager import (
    BatchSelectionListTemplate,
    StorageConversionResultTemplate,
    StorageListTemplate,
    StorageManageOldWorldTemplate,
    StorageManageWorldTemplate,
)
from .wizard_shell import (
    ChoiceCardGridTemplate,
    FeaturePromoSplitCard,
    OnboardingSummaryTemplate,
    SafeZoneCalibrationTemplate,
    WizardStepLayout,
)
from .worlds_edit import EditWorldTemplate
from ..template_services import TemplateServices

__all__ = [
    "AccountSummaryTemplate",
    "AccountUnlinkTemplate",
    "AddServerFormTemplate",
    "BatchSelectionListTemplate",
    "ChoiceCardGridTemplate",
    "CloudSyncTemplate",
    "CreateNewWorldTemplate",
    "DisconnectedDetailsTemplate",
    "DisconnectedTemplate",
    "EditRealmWorldTemplate",
    "EditServerFormTemplate",
    "EditWorldTemplate",
    "EditWorldThumbnailTemplate",
    "ErrorDecisionTemplate",
    "ErrorDetailsTemplate",
    "ExportWorldTemplate",
    "FeaturePromoSplitCard",
    "FirstTimeSignInTemplate",
    "GlobalErrorModal",
    "GlobalInputLegendHost",
    "GlobalModalManager",
    "GlobalServerJoinOverlay",
    "GlobalTexturePreloader",
    "IdleOverlayTemplate",
    "JoinExperienceTemplate",
    "MainMenuTemplate",
    "MobileDataBlockedTemplate",
    "MsaProfileTemplate",
    "NewPlayerPathCharacterSelectorTemplate",
    "NewPlayerPathModeTemplate",
    "NewPlayerPathRedirectTemplate",
    "NewPlayerPathSignInTemplate",
    "NewPlayerPathSummaryTemplate",
    "NewPlayerPathSurvivalDifficultyTemplate",
    "NewPlayerPathTouchControlSelectionTemplate",
    "NewPlayerPathTutorialTemplate",
    "OnboardingSummaryTemplate",
    "OnlinePlayWarningTemplate",
    "PlayTemplate",
    "PlayerBannedModalTemplate",
    "PlayerReportTemplate",
    "PreStartAccessibilitySettingsTemplate",
    "PreStartAutoSaveTemplate",
    "PreStartBrandMomentTemplate",
    "PreStartFirstTimeSignInTemplate",
    "PreStartMsaProfileTemplate",
    "PreStartPlatformSignInTemplate",
    "PreStartScreenSizeTemplate",
    "PreStartTemplate",
    "RenderDistanceWarningTemplate",
    "SafeZoneCalibrationTemplate",
    "SavedServersTemplate",
    "SeedTemplatesTemplate",
    "ServerExperienceDetailsTemplate",
    "SettingsTemplate",
    "SignInOfferTemplate",
    "StartFromTemplateTemplate",
    "StorageConversionResultTemplate",
    "StorageListTemplate",
    "StorageManageOldWorldTemplate",
    "StorageManageWorldTemplate",
    "TemplateServices",
    "TouchControlSelectionTemplate",
    "WizardStepLayout",
]
