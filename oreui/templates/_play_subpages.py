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


@pr.Component
def EditServerFormTemplate(serverId="1", onBack=None, onDone=None, **options):
    """Official Bedrock 1.26.71 `/play/servers/<id>/external/edit` edit/delete server form."""
    det_q = get_runtime_context("vanilla.networkWorldDetails") or {}
    net_det = det_q.get("networkDetails") or {}
    ext_list = (get_fixture("external_servers_zh") or {}).get("externalServerWorlds") or []
    fallback_srv = ext_list[0] if ext_list else {}

    init_name = coerce_utf8_bytes(net_det.get("name") or fallback_srv.get("name") or "Example")
    init_addr = coerce_utf8_bytes(net_det.get("address") or fallback_srv.get("address") or "example.invalid")
    init_port = coerce_utf8_bytes(str(net_det.get("port") or fallback_srv.get("port") or 19132))
    sid_int = int(serverId) if coerce_utf8_bytes(serverId).isdigit() else 1

    name_val, set_name = pr.use_state(init_name)
    addr_val, set_addr = pr.use_state(init_addr)
    port_val, set_port = pr.use_state(init_port)
    del_modal_open, set_del_modal_open = pr.use_state(False)
    vp = use_viewport()

    def _sync_route():
        set_current_route("/play/servers/%d/external/edit" % sid_int, replace=True)
        return None

    pr.use_effect(_sync_route, (sid_int,))

    def _back():
        if del_modal_open:
            set_del_modal_open(False)
        elif callable(onBack):
            onBack()
        else:
            set_current_route("/play/all", replace=True)

    use_navigation_stack(_back)

    def _on_port_blur(val):
        set_port(clamp_server_port(val))

    def _on_save():
        n_str = coerce_utf8_bytes(name_val)
        a_str = coerce_utf8_bytes(addr_val)
        p_int = int(clamp_server_port(port_val))
        record_host_call("vanilla.externalServerWorldList", "editExternalServerWorld", sid_int, n_str, a_str, p_int)
        set_current_route("/play/all", replace=True)
        if callable(onDone):
            onDone()
        else:
            queue_snackbar("已保存服务器更改")

    def _on_confirm_delete():
        set_del_modal_open(False)
        record_host_call("vanilla.externalServerWorldList", "removeExternalServerWorld", sid_int)
        set_current_route("/play/all", replace=True)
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
                    OreButton(label="删除服务器", role="destructive", size="md", onClick=partial(set_del_modal_open, True), style=pr.Style(flexGrow=1, flexBasis=0, height=24.0)),
                    OreButton(label="保存更改", role="primary", size="md", onClick=_on_save, style=pr.Style(flexGrow=1, flexBasis=0, height=24.0)),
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
def SavedServersTemplate(onBack=None, onEditServer=None, **options):
    """Official Bedrock 1.26.71 `/play/servers/saved` external servers manager."""
    ext_data = get_fixture("external_servers_zh") or {}
    servers = list(ext_data.get("externalServerWorlds") or ())
    det_q = get_runtime_context("vanilla.networkWorldDetails") or {}
    net_det = det_q.get("networkDetails") or {}

    sel_idx, set_sel_idx = pr.use_state(0)
    reveal_modal, set_reveal_modal = pr.use_state(False)
    revealed, set_revealed = pr.use_state(False)
    edit_id, set_edit_id = pr.use_state(None)
    loaded_ref = pr.use_ref(False)
    vp = use_viewport()

    first_id = coerce_utf8_bytes(servers[0].get("id", "ext-1")) if servers else "ext-1"

    def _on_mount():
        if edit_id is None:
            set_current_route("/play/servers/saved", replace=True)
        if (not loaded_ref.current) and servers:
            loaded_ref.current = True
            record_host_call("vanilla.networkWorldDetails", "loadNetworkWorldDetails", first_id, 1)
        return None

    pr.use_effect(_on_mount, (first_id, edit_id))

    if edit_id is not None:
        return EditServerFormTemplate(serverId=edit_id, onBack=partial(set_edit_id, None))

    def _handle_back():
        if reveal_modal:
            set_reveal_modal(False)
        elif callable(onBack):
            onBack()

    use_navigation_stack(_handle_back)

    active_srv = servers[sel_idx] if (0 <= sel_idx < len(servers)) else (servers[0] if servers else None)
    disp_name = coerce_utf8_bytes((active_srv or {}).get("name") or net_det.get("name") or "本地测试基岩服")
    raw_addr = coerce_utf8_bytes(net_det.get("address") or (active_srv or {}).get("address") or "example.invalid")
    raw_port = coerce_utf8_bytes(str(net_det.get("port") or (active_srv or {}).get("port") or 19132))
    detail_id = coerce_utf8_bytes(str(net_det.get("id") or "1"))
    shown_addr = raw_addr if revealed else "XX.XXX.XXX.XXX"

    def _on_toggle_reveal():
        if revealed:
            set_revealed(False)
        else:
            set_reveal_modal(True)

    def _confirm_reveal():
        set_reveal_modal(False)
        set_revealed(True)

    def _open_edit():
        if callable(onEditServer):
            onEditServer(detail_id)
        else:
            set_edit_id(detail_id)

    left_rows = []
    for i, srv in enumerate(servers):
        sname = coerce_utf8_bytes(srv.get("name", "服务器"))
        left_rows.append(
            OreButton(
                key="saved_srv_%d" % i,
                label=sname,
                role="primary" if i == sel_idx else "secondary",
                fullWidth=True,
                onClick=partial(set_sel_idx, i),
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
        onClose=partial(set_reveal_modal, False),
        footer=[
            OreButton(label="取消", role="secondary", size="md", onClick=partial(set_reveal_modal, False), style=pr.Style(flexGrow=1, flexBasis=0)),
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
                            detail_box,
                        ],
                    ),
                ],
            ),
            reveal_dialog,
            OreSnackbarHost(),
            OreToastHost(),
        ],
    )
