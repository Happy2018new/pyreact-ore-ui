# -*- coding: utf-8 -*-
"""Official Bedrock 1.26.71 Social Drawer & Friend Options Logic (`_j` / `KH`, Python 2.7).

Encapsulates all 16 official friend menu options, predicate evaluation, friends-list
merging/filtering/pagination (15/page), and exact host facet call dispatching so
`_EditWorldSocialHost` is 100% self-contained across every host template (`Play`,
`CreateNewWorld`, `EditWorld`, `ServerExperienceDetails`, etc.).
"""

from ..core._page_cache import coerce_utf8_bytes
from ..tokens.harness_fixtures import get_fixture, get_runtime_context, record_host_call

_DEFAULT_XBL_FRIENDS = (
    {
        "xuid": "2535498765432100",
        "gamerTag": "AlexCrafter",
        "gamertag": "AlexCrafter",
        "favoriteStatus": 1,
        "presence": 1,
        "partyPresence": 0,
        "presenceMessage": "正在玩 翡翠山谷生存",
        "isCurrentlyPlaying": True,
        "isFriend": True,
        "isBlocked": False,
        "isMuted": False,
        "relation": 0,
        "playingOnServerId": "",
        "playingOnRealmId": "",
    },
    {
        "xuid": "2535498765432101",
        "gamerTag": "NoorArchitect",
        "gamertag": "NoorArchitect",
        "favoriteStatus": 2,
        "presence": 1,
        "partyPresence": 0,
        "presenceMessage": "正在建造红石城堡",
        "isCurrentlyPlaying": True,
        "isFriend": True,
        "isBlocked": False,
        "isMuted": False,
        "relation": 0,
        "playingOnServerId": "",
        "playingOnRealmId": "",
    },
    {
        "xuid": "2535498765432102",
        "gamerTag": "KaiExplorer",
        "gamertag": "KaiExplorer",
        "favoriteStatus": 2,
        "presence": 3,
        "partyPresence": 0,
        "presenceMessage": "离线",
        "isCurrentlyPlaying": False,
        "isFriend": True,
        "isBlocked": False,
        "isMuted": False,
        "relation": 0,
        "playingOnServerId": "",
        "playingOnRealmId": "",
    },
)

_DEFAULT_SELF_PROFILE = {
    "xuid": "2535412345678901",
    "gamerTag": "SteveBuilder",
    "gamertag": "SteveBuilder",
    "presence": 1,
    "presenceMessage": "正在游玩 Minecraft",
    "isCurrentlyPlaying": True,
    "isFriend": False,
}


def is_legacy_social_drawer():
    """Official `_De`: switches to legacy friends drawer when `vanilla.parties` flag is False."""
    flags = get_runtime_context("featureFlags") or {}
    if "vanilla.parties" in flags:
        return not bool(flags["vanilla.parties"])
    return False


def get_default_social_tab(in_game=False):
    """Official `h$`: default to `party` when already in a party with members, else `people`."""
    party_q = get_runtime_context("vanilla.currentParty.dataQuery") or {}
    members_q = get_runtime_context("vanilla.currentParty.membersQuery") or {}
    if bool(party_q.get("isInParty", False)) and bool(members_q.get("members")):
        return "party"
    if in_game and get_runtime_context("enableWorldPlayersTab", False):
        return "world"
    return "people"


def _normalize_friend_entry(raw_f, idx):
    f = dict(raw_f)
    gt = coerce_utf8_bytes(f.get("gamertag") or f.get("gamerTag") or ("Test%d" % idx))
    f["gamertag"] = gt
    f["gamerTag"] = gt
    if "xuid" not in f:
        f["xuid"] = "25354987654321%02d" % idx
    f["xuid"] = coerce_utf8_bytes(f["xuid"]) if f["xuid"] is not None else ""
    f["platformId"] = coerce_utf8_bytes(f.get("platformId", ""))
    pres = int(f.get("presence", 1 if f.get("isCurrentlyPlaying", True) else 3))
    f["presence"] = pres
    if "isCurrentlyPlaying" not in f:
        f["isCurrentlyPlaying"] = (pres in (1, 2))
    if "presenceMessage" not in f:
        f["presenceMessage"] = "正在游玩 Minecraft" if f["isCurrentlyPlaying"] else "离线"
    else:
        f["presenceMessage"] = coerce_utf8_bytes(f["presenceMessage"])
    f["favoriteStatus"] = int(f.get("favoriteStatus", 2))
    f["relation"] = int(f.get("relation", 0))
    f["isBlocked"] = bool(f.get("isBlocked", False))
    f["isMuted"] = bool(f.get("isMuted", False))
    f["playingOnServerId"] = coerce_utf8_bytes(f.get("playingOnServerId", ""))
    f["playingOnRealmId"] = coerce_utf8_bytes(f.get("playingOnRealmId", ""))
    return f


