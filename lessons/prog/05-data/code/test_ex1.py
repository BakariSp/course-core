import time

from ex1 import dedupe


def test_empty_records_returns_empty_list():
    assert dedupe([]) == []


def test_single_record_is_kept():
    assert dedupe(['d1']) == ['d1']


def test_keeps_first_occurrence_order():
    assert dedupe(['b', 'a', 'b', 'c', 'a']) == ['b', 'a', 'c']


def test_all_duplicates_collapse_to_one():
    assert dedupe(['x', 'x', 'x']) == ['x']


def test_result_contains_no_duplicates():
    out = dedupe(['a', 'b', 'a', 'b', 'c', 'a'])
    assert len(out) == len(set(out))


def test_result_is_a_new_list_and_input_is_untouched():
    records = ['a', 'b', 'a']
    out = dedupe(records)
    assert out is not records
    assert records == ['a', 'b', 'a']


def test_40000_all_distinct_records_finish_quickly():
    records = [str(i) for i in range(40000)]
    start = time.time()
    out = dedupe(records)
    elapsed = time.time() - start
    assert out == records
    assert elapsed < 5.0
