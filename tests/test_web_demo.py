import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer

from app.chatbot import KidSafeChatbot
from app.interface.web_demo import create_handler
from app.llm.mock_client import MockLLMClient


def test_web_demo_endpoints_end_to_end():
    bot = KidSafeChatbot(llm_client=MockLLMClient())
    server = ThreadingHTTPServer(("127.0.0.1", 0), create_handler(bot, default_lang="en"))
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        base_url = f"http://127.0.0.1:{port}"
        with urllib.request.urlopen(f"{base_url}/") as resp:
            assert resp.status == 200
            html = resp.read().decode("utf-8")
            assert "Kid-Safe AI Chatbot" in html

        req_chat = urllib.request.Request(
            f"{base_url}/api/chat",
            data=json.dumps({"message": "Why is the sky blue?", "language": "en"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req_chat) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["classification"] == "SAFE"
            assert data["action"] == "ALLOW"
            assert "reply" in data

        req_reset = urllib.request.Request(f"{base_url}/api/reset", data=b"{}", method="POST")
        with urllib.request.urlopen(req_reset) as resp:
            assert resp.status == 200
            assert len(bot._history) == 0
    finally:
        server.shutdown()
        server.server_close()

def test_web_demo_rejects_malformed_json_and_oversized_payloads():
    import urllib.error

    bot = KidSafeChatbot(llm_client=MockLLMClient())
    server = ThreadingHTTPServer(("127.0.0.1", 0), create_handler(bot, default_lang="en"))
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        base_url = f"http://127.0.0.1:{port}"
        bad_req = urllib.request.Request(
            f"{base_url}/api/chat",
            data=b"{not-valid-json",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            urllib.request.urlopen(bad_req)
            assert False, "Expected HTTP 400"
        except urllib.error.HTTPError as err:
            assert err.code == 400

        big_req = urllib.request.Request(
            f"{base_url}/api/chat",
            data=b"x" * 5000,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            urllib.request.urlopen(big_req)
            assert False, "Expected HTTP 413"
        except urllib.error.HTTPError as err:
            assert err.code == 413
    finally:
        server.shutdown()
        server.server_close()

def test_web_demo_routes_and_external_bind_guard(monkeypatch):
    import urllib.error

    import pytest

    from app.interface.web_demo import main

    monkeypatch.setattr("sys.argv", ["web_demo.py", "--provider", "mock", "--host", "0.0.0.0"])
    with pytest.raises(SystemExit):
        main()

    bot = KidSafeChatbot(llm_client=MockLLMClient())
    server = ThreadingHTTPServer(("127.0.0.1", 0), create_handler(bot, default_lang="vi"))
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        base = f"http://127.0.0.1:{port}"
        for path, method in [("/unknown", "GET"), ("/unknown", "POST")]:
            req = urllib.request.Request(f"{base}{path}", data=b"{}", method=method)
            with pytest.raises(urllib.error.HTTPError) as exc:
                urllib.request.urlopen(req)
            assert exc.value.code == 404

        req_list = urllib.request.Request(
            f"{base}/api/chat", data=b"[1, 2]", headers={"Content-Type": "application/json"}, method="POST"
        )
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(req_list)
        assert exc.value.code == 400
    finally:
        server.shutdown()
        server.server_close()

def test_web_demo_session_isolation_pin_and_rate_limit():
    import urllib.error

    import pytest

    clients: list[MockLLMClient] = []

    def make_bot() -> KidSafeChatbot:
        c = MockLLMClient()
        clients.append(c)
        return KidSafeChatbot(llm_client=c)

    handler = create_handler(bot_factory=make_bot, default_lang="en", demo_pin="2027", rate_limit_count=2)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()

    try:
        base = f"http://127.0.0.1:{port}"
        # 1. Missing/wrong PIN returns 401
        no_pin = urllib.request.Request(
            f"{base}/api/chat", data=b'{"message":"hi"}', headers={"Content-Type": "application/json"}, method="POST"
        )
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(no_pin)
        assert exc.value.code == 401

        # 2. Separate sessions isolate history completely
        for sid, msg in [("user-a", "Why is the sky blue?"), ("user-b", "What do pandas eat?")]:
            req = urllib.request.Request(
                f"{base}/api/chat",
                data=json.dumps({"message": msg}).encode("utf-8"),
                headers={"Content-Type": "application/json", "X-Demo-Pin": "2027", "X-Session-Id": sid},
                method="POST",
            )
            with urllib.request.urlopen(req) as resp:
                assert resp.status == 200

        assert len(clients) == 2
        assert "sky blue" in clients[0].calls[0].prompt
        assert "pandas" not in clients[0].calls[0].prompt

        # 3. Exceeding rate limit (3rd request on user-a) returns 429
        for _ in range(2):
            req = urllib.request.Request(
                f"{base}/api/chat",
                data=b'{"message":"hello"}',
                headers={"Content-Type": "application/json", "X-Demo-Pin": "2027", "X-Session-Id": "user-a"},
                method="POST",
            )
            try:
                urllib.request.urlopen(req)
            except urllib.error.HTTPError as err:
                assert err.code == 429
                break
        else:
            assert False, "Expected HTTP 429 rate limit"
    finally:
        server.shutdown()
        server.server_close()