def load_social_people_state():
    """Return official `KH` People state: self profile, status (`ready|signed_out|loading|error|empty`), online & offline lists."""
    ctx = get_runtime_context() or {}
    if ctx.get("isLoggedIn") is False:
        return {
            "status": "signed_out",
            "self_profile": dict(_DEFAULT_SELF_PROFILE),
            "online": [],
            "offline": [],
            "all_friends": [],
        }

    fl_ov = ctx.get("friendsListOverride")
    if isinstance(fl_ov, dict):
        xbl_state = int(fl_ov.get("xblLoadingState", 2))
        plat_state = int(fl_ov.get("platformLoadingState", 2))
        if xbl_state == 1 or plat_state == 1:
            return {"status": "loading", "self_profile": dict(_DEFAULT_SELF_PROFILE), "online": [], "offline": [], "all_friends": []}
        if xbl_state == 3 or plat_state == 3:
            return {"status": "error", "self_profile": dict(_DEFAULT_SELF_PROFILE), "online": [], "offline": [], "all_friends": []}
        raw_xbl = fl_ov.get("xblFriends")
        raw_plat = fl_ov.get("platformFriends") or []
        if isinstance(raw_xbl, dict) and "copy_index" in raw_xbl:
            base_src = _DEFAULT_XBL_FRIENDS[int(raw_xbl.get("copy_index", 0))]
            raw_list = []
            for r_i, row_patch in enumerate(raw_xbl.get("rows") or ()):
                item = dict(base_src)
                if isinstance(row_patch, dict):
                    if "gamerTag" in row_patch and "gamertag" not in row_patch:
                        item["gamertag"] = row_patch["gamerTag"]
                    elif "gamertag" in row_patch and "gamerTag" not in row_patch:
                        item["gamerTag"] = row_patch["gamertag"]
                    item.update(row_patch)
                if "gamerTag" not in (row_patch or {}) and "gamertag" not in (row_patch or {}):
                    item["gamerTag"] = "Test%d" % r_i
                    item["gamertag"] = "Test%d" % r_i
                if "xuid" not in (row_patch or {}):
                    item["xuid"] = "25354987654322%02d" % r_i
                raw_list.append(item)
        else:
            raw_list = list(raw_xbl or ()) + list(raw_plat or ())
    else:
        raw_list = [dict(x) for x in _DEFAULT_XBL_FRIENDS]

    patches = ctx.get("friendPatches") or {}
    for p_idx, p_vals in patches.items():
        if 0 <= int(p_idx) < len(raw_list) and isinstance(p_vals, dict):
            raw_list[int(p_idx)].update(p_vals)

    friends = [_normalize_friend_entry(x, i) for i, x in enumerate(raw_list)]
    if not friends:
        return {
            "status": "empty",
            "self_profile": dict(_DEFAULT_SELF_PROFILE),
            "online": [],
            "offline": [],
            "all_friends": [],
        }

    online = [f for f in friends if f["isCurrentlyPlaying"]]
    offline = [f for f in friends if not f["isCurrentlyPlaying"]]
    return {
        "status": "ready",
        "self_profile": dict(_DEFAULT_SELF_PROFILE),
        "online": online,
        "offline": offline,
        "all_friends": online + offline,
    }


