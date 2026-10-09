import copy

from ex1 import build_memory_files


def sample_entries():
    return [
        {"id": 3, "scope": "topic", "topic_id": "t1", "text": "第三条"},
        {"id": 1, "scope": "global", "topic_id": None, "text": "全局第一条"},
        {"id": 2, "scope": "topic", "topic_id": "t2", "text": "第二条"},
    ]


def test_memory_md_holds_all_rows_sorted_by_id():
    out = build_memory_files(sample_entries())
    assert out["MEMORY.md"] == "全局第一条\n第二条\n第三条\n"


def test_global_md_holds_only_global_scope_rows():
    out = build_memory_files(sample_entries())
    assert out["GLOBAL_MEMORY.md"] == "全局第一条\n"


def test_topic_md_prefixes_topic_id_and_sorts_by_id():
    out = build_memory_files(sample_entries())
    assert out["TOPIC_MEMORY.md"] == "t2: 第二条\nt1: 第三条\n"


def test_empty_source_gives_three_empty_files():
    out = build_memory_files([])
    assert out == {"MEMORY.md": "", "GLOBAL_MEMORY.md": "", "TOPIC_MEMORY.md": ""}


def test_topic_md_empty_when_all_rows_are_global():
    entries = [{"id": 1, "scope": "global", "topic_id": None, "text": "只有全局"}]
    out = build_memory_files(entries)
    assert out["TOPIC_MEMORY.md"] == ""
    assert out["GLOBAL_MEMORY.md"] == "只有全局\n"


def test_does_not_modify_source_entries():
    entries = sample_entries()
    before = copy.deepcopy(entries)
    build_memory_files(entries)
    assert entries == before
