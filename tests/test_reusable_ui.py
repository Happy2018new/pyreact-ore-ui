"""Consumer regressions for Ore UI, on both the bundled and the selected PyreactMC."""

from tests.pyreact_harness import OfflineRenderSession


def test_trailing_actions_reserve_their_final_width():
    session = OfflineRenderSession(480, 270, 4)
    from oreui.components import OreButton, SemanticListItem, SquareIconButton

    session.mount(SemanticListItem(
        title="Camp",
        trailing=[OreButton(label="Go"), SquareIconButton(icon="Options", size=24)],
    ))
    try:
        buttons = session.find_buttons()
        assert len(buttons) == 2
        row = session.host.controls[buttons[0].path.rsplit("/", 1)[0]]
        assert [button.size[0] for button in buttons] == [48, 24]
        assert row.size[0] == 48 + 4 + 24
    finally:
        session.unmount()


def test_cached_pages_keep_distinct_keys_and_unmount_on_eviction():
    session = OfflineRenderSession(480, 270, 4)
    pr = session.pyreact
    from oreui.core._page_cache import OrePageCache

    mounted = set()
    select = []

    @pr.Component
    def Page(label):
        def attach():
            mounted.add(label)
            return lambda: mounted.remove(label)

        pr.use_effect(attach, ())
        return pr.Panel(style=pr.Style(width=28, height=11))

    def page(key):
        return Page(label=key)

    @pr.Component
    def Pages():
        key, set_key = pr.use_state("a-b")
        select[:] = [set_key]
        return OrePageCache(activeKey=key, renderPage=page, maxCached=2,
                            renderViewport=lambda item, active: item)

    session.mount(Pages())
    try:
        for key, expected in (
            ("a_b", {"a-b", "a_b"}),
            ("a-b", {"a-b", "a_b"}),
            ("中文", {"a-b", "中文"}),
            ("文中", {"中文", "文中"}),
        ):
            select[0](key)
            session.flush()
            assert mounted == expected
    finally:
        session.unmount()
    assert not mounted
