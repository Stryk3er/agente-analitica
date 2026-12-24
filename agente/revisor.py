def revisar_resultado(spec, resultado):
    """Revisa el resultado de la consulta. Devuelve una lista de advertencias."""
    advertencias = []

    if resultado.empty:
        return ["La consulta no devolvió filas: revisa los filtros o el periodo."]

    valores = resultado.iloc[:, -1]          # la columna de la métrica
    metrica = spec["metrica"].lower()

    # 1. Valores vacíos en la métrica
    nulos = valores.isna().sum()
    if nulos > 0:
        advertencias.append(f"{nulos} fila(s) tienen la métrica vacía (NULL).")

    # 2. Porcentajes fuera de rango
    if metrica.startswith("%") or "porcentaje" in metrica:
        if (valores < 0).any() or (valores > 1).any():
            advertencias.append("Hay porcentajes fuera del rango 0 a 1.")
        if (valores == 0).all() or (valores == 1).all():
            advertencias.append("Todos los porcentajes son 0% o 100%: probablemente hay un filtro que altera el cálculo.")

    # 3. Montos o conteos negativos
    if not metrica.startswith("%") and (valores < 0).any():
        advertencias.append("Hay valores negativos en una métrica que no debería tenerlos.")

    # 4. Todas las filas con el mismo valor en un desglose
    if len(valores) > 1 and valores.nunique() == 1:
        advertencias.append("Todas las filas tienen el mismo valor: revisa si la agrupación tiene sentido.")

    return advertencias

if __name__ == "__main__":
    import pandas as pd

    spec = {"metrica": "% a tiempo"}

    bueno = pd.DataFrame({"pct_a_tiempo": [0.9337]})
    malo = pd.DataFrame({"mes": range(1, 13), "pct_a_tiempo": [1.0] * 12})
    vacio = pd.DataFrame({"pct_a_tiempo": []})

    print("Bueno:", revisar_resultado(spec, bueno))
    print("Malo:", revisar_resultado(spec, malo))
    print("Vacío:", revisar_resultado(spec, vacio))