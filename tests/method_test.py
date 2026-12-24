# SPDX-FileCopyrightText: 2021 ladyada for Adafruit Industries
#
# SPDX-License-Identifier: Unlicense

"""Post Tests"""

import mocket
import pytest


@pytest.mark.parametrize(
    "call",
    (
        "DELETE",
        "GET",
        "HEAD",
        "OPTIONS",
        "PATCH",
        "POST",
        "PUT",
    ),
)
def test_methods(call, sock, requests):
    method = getattr(requests, call.lower())
    method("http://" + mocket.MOCK_HOST_1 + "/" + call.lower())
    sock.connect.assert_called_once_with((mocket.MOCK_POOL_IP, 80))

    assert sock.sent_data == [
        f"{call} /{call.lower()} HTTP/1.1\r\n".encode()
        + b"Host: wifitest.adafruit.com\r\n"
        + b"User-Agent: Adafruit CircuitPython\r\n\r\n"
    ]


def test_post_string(sock, requests):
    data = "31F"
    requests.post("http://" + mocket.MOCK_HOST_1 + "/post", data=data)
    sock.connect.assert_called_once_with((mocket.MOCK_POOL_IP, 80))
    assert sock.sent_data == [
        b"POST /post HTTP/1.1\r\n"
        b"Host: wifitest.adafruit.com\r\n"
        b"User-Agent: Adafruit CircuitPython\r\n"
        b"Content-Length: 3\r\n\r\n"
        b"31F"
    ]


def test_post_form(sock, requests):
    data = {
        "Date": "July 25, 2019",
        "Time": "12:00",
    }
    requests.post("http://" + mocket.MOCK_HOST_1 + "/post", data=data)
    sock.connect.assert_called_once_with((mocket.MOCK_POOL_IP, 80))
    assert sock.sent_data == [
        b"POST /post HTTP/1.1\r\n"
        b"Host: wifitest.adafruit.com\r\n"
        b"User-Agent: Adafruit CircuitPython\r\n"
        b"Content-Type: application/x-www-form-urlencoded\r\n"
        b"Content-Length: 29\r\n\r\n"
        b"Date=July 25, 2019&Time=12:00"
    ]


def test_post_json(sock, requests):
    json_data = {
        "Date": "July 25, 2019",
        "Time": "12:00",
    }
    requests.post("http://" + mocket.MOCK_HOST_1 + "/post", json=json_data)
    sock.connect.assert_called_once_with((mocket.MOCK_POOL_IP, 80))
    assert sock.sent_data == [
        b"POST /post HTTP/1.1\r\n"
        b"Host: wifitest.adafruit.com\r\n"
        b"User-Agent: Adafruit CircuitPython\r\n"
        b"Content-Type: application/json\r\n"
        b"Content-Length: 42\r\n\r\n"
        b'{"Date": "July 25, 2019", "Time": "12:00"}'
    ]
