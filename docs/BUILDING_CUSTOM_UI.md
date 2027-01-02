# 组合 Ore UI 页面

本指南只使用仓库现有的公开组件。代码面向 PyreactMC 客户端，兼容 Python 2.7。

## 初始化与导入

在客户端入口初始化 Pyreact，再挂载页面组件。仓库展台入口使用
`oreui.configure_pyreact(pyreact)`。组件文件通过 `get_pyreact()` 取得配置后的模块：

```python
# -*- coding: utf-8 -*-
# pylint: disable=unexpected-keyword-arg,E1123
from functools import partial

from oreui.components import (
    OreButton,
    OreCard,
    OreCenteredPageLayout,
    OreConfirmModal,
    OreNavigationBar,
    OreTabBar,
    OreTextField,
)
from oreui.core import get_pyreact

pr = get_pyreact()
```

自定义页面用 `@pr.Component` 声明，最后把 `GuildManagementDemo()` 这样的 Element
交给 Pyreact 根节点或 navigator。`GuildManagementDemo()` 展示已有公会，
`GuildCreationDemo()` 展示创建空状态。完整入口示例见
[`examples/guild_management_ui.py`](../examples/guild_management_ui.py)。

## 用布局组件组合页面

`OreCenteredPageLayout` 接受 `header`、`children`、`footer`、`overlays`。页面标题放在
`header`，可滚动的主内容放在 `children`，固定操作栏放在 `footer`，模态框等覆盖内容
放在 `overlays`。`overlays` 是布局根节点的兄弟层，不会跟随正文滚动。

```python
@pr.Component
def GuildSettingsPage(name, onSave, onBack):
    value, set_value = pr.use_state(name or u"")
    modal_open, set_modal_open = pr.use_state(False)

    def save():
        onSave(value)
        set_modal_open(False)

    return OreCenteredPageLayout(
        header=OreNavigationBar(title=u"公会设置", onBack=onBack),
        children=OreCard(
            title=u"基本设置",
            children=OreTextField(
                label=u"公会名称",
                value=value,
                onChange=set_value,
                maxLength=24,
            ),
        ),
        footer=OreButton(label=u"保存", role="primary",
                         onClick=partial(set_modal_open, True)),
        overlays=(OreConfirmModal(
            title=u"保存公会设置？",
            onConfirm=save,
            onCancel=partial(set_modal_open, False),
        ) if modal_open else None),
        maxWidth=520.0,
        scrollable=True,
    )
```

`OreCenteredPageLayout` 还支持 `paddingHorizontal`、`paddingVertical`、`gap`、
`backgroundColor`、`topShadow` 和 `inputMode`。`OreTwoColumnLayout` 提供 `header`、
`sidebar`、`content`、`footer`、`overlays` 插槽，适合设置页或管理页的双栏结构，布局
选项包括 `sidebarWidth`、`collapseOnMobile` 和 `responsiveWide`。

`OreTabBar.tabs` 的每一项可以使用 `(key, label)` 二元组，也可以使用字典，至少包含
`key` 和 `label`。`activeKey` 对应其中的 `key`，`onChange` 收到所选 `key`。例如：

```python
OreTabBar(
    tabs=[
        {"key": "daily", "label": u"每日任务"},
        {"key": "weekly", "label": u"每周任务"},
    ],
    activeKey="daily",
    onChange=set_category,
)
```

## 常用组件和回调

| 页面区域 | 组件 |
| --- | --- |
| 顶栏和返回操作 | `OreNavigationBar(title, onBack)` |
| 横向页面切换 | `OreTabBar(tabs, activeKey, onChange)` |
| 侧边导航 | `OreSideMenu(items, activeKey, onSelect)` |
| 可滚动单栏或双栏外壳 | `OreCenteredPageLayout`、`OreTwoColumnLayout` |
| 设置分组和表单项 | `OreCard`、`OreTextField`、`OreSlider`、`OreToggleRow` |
| 列表和空状态 | `SemanticListItem`、`EmptyStateMessage` |
| 操作和确认 | `OreButton`、`OreConfirmModal`、`OreModal`、`OreDrawer` |
| 文本和空状态 | `OreText(content=...)`、`EmptyStateMessage(title=..., description=...)` |

值变更回调按组件传入新值，例如 `OreTextField.onChange(value)`、
`OreToggleRow.onChange(checked)`、`OreSlider.onChange(value)` 和
`OreTabBar.onChange(key)`。按钮、确认框操作回调不带参数。循环里的行操作使用
`functools.partial(callback, row)` 绑定当前记录。

`OreConfirmModal` 的常用参数是 `title`、`message`、`onConfirm`、`onCancel`、
`confirmLabel`、`cancelLabel` 和 `destructive`。当它需要盖住滚动内容时，放进外层
布局的 `overlays`。模态框的开关状态仍由页面组件持有，关闭回调应更新该状态。

`OreText` 使用 `content` 参数接收文字内容。布局和卡片的 `children` 可以接收单个
组件，也可以接收组件列表。

所有当前公开的组件名都列在 [`oreui/components/__init__.py`](../oreui/components/__init__.py)。
新页面组合示例见 [`examples/guild_management_ui.py`](../examples/guild_management_ui.py)，
其 `GuildManagementPage` 接收调用方数据。任务列表、筛选和领取确认示例见
[`examples/task_management_ui.py`](../examples/task_management_ui.py)。原有保存回调仍为
`onSave(name, recruiting)`，可选的踢出回调为 `onKick(member)`，创建回调为
`onCreateGuild(name, recruiting, permissions)`，权限开关变更回调为
`onPermissionsChange(permissions)`。
