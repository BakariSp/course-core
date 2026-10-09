from ex1 import ReadingHistory


def test_construction_with_pages_gives_those_pages_in_order():
    h = ReadingHistory([3, 1, 2])
    assert h.pages() == [3, 1, 2]


def test_changing_the_input_list_does_not_change_the_object():
    src = [1, 2]
    h = ReadingHistory(src)
    src.append(3)
    assert h.pages() == [1, 2]


def test_clearing_the_input_list_does_not_change_the_object():
    src = [1, 2]
    h = ReadingHistory(src)
    src.clear()
    assert h.pages() == [1, 2]


def test_changing_the_returned_list_does_not_change_the_object():
    h = ReadingHistory([1, 2])
    got = h.pages()
    got.append(99)
    assert h.pages() == [1, 2]


def test_add_page_appends_at_the_end():
    h = ReadingHistory([1])
    h.add_page(2)
    assert h.pages() == [1, 2]


def test_last_page_returns_the_most_recent_page():
    h = ReadingHistory([5, 6, 7])
    assert h.last_page() == 7


def test_last_page_does_not_change_the_object():
    h = ReadingHistory([5, 6])
    h.last_page()
    assert h.pages() == [5, 6]


def test_empty_history_is_allowed_then_add_page():
    h = ReadingHistory([])
    assert h.pages() == []
    h.add_page(9)
    assert h.last_page() == 9
