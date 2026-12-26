import json
import os
import re

from catalogo import leer_catalogo, ruta_contexto
from llm import preguntar_json

from catalogo import cargar_catalogo

OPERADORES = ["=", "!=", ">", ">=", "<", "<="]


def construir_where(filtros):
    """Convierte la lista de filtros en un WHERE y sus valores separados."""
    condiciones = []
    valores = {}
    for i, filtro in enumerate(filtros):
        if filtro["operador"] not in OPERADORES:
            raise ValueError(f"Operador no permitido: {filtro['operador']}")
        nombre = f"v{i}"
        condiciones.append(f"{filtro['columna']} {filtro['operador']} :{nombre}")
        valores[nombre] = filtro["valor"]
    if not condiciones:
        return "", {}
    return "WHERE " + " AND ".join(condiciones), valores

def normalizar_calculo(calculo):
    """Convierte AVG(columna) en AVG(CAST(columna AS float)) para no perder decimales."""
    return re.sub(r"AVG\((\w+)\)", r"AVG(CAST(\1 AS float))", calculo, flags=re.IGNORECASE)

def obtener_columna_fecha(tabla):
    """Devuelve la columna de fecha que el catálogo indica para la tabla."""
    catalogo = leer_catalogo()
    for t in catalogo["tablas"]:
        if t["nombre"] == tabla:
            return t.get("columna_fecha")
    return None

def construir_sql(spec):
    """Arma la consulta completa a partir de la especificación."""
    columnas_grupo = []      # lo que va en el SELECT y en el GROUP BY
    for grupo in spec["agrupar_por"]:
        if grupo == "mes":
            fecha = obtener_columna_fecha(spec["tabla"])
            if fecha is None:
                raise ValueError(f"La tabla {spec['tabla']} no tiene columna_fecha en el catálogo")
            columnas_grupo += [f"YEAR({fecha}) AS anio", f"MONTH({fecha}) AS mes"]
        else:
            columnas_grupo.append(grupo)
    alias = spec["metrica"].replace(" ", "_").replace("%", "pct")
    select = ", ".join(columnas_grupo + [f"{normalizar_calculo(spec['calculo'])} AS {alias}"])
    where, valores = construir_where(spec["filtros"])

    sql = f"SELECT {select} FROM {spec['tabla']} {where}"

    if columnas_grupo:
        expresiones = [c.split(" AS ")[0] for c in columnas_grupo]   # sin el alias
        sql += " GROUP BY " + ", ".join(expresiones)
        sql += " ORDER BY " + ", ".join(expresiones)

    return sql, valores

DIALECTO = os.getenv("SQL_DIALECTO", "SQL Server (T-SQL)")

REGLAS = f"""Eres el agente que traduce una especificación a una consulta SQL.
Dialecto: {DIALECTO}.

Reglas:
1. Usa solo la tabla, columnas, filtros y agrupaciones de la especificación.
2. Escribe una sola consulta SELECT. Nunca INSERT, UPDATE, DELETE, DROP ni ALTER.
3. Al promediar una columna entera (por ejemplo, a_tiempo), conviértela antes: AVG(CAST(columna AS float)).
4. Si agrupar_por incluye "mes", agrupa por YEAR(fecha) y MONTH(fecha), y muéstralos como columnas anio y mes.
5. Pon un alias claro a cada columna calculada.
6. Responde solo con un JSON de la forma {{"sql": "..."}}.
7. Copia cada filtro tal como viene en la especificación: misma columna, mismo operador y mismo valor. No envuelvas columnas en funciones como YEAR() en el WHERE.
"""


def generar_sql(spec):
    """Convierte una especificación confirmada en una consulta SQL (texto)."""
    instrucciones = REGLAS + "\nCatálogo de datos:\n" + cargar_catalogo()

    return preguntar_json(instrucciones, json.dumps(spec, ensure_ascii=False))["sql"]


if __name__ == "__main__":
    with open("contexto/ejemplo_spec.json", encoding="utf-8") as archivo:
        spec = json.load(archivo)
    sql, valores = construir_sql(spec)
    print(sql)
    print(valores)