class ReadingHistory:
    """记录看过的页，内部用一个 list 按顺序存页码。"""

    def __init__(self, pages: list[int]) -> None:
        """effects: 建一个新的 ReadingHistory，里面存着 pages 里的页码，顺序一样；
        建好之后，外部再改 pages 不会影响这个对象里的内容。
        """
        self._pages = list(pages)

    def add_page(self, page: int) -> None:
        """effects: 在看过的页的最后追加 page。"""
        self._pages.append(page)


    def last_page(self) -> int:
        """requires: 至少看过一页。
        effects: 返回最后看过的页码；调用不会改变这个对象里的内容。
        """
        return self._pages[len(self._pages) - 1]

    def pages(self) -> list[int]:
        """effects: 返回一个 list，里面的页码和对象里现在的页码一样、顺序一样；
        之后改这个 list 不会影响这个对象里的内容。
        """
        return list(self._pages)
