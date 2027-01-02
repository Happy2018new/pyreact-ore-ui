# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Official Bedrock 1.26.71 Play Server Subpages (`_play_subpages.py`, Python 2.7).

Implements:
  - `ServerExperienceDetailsTemplate` (`/play/servers/experience/<expId>/<layoutId>`)
    including shared `_EditWorldSocialHost` and `loadNetworkWorldDetails(expId, 0)`.
  - `SavedServersTemplate` (`/play/servers/saved`) with masked IP reveal/hide modal flow
    and `loadNetworkWorldDetails(id, 1)`.
  - `EditServerFormTemplate` (`/play/servers/<id>/external/edit`) with live edit, port
    blur clamping, save (`editExternalServerWorld`), and confirmed delete (`removeExternalServerWorld`).
  - Shared `clamp_server_port` helper reused by `AddServerFormTemplate`.
"""

from functools import partial

from ..components import (
    OreButton,
    OreModal,
    OreNavigationBar,
    OreScrollView,
    OreSnackbarHost,
    OreText,
    OreTextField,
    OreToastHost,
)
from ..components.containers import _split_background
from ..core import (
    OreAssetImage,
    get_pyreact,
    palette_color,
    queue_snackbar,
    rgba_to_color,
    set_current_route,
    use_navigation_stack,
    use_viewport,
)
from ..core._page_cache import coerce_utf8_bytes
from ..tokens.harness_fixtures import get_fixture, get_runtime_context, record_host_call
from ..tokens.spacing import LAYERS
from ._play_prompts import OnlinePlayWarningTemplate
from ._worlds_edit_social import _EditWorldSocialHost
from .worlds_edit import _call_bus, _use_deferred_social_bus

pr = get_pyreact()

_BEVEL_TOP = (1.0, 1.0, 1.0, 0.10)
_BEVEL_BOT = (0.0, 0.0, 0.0, 0.30)


def clamp_server_port(raw_val):
    """Official Bedrock 1.26.71 external server port blur rule: empty/non-digit->19132, >65535->65535, 0->0."""
    s = coerce_utf8_bytes(raw_val or "").strip()
    if (not s) or (not s.isdigit()):
        return "19132"
    num = int(s)
    if num > 65535:
        return "65535"
    if num < 0:
        return "0"
    return str(num)


def _bevel_row(children, height=50.0, pad_x=12.0, pad_y=6.0):
    return pr.Panel(
        style=pr.Style(width="100%", height=height, flexShrink=0),
        children=[
            pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=rgba_to_color(_BEVEL_TOP), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, height=1.0, zIndex=2)),
            pr.Image(color=rgba_to_color(_BEVEL_BOT), style=pr.Style(position=pr.Position.absolute, left=0, bottom=0, right=0, height=1.0, zIndex=2)),
            pr.Panel(
                style=pr.Style(width="100%", height="100%", paddingHorizontal=pad_x, paddingVertical=pad_y, flexDirection=pr.FlexDirection.column, justifyContent=pr.JustifyContent.flex_start, zIndex=3),
                children=children,
            ),
        ],
    )


@pr.Component
def ServerExperienceDetailsTemplate(experienceId="", layoutId="ExampleLayout", onBack=None, **options):
    """Official Bedrock 1.26.71 `/play/servers/experience/<expId>/<layoutId>` PDP page."""
    warning_open, set_warning_open = pr.use_state(False)
    social_bus = pr.use_ref({})
    social_mounted, inner_social_bus = _use_deferred_social_bus(social_bus)
    vp = use_viewport()

    eid = coerce_utf8_bytes(experienceId or "00000000-0000-4000-8000-000000000012")
    lid = coerce_utf8_bytes(layoutId or "ExampleLayout")
    pdp_route = "/play/servers/experience/%s/%s" % (eid, lid)

    def _sync_route():
        if not warning_open:
            set_current_route(pdp_route, replace=True)
        return None

    pr.use_effect(_sync_route, (pdp_route, warning_open))

    fab_q = get_runtime_context("vanilla.menus.fabQuery") or {}
    pdp = ((fab_q.get("fab") or {}).get("experiencePdp")) or {}
    title = coerce_utf8_bytes((pdp.get("title") or {}).get("value", "Example World"))
    creator = coerce_utf8_bytes(pdp.get("creatorName", "Example Creator"))
    desc = coerce_utf8_bytes((pdp.get("description") or {}).get("value", "Sample description"))
    motds = pdp.get("motds") or [{"value": "Message A"}]
    motd_txt = coerce_utf8_bytes((motds[0] or {}).get("value", "Message A")) if motds else ""
    bg_url = coerce_utf8_bytes((pdp.get("backgroundImage") or {}).get("url", "id://world-1"))

    def _handle_back():
        if warning_open:
            set_warning_open(False)
            set_current_route(pdp_route, replace=True)
        elif callable(onBack):
            onBack()

    use_navigation_stack(_handle_back)
    open_social = pr.use_callback(partial(_call_bus, social_bus, "set_open", True), ())

    def _on_play():
        record_host_call("vanilla.networkWorldDetails", "loadNetworkWorldDetails", eid, 0)
        set_warning_open(True)

    if warning_open:
        return OnlinePlayWarningTemplate(
            kind="third-party",
            targetId=eid,
            returnRoute=pdp_route,
            onBack=_handle_back,
        )

    hero_w = min(516.0, max(260.0, float(vp["safe_w"]) - 20.0))
    hero_h = hero_w * 0.30
    return pr.Panel(
        key="server_pdp_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, flexDirection=pr.FlexDirection.column, zIndex=4),
                children=[
                    OreNavigationBar(
                        title="游戏", showBack=True, onBack=_handle_back,
                        socialLabel="社交 (2)", onSocialClick=open_social,
                    ),
                    OreScrollView(
                        key="server_pdp_sv",
                        alwaysShowScrollbar=False,
                        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
                        contentStyle=pr.Style(width="100%", alignItems=pr.AlignItems.center, paddingVertical=10.0),
                        children=pr.Panel(
                            style=pr.Style(width=hero_w, flexDirection=pr.FlexDirection.column, gap=6.0),
                            children=[
                                OreAssetImage(src=bg_url, width=hero_w, height=hero_h, fit="cover", smooth=True),
                                OreText(content=title, variant="header1", color=palette_color("white"), shadow=True),
                                OreText(content=creator, variant="row_title", color=palette_color("secondary_grey")),
                                OreText(content=motd_txt, variant="row_title", color=palette_color("white")),
                                OreText(content=desc, variant="body", color=palette_color("secondary_grey")),
                                OreButton(
                                    key="server_pdp_play_btn",
                                    label="游戏",
                                    role="primary",
                                    size="lg",
                                    onClick=_on_play,
                                    style=pr.Style(width=120.0, height=24.0, marginTop=4.0),
                                ),
                            ],
                        ),
                    ),
                ],
            ),
            _EditWorldSocialHost(key="pdp_social_host", socialBus=inner_social_bus, hasOuterModal=False) if social_mounted else None,
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


def _server_id(server):
    return coerce_utf8_bytes(server.get("id"))


def _preview_servers():
    return (get_fixture("external_servers_zh") or {}).get("externalServerWorlds") or []


def _server_details(server):
    return server.get("details") or server


def _preview_save(server):
    sid = _server_id(server)
    record_host_call("vanilla.externalServerWorldList", "editExternalServerWorld",
                     int(sid) if sid.isdigit() else sid, server["name"], server["address"], server["port"])


def _preview_delete(server_id):
    sid = coerce_utf8_bytes(server_id)
    record_host_call("vanilla.externalServerWorldList", "removeExternalServerWorld",
                     int(sid) if sid.isdigit() else sid)


@pr.Component
def EditServerFormTemplate(serverId=None, onBack=None, onDone=None, server=None, **options):
    """Edit one bound record. Switching ids remounts the draft, including its confirmation dialog."""
    if server is None:
        sid = coerce_utf8_bytes(serverId if serverId is not None else "1")
        server = next((_server_details(s) for s in _preview_servers()
                       if _server_id(_server_details(s)) == sid), {"id": sid})
        options["onSave"] = options.get("onSave") or _preview_save
        options["onDelete"] = options.get("onDelete") or _preview_delete
    sid = _server_id(server)
    if not sid or (serverId is not None and sid != coerce_utf8_bytes(serverId)):
        raise ValueError("EditServerFormTemplate requires a matching server id")
    return _ServerEditor(key=sid, server=server, onBack=onBack, onDone=onDone, **options)


@pr.Component
def _ServerEditor(server, onBack=None, onDone=None, onSave=None, onDelete=None, **options):
    sid = _server_id(server)
    init_name = coerce_utf8_bytes(server.get("name", ""))
    init_addr = coerce_utf8_bytes(server.get("address", ""))
    init_port = coerce_utf8_bytes(server.get("port", 19132))

    name_val, set_name = pr.use_state(init_name)
    addr_val, set_addr = pr.use_state(init_addr)
    port_val, set_port = pr.use_state(init_port)
    del_modal_open, set_del_modal_open = pr.use_state(False)
    vp = use_viewport()

    def _sync_route():
        set_current_route("/play/servers/%s/external/edit" % sid, replace=True)
        return None

    pr.use_effect(_sync_route, (sid,))

    def _back():
        if del_modal_open:
            set_del_modal_open(False)
        elif callable(onBack):
            onBack()
    use_navigation_stack(_back)

    def _on_port_blur(val):
        set_port(clamp_server_port(val))

    def _on_save():
        n_str = coerce_utf8_bytes(name_val)
        a_str = coerce_utf8_bytes(addr_val)
        p_int = int(clamp_server_port(port_val))
        if not callable(onSave) or onSave(dict(server, name=n_str, address=a_str, port=p_int)) is False:
            return
        if callable(onDone):
            onDone()
        else:
            queue_snackbar("已保存服务器更改")

    def _on_confirm_delete():
        set_del_modal_open(False)
        if not callable(onDelete) or onDelete(server["id"]) is False:
            return
        if callable(onDone):
            onDone()
        else:
            queue_snackbar("已删除服务器")

    card_inner = [
        _bevel_row(OreTextField(label="服务器名称", value=name_val, placeholder="示例服务器名称", onChange=set_name), height=50.0),
        _bevel_row(OreTextField(label="服务器地址", value=addr_val, placeholder="IP (1.0.0.1) 或 URL", onChange=set_addr), height=50.0),
        _bevel_row(OreTextField(label="端口", value=port_val, placeholder="19132", maxLength=5, onChange=set_port, onBlur=_on_port_blur), height=50.0),
        _bevel_row(
            pr.Panel(
                style=pr.Style(width="100%", height=24.0, flexDirection=pr.FlexDirection.row, gap=4.0, alignItems=pr.AlignItems.center),
                children=[
                    OreButton(label="删除服务器", role="destructive", disabled=not callable(onDelete),
                              onClick=partial(set_del_modal_open, True), style=pr.Style(flexGrow=1, flexBasis=0, height=24.0)),
                    OreButton(label="保存更改", role="primary", disabled=not callable(onSave),
                              onClick=_on_save, style=pr.Style(flexGrow=1, flexBasis=0, height=24.0)),
                ],
            ),
            height=42.0, pad_x=8.0, pad_y=9.0,
        ),
    ]

    card = pr.Panel(
        style=pr.Style(width=508.0, maxWidth="94%", marginTop=4.0, flexShrink=0),
        children=[
            pr.Panel(style=pr.Style(width="100%", padding=1.0, flexDirection=pr.FlexDirection.column, zIndex=1), children=card_inner),
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, height=1.0, zIndex=2)),
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, bottom=0, right=0, height=1.0, zIndex=2)),
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, bottom=0, width=1.0, zIndex=2)),
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, right=0, top=0, bottom=0, width=1.0, zIndex=2)),
        ],
    )

    del_modal = OreModal(
        open=True,
        title="正在删除服务器",
        width=240.0,
        onClose=partial(set_del_modal_open, False),
        footer=[
            OreButton(label="取消", role="secondary", size="md", onClick=partial(set_del_modal_open, False), style=pr.Style(flexGrow=1, flexBasis=0)),
            OreButton(label="删除服务器", role="destructive", size="md", onClick=_on_confirm_delete, style=pr.Style(flexGrow=1, flexBasis=0)),
        ],
        children=OreText(content="确定要永久删除此已保存的服务器吗？", variant="body", color=palette_color("white")),
    ) if del_modal_open else None

    return pr.Panel(
        key="edit_server_form_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, flexDirection=pr.FlexDirection.column, zIndex=4),
                children=[
                    OreNavigationBar(title="编辑服务器", showBack=True, onBack=_back),
                    OreScrollView(
                        key="edit_srv_sv",
                        alwaysShowScrollbar=False,
                        contentStyle=pr.Style(width="100%", alignItems=pr.AlignItems.center, paddingBottom=12.0),
                        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, flexBasis=0),
                        children=card,
                    ),
                ],
            ),
            del_modal,
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )


@pr.Component
def SavedServersTemplate(onBack=None, onEditServer=None, servers=None, onLoadServer=None, **options):
    """Official Bedrock 1.26.71 `/play/servers/saved` external servers manager."""
    preview = servers is None
    if preview:
        servers = _preview_servers()
        options["onSaveServer"] = options.get("onSaveServer") or _preview_save
        options["onDeleteServer"] = options.get("onDeleteServer") or _preview_delete
    selected, set_selected = pr.use_state(None)
    reveal_for, set_reveal_for = pr.use_state(None)
    revealed_for, set_revealed_for = pr.use_state(None)
    editing, set_editing = pr.use_state(False)
    vp = use_viewport()
    active = next((s for s in servers if _server_id(s) == selected), servers[0] if servers else {})
    active_id = _server_id(active)
    details = _server_details(active)
    detail_id = _server_id(details)
    identity = (active_id, detail_id)
    reveal_modal = reveal_for == identity
    revealed = revealed_for == identity

    def _sync_route():
        if not editing:
            set_current_route("/play/servers/saved", replace=True)

    def _load_selected():
        set_reveal_for(None)
        set_revealed_for(None)
        set_editing(False)
        if active_id:
            set_selected(active_id)
            if callable(onLoadServer):
                onLoadServer(active["id"])
            elif preview:
                record_host_call("vanilla.networkWorldDetails", "loadNetworkWorldDetails", active_id, 1)

    pr.use_effect(_sync_route, (editing,))
    pr.use_effect(_load_selected, (active_id,))

    def _handle_back():
        if reveal_modal:
            set_reveal_for(None)
        elif callable(onBack):
            onBack()

    use_navigation_stack(_handle_back)

    if editing and active_id == selected and detail_id:
        finish_edit = partial(set_editing, False)
        return EditServerFormTemplate(server=details, onBack=finish_edit, onDone=finish_edit,
                                      onSave=options.get("onSaveServer"), onDelete=options.get("onDeleteServer"))

    disp_name = coerce_utf8_bytes(details.get("name") or active.get("name"))
    raw_addr = coerce_utf8_bytes(details.get("address"))
    raw_port = coerce_utf8_bytes(details.get("port", 19132))
    shown_addr = raw_addr if revealed else "XX.XXX.XXX.XXX"

    def _on_toggle_reveal():
        if revealed:
            set_revealed_for(None)
        else:
            set_reveal_for(identity)

    def _confirm_reveal():
        set_reveal_for(None)
        set_revealed_for(identity)

    def _open_edit():
        if callable(onEditServer):
            onEditServer(details["id"])
        else:
            set_editing(True)

    left_rows = []
    for srv in servers:
        row_id = _server_id(srv)
        sname = coerce_utf8_bytes(srv.get("name", "服务器"))
        left_rows.append(
            OreButton(
                key="saved_srv_" + row_id,
                label=sname,
                role="primary" if row_id == active_id else "secondary",
                fullWidth=True,
                onClick=partial(set_selected, row_id),
            )
        )

    detail_box = pr.Panel(
        style=pr.Style(flexGrow=1, flexShrink=1, flexBasis=0, padding=10.0, flexDirection=pr.FlexDirection.column, gap=6.0),
        children=[
            pr.Image(color=palette_color("border_dark"), style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, zIndex=1)),
            pr.Image(color=palette_color("bg_surface"), style=pr.Style(position=pr.Position.absolute, left=1, top=1, right=1, bottom=1, zIndex=2)),
            pr.Panel(
                style=pr.Style(width="100%", flexDirection=pr.FlexDirection.column, gap=6.0, zIndex=3),
                children=[
                    OreText(content=disp_name, variant="title", color=palette_color("white")),
                    OreText(content="服务器地址：" + shown_addr, variant="row_title", color=palette_color("secondary_grey")),
                    OreText(content="端口：" + raw_port, variant="body", color=palette_color("secondary_grey")),
                    pr.Panel(
                        style=pr.Style(width="100%", flexDirection=pr.FlexDirection.row, gap=6.0, marginTop=4.0),
                        children=[
                            OreButton(
                                key="saved_addr_toggle_btn",
                                label="躲藏" if revealed else "显示",
                                role="secondary",
                                onClick=_on_toggle_reveal,
                                style=pr.Style(width=80.0),
                            ),
                            OreButton(
                                key="saved_edit_server_btn",
                                label="编辑服务器",
                                role="secondary",
                                onClick=_open_edit,
                                style=pr.Style(width=100.0),
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )

    reveal_dialog = OreModal(
        open=True,
        title="确定要显示你的服务器地址吗？",
        width=248.0,
        onClose=partial(set_reveal_for, None),
        footer=[
            OreButton(label="取消", role="secondary", size="md", onClick=partial(set_reveal_for, None), style=pr.Style(flexGrow=1, flexBasis=0)),
            OreButton(label="显示服务器地址", role="primary", size="md", onClick=_confirm_reveal, style=pr.Style(flexGrow=1, flexBasis=0)),
        ],
        children=OreText(content="如果你正在直播或录屏，服务器地址可能会暴露给观众。", variant="body", color=palette_color("white")),
    ) if reveal_modal else None

    return pr.Panel(
        key="saved_servers_screen",
        style=pr.Style(width="100%", height="100%"),
        children=_split_background(options.get("backdropTexture", "hbui/background-main"), vp) + [
            pr.Panel(
                style=pr.Style(position=pr.Position.absolute, left=0, top=0, right=0, bottom=0, flexDirection=pr.FlexDirection.column, zIndex=4),
                children=[
                    OreNavigationBar(title="我的服务器", showBack=True, onBack=_handle_back),
                    pr.Panel(
                        style=pr.Style(width="100%", flexGrow=1, flexShrink=1, padding=10.0, flexDirection=pr.FlexDirection.row, gap=8.0),
                        children=[
                            pr.Panel(style=pr.Style(width=180.0, flexDirection=pr.FlexDirection.column, gap=4.0, flexShrink=0), children=left_rows),
                            detail_box if detail_id else None,
                        ],
                    ),
                ],
            ),
            reveal_dialog,
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )
