import asyncio
import time

from ex7 import fetch_all


def test_returns_all_items_in_input_order():
    result = asyncio.run(fetch_all(["咖啡", "茶叶", "牛奶"]))
    assert result == ["咖啡:ok", "茶叶:ok", "牛奶:ok"]


def test_empty_items_returns_empty_list():
    assert asyncio.run(fetch_all([])) == []


def test_runs_concurrently_not_one_after_another():
    start = time.perf_counter()
    asyncio.run(fetch_all(["a", "b", "c"], delay=0.3))
    elapsed = time.perf_counter() - start
    assert elapsed < 0.6, f"三个各等 0.3 秒的查询一共花了 {elapsed:.2f} 秒，看起来是一个接一个串行跑的"


def test_does_not_block_the_event_loop():
    async def main():
        ticks = 0

        async def heartbeat():
            nonlocal ticks
            while True:
                await asyncio.sleep(0.05)
                ticks += 1

        task = asyncio.create_task(heartbeat())
        await fetch_all(["a", "b"], delay=0.3)
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        return ticks

    assert asyncio.run(main()) >= 3, "等待查询的这段时间里 event loop 被占住了，心跳几乎没跑"
