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
