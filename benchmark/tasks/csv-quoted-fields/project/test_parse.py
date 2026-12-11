from parse import parse_line


def test_plain():
    assert parse_line("a,b,c\n") == ["a", "b", "c"]


def test_quoted_comma():
    assert parse_line('1,"Smith, John",42\n') == ["1", "Smith, John", "42"]
