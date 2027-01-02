# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Composable guild page example. Mount ``GuildManagementDemo()`` in a client root."""

from functools import partial

from oreui.components import (
    EmptyStateMessage,
    OreButton,
    OreCard,
    OreCenteredPageLayout,
    OreConfirmModal,
    OreNavigationBar,
    OreSearchBar,
    OreSnackbarHost,
    OreTabBar,
    OreTextField,
    OreToggleRow,
    SemanticListItem,
)
from oreui.core import get_pyreact, queue_snackbar

pr = get_pyreact()


def _text(value):
    if isinstance(value, bytes):
        return value.decode("utf-8")
    return value or u""


def _member_rows(members, query, onClearSearch, onRequestKick, canKick):
    needle = _text(query).strip().lower()
    rows = []
    for member in members:
        if needle and needle not in _text(member.get("name", u"")).lower():
            continue
        trailing = None
        if canKick:
            trailing = OreButton(
                label=u"移出",
                role="destructive",
                size="sm",
                onClick=partial(onRequestKick, member),
            )
        rows.append(SemanticListItem(
            key=member["id"],
            title=member.get("name", u"未命名玩家"),
            subtitle=member.get("role", u"成员"),
            trailing=trailing,
        ))
    if rows:
        return rows
    if needle:
        return [EmptyStateMessage(
            title=u"找不到匹配的成员",
            ctaLabel=u"清除搜索",
            onCta=onClearSearch,
        )]
    return [EmptyStateMessage(title=u"暂无公会成员")]


@pr.Component
def GuildManagementPage(initialName, initialRecruiting, members, onSave, onBack,
                        initialPermissions=None, onKick=None,
                        onCreateGuild=None, onPermissionsChange=None):
    """Build a guild settings, member, and permissions page from public controls.

    ``members`` records have ``id``, ``name``, and optional ``role`` fields.
    ``onSave(name, recruiting)`` keeps the original example contract. Optional
    callbacks receive ``onKick(member)``,
    ``onCreateGuild(name, recruiting, permissions)``, and
    ``onPermissionsChange(permissions)``.
    """
    name, set_name = pr.use_state(initialName or u"")
    recruiting, set_recruiting = pr.use_state(bool(initialRecruiting))
    query, set_query = pr.use_state(u"")
    active_key, set_active_key = pr.use_state("members")
    dialog, set_dialog = pr.use_state((None, None))
    defaults = {"invite": True, "edit": False, "kick": False}
    initial_permissions = dict(defaults)
    initial_permissions.update(initialPermissions or {})
    permissions, set_permissions = pr.use_state(initial_permissions)
    selected_member = dialog[1]
    is_create = not bool(_text(initialName).strip())

    def close_dialog():
        set_dialog((None, None))

    def save():
        clean_name = _text(name).strip()
        close_dialog()
        if is_create and callable(onCreateGuild):
            onCreateGuild(clean_name, recruiting, dict(permissions))
        else:
            onSave(clean_name, recruiting)

    def kick_selected():
        close_dialog()
        if callable(onKick):
            onKick(selected_member)

    def clear_search(_unused=None):
        set_query(u"")

    def request_kick(member):
        set_dialog(("kick", member))

    if active_key == "settings":
        page_content = [
            OreCard(
                title=u"公会设置",
                children=[
                    OreTextField(
                        label=u"公会名称",
                        value=name,
                        onChange=set_name,
                        maxLength=24,
                    ),
                    OreToggleRow(
                        title=u"接受入会申请",
                        checked=recruiting,
                        onChange=set_recruiting,
                    ),
                ],
            ),
        ]
    elif active_key == "permissions":
        page_content = [
            OreCard(
                title=u"成员权限",
                children=[
                    OreToggleRow(
                        title=u"成员可以邀请玩家",
                        checked=permissions["invite"],
                        onChange=partial(_set_permission, permissions, set_permissions,
                                         "invite", onPermissionsChange),
                    ),
                    OreToggleRow(
                        title=u"成员可以编辑公会信息",
                        checked=permissions["edit"],
                        onChange=partial(_set_permission, permissions, set_permissions,
                                         "edit", onPermissionsChange),
                    ),
                    OreToggleRow(
                        title=u"成员可以移出其他成员",
                        checked=permissions["kick"],
                        onChange=partial(_set_permission, permissions, set_permissions,
                                         "kick", onPermissionsChange),
                    ),
                ],
            ),
        ]
    else:
        page_content = [
            OreSearchBar(
                value=query,
                onChange=set_query,
                placeholder=u"搜索成员名称",
                showIcon=True,
            ),
        ]
        page_content.extend(_member_rows(
            members or (), query, clear_search, request_kick, callable(onKick),
        ))

    footer = OreButton(
        label=u"创建公会" if is_create else u"保存设置",
        role="primary",
        disabled=not bool(_text(name).strip()),
        onClick=partial(set_dialog, ("save", None)),
    )

    modal = None
    if dialog[0] == "save":
        modal = OreConfirmModal(
            title=u"创建公会？" if is_create else u"保存公会设置？",
            message=u"公会名称：%s\n入会申请：%s" % (
                _text(name).strip(), u"开放" if recruiting else u"关闭",
            ),
            confirmLabel=u"创建" if is_create else u"保存",
            onConfirm=save,
            onCancel=close_dialog,
        )
    elif dialog[0] == "kick" and selected_member is not None:
        modal = OreConfirmModal(
            title=u"移出公会成员？",
            message=u"确定将 %s 移出公会吗？" % _text(selected_member.get("name", u"")),
            confirmLabel=u"移出",
            destructive=True,
            onConfirm=kick_selected,
            onCancel=close_dialog,
        )

    return OreCenteredPageLayout(
        header=OreNavigationBar(title=u"公会管理", onBack=onBack),
        children=[
            OreTabBar(
                tabs=[("members", u"成员"), ("settings", u"设置"),
                      ("permissions", u"权限")],
                activeKey=active_key,
                onChange=set_active_key,
            ),
        ] + page_content,
        footer=footer,
        overlays=modal,
        maxWidth=520.0,
        scrollable=True,
    )


