"""Every credential-bearing caller drops its secret when the server redirects to another origin.

Wire-level: a real source server answers 302 to a real sink on a different origin, and the
sink records what actually arrived.
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest


class _Handler(BaseHTTPRequestHandler):
    redirect_to = ""
    sent: list[dict[str, str]] = []  # requests the redirecting source received
    seen: list[dict[str, str]] = []  # requests that arrived after the redirect

    def _answer(self):
        if self.command == "POST":
            self.rfile.read(int(self.headers.get("Content-Length", "0")))
        headers = {k.lower(): v for k, v in self.headers.items()}
        if self.path.startswith("/redirect"):
            type(self).sent.append(headers)
            self.send_response(302)
            self.send_header("Location", type(self).redirect_to)
            self.end_headers()
            return
        type(self).seen.append(headers)
        body = json.dumps({}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = do_POST = _answer

    def log_message(self, format, *args):
        pass


def _nous_account(base):
    from hermes_cli import nous_account
    nous_account._fetch_nous_account_info("portal-secret", portal_base_url=base)


def _dashboard_register(base):
    from hermes_cli import dashboard_register
    dashboard_register._register_self_hosted_client(
        access_token="portal-secret", portal_base_url=base, name="n", custom_redirect_uri=None)


def _a2a_peer(base):
    from plugins.platforms.a2a import tools
    tools._http_json(f"{base}/a2a", {"Authorization": "Bearer peer-secret"}, 3, "GET")


def _voice_live(base, monkeypatch):
    from speech.voice import live as voice_live
    monkeypatch.setattr(voice_live, "_chatgpt_sign_in", lambda _read_only: None)
    monkeypatch.setattr(voice_live, "_api_key",
                        lambda live: voice_live.LiveCredential("sk-secret", base, "api_key", voice_live.SOURCE_API_KEY))
    monkeypatch.setattr(voice_live, "_live_section", lambda voice=None: {})
    voice_live.create_webrtc_session("v=0")


def _nous_billing(base, monkeypatch):
    from hermes_cli import nous_billing
    monkeypatch.setattr(nous_billing, "_resolve_token_and_base", lambda use_cache=True: ("portal-secret", base))
    nous_billing._request("GET", "/usage")


_NEEDS_MONKEYPATCH = {_voice_live, _nous_billing}


@pytest.mark.parametrize("cross_origin", [True, False], ids=["cross-origin", "same-origin"])
@pytest.mark.parametrize("call", [
    _nous_account, _dashboard_register, _a2a_peer, _voice_live, _nous_billing,
], ids=lambda f: f.__name__.lstrip("_"))
def test_redirect_carries_the_credential_only_within_its_origin(call, cross_origin, monkeypatch):
    source = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    sink = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    for server in (source, sink):
        Thread(target=server.serve_forever, daemon=True).start()
    _Handler.sent = []
    _Handler.seen = []
    # localhost vs 127.0.0.1: a different origin on the same machine.
    _Handler.redirect_to = (f"http://localhost:{sink.server_port}/sink" if cross_origin
                            else f"http://127.0.0.1:{source.server_port}/sink")
    base = f"http://127.0.0.1:{source.server_port}/redirect"
    try:
        try:
            if call in _NEEDS_MONKEYPATCH:
                call(base, monkeypatch)
            else:
                call(base)
        except Exception:
            pass  # the sink's empty answer may not parse for the caller; only the wire matters
    finally:
        source.shutdown()
        sink.shutdown()

    # The configured server must get the credential: an opener that strips it everywhere
    # would otherwise pass the cross-origin rows while breaking every authenticated call.
    assert _Handler.sent, "the caller never reached the configured server"
    bearers = {headers.get("authorization", "") for headers in _Handler.sent}
    assert "" not in bearers
    assert _Handler.seen, "the redirect was never followed"
    for headers in _Handler.seen:
        if cross_origin:
            assert "authorization" not in headers
            assert not any("secret" in value or value in bearers for value in headers.values())
        else:
            assert headers.get("authorization") in bearers
