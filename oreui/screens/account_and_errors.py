# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Layer 3 Final UI Screens for Bedrock 1.26.71 Sign-In, Account & Errors (Python 2.7).

Exports all 12 dedicated screen entries:
  - `MsaProfileScreen` (`/msa-profile`)
  - `SignInAchievementsScreen` (`/sign-in-achievements`)
  - `SignInAddFriendScreen` (`/sign-in-add-friend`)
  - `SignInDressingRoomScreen` (`/sign-in-dressing-room`)
  - `SignInMarketplaceScreen` (`/sign-in-marketplace`)
  - `SignInWorldsFriendsServersScreen` (`/sign-in-worlds-friends-servers`)
  - `FirstTimeSignInScreen` (`/first-time-sign-in`)
  - `AccountUnlinkScreen` (`/account-unlink`)
  - `PlayerBannedModalScreen` (`/player-banned-modal`)
  - `PlayerReportScreen` (`/player-report`)
  - `DisconnectedScreen` (`/disconnected`)
  - `DisconnectedDetailsScreen` (`/disconnected/details`)
"""

from ..core.pyreact_bridge import get_pyreact
from ..templates.account_sign_in import (
    AccountUnlinkTemplate,
    FirstTimeSignInTemplate,
    MsaProfileTemplate,
    SignInOfferTemplate,
)
from ..templates.errors_and_reports import (
    DisconnectedDetailsTemplate,
    DisconnectedTemplate,
    PlayerBannedModalTemplate,
    PlayerReportTemplate,
)

pr = get_pyreact()

__all__ = [
    "MsaProfileScreen",
    "SignInAchievementsScreen",
    "SignInAddFriendScreen",
    "SignInDressingRoomScreen",
    "SignInMarketplaceScreen",
    "SignInWorldsFriendsServersScreen",
    "FirstTimeSignInScreen",
    "AccountUnlinkScreen",
    "PlayerBannedModalScreen",
    "PlayerReportScreen",
    "DisconnectedScreen",
    "DisconnectedDetailsScreen",
]


@pr.Component
def MsaProfileScreen(profile=None, onContinue=None, onSignOut=None,
                     services=None, **options):
    """Official `/msa-profile` final route screen."""
    return MsaProfileTemplate(
        profile=profile,
        onContinue=onContinue,
        onSignOut=onSignOut,
        services=services,
        **options
    )


@pr.Component
def SignInAchievementsScreen(onSignIn=None, onLater=None, onClose=None,
                             services=None, **options):
    """Official `/sign-in-achievements` final route screen."""
    return SignInOfferTemplate(
        variant="achievements",
        onSignIn=onSignIn,
        onLater=onLater,
        onClose=onClose,
        services=services,
        **options
    )


@pr.Component
def SignInAddFriendScreen(onSignIn=None, onLater=None, onClose=None,
                          services=None, **options):
    """Official `/sign-in-add-friend` final route screen."""
    return SignInOfferTemplate(
        variant="add_friend",
        onSignIn=onSignIn,
        onLater=onLater,
        onClose=onClose,
        services=services,
        **options
    )


@pr.Component
def SignInDressingRoomScreen(onSignIn=None, onLater=None, onClose=None,
                             services=None, **options):
    """Official `/sign-in-dressing-room` final route screen."""
    return SignInOfferTemplate(
        variant="dressing_room",
        onSignIn=onSignIn,
        onLater=onLater,
        onClose=onClose,
        services=services,
        **options
    )


@pr.Component
def SignInMarketplaceScreen(onSignIn=None, onLater=None, onClose=None,
                            services=None, **options):
    """Official `/sign-in-marketplace` final route screen."""
    return SignInOfferTemplate(
        variant="marketplace",
        onSignIn=onSignIn,
        onLater=onLater,
        onClose=onClose,
        services=services,
        **options
    )


@pr.Component
def SignInWorldsFriendsServersScreen(onSignIn=None, onLater=None, onClose=None,
                                     services=None, **options):
    """Official `/sign-in-worlds-friends-servers` final route screen."""
    return SignInOfferTemplate(
        variant="worlds_friends_servers",
        onSignIn=onSignIn,
        onLater=onLater,
        onClose=onClose,
        services=services,
        **options
    )


@pr.Component
def FirstTimeSignInScreen(onSignIn=None, onLater=None, services=None, **options):
    """Official `/first-time-sign-in` final route screen."""
    return FirstTimeSignInTemplate(
        onSignIn=onSignIn,
        onLater=onLater,
        services=services,
        **options
    )


@pr.Component
def AccountUnlinkScreen(profile=None, status=None, onConfirmUnlink=None,
                        onCancel=None, services=None, **options):
    """Official `/account-unlink` final route screen."""
    return AccountUnlinkTemplate(
        profile=profile,
        status=status,
        onConfirmUnlink=onConfirmUnlink,
        onCancel=onCancel,
        services=services,
        **options
    )


@pr.Component
def PlayerBannedModalScreen(banInfo=None, onLearnMore=None, onClose=None,
                            services=None, **options):
    """Official `/player-banned-modal` final route screen."""
    return PlayerBannedModalTemplate(
        banInfo=banInfo,
        onLearnMore=onLearnMore,
        onClose=onClose,
        services=services,
        **options
    )


@pr.Component
def PlayerReportScreen(gamertag="AlexCrafter", xuid="2535498765432100",
                       isFriend=True, areas=None, reasons=None,
                       onSubmit=None, onCancel=None, onBack=None,
                       services=None, **options):
    """Official `/player-report` final route screen."""
    return PlayerReportTemplate(
        gamertag=gamertag,
        xuid=xuid,
        isFriend=isFriend,
        areas=areas,
        reasons=reasons,
        onSubmit=onSubmit,
        onCancel=onCancel,
        onBack=onBack,
        services=services,
        **options
    )


@pr.Component
def DisconnectedScreen(errorInfo=None, onReturnMenu=None, onReconnect=None,
                       onLearnMore=None, onDetails=None, services=None, **options):
    """Official `/disconnected` final route screen."""
    return DisconnectedTemplate(
        errorInfo=errorInfo,
        onReturnMenu=onReturnMenu,
        onReconnect=onReconnect,
        onLearnMore=onLearnMore,
        onDetails=onDetails,
        services=services,
        **options
    )


@pr.Component
def DisconnectedDetailsScreen(errorInfo=None, details=None, onBack=None,
                              services=None, **options):
    """Official `/disconnected/details` final route screen."""
    return DisconnectedDetailsTemplate(
        errorInfo=errorInfo,
        details=details,
        onBack=onBack,
        services=services,
        **options
    )