def _set_permission(current, set_current, key, callback, value):
    updated = dict(current)
    updated[key] = bool(value)
    set_current(updated)
    if callable(callback):
        callback(updated)


@pr.Component
def GuildManagementDemo():
    """Runnable sample entry. Mount this component after Pyreact runtime setup."""
    members, set_members = pr.use_state([
        {"id": "alex", "name": u"Alex", "role": u"会长"},
        {"id": "sam", "name": u"Sam", "role": u"管理员"},
        {"id": "kim", "name": u"Kim", "role": u"成员"},
    ])
    current_name, set_current_name = pr.use_state(u"星火公会")
    recruiting, set_recruiting = pr.use_state(True)

    def save(name, accepts_requests):
        set_current_name(name)
        set_recruiting(accepts_requests)
        queue_snackbar(u"公会设置已保存")

    def create(name, accepts_requests, _permissions):
        set_current_name(name)
        set_recruiting(accepts_requests)
        queue_snackbar(u"公会已创建")

    def kick(member):
        if member is None:
            return
        set_members([item for item in members if item.get("id") != member.get("id")])
        queue_snackbar(u"已移出公会成员：%s" % _text(member.get("name", u"")))

    def permissions_changed(_permissions):
        queue_snackbar(u"权限已更新")

    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            GuildManagementPage(
                initialName=current_name,
                initialRecruiting=recruiting,
                members=members,
                onSave=save,
                onBack=partial(queue_snackbar, u"返回上一页"),
                onKick=kick,
                onCreateGuild=create,
                initialPermissions={"invite": True, "edit": False, "kick": False},
                onPermissionsChange=permissions_changed,
            ),
            OreSnackbarHost(),
        ],
    )


@pr.Component
def GuildCreationDemo():
    """Runnable blank-state entry for the create-guild flow."""
    def create(name, accepts_requests, _permissions):
        queue_snackbar(u"已创建公会：%s" % name)

    def save(_name, _accepts_requests):
        return None

    return pr.Panel(
        style=pr.Style(width="100%", height="100%"),
        children=[
            GuildManagementPage(
                initialName=u"",
                initialRecruiting=True,
                members=[],
                onSave=save,
                onBack=partial(queue_snackbar, u"返回上一页"),
                onCreateGuild=create,
            ),
            OreSnackbarHost(),
        ],
    )
