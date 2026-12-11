import pytest
from pager import paginate, page_count


def test_hidden_small_pages():
    assert paginate([0, 1, 2, 3, 4], 1, 2) == [0, 1]
    assert paginate([0, 1, 2, 3, 4], 2, 2) == [2, 3]
    assert paginate([0, 1, 2, 3, 4], 3, 2) == [4]
    assert paginate([0, 1, 2, 3, 4], 4, 2) == []


def test_hidden_invalid():
    with pytest.raises(ValueError):
        paginate([1, 2], 0)


def test_hidden_count_unchanged():
    assert page_count([], 10) == 0
    assert page_count(list(range(21)), 10) == 3
