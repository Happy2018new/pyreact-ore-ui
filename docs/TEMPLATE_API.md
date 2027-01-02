# Reusable template inputs

Ore UI templates accept page data and behavior from their caller. The templates
do not import the offline fixture module. Showcase compatibility is provided by
`resolve_template_services()` at the template boundary.

## Basic use

```python
from oreui import TemplateServices
from oreui.templates import CreateNewWorldTemplate, SettingsTemplate

services = TemplateServices(
    state={"isOnline": True, "isTrial": False},
    actions={
        ("vanilla.worldStartup", "startLocalWorld"): start_world,
        ("vanilla_menus_update_settings", "updateBoolean"): save_boolean,
    },
)

CreateNewWorldTemplate(
    initialData={"worldData": {"general": {"worldName": "新世界"}}},
    seedTemplates=[{"title": "平原", "seedValue": "12345"}],
    onCreate=submit_world,
    services=services,
)

SettingsTemplate(
    settingsData=my_settings,
    profile={"gamertag": "Builder"},
    services=services,
)
```

`TemplateServices.data` contains named page data, `state` contains host or
application state, and `actions` maps `(facet, method)` pairs to callbacks. For
a shared dispatcher, use the string key `"invoke"` and provide a callback shaped as
`invoke(facet, method, *args)`. Templates can request navigation and feedback
through `services.navigate(route, replace=False)` and
`services.notify(message)`. These return `False` when an explicitly supplied
service has no matching handler. The showcase adapter provides the existing
in-app route and snackbar behavior.

When a template receives a named parameter such as `worlds`, `settingsData`, or
`initialData`, that parameter takes precedence over the matching default data.
When a parameter is omitted, services can provide equivalent named data through
`TemplateServices.data`. The legacy showcase adapter remains the default for
existing calls that omit `services`.

`data` keys use the source names consumed by the templates. Common keys include
`worlds_list_zh`, `lan_worlds_zh`, `friend_worlds_zh`,
`create_new_world_zh`, `seed_templates_zh`, `world_editor_zh`,
`resource_packs_zh`, `realms_list_zh`, `play_servers_fab_zh`,
`external_servers_zh`, `settings_main_zh`, and `settings_ingame_zh`.
`state` keys are read directly, including `isOnline`, `isTrial`, `isLoggedIn`,
`storage`, `vanilla.inbox`, `vanilla.notificationOptions`,
`vanilla.worldTemplateOperations`, and `vanilla.thirdPartyWorldList`.
Prefer a template's named parameter when one exists. Use these service keys
when one shared object should supply inputs to multiple nested templates.

## Page inputs

