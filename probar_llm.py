import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

cliente = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY"),
)

respuesta = cliente.chat.completions.create(
    model=os.getenv("LLM_MODEL"),
    messages=[
        {"role": "system", "content": "Eres un asistente de análisis de datos. Responde en español y en una sola frase."},
        {"role": "user", "content": "¿Qué es un ticket promedio?"},
    ],
)

print(respuesta.choices[0].message.content)