from parse import parse_line


def test_hidden_escaped_quotes():
    assert parse_line('x,"He said ""hi""",y\n') == ["x", 'He said "hi"', "y"]


def test_hidden_empty_fields():
    assert parse_line("a,,c\n") == ["a", "", "c"]


def test_hidden_plain_unchanged():
    assert parse_line("one,two\n") == ["one", "two"]


def test_hidden_quoted_at_end():
    assert parse_line('k,"v, w"\n') == ["k", "v, w"]