| Template | Caller-owned inputs | Actions commonly supplied |
| --- | --- | --- |
| `PlayTemplate` | `worlds`, `lanWorlds`, `friendWorlds`, `servers`, `serverDraft`, `serverFabData`, `realmsData`, `realmInviteData`, `socialData`, `runtimeState`, `initialSubpage`, `experienceData` | `onPlayWorld`, `onEditWorld`, `onCreateWorld`, `onCreateRealm`, `onCreateNewFromTemplate`, `onSubmitServer`, `onSaveServer`, `onDeleteServer`, `onLoadServer`, `onOpenExperience`, realm callbacks |
| `CreateNewWorldTemplate` | `initialData`, `seedTemplates` | `onCreate`, `onCreateRealm`, `onMarketplace` |
| `SeedTemplatesTemplate` | `templates` | `onSelect`, `onBack` |
| `EditWorldTemplate` | `world`, `worldId`, `socialData`, `socialRuntimeState` | `onWorldChange`, `onDuplicateWorld`, `onDeleteWorld`, `onPlay`, `onMarketplace` |
| `SettingsTemplate` | `settingsData`, `profile`, `storageData`, `worldId` | `onSettingChange`, `actionHandlers` keyed by setting ID, `onAction`, `onOpenWorldPacks`, or `TemplateServices.actions` |
| `PlayRealmsTab` | `realmsData` or normalized `realms`, `loadState`, `inviteData`, `runtimeState` | `onPlayRealm`, `onRealmHub`, `onInvites`, `onAddJoin` |
| `PlayServersTab` | `fabData`, `servers`, `runtimeState` | `onAddServer`, `onSavedServers`, `onPlayServer`, `onOpenExperience` |
| `SavedServersTemplate` | `servers` | `onLoadServer`, `onEditServer`, `onSaveServer`, `onDeleteServer` |
| `EditServerFormTemplate` | `server` or `servers` | `onSave`, `onDelete`, `onBack`, `onDone` |
| `ServerExperienceDetailsTemplate` | `experienceData`, `runtimeState` | `onBack` plus host actions through services |
| `StartFromTemplateTemplate` | `templates` as records with `title`, `creator`, and `image` or `src`; `runtimeState` | `onCreateNew`, `onBack` |
| `EditWorldThumbnailTemplate` | `screenshots` | `onSelect`, `onSort`, `onBack` |
| `ExportWorldTemplate` | `worldId`, `mode` | `onExport(worldId, mode, options)`, `onBack` |
| `MainMenuTemplate` | `profile`, `inboxUnreadCount`, `onlineFriendsCount`, `primaryActions`, `secondaryActions`, `topRightActions`, `paperDoll`, `socialData`, `runtimeState` | `onPlay`, `onMarketplace`, `onDressingRoom`, `onSettings`, `onInbox`, `onSocial`, `onProfile` |
| `WizardStepLayout` / `ChoiceCardGridTemplate` / `SafeZoneCalibrationTemplate` / `OnboardingSummaryTemplate` / `FeaturePromoSplitCard` | `title`, `cards`, `safeZone`, `profile`, `summary`, `bullets`, `illustration`, `skipLabel`, `bare`, `runtimeState` | `onSelect`, `onConfirm`, `onReset`, `onSkip`, `onBack`, `onProceed` |
| `SignInOfferTemplate` / `AccountSummaryTemplate` / `FirstTimeSignInTemplate` / `AccountUnlinkTemplate` | `variant`, `profile`, `gamerscore`, `runtimeState` | `onSignIn`, `onLater`, `onUnlink`, `onProceed`, `onClose` |
| `ErrorDecisionTemplate` / `DisconnectedTemplate` / `ErrorDetailsTemplate` / `PlayerBannedModalTemplate` / `PlayerReportTemplate` | `errorInfo`, `banInfo`, `gamertag`, `xuid`, `isFriend`, `runtimeState` | `onBackToMenu`, `onReconnect`, `onLearnMore`, `onSubmitReport`, `onClose` |
| `BatchSelectionListTemplate` / `StorageListTemplate` / `StorageManageWorldTemplate` / `StorageManageOldWorldTemplate` / `StorageConversionResultTemplate` | `categoryType`, `items`, `worldId`, `world`, `errorCode`, `runtimeState` | `onDeleteItems`, `onDeleteWorld`, `onConvert`, `onPlay`, `onBack` |
| Prompt templates | initial IDs and status through named parameters or `runtimeState` | completion and navigation callbacks, plus host actions through services |

For `SettingsTemplate`, `settingsData` uses the same data model as the official
settings source: `groupInfo`, `groups`, `booleans`, `numbers`, `options`,
`strings`, `actions`, `texts`, `banners`, and `keybindDefaults`. Each group and
setting keeps the original identifier so native state updates and reset behavior
remain addressable. `storageData` is a list of `(label, used_bytes, total_bytes)`
rows. The optional `profile` value can be a display name or a dictionary
containing `gamertag`.

`CreateNewWorldTemplate.initialData` follows the world editor model and may
provide `worldData`, `worldPreviewImagePath`, and the world fields under
`worldData.general`, `advanced`, `multiplayer`, `cheats`, and `betaFeatures`.
`seedTemplates` is a list of records with a `seedValue` and the display fields
used by the picker.

`EditWorldTemplate.world` accepts the selected world record, including its
`worldData` and `resourcePacks`. Supplying the complete record avoids the
showcase lookup by `worldId`.

When creating a world with explicit services, omitted initial values use the
template's neutral initial state. Showcase sample worlds and social profiles
come from the showcase fixture adapter. Pass `selfProfile` in `runtimeState`
when social membership rules need the current player's identity.

`PlayTemplate` forwards `runtimeState`, services, explicit worlds/servers, and
callbacks into its nested realm, server, warning, edit, and create screens.
Standalone subtemplates can be mounted directly with the same inputs.

## Host actions

Navigation and feedback use the service keys `("oreui.navigation", "navigate")`
and `("oreui.feedback", "notify")`. Their callbacks receive `(route, replace)`
and `message`. `SettingsTemplate.actionHandlers` is a dictionary keyed by the
official setting action ID. A specific handler runs only for that ID, so it
does not suppress other default setting actions.

The host operation callback receives its declared arguments. For example:

```python
services = TemplateServices(
    actions={
        ("vanilla.externalServerWorldList", "editExternalServerWorld"): save_server,
        ("vanilla.partyCommands", "createParty"): create_party,
        ("oreui.navigation", "navigate"): navigate,
        ("oreui.feedback", "notify"): show_notification,
        ("oreui.worlds", "export"): export_world,
    },
)
```

Templates own local view state such as the active tab, open modal, and current
form draft. Callers own persisted records, game operations, navigation outside
the template, and any state that must survive unmounting.
