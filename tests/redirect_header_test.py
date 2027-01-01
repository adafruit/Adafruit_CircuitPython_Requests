# SPDX-FileCopyrightText: 2027 Bang Toyo
#
# SPDX-License-Identifier: Unlicense

"""Sensitive headers must not leak across redirect hosts or downgrades."""

import mocket
import pytest

import adafruit_requests

SENSITIVE = {
    "Authorization": "Bearer canary-secret",
    "X-AIO-Key": "canary-aio-key",
    "Cookie": "session=canary-cookie",
    "X-Custom": "keep-me",
}


def _redirect_response(location):
    return (
        b"HTTP/1.1 307 Temporary Redirect\r\n"
        b"Location: " + location + b"\r\n"
        b"Content-Length: 0\r\n\r\n"
    )


def _run_redirect(pool, start_url, location, ssl=False):
    sock1 = mocket.Mocket(_redirect_response(location))
    sock2 = mocket.Mocket()
    pool.socket.side_effect = (sock1, sock2)
    if ssl:
        session = adafruit_requests.Session(pool, mocket.SSLContext())
    else:
        session = adafruit_requests.Session(pool)
    headers = dict(SENSITIVE)
    response = session.get(start_url, headers=headers)
    assert response.status_code == 200
    # The caller's dict must never be mutated by following a redirect.
    assert headers == SENSITIVE
    return b"".join(sock1.sent_data), b"".join(sock2.sent_data)


@pytest.mark.parametrize(
    ("start_url", "location", "ssl"),
    (
        # https -> different https host
        (
            "https://io.adafruit.com/api",
            b"https://evil.example.com/collect",
            True,
        ),
        # https -> http downgrade, same host
        (
            "https://io.adafruit.com/api",
            b"http://io.adafruit.com/api",
            True,
        ),
        # http -> different http host
        (
            "http://io.adafruit.com/api",
            b"http://evil.example.com/collect",
            False,
        ),
        # same host, different port is a different origin
        (
            "https://io.adafruit.com/api",
            b"https://io.adafruit.com:8443/api",
            True,
        ),
    ),
)
def test_sensitive_headers_stripped(pool, start_url, location, ssl):
    sent1, sent2 = _run_redirect(pool, start_url, location, ssl=ssl)
    # Canary secrets really were sent to the original host...
    assert b"canary-secret" in sent1
    assert b"canary-aio-key" in sent1
    # ...but must not reach the redirect target.
    assert b"canary-secret" not in sent2
    assert b"canary-aio-key" not in sent2
    assert b"canary-cookie" not in sent2
    assert b"Authorization" not in sent2
    assert b"X-AIO-Key" not in sent2
    assert b"Cookie" not in sent2
    # Non-sensitive headers still pass through.
    assert b"X-Custom: keep-me" in sent2


def test_sensitive_headers_kept_same_host(pool):
    # Negative control: a same-host https redirect keeps headers intact.
    _sent1, sent2 = _run_redirect(
        pool,
        "https://io.adafruit.com/api",
        b"https://io.adafruit.com/api/v2",
        ssl=True,
    )
    assert b"Authorization: Bearer canary-secret" in sent2
    assert b"X-AIO-Key: canary-aio-key" in sent2
    assert b"Cookie: session=canary-cookie" in sent2
    assert b"X-Custom: keep-me" in sent2


def test_sensitive_headers_kept_relative_redirect(pool):
    _sent1, sent2 = _run_redirect(
        pool,
        "https://io.adafruit.com/api",
        b"/api/v2",
        ssl=True,
    )
    assert b"Authorization: Bearer canary-secret" in sent2
    assert b"X-AIO-Key: canary-aio-key" in sent2
