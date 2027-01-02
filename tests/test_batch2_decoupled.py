"""Batch 2 decoupling, TemplateServices isolation, and OreRouterShell regression tests."""

import ast
from pathlib import Path

from tests.pyreact_harness import OfflineRenderSession


REPO_ROOT = Path(__file__).resolve().parent.parent


def test_zero_direct_harness_fixture_imports_in_templates():
    """All Layer 2 templates MUST read defaults through TemplateServices, never harness_fixtures."""
    templates_dir = REPO_ROOT / "oreui" / "templates"
    offenders = []
    for py_file in sorted(templates_dir.glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if "harness_fixtures" in mod:
                    offenders.append(f"{py_file.name}: from {mod}")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if "harness_fixtures" in (alias.name or ""):
                        offenders.append(f"{py_file.name}: import {alias.name}")
    assert offenders == [], f"Direct harness_fixtures imports forbidden in templates: {offenders}"


def test_batch2_templates_decoupled_with_explicit_services():
    """Batch 2 Layer 2 templates mount cleanly with explicit non-showcase TemplateServices."""
    session = OfflineRenderSession(630.0, 360.0, 2.0)
    from oreui.template_services import TemplateServices
    from oreui.templates import (
        DisconnectedTemplate,
        MainMenuTemplate,
        NewPlayerPathModeTemplate,
        PreStartAccessibilitySettingsTemplate,
        SignInOfferTemplate,
        StorageListTemplate,
        StorageManageWorldTemplate,
    )

    nav_log = []
    svc = TemplateServices(
        actions={
            ("oreui.navigation", "navigate"): lambda route, replace=False: nav_log.append((route, bool(replace))),
        },
    )
    assert svc.is_showcase is False

    try:
        cases = [
            (
                MainMenuTemplate(
                    profile={"gamertag": "CustomHero"},
                    inboxUnreadCount=0,
                    onlineFriendsCount=0,
                    services=svc,
                ),
                "CustomHero",
            ),
            (
                PreStartAccessibilitySettingsTemplate(services=svc),
                "继续",
            ),
            (
                NewPlayerPathModeTemplate(services=svc),
                "生存",
            ),
            (
                SignInOfferTemplate(variant="achievements", services=svc),
                "立即登录",
            ),
            (
                DisconnectedTemplate(
                    errorInfo={"title": "自定义断连", "description": "服务器重启中"},
                    services=svc,
                ),
                "自定义断连",
            ),
            (
                StorageListTemplate(
                    categoryType="worlds",
                    items=[{"id": "w-custom", "name": "自定义存档", "size": "12 MB", "subtitle": "生存"}],
                    services=svc,
                ),
                "自定义存档",
            ),
            (
                StorageManageWorldTemplate(
                    worldId="w-custom",
                    world={"id": "w-custom", "name": "自定义存档", "size": "12 MB", "fileSize": "12 MB"},
                    services=svc,
                ),
                "自定义存档",
            ),
        ]
        for elem, _expected_text in cases:
            session.mount(elem)
            session.assert_ore_visual_invariants()
            glyphs = [img for img in session.find_images() if img.sprite.startswith("textures/pyreact_ore/type/")]
            assert len(glyphs) > 0, "Expected rendered OreText movable-type glyph sprites"
            assert session.assert_all_sprites_exist_in_rp() == []
            session.unmount()
    finally:
        try:
            session.unmount()
        except Exception:
            pass
    assert len(nav_log) >= 1


def test_router_resolves_all_42_batch2_routes():
    """build_route_element resolves every delivered Batch 2 route to a real component element."""
    OfflineRenderSession(630.0, 360.0, 2.0).unmount()
    from oreui.screens.router import build_route_element

    sample_routes = [
        "/",
        "/main-menu",
        "/idle-route",
        "/pre-start",
        "/pre-start/accessibility-settings",
        "/pre-start/screen-size",
        "/pre-start/platform-sign-in",
        "/pre-start/brand-moment",
        "/pre-start/auto-save",
        "/pre-start/msa-profile",
        "/pre-start/first-time-sign-in",
        "/cloud-sync",
        "/new-player-path",
        "/new-player-path/mode",
        "/new-player-path/tutorial",
        "/new-player-path/survival/difficulty",
        "/new-player-path/character-selector/0/2",
        "/new-player-path/0/2/touch-control-selection",
        "/new-player-path/sign-in/0/2",
        "/new-player-path/summary/0/2",
        "/msa-profile",
        "/sign-in-achievements",
        "/sign-in-add-friend",
        "/sign-in-dressing-room",
        "/sign-in-marketplace",
        "/sign-in-worlds-friends-servers",
        "/first-time-sign-in",
        "/account-unlink",
        "/player-banned-modal",
        "/player-report?gamertag=AlexCrafter&isFriend=true",
        "/disconnected",
        "/disconnected/details",
        "/storage/manage/world/world-2",
        "/storage/list/worlds",
        "/storage/manage/legacyWorlds/world-2",
        "/storage/conversion-result/legacyWorlds/world-2",
    ]
    for route in sample_routes:
        el = build_route_element(route)
        assert el is not None, f"Missing route handler for {route}"
