import pytest

TASK = "html_quote"


@pytest.mark.parametrize("text, expected", [
    ("a<b", '"a&lt;b"'),                                   # the prompt's example
    ("hello", '"hello"'),                                  # normal
    ("", '""'),                                            # edge: empty
    ('& < > " \'', '"&amp; &lt; &gt; &quot; &#039;"'),
    ("a\nb\rc\td", '"a&#10;b&#13;c&#9;d"'),                # newline, CR, tab
    ("&#10;", '"&amp;#10;"'),                              # each character escaped exactly once
    ("&lt;", '"&amp;lt;"'),
])
def test_quotes(impl, text, expected):
    assert impl(text) == expected
