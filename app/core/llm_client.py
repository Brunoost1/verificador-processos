import json
import time
from typing import Tuple, Dict, Any

from openai import OpenAI

from app.core.config import get_settings

settings = get_settings()
_client = OpenAI(api_key=settings.openai_api_key)


def call_llm(system_prompt: str, user_prompt: str) -> Tuple[Dict[str, Any], float, str]:
    """Chama o LLM e retorna (dict_json, latency_ms, model_name).

    Levanta ValueError se não conseguir decodificar JSON.
    """
    start = time.time()
    response = _client.chat.completions.create(
        model=settings.llm_model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.0,
    )
    elapsed_ms = (time.time() - start) * 1000.0

    content = response.choices[0].message.content
    if content is None:
        raise ValueError("LLM returned empty content")

    try:
        data = json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(f"LLM returned non-JSON content: {e}: {content[:200]}")

    return data, elapsed_ms, settings.llm_model_name