def compute_friend_menu_groups(player, in_game=False):
    """Exact official `_j` 16-option friend menu grouping for `player`."""
    ctx = get_runtime_context() or {}
    is_logged_in = (ctx.get("isLoggedIn") is not False)
    xuid = coerce_utf8_bytes(player.get("xuid", ""))
    account = is_logged_in and bool(xuid)
    blocked = bool(player.get("isBlocked", False))
    muted = bool(player.get("isMuted", False))
    rel = int(player.get("relation", 0))
    is_friend = rel in (1, 2)
    fav = int(player.get("favoriteStatus", 2))

    party_q = ctx.get("vanilla.currentParty.dataQuery") or {}
    members_q = ctx.get("vanilla.currentParty.membersQuery") or {}
    in_party = bool(party_q.get("isInParty", False))
    restrict_invites = bool(party_q.get("restrictInvitesToLeader", False))
    leader_xuid = coerce_utf8_bytes(members_q.get("leaderXuid", ""))
    members = list(members_q.get("members") or ())
    max_members = int(members_q.get("maxMemberCount", 8))
    self_xuid = _DEFAULT_SELF_PROFILE["xuid"]
    is_leader = in_party and (leader_xuid == self_xuid)
    is_member = any(coerce_utf8_bytes((m or {}).get("xuid", "")) == xuid for m in members) if xuid else False
    party_full = in_party and (len(members) >= max_members)

    # Matching joinable party
    jp_list = (ctx.get("vanilla.joinablePartyList") or {}).get("joinablePartyFriends") or ()
    matching_party_id = None
    for jp in jp_list:
        pf = (jp or {}).get("partyFriend") or {}
        if xuid and coerce_utf8_bytes(pf.get("xuid", "")) == xuid:
            matching_party_id = coerce_utf8_bytes(jp.get("partyId", ""))
            break

    srv_id = coerce_utf8_bytes(player.get("playingOnServerId", ""))
    rlm_id = coerce_utf8_bytes(player.get("playingOnRealmId", ""))
    joinable_id = srv_id or rlm_id

    g1 = []
    if account and (not blocked):
        if is_friend:
            if fav == 1:
                g1.append({"testid": "remove-from-favorites", "label": "从收藏夹中移除", "action": "unfavorite"})
            else:
                g1.append({"testid": "add-to-favorites", "label": "添加至收藏夹", "action": "favorite"})
        else:
            g1.append({"testid": "add-friend", "label": "添加好友", "action": "addFriend"})
    if account and is_leader and is_member:
        g1.append({"testid": "party-promote", "label": "晋升为队长", "action": "setLeader"})
        g1.append({"testid": "party-remove", "label": "从派对中移除", "action": "removeMemberPrompt"})

    g2 = []
    if account and (not blocked) and (not is_member) and (is_leader or (not restrict_invites)):
        g2.append({
            "testid": "party-invite",
            "label": "邀请加入派对",
            "action": "sendInvite",
            "disabled": party_full,
            "badge": "已满" if party_full else None,
        })
    if account and (not blocked) and matching_party_id:
        g2.append({
            "testid": "join-party",
            "label": "加入派对",
            "action": "joinParty",
            "partyId": matching_party_id,
        })
    if (not blocked) and bool(joinable_id) and is_friend:
        g2.append({
            "testid": "join-game",
            "label": "加入游戏",
            "action": "joinGame",
            "serverId": srv_id,
            "realmId": rlm_id,
        })

    g3 = []
    if account:
        if muted:
            g3.append({"testid": "unmute-option", "label": "取消静音", "action": "unmute"})
        else:
            g3.append({"testid": "mute-option", "label": "静音", "action": "mute"})
        if blocked:
            g3.append({"testid": "block-option", "label": "解除屏蔽", "action": "unblock"})
        else:
            g3.append({"testid": "unblock-option", "label": "拉黑", "action": "block"})
        g3.append({"testid": "report-option", "label": "举报", "action": "report"})
        if is_friend:
            g3.append({"testid": "remove-friend", "label": "移除好友", "action": "removeFriend"})

    return [grp for grp in (g1, g2, g3) if grp]


def dispatch_friend_menu_action(player, item):
    """Execute official host facet call for `item` on `player`; return `(action_kind, payload)`."""
    xuid = coerce_utf8_bytes(player.get("xuid", ""))
    gtag = coerce_utf8_bytes(player.get("gamertag") or player.get("gamerTag") or "Player")
    rel = int(player.get("relation", 0))
    act = item["action"]

    if act == "addFriend":
        record_host_call("vanilla.playerSocialManager", "addFriend", xuid, 8)
        return ("close_toast", "添加好友: " + gtag)
    if act == "favorite":
        record_host_call("vanilla.playerSocialManager", "favorite", xuid)
        return ("close_toast", "添加至收藏夹: " + gtag)
    if act == "unfavorite":
        record_host_call("vanilla.playerSocialManager", "unfavorite", xuid)
        return ("close_toast", "从收藏夹中移除: " + gtag)
    if act == "removeFriend":
        record_host_call("vanilla.playerSocialManager", "removeFriend", xuid)
        return ("close_toast", "移除好友: " + gtag)
    if act == "mute":
        record_host_call("vanilla.playerSocialManager", "mute", xuid)
        return ("close_toast", "静音: " + gtag)
    if act == "unmute":
        record_host_call("vanilla.playerSocialManager", "unmute", xuid)
        return ("close_toast", "取消静音: " + gtag)
    if act == "block":
        record_host_call("vanilla.playerSocialManager", "block", xuid)
        return ("close_toast", "拉黑: " + gtag)
    if act == "unblock":
        record_host_call("vanilla.playerSocialManager", "unblock", xuid)
        return ("close_toast", "解除屏蔽: " + gtag)
    if act == "sendInvite":
        if item.get("disabled"):
            return ("noop", None)
        record_host_call("vanilla.partyCommands", "sendInvite", xuid)
        return ("close_toast", "邀请加入派对: " + gtag)
    if act == "setLeader":
        record_host_call("vanilla.partyCommands", "setLeader", xuid)
        return ("close_toast", "晋升为队长: " + gtag)
    if act == "joinParty":
        record_host_call("vanilla.partyCommands", "joinParty", item.get("partyId", ""))
        return ("close_toast", "加入派对: " + gtag)
    if act == "joinGame":
        if item.get("serverId"):
            record_host_call("vanilla.networkWorldJoiner", "joinFriendServer", item["serverId"])
        elif item.get("realmId"):
            record_host_call("vanilla.networkWorldJoiner", "joinRealm", item["realmId"])
        return ("close_toast", "加入游戏: " + gtag)
    if act == "removeMemberPrompt":
        return ("confirm_remove", player)
    if act == "report":
        is_fr_str = "true" if rel == 1 else "false"
        route = "/player-report?gamertag=%s&isFriend=%s&xuid=%s" % (gtag, is_fr_str, xuid)
        return ("open_report", {"route": route, "player": player})
    return ("close_toast", item.get("label", ""))
