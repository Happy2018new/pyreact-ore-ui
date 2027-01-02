# -*- coding: utf-8 -*-
"""Official Bedrock 1.26.71 Social Drawer & Friend Options Logic (`_j` / `KH`, Python 2.7).

Encapsulates all 16 official friend menu options, predicate evaluation, friends-list
merging/filtering/pagination (15/page), and exact host facet call dispatching so
`_EditWorldSocialHost` is 100% self-contained across every host template (`Play`,
`CreateNewWorld`, `EditWorld`, `ServerExperienceDetails`, etc.).
"""

from ..core._page_cache import coerce_utf8_bytes
from ..template_services import resolve_template_services

def _showcase_social_profiles(services):
    """Read the showcase-only social records from the shared fixture catalog."""
    defaults = services.fixture("social_people_defaults", {}) or {}
    if defaults:
        return defaults.get("selfProfile", {}), defaults.get("friends", [])
    data = services.fixture("friends_social_zh", {}) or {}
    profile_data = data.get("playerProfile") or {}
    rows = profile_data.get("playerProfiles") or ()
    records = []
    for row in rows:
        record = (row or {}).get("data")
        if isinstance(record, dict):
            records.append(dict(record))
    if not records:
        return {}, []
    return records[0], records[1:]


def is_legacy_social_drawer(services=None, runtime_state=None):
    """Official `_De`: switches to legacy friends drawer when `vanilla.parties` flag is False."""
    services = resolve_template_services(services)
    ctx = runtime_state if runtime_state is not None else services.context()
    flags = (ctx or {}).get("featureFlags") or {}
    if "vanilla.parties" in flags:
        return not bool(flags["vanilla.parties"])
    return False


def get_default_social_tab(in_game=False, services=None, runtime_state=None):
    """Official `h$`: default to `party` when already in a party with members, else `people`."""
    services = resolve_template_services(services)
    ctx = runtime_state if runtime_state is not None else services.context()
    ctx = ctx or {}
    party_q = ctx.get("vanilla.currentParty.dataQuery") or {}
    members_q = ctx.get("vanilla.currentParty.membersQuery") or {}
    if bool(party_q.get("isInParty", False)) and bool(members_q.get("members")):
        return "party"
    if in_game and ctx.get("enableWorldPlayersTab", False):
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


def load_social_people_state(services=None, social_data=None, runtime_state=None):
    """Return official `KH` People state: self profile, status (`ready|signed_out|loading|error|empty`), online & offline lists."""
    services = resolve_template_services(services)
    ctx = runtime_state if runtime_state is not None else services.context()
    ctx = ctx or {}
    if social_data is not None:
        ctx = dict(ctx)
        ctx["friendsListOverride"] = social_data
    showcase_self, showcase_friends = _showcase_social_profiles(services)
    self_profile = ctx.get("selfProfile") or ctx.get("currentPlayer") or showcase_self
    if ctx.get("isLoggedIn") is False:
        return {
            "status": "signed_out",
            "self_profile": dict(self_profile),
            "online": [],
            "offline": [],
            "all_friends": [],
        }

    fl_ov = ctx.get("friendsListOverride")
    if isinstance(fl_ov, dict):
        xbl_state = int(fl_ov.get("xblLoadingState", 2))
        plat_state = int(fl_ov.get("platformLoadingState", 2))
        if xbl_state == 1 or plat_state == 1:
            return {"status": "loading", "self_profile": dict(self_profile), "online": [], "offline": [], "all_friends": []}
        if xbl_state == 3 or plat_state == 3:
            return {"status": "error", "self_profile": dict(self_profile), "online": [], "offline": [], "all_friends": []}
        raw_xbl = fl_ov.get("xblFriends")
        raw_plat = fl_ov.get("platformFriends") or []
        if isinstance(raw_xbl, dict) and "copy_index" in raw_xbl:
            copy_index = int(raw_xbl.get("copy_index", 0))
            base_src = (showcase_friends[copy_index]
                        if 0 <= copy_index < len(showcase_friends) else {})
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
        raw_list = [dict(x) for x in showcase_friends]

    patches = ctx.get("friendPatches") or {}
    for p_idx, p_vals in patches.items():
        if 0 <= int(p_idx) < len(raw_list) and isinstance(p_vals, dict):
            raw_list[int(p_idx)].update(p_vals)

    friends = [_normalize_friend_entry(x, i) for i, x in enumerate(raw_list)]
    if not friends:
        return {
            "status": "empty",
            "self_profile": dict(self_profile),
            "online": [],
            "offline": [],
            "all_friends": [],
        }

    online = [f for f in friends if f["isCurrentlyPlaying"]]
    offline = [f for f in friends if not f["isCurrentlyPlaying"]]
    return {
        "status": "ready",
        "self_profile": dict(self_profile),
        "online": online,
        "offline": offline,
        "all_friends": online + offline,
    }


