TASK = "yieldroutes"


# The prompt's four examples.
def a(): pass
def b(x, y): pass
def c(x, y=5): pass
def d(x=5, y=6): pass


def api__users(user_id, page=1): pass   # '__' becomes '/'
def __hidden(): pass                    # no extra leading slash


def test_no_parameters(impl):
    assert list(impl(a)) == ["/a"]


def test_required_parameters(impl):
    assert list(impl(b)) == ["/b/<x>/<y>"]


def test_one_optional_parameter(impl):
    assert list(impl(c)) == ["/c/<x>", "/c/<x>/<y>"]


def test_only_optional_parameters(impl):
    assert list(impl(d)) == ["/d", "/d/<x>", "/d/<x>/<y>"]


def test_double_underscore_becomes_slash(impl):
    assert list(impl(api__users)) == ["/api/users/<user_id>", "/api/users/<user_id>/<page>"]


def test_no_extra_leading_slash(impl):
    assert list(impl(__hidden)) == ["/hidden"]
