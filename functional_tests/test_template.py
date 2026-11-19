import bottle
import pytest

TASK = "template"


@pytest.fixture(autouse=True)
def empty_cache(impl):
    """Start every test with an empty TEMPLATES cache (it is shared module state)."""
    cache = impl.__globals__.get("TEMPLATES")
    if isinstance(cache, dict):
        cache.clear()
    yield
    if isinstance(cache, dict):
        cache.clear()


class FakeTemplate:
    """Records how it was constructed; render() returns what it was given."""
    created = []

    def __init__(self, source=None, name=None, lookup=None, **settings):
        self.source, self.name, self.lookup, self.settings = source, name, lookup, settings
        self.prepared = None
        FakeTemplate.created.append(self)

    def prepare(self, **settings):
        self.prepared = settings

    def render(self, *args, **kwargs):
        variables = dict(*args, **kwargs)
        return ("rendered", self.source, self.name, variables)


@pytest.fixture
def fake():
    FakeTemplate.created = []
    return FakeTemplate


def test_renders_source_with_default_adapter(impl):
    assert impl("Hello {{name}}!", name="World") == "Hello World!"


def test_renders_named_template_from_lookup(impl, tmp_path):
    (tmp_path / "page.tpl").write_text("Hi {{x}}")
    assert impl("page", template_lookup=[str(tmp_path)], x=1) == "Hi 1"


def test_positional_dicts_override_keywords(impl):
    assert impl("{{a}}-{{b}}", {"a": "dict"}, a="kw", b="kw") == "dict-kw"


@pytest.mark.parametrize("tpl, kind", [
    ("plain_name", "name"),
    ("line\nbreak", "source"),
    ("a{b", "source"),
    ("50%", "source"),
    ("$x", "source"),
])
def test_source_or_name(impl, fake, tpl, kind):
    impl(tpl, template_adapter=fake, template_lookup=["views"])
    created = fake.created[-1]
    assert getattr(created, kind) == tpl
    assert created.lookup == ["views"]


def test_settings_and_control_arguments(impl, fake):
    result = impl("{{x}}", template_adapter=fake, template_lookup=[],
                  template_settings={"opt": 1}, x=5)
    assert fake.created[-1].settings == {"opt": 1}
    assert result[3] == {"x": 5}          # control keywords are not template variables


def test_template_object_is_prepared_and_rendered(impl, fake):
    obj = fake(source="given")
    result = impl(obj, template_adapter=fake, template_settings={"opt": 2}, y=1)
    assert obj.prepared == {"opt": 2}
    assert result == ("rendered", "given", None, {"y": 1})


def test_cached_unless_debug(impl, fake, monkeypatch):
    lookup = ["views"]
    monkeypatch.setitem(impl.__globals__, "DEBUG", False)
    impl("{{x}}", template_adapter=fake, template_lookup=lookup, x=1)
    impl("{{x}}", template_adapter=fake, template_lookup=lookup, x=2)
    assert len(fake.created) == 1
    monkeypatch.setitem(impl.__globals__, "DEBUG", True)
    impl("{{x}}", template_adapter=fake, template_lookup=lookup, x=3)
    assert len(fake.created) == 2


def test_missing_template_aborts_500(impl, tmp_path):
    with pytest.raises(bottle.HTTPError) as error:
        impl("does_not_exist", template_lookup=[str(tmp_path)])
    assert error.value.status_code == 500
    assert error.value.body == "Template (does_not_exist) not found"
