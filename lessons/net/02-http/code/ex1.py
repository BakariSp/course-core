def object_bytes(response: str) -> int | None:
    """从一条 HTTP 响应报文的文本里，读出被返回对象的字节数。

    response 是一条完整的响应报文文本，结构是：
      第一行          状态行
      若干行          首部行，每行形如「字段名: 值」
      一个空行        首部区到此结束
      后面           正文（对象本体）

    首部行之间用 CRLF 分隔，CRLF 就是两个字符 "\r\n"；
    首部区和正文之间，是再一次的 "\r\n"。

    首部字段名不区分大小写（Content-Length 和 content-length 是同一个字段）。
    字段值的前后可能有多余的空格。

    报文里没有 Content-Length 首部时，返回 None。
    """
    raise NotImplementedError
