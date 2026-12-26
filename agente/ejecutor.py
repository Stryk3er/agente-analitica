import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DB_URL"))


def ejecutar(sql, valores):
    """Ejecuta una consulta de solo lectura y devuelve el resultado como tabla."""
    if not sql.strip().upper().startswith("SELECT"):
        raise ValueError("Solo se permiten consultas SELECT")
    return pd.read_sql(text(sql), engine, params=valores)


if __name__ == "__main__":
    import json
    from catalogo import ruta_contexto
    from generador_sql import construir_sql

    with open(ruta_contexto("ejemplo_spec.json"), encoding="utf-8") as archivo:
        spec = json.load(archivo)
    sql, valores = construir_sql(spec)
    print(ejecutar(sql, valores))