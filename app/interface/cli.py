import argparse

from app.chatbot import KidSafeChatbot
from app.config import get_config
from app.llm.base import BaseLLMClient
from app.llm.gemini_client import GeminiLLMClient
from app.llm.mock_client import MockLLMClient
from app.prompts import Language


def _build_client(provider: str) -> BaseLLMClient:
    cfg = get_config()
    if provider == "gemini":
        return GeminiLLMClient(
            api_key=cfg.gemini_api_key,
            model=cfg.gemini_model,
            timeout_sec=cfg.request_timeout_sec,
            max_retries=cfg.max_retries,
        )
    return MockLLMClient()


def main() -> None:
    parser = argparse.ArgumentParser(description="Kid-Safe AI Chatbot CLI")
    parser.add_argument("--provider", choices=["mock", "gemini"], default="mock")
    parser.add_argument("--lang", choices=["en", "vi"], default="en")
    args = parser.parse_args()

    cfg = get_config()
    client = _build_client(args.provider)
    bot = KidSafeChatbot(llm_client=client, config=cfg)
    lang: Language = args.lang

    print(f"Kid-Safe AI Chatbot CLI (provider={args.provider}, lang={lang})")
    print("Commands: /reset, /lang en|vi, /exit\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not user_input:
            continue
        if user_input == "/exit":
            break
        if user_input == "/reset":
            bot.reset_history()
            print("History cleared.\n")
            continue
        if user_input.startswith("/lang "):
            candidate = user_input.split(" ", 1)[1].strip()
            if candidate in ("en", "vi"):
                lang = candidate  # type: ignore[assignment]
                print(f"Switched language to {lang}.\n")
            continue

        result = bot.chat(user_input, language=lang)
        print(
            f"Bot [{result.classification.value}/{result.action.value} | "
            f"{result.latency_ms:.1f}ms]: {result.reply}\n"
        )


if __name__ == "__main__":
    main()
