from ex1 import object_bytes

CRLF = "\r\n"


def test_reads_bytes_from_a_normal_response():
    response = CRLF.join([
        "HTTP/1.1 200 OK",
        "Date: Wed, 30 Sep 2026 10:15:03 GMT",
        "Server: uvicorn",
        "Content-Length: 418",
        "Connection: close",
        "Content-Type: text/html",
        "",
        "<!DOCTYPE html><html></html>",
    ])
    assert object_bytes(response) == 418


def test_field_name_is_case_insensitive():
    response = CRLF.join([
        "HTTP/1.1 200 OK",
        "content-length: 27",
        "",
        "abcdefghijklmnopqrstuvwxyz1",
    ])
    assert object_bytes(response) == 27


def test_extra_spaces_around_value_are_ignored():
    response = CRLF.join([
        "HTTP/1.1 200 OK",
        "Content-Length:     1024   ",
        "",
        "x",
    ])
    assert object_bytes(response) == 1024


def test_other_numeric_headers_are_not_mistaken_for_content_length():
    response = CRLF.join([
        "HTTP/1.1 200 OK",
        "Server: Apache/2.2.3 (CentOS)",
        "Retry-After: 30",
        "Content-Length: 5",
        "",
        "hello",
    ])
    assert object_bytes(response) == 5


def test_missing_content_length_returns_none():
    response = CRLF.join([
        "HTTP/1.1 200 OK",
        "Connection: close",
        "",
        "",
    ])
    assert object_bytes(response) is None
