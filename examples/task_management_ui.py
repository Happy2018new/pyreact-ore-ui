# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
"""Daily and weekly task browser for a configured PyreactMC client."""
from functools import partial

from oreui.components import (
    OreButton,
    OreCard,
    OreCenteredPageLayout,
    OreConfirmModal,
    EmptyStateMessage,
    OreNavigationBar,
    OreTabBar,
    OreText,
    OreTextField,
)
from oreui.core import get_pyreact

pr = get_pyreact()


@pr.Component
def TaskManagementDemo(tasks, onBack, onAccept, onClaim):
    """Mount with task dictionaries and callbacks onBack(), onAccept(task), onClaim(task).

    Each task has a unique string id, category ('daily' or 'weekly'), Unicode
    title, and optional Unicode description, progressText and rewardText.
    Set action to 'accept', 'claim' or None. The caller supplies updated tasks
    after handling an action, including any pending or completed states.
    """
    category, set_category = pr.use_state("daily")
    query, set_query = pr.use_state(u"")
    selected_id, set_selected_id = pr.use_state(None)
    pending, set_pending = pr.use_state(None)

    keyword = query.strip().lower()
    visible = [
        task for task in tasks
        if task["category"] == category and (
            keyword in task["title"].lower()
            or keyword in task.get("description", u"").lower()
        )
    ]
    selected = visible[0] if visible else None
    rows = []
    for task in visible:
        if task["id"] == selected_id:
            selected = task
        rows.append(OreButton(
            key=task["id"],
            label=task["title"],
            onClick=partial(set_selected_id, task["id"]),
        ))

    if not rows:
        empty_title = u"没有符合搜索条件的任务" if keyword else u"暂无任务"
        rows.append(EmptyStateMessage(title=empty_title, hideImage=True))

    body = [
        OreTabBar(
            tabs=[
                {"key": "daily", "label": u"每日任务"},
                {"key": "weekly", "label": u"每周任务"},
            ],
            activeKey=category,
            onChange=set_category,
        ),
        OreTextField(label=u"搜索任务", value=query, onChange=set_query),
        OreCard(title=u"任务列表", children=rows),
    ]
    footer = None
    modal = None
    if selected is not None:
        details = []
        for field, prefix in (("description", u""), ("progressText", u"进度："),
                              ("rewardText", u"奖励：")):
            if selected.get(field):
                details.append(OreText(content=prefix + selected[field]))
        body.append(OreCard(title=u"任务详情 · " + selected["title"], children=details))

        actions = {
            "accept": (u"接受任务", onAccept),
            "claim": (u"领取奖励", onClaim),
        }
        action = selected.get("action")
        if action in actions:
            label, callback = actions[action]
            request = (selected["id"], action)
            footer = OreButton(
                label=label,
                role="primary",
                onClick=partial(set_pending, request),
            )
            if pending == request:
                def confirm():
                    set_pending(None)
                    callback(selected)

                modal = OreConfirmModal(
                    title=u"确认" + label + u"？",
                    message=selected["title"],
                    confirmLabel=label,
                    cancelLabel=u"取消",
                    onConfirm=confirm,
                    onCancel=partial(set_pending, None),
                )

    return OreCenteredPageLayout(
        header=OreNavigationBar(title=u"任务管理", onBack=onBack),
        children=body,
        footer=footer,
        overlays=modal,
        maxWidth=520.0,
        scrollable=True,
    )
