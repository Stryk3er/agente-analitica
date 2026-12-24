import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from catalogo import cargar_catalogo

load_dotenv()

cliente = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY"),
)

REGLAS = """Eres el agente intérprete de un sistema de análisis de datos.
Tu trabajo es convertir una pregunta de negocio en una especificación en JSON.

Reglas:
1. No escribas SQL. Solo describe qué se quiere medir.
2. Usa únicamente tablas y columnas que existan en el catálogo, con su nombre exacto.
3. En "supuestos" anota todo lo que la pregunta no aclara y tuviste que decidir.
4. Responde solo con el JSON, sin texto antes ni después.
5. "agrupar_por" solo contiene nombres de columnas o "mes". Nunca condiciones como "= 2017": las condiciones van en "filtros".
6. Toda exclusión que menciones en "supuestos" debe aparecer también en "filtros". No excluyas estados de pedido salvo que la pregunta lo pida.
7. Si la pregunta pide un solo valor ("¿cuánto...?", "¿qué porcentaje...?", "¿cuántos...?") y no dice "por mes", "por estado" u otro desglose, "agrupar_por" debe ser [].
8. Nunca filtres por la misma columna que usas en "calculo". Solo agrega filtros que la pregunta pida explícitamente, además del periodo.
"""


def interpretar(pregunta):
    """Convierte una pregunta en una especificación (diccionario de Python)."""
    with open("contexto/ejemplo_spec.json", encoding="utf-8") as archivo:
        ejemplo = archivo.read()

    instrucciones = (
        REGLAS
        + "\nCatálogo de datos:\n" + cargar_catalogo()
        + "\nEjemplo de una especificación correcta:\n" + ejemplo
    )

    respuesta = cliente.chat.completions.create(
        model=os.getenv("LLM_MODEL"),
        messages=[
            {"role": "system", "content": instrucciones},
            {"role": "user", "content": pregunta},
        ],
        response_format={"type": "json_object"},   # pide que responda en JSON
        temperature=0,                             # respuestas consistentes, sin creatividad
    )

    return json.loads(respuesta.choices[0].message.content)


if __name__ == "__main__":
    spec = interpretar("¿Cuánto vendimos por mes en 2017?")
    print(json.dumps(spec, indent=2, ensure_ascii=False))