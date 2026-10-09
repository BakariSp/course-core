def build_memory_files(entries):
    """从唯一的数据源重建三份派生数据。

    entries 是 memory_entry 表的内容：list[dict]，每行形如
        {"id": 3, "scope": "topic", "topic_id": "t1", "text": "学生偏好先给心智模型"}
    其中 id 是 int，scope 是 "global" 或 "topic"，topic_id 在 scope == "topic"
    时是话题 id 字符串、否则是 None，text 是 str。

    返回一个 dict，正好三个 key：
      "MEMORY.md"        -> 所有行的 text，按 id 升序，每行以 "\n" 结尾
      "GLOBAL_MEMORY.md" -> 只取 scope == "global" 的行，按 id 升序，每行 text + "\n"
      "TOPIC_MEMORY.md"  -> 只取 scope == "topic" 的行，按 id 升序，每行 "topic_id: text\n"
    没有对应行时，该 key 的值就是空字符串 ""。
    本函数不修改传进来的 entries。
    """
    raise NotImplementedError
