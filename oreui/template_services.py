# -*- coding: utf-8 -*-
"""Explicit data and host boundaries for reusable Ore UI templates.

Application code can pass :class:`TemplateServices` to a template. The showcase
uses the compatibility adapter returned by ``resolve_template_services`` when
older callers omit it.
"""


class TemplateServices(object):
    """Values and callbacks available to a template instance.

    ``data`` maps names to page data, ``state`` maps names to host state, and
    ``actions`` maps ``(facet, method)`` pairs to callables. A generic ``invoke``
    action can be supplied when the application prefers one dispatcher.
    """

    is_showcase = False

    def __init__(self, data=None, state=None, actions=None):
        self.data = dict(data or {})
        self.state = dict(state or {})
        self.actions = dict(actions or {})

    def fixture(self, name, default=None):
        return self.data.get(name, default)

    def context(self, key=None, default=None):
        if key is None:
            return dict(self.state)
        return self.state.get(key, default)

    def call(self, facet, method, *args):
        callback = self.actions.get((facet, method))
        if callback is None:
            callback = self.actions.get("invoke")
            if callable(callback):
                return callback(facet, method, *args)
            return None
        return callback(*args)

    def handles(self, facet, method):
        return ((facet, method) in self.actions or
                callable(self.actions.get("invoke")))

    def navigate(self, route, replace=False):
        """Request host navigation through the public service boundary.

        Returns False when the caller has not supplied a navigation handler.
        """
        if not self.handles("oreui.navigation", "navigate"):
            return False
        return self.call("oreui.navigation", "navigate", route, bool(replace)) is not False

    def notify(self, message):
        """Request a host notification; no notification is fabricated by default."""
        if not self.handles("oreui.feedback", "notify"):
            return False
        return self.call("oreui.feedback", "notify", message) is not False


class _HarnessTemplateServices(TemplateServices):
    """Compatibility adapter for the offline showcase and existing harnesses."""

    is_showcase = True

    def fixture(self, name, default=None):
        from .tokens.harness_fixtures import get_fixture
        return get_fixture(name, default)

    def context(self, key=None, default=None):
        from .tokens.harness_fixtures import get_runtime_context
        return get_runtime_context(key, default)

    def call(self, facet, method, *args):
        from .tokens.harness_fixtures import record_host_call
        return record_host_call(facet, method, *args)

    def handles(self, facet, method):
        if facet == "oreui.settings":
            return False
        return True

    def navigate(self, route, replace=False):
        from .core import set_current_route
        set_current_route(route, replace=replace)
        return True

    def notify(self, message):
        from .core import queue_snackbar
        queue_snackbar(message)
        return True


_HARNESS_SERVICES = _HarnessTemplateServices()


def resolve_template_services(services=None):
    """Return explicit services or the legacy showcase adapter."""
    if services is None:
        return _HARNESS_SERVICES
    if isinstance(services, TemplateServices):
        return services
    raise TypeError("services must be a TemplateServices instance")
