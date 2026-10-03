def missing_sections(requirement):
    """返回这条需求还缺哪几条判据。

    requirement 是一个 dict，可能包含这六个键：
        starting_state    起始状态
        action            动作
        expected_change   预期变化
        counter_example   反例
        open_hole         没处理的洞
        out_of_bounds     界外用例

    返回一个 list：把没写（键不存在、或者是 None）、或者写了但只含空白字符的键名放进去。
    返回顺序固定按上面列出的顺序，不是 requirement 里的顺序。
    """
    raise NotImplementedError
