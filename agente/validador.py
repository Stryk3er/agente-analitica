from catalogo import leer_catalogo

CAMPOS = ["pregunta", "metrica", "tabla", "calculo", "agrupar_por", "filtros", "supuestos"]
OPERADORES = ["=", "!=", ">", ">=", "<", "<="]


def validar_spec(spec):
    """Revisa una especificación. Devuelve una lista de errores; vacía si está bien."""
    catalogo = leer_catalogo()
    errores = []

    # 1. Que estén todos los campos
    for campo in CAMPOS:
        if campo not in spec:
            errores.append(f"Falta el campo '{campo}'")
    if errores:
        return errores          # sin campos completos no tiene caso seguir

    # 2. Que la tabla exista en el catálogo
    tablas = {t["nombre"]: t for t in catalogo["tablas"]}
    if spec["tabla"] not in tablas:
        errores.append(f"La tabla '{spec['tabla']}' no existe en el catálogo")
        return errores

    columnas = tablas[spec["tabla"]]["columnas"]

    # 3. Que agrupar_por solo tenga columnas de esa tabla o "mes"
    for grupo in spec["agrupar_por"]:
        if grupo != "mes" and grupo not in columnas:
            errores.append(f"No se puede agrupar por '{grupo}'")

    # 4. Que cada filtro use una columna real y un operador permitido
    for filtro in spec["filtros"]:
        if filtro.get("columna") not in columnas:
            errores.append(f"El filtro usa la columna '{filtro.get('columna')}', que no existe en {spec['tabla']}")
        if filtro.get("operador") not in OPERADORES:
            errores.append(f"Operador no permitido: '{filtro.get('operador')}'")

        # 5. No filtrar por la misma columna que se mide
    for filtro in spec["filtros"]:
        if filtro.get("columna") and filtro["columna"] in spec["calculo"]:
            errores.append(
                f"No filtres por '{filtro['columna']}': es la columna que se está midiendo y alteraría el resultado"
            )

    # 6. No agrupar si la pregunta no pide un desglose
    pregunta = spec["pregunta"].lower()
    pide_desglose = any(palabra in pregunta for palabra in [" por ", "mensual", "cada "])
    if spec["agrupar_por"] and not pide_desglose:
        errores.append("La pregunta pide un solo valor: 'agrupar_por' debe ser []")

    return errores


if __name__ == "__main__":
    buena = {
        "pregunta": "prueba", "metrica": "venta total", "tabla": "model.fact_ventas",
        "calculo": "SUM(precio)", "agrupar_por": ["mes"],
        "filtros": [{"columna": "fecha", "operador": ">=", "valor": "2017-01-01"}],
        "supuestos": [],
    }
    mala = dict(buena, tabla="model.ventas", agrupar_por=["YEAR(fecha) = 2017"])

    print("Buena:", validar_spec(buena))
    print("Mala:", validar_spec(mala))