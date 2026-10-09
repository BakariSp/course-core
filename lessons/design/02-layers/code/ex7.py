def record_review(repo, session_id, card_id):
    """用端口 repo 把 card_id 记进 session_id 这次复习会话。

    repo 只有两个方法：
      repo.load(session_id) -> list[str] 或 None   # 会话还不存在时返回 None
      repo.save(session_id, card_ids) -> None

    规则：
      - load 返回 None 时，从空列表开始。
      - 同一张卡在一次会话里只能记一次：card_id 已经在列表里时抛 ValueError，
        而且这时不要调用 repo.save。
      - 成功时保存，并返回这次会话记录的总卡片数（int）。
    """
    raise NotImplementedError
