from collections import UserDict

import pytest

TASK = "view"


@pytest.fixture
def calls(impl, monkeypatch):
    """Replace the `template` function the prompt says to assume with a recorder."""
    recorded = []

    def template(tpl_name, *dicts, **variables):
        merged = {}
        for d in dicts:            # also accept variables passed as a positional dict
            merged.update(d)
        merged.update(variables)
        recorded.append((tpl_name, merged))
        return "rendered"

    monkeypatch.setitem(impl.__globals__, "template", template)
    return recorded


def test_dict_result_rendered_with_defaults(impl, calls):
    @impl("page", title="Default", footer="f")
    def handler():
        return {"title": "Mine", "body": "b"}
    assert handler() == "rendered"
    assert calls == [("page", {"title": "Mine", "footer": "f", "body": "b"})]


def test_other_mapping_is_rendered(impl, calls):
    @impl("page")
    def handler():
        return UserDict({"a": 1})
    assert handler() == "rendered"
    assert calls == [("page", {"a": 1})]


def test_none_rendered_with_defaults_only(impl, calls):
    @impl("page", title="Default")
    def handler():
        return None
    assert handler() == "rendered"
    assert calls == [("page", {"title": "Default"})]


@pytest.mark.parametrize("result", ["plain text", b"bytes", 42, ["a", "list"]],
                         ids=["str", "bytes", "int", "list"])
def test_other_results_returned_unchanged(impl, calls, result):
    @impl("page")
    def handler():
        return result
    assert handler() is result
    assert calls == []


def test_arguments_passed_through(impl, calls):
    @impl("page")
    def handler(a, b=None):
        return {"a": a, "b": b}
    handler(1, b=2)
    assert calls == [("page", {"a": 1, "b": 2})]


def test_keeps_name_and_docstring(impl, calls):
    @impl("page")
    def my_handler():
        """Docs."""
    assert my_handler.__name__ == "my_handler"
    assert my_handler.__doc__ == "Docs."
