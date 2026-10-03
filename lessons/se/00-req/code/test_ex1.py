from ex1 import missing_sections

FULL = {
    "starting_state": "用户昨天学到第 3 节，没学完",
    "action": "用户今天重新打开这条路径",
    "expected_change": "页面停在第 3 节",
    "counter_example": "不该跳到第 1 节",
    "open_hole": "学到一半退出去算不算停在第 3 节，还没定",
    "out_of_bounds": "这次不做跨设备同步",
}


def test_complete_requirement_has_nothing_missing():
    assert missing_sections(dict(FULL)) == []


def test_none_value_is_reported_as_missing():
    assert missing_sections(dict(FULL, counter_example=None)) == ["counter_example"]


def test_absent_key_is_reported_as_missing():
    req = dict(FULL)
    del req["out_of_bounds"]
    assert missing_sections(req) == ["out_of_bounds"]


def test_blank_and_whitespace_only_values_are_missing():
    assert missing_sections(dict(FULL, counter_example="", out_of_bounds="   ")) == [
        "counter_example",
        "out_of_bounds",
    ]


def test_result_order_is_fixed_not_input_order():
    req = {
        "out_of_bounds": "这次不做跨设备同步",
        "counter_example": None,
        "expected_change": "页面停在第 3 节",
        "action": "用户今天重新打开这条路径",
        "starting_state": "  ",
        "open_hole": "学到一半退出去算不算停在第 3 节，还没定",
    }
    assert missing_sections(req) == ["starting_state", "counter_example"]


def test_empty_dict_reports_all_six_in_order():
    assert missing_sections({}) == [
        "starting_state",
        "action",
        "expected_change",
        "counter_example",
        "open_hole",
        "out_of_bounds",
    ]
