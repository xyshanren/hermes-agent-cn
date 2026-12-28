"""Real expiry consumers must count suspend, without moving execution clocks (#126516)."""
import asyncio
import json
import shlex
import sys
import threading
import time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

import pytest


# The clock that counts suspend on this host: CLOCK_BOOTTIME on Linux; on macOS
# CLOCK_MONOTONIC (Python's monotonic() there is mach_absolute_time, which stops).
_SUSPEND_CLOCK = time.CLOCK_MONOTONIC if sys.platform == "darwin" else getattr(time, "CLOCK_BOOTTIME", None)


def _advance_suspend(monkeypatch):
    # Advance ONLY the suspend-inclusive clock, as a real suspend does: a consumer
    # reading any other clock sees no time pass and keeps the stale value.
    clock = time.clock_gettime
    offset = [0.0]
    monkeypatch.setattr(time, "clock_gettime", lambda clock_id: clock(clock_id) + (
        offset[0] if clock_id == _SUSPEND_CLOCK else 0.0))
    return offset


@contextmanager
def _token_server(calls, on_post=lambda: None):
    class TokenHandler(BaseHTTPRequestHandler):
        def do_POST(self):
            calls.append(self.rfile.read(int(self.headers["Content-Length"])))
            on_post()
            body = json.dumps({"access_token": f"token-{len(calls)}", "expires_in": 3600}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), TokenHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/token"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


@pytest.mark.platforms("linux", "macos")
def test_key_command_and_search_cache_expire_after_suspend(tmp_path, monkeypatch):
    from agent.command_token_source import CommandTokenSource
    from tools.web_result_cache import SearchMemo

    offset = _advance_suspend(monkeypatch)
    counter = tmp_path / "mints"
    script = tmp_path / "mint.py"
    script.write_text(
        "import json\nfrom pathlib import Path\n"
        f"p=Path({str(counter)!r})\n"
        "n=int(p.read_text())+1 if p.exists() else 1\np.write_text(str(n))\n"
        "print(json.dumps({'access_token':str(n), 'expires_in':3600}))\n",
        encoding="utf-8",
    )
    source = CommandTokenSource(f"{shlex.quote(sys.executable)} {shlex.quote(str(script))}")
    memo = SearchMemo()
    response = {"success": True, "data": {"web": []}}
    assert source() == source() == "1"
    memo.store("fixture", "query", 5, response)
    assert memo.lookup("fixture", "query", 5) == response
    offset[0] += 8 * 3600
    assert source() == "2"
    assert counter.read_text(encoding="utf-8-sig") == "2"
    assert memo.lookup("fixture", "query", 5) is None


