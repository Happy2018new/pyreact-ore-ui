# -*- coding: utf-8 -*-
"""Layer 3 Final UI Screens for Bedrock 1.26.71 Pre-Start & Cloud Sync (`/pre-start/*`, `/cloud-sync`, Python 2.7)."""

from ..core.pyreact_bridge import get_pyreact
from ..templates.pre_start import (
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

pr = get_pyreact()


@pr.Component
def PreStartScreen(preStartFlow=None, cloudSyncFlow=None, onRedirect=None, **options):
    """Official `/pre-start` startup flow dispatcher screen."""
    return PreStartTemplate(
        preStartFlow=preStartFlow,
        cloudSyncFlow=cloudSyncFlow,
        onRedirect=onRedirect,
        **options
    )


@pr.Component
def PreStartAccessibilitySettingsScreen(onProceed=None, **options):
    """Official `/pre-start/accessibility-settings` final route screen."""
    return PreStartAccessibilitySettingsTemplate(onProceed=onProceed, **options)


@pr.Component
def PreStartScreenSizeScreen(onConfirm=None, onReset=None, **options):
    """Official `/pre-start/screen-size` final route screen."""
    return PreStartScreenSizeTemplate(onConfirm=onConfirm, onReset=onReset, **options)


@pr.Component
def PreStartPlatformSignInScreen(platform=None, onSignIn=None, onPlayOffline=None, **options):
    """Official `/pre-start/platform-sign-in` final route screen."""
    return PreStartPlatformSignInTemplate(
        platform=platform,
        onSignIn=onSignIn,
        onPlayOffline=onPlayOffline,
        **options
    )


@pr.Component
def PreStartBrandMomentScreen(phase=None, onGetStarted=None, onMoreOptions=None, **options):
    """Official `/pre-start/brand-moment/:phase?` final route screen."""
    return PreStartBrandMomentTemplate(
        phase=phase,
        onGetStarted=onGetStarted,
        onMoreOptions=onMoreOptions,
        **options
    )


@pr.Component
def PreStartAutoSaveScreen(onContinue=None, **options):
    """Official `/pre-start/auto-save` final route screen."""
    return PreStartAutoSaveTemplate(onContinue=onContinue, **options)


@pr.Component
def PreStartMsaProfileScreen(profile=None, returnTo="/main-menu", onConfirm=None, **options):
    """Official `/pre-start/msa-profile` final route screen."""
    return PreStartMsaProfileTemplate(
        profile=profile,
        returnTo=returnTo,
        onConfirm=onConfirm,
        **options
    )


@pr.Component
def PreStartFirstTimeSignInScreen(platform=None, onSignIn=None, onLater=None, **options):
    """Official `/pre-start/first-time-sign-in` final route screen."""
    return PreStartFirstTimeSignInTemplate(
        platform=platform,
        onSignIn=onSignIn,
        onLater=onLater,
        **options
    )


@pr.Component
def CloudSyncScreen(status=None, isBlocking=None, showCancelButton=None,
                    redirectTo=None, onCancel=None, onComplete=None, **options):
    """Official `/cloud-sync` final route screen."""
    return CloudSyncTemplate(
        status=status,
        isBlocking=isBlocking,
        showCancelButton=showCancelButton,
        redirectTo=redirectTo,
        onCancel=onCancel,
        onComplete=onComplete,
        **options
    )


__all__ = [
    "CloudSyncScreen",
    "PreStartAccessibilitySettingsScreen",
    "PreStartAutoSaveScreen",
    "PreStartBrandMomentScreen",
    "PreStartFirstTimeSignInScreen",
    "PreStartMsaProfileScreen",
    "PreStartPlatformSignInScreen",
    "PreStartScreen",
    "PreStartScreenSizeScreen",
]
