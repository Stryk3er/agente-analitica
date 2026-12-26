import json
import os

import httpx
from dotenv import load_dotenv

load_dotenv()


def preguntar_json(instrucciones, mensaje):
    """Manda instrucciones y un mensaje al modelo y devuelve su respuesta como diccionario."""
    url = os.getenv("LLM_BASE_URL").rstrip("/") + "/chat/completions"
    respuesta = httpx.post(
        url,
        headers={"Authorization": f"Bearer {os.getenv('LLM_API_KEY')}"},
        json={
            "model": os.getenv("LLM_MODEL"),
            "messages": [
                {"role": "system", "content": instrucciones},
                {"role": "user", "content": mensaje},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0,
        },
        timeout=float(os.getenv("LLM_TIMEOUT", "600")),
    )
    respuesta.raise_for_status()
    return json.loads(respuesta.json()["choices"][0]["message"]["content"])