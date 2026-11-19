import pytest

TASK = "html_escape"


@pytest.mark.parametrize("text, expected", [
    ("hello", "hello"),                                   # normal
    ("", ""),                                             # edge: empty
    ("<b>", "&lt;b&gt;"),
    ('a "q" & \'s\'', "a &quot;q&quot; &amp; &#039;s&#039;"),
    ("&lt;", "&amp;lt;"),                                 # each character escaped exactly once
    ("&&", "&amp;&amp;"),
])
def test_escapes(impl, text, expected):
    assert impl(text) == expected
