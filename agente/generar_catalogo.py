import json
import os
import sys

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect

from catalogo import ruta_contexto

load_dotenv()


def generar_borrador(tablas):
    """Lee la estructura de las tablas indicadas y arma un catálogo con descripciones pendientes."""
    engine = create_engine(os.getenv("DB_URL"))
    inspector = inspect(engine)
    catalogo = {"tablas": [], "metricas": {}}

    for nombre in tablas:
        esquema, tabla = nombre.split(".")
        columnas = {}
        fechas = []
        for columna in inspector.get_columns(tabla, schema=esquema):
            tipo = str(columna["type"]).split(" COLLATE")[0]
            columnas[columna["name"]] = f"PENDIENTE ({tipo})"
            if "DATE" in tipo.upper():
                fechas.append(columna["name"])

        entrada = {"nombre": nombre, "descripcion": "PENDIENTE"}
        if fechas:
            entrada["columna_fecha"] = fechas[0]   # sugerencia: revisar a mano
        entrada["columnas"] = columnas
        catalogo["tablas"].append(entrada)

    return catalogo


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python agente/generar_catalogo.py Esquema.Tabla [Esquema.Tabla ...]")
        sys.exit(1)

    borrador = generar_borrador(sys.argv[1:])
    ruta = ruta_contexto("catalogo_borrador.json")
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(borrador, archivo, indent=2, ensure_ascii=False)
    print(f"Borrador guardado en {ruta}")