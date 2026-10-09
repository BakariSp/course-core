def dedupe(records):
    """去重，并保持第一次出现的顺序。

    records: list，元素是字符串 doc_id。
    返回: 一个新的 list，每个值只保留第一次出现的那一次，
          顺序和它们在 records 里第一次出现的顺序一致。
    要求平均 O(n)，且不修改传入的 records。
    """
    raise NotImplementedError
