# core/llm.py
import os
from typing import Optional

def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except Exception:
        return default

def make_llm():
    """
    يبني كائن LLM بناءً على مزود الخدمة من .env
    - Gemini (langchain-google-genai)
    - أو OpenAI (langchain-openai)
    """
    provider = (os.getenv("PROVIDER") or "gemini").lower()

    # إعدادات عامة لتقليل الاستهلاك
    temperature = float(os.getenv("GEN_TEMPERATURE", "0.0"))
    max_output_tokens = _int("GEN_MAX_TOKENS", 512)
    request_timeout = _int("GEN_TIMEOUT_SEC", 60)

    if provider == "gemini":
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
        except Exception as e:
            raise RuntimeError(
                "Missing 'langchain-google-genai'. Install it with: pip install langchain-google-genai google-generativeai"
            ) from e

        model = os.getenv("GEMINI_MODEL") or "gemini-1.5-flash-8b"
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is missing in .env")

        # LangChain wrapper
        llm = ChatGoogleGenerativeAI(
            model=model,
            google_api_key=api_key,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            convert_system_message_to_human=True,
            request_timeout=request_timeout,
            # retries مضبوطة داخليًا
        )
        return llm

    elif provider == "openai":
        try:
            from langchain_openai import ChatOpenAI
        except Exception as e:
            raise RuntimeError(
                "Missing 'langchain-openai'. Install it with: pip install langchain-openai openai"
            ) from e

        model = os.getenv("OPENAI_MODEL") or "gpt-4o-mini"
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is missing in .env")

        llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            max_tokens=max_output_tokens,
            timeout=request_timeout,
        )
        return llm

    else:
        raise RuntimeError(f"Unsupported PROVIDER='{provider}' in .env")