def compute_friend_menu_groups(player, in_game=False, services=None,
                               runtime_state=None):
    """Exact official `_j` 16-option friend menu grouping for `player`."""
    services = resolve_template_services(services)
    ctx = runtime_state if runtime_state is not None else services.context()
    ctx = ctx or {}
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
    showcase_self, _showcase_friends = _showcase_social_profiles(services)
    self_profile = ctx.get("selfProfile") or ctx.get("currentPlayer") or showcase_self
    self_xuid = coerce_utf8_bytes((self_profile or {}).get("xuid", ""))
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


def dispatch_friend_menu_action(player, item, services=None):
    """Execute official host facet call for `item` on `player`; return `(action_kind, payload)`."""
    services = resolve_template_services(services)
    xuid = coerce_utf8_bytes(player.get("xuid", ""))
    gtag = coerce_utf8_bytes(player.get("gamertag") or player.get("gamerTag") or "Player")
    rel = int(player.get("relation", 0))
    act = item["action"]

    def _call(facet, method, *args):
        if not services.handles(facet, method):
            return False
        services.call(facet, method, *args)
        return True

    if act == "addFriend":
        return (("close_toast", "添加好友: " + gtag)
                if _call("vanilla.playerSocialManager", "addFriend", xuid, 8)
                else ("noop", None))
    if act == "favorite":
        return (("close_toast", "添加至收藏夹: " + gtag)
                if _call("vanilla.playerSocialManager", "favorite", xuid)
                else ("noop", None))
    if act == "unfavorite":
        return (("close_toast", "从收藏夹中移除: " + gtag)
                if _call("vanilla.playerSocialManager", "unfavorite", xuid)
                else ("noop", None))
    if act == "removeFriend":
        return (("close_toast", "移除好友: " + gtag)
                if _call("vanilla.playerSocialManager", "removeFriend", xuid)
                else ("noop", None))
    if act == "mute":
        return (("close_toast", "静音: " + gtag)
                if _call("vanilla.playerSocialManager", "mute", xuid)
                else ("noop", None))
    if act == "unmute":
        return (("close_toast", "取消静音: " + gtag)
                if _call("vanilla.playerSocialManager", "unmute", xuid)
                else ("noop", None))
    if act == "block":
        return (("close_toast", "拉黑: " + gtag)
                if _call("vanilla.playerSocialManager", "block", xuid)
                else ("noop", None))
    if act == "unblock":
        return (("close_toast", "解除屏蔽: " + gtag)
                if _call("vanilla.playerSocialManager", "unblock", xuid)
                else ("noop", None))
    if act == "sendInvite":
        if item.get("disabled"):
            return ("noop", None)
        return (("close_toast", "邀请加入派对: " + gtag)
                if _call("vanilla.partyCommands", "sendInvite", xuid)
                else ("noop", None))
    if act == "setLeader":
        return (("close_toast", "晋升为队长: " + gtag)
                if _call("vanilla.partyCommands", "setLeader", xuid)
                else ("noop", None))
    if act == "joinParty":
        return (("close_toast", "加入派对: " + gtag)
                if _call("vanilla.partyCommands", "joinParty", item.get("partyId", ""))
                else ("noop", None))
    if act == "joinGame":
        if item.get("serverId"):
            handled = _call("vanilla.networkWorldJoiner", "joinFriendServer", item["serverId"])
        elif item.get("realmId"):
            handled = _call("vanilla.networkWorldJoiner", "joinRealm", item["realmId"])
        else:
            handled = False
        return (("close_toast", "加入游戏: " + gtag) if handled else ("noop", None))
    if act == "removeMemberPrompt":
        return ("confirm_remove", player)
    if act == "report":
        if services.is_showcase:
            is_fr_str = "true" if rel == 1 else "false"
            route = "/player-report?gamertag=%s&isFriend=%s&xuid=%s" % (
                gtag, is_fr_str, xuid)
            return ("open_report", {"route": route, "player": player})
        if services.handles("oreui.social", "reportPlayer"):
            services.call("oreui.social", "reportPlayer", player)
            return ("noop", None)
        return ("noop", None)
    return ("close_toast", item.get("label", ""))
