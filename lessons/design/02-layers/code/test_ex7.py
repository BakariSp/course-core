import pytest

from ex7 import record_review


class FakeRepo:
    """只实现 load / save 两个方法的测试替身，数据放在内存里。"""

    def __init__(self, data=None):
        self.data = dict(data or {})
        self.save_calls = 0

    def load(self, session_id):
        if session_id not in self.data:
            return None
        return list(self.data[session_id])

    def save(self, session_id, card_ids):
        self.save_calls += 1
        self.data[session_id] = list(card_ids)


def test_new_session_saves_first_card_and_returns_count():
    repo = FakeRepo()
    assert record_review(repo, "s-1", "c-1") == 1
    assert repo.data == {"s-1": ["c-1"]}


def test_existing_empty_session_saves_first_card():
    repo = FakeRepo({"s-1": []})
    assert record_review(repo, "s-1", "c-1") == 1
    assert repo.data == {"s-1": ["c-1"]}


def test_second_distinct_card_is_appended_and_count_is_total():
    repo = FakeRepo({"s-1": ["c-1"]})
    assert record_review(repo, "s-1", "c-2") == 2
    assert repo.data == {"s-1": ["c-1", "c-2"]}


def test_duplicate_card_raises_value_error():
    repo = FakeRepo({"s-1": ["c-1"]})
    with pytest.raises(ValueError):
        record_review(repo, "s-1", "c-1")


def test_duplicate_card_does_not_touch_the_repository():
    repo = FakeRepo({"s-1": ["c-1"]})
    with pytest.raises(ValueError):
        record_review(repo, "s-1", "c-1")
    assert repo.save_calls == 0
    assert repo.data == {"s-1": ["c-1"]}


def test_only_the_port_methods_are_used():
    class MinimalRepo:
        def __init__(self):
            self.stored = None

        def load(self, session_id):
            return self.stored

        def save(self, session_id, card_ids):
            self.stored = card_ids

    repo = MinimalRepo()
    assert record_review(repo, "x", "c-9") == 1
    assert repo.stored == ["c-9"]
