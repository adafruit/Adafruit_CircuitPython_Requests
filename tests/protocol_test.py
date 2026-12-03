# SPDX-FileCopyrightText: 2021 ladyada for Adafruit Industries
#
# SPDX-License-Identifier: Unlicense

"""Protocol Tests"""

import mocket
import pytest


def test_get_https_no_ssl(requests):
    with pytest.raises(ValueError):
        requests.get("https://" + mocket.MOCK_ENDPOINT_1)


def test_get_https_text(sock, requests_ssl):
    response = requests_ssl.get("https://" + mocket.MOCK_ENDPOINT_1)

    sock.connect.assert_called_once_with((mocket.MOCK_HOST_1, 443))

    assert sock.sent_data == [
        b"GET /testwifi/index.html HTTP/1.1\r\n"
        b"Host: wifitest.adafruit.com\r\n"
        b"User-Agent: Adafruit CircuitPython\r\n\r\n"
    ]
    assert response.text == str(mocket.MOCK_RESPONSE_TEXT, "utf-8")

    # Close isn't needed but can be called to release the socket early.
    response.close()


def test_get_http_text(sock, requests):
    response = requests.get("http://" + mocket.MOCK_ENDPOINT_1)

    sock.connect.assert_called_once_with((mocket.MOCK_POOL_IP, 80))

    assert sock.sent_data == [
        b"GET /testwifi/index.html HTTP/1.1\r\n"
        b"Host: wifitest.adafruit.com\r\n"
        b"User-Agent: Adafruit CircuitPython\r\n\r\n"
    ]
    assert response.text == str(mocket.MOCK_RESPONSE_TEXT, "utf-8")


def test_get_close(sock, requests):
    """Test that a response can be closed without the contents being accessed."""
    response = requests.get("http://" + mocket.MOCK_ENDPOINT_1)

    sock.connect.assert_called_once_with((mocket.MOCK_POOL_IP, 80))

    assert sock.sent_data == [
        b"GET /testwifi/index.html HTTP/1.1\r\n"
        b"Host: wifitest.adafruit.com\r\n"
        b"User-Agent: Adafruit CircuitPython\r\n\r\n"
    ]
    response.close()
