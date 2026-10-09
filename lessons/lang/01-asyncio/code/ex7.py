import asyncio


async def fetch_all(items: list[str], delay: float = 0.2) -> list[str]:
    """并发地取回每个 item 的结果。

    每个 item 的查询固定要等 delay 秒（用 asyncio.sleep 模拟）；
    返回值顺序必须和 items 一致，每个元素是 f"{item}:ok"。
    """
    raise NotImplementedError
