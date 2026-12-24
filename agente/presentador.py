import os
import webbrowser
from datetime import datetime

import plotly.express as px

CARPETA = "resultados"


def formatear(valor, metrica):
    """Da formato a un número según el tipo de métrica."""
    if metrica.startswith("%"):
        return f"{valor:.1%}"
    return f"{valor:,.2f}"


def resumir(spec, resultado):
    """Arma una frase de resumen a partir de los datos."""
    metrica = spec["metrica"]
    valores = resultado.iloc[:, -1]

    if len(resultado) == 1:
        return f"{metrica}: {formatear(valores.iloc[0], metrica)}"

    fila_max = resultado.loc[valores.idxmax()]
    fila_min = resultado.loc[valores.idxmin()]

    def etiqueta(fila):
        partes = []
        for columna in resultado.columns[:-1]:
            valor = fila[columna]
            if isinstance(valor, float) and valor.is_integer():
                valor = int(valor)
            partes.append(str(valor))
        return "-".join(partes)

    return (
        f"{metrica} en {len(resultado)} periodos o grupos. "
        f"Máximo: {formatear(valores.max(), metrica)} ({etiqueta(fila_max)}). "
        f"Mínimo: {formatear(valores.min(), metrica)} ({etiqueta(fila_min)})."
    )


def presentar(spec, resultado):
    """Muestra el resumen, guarda el CSV y abre la gráfica si aplica."""
    os.makedirs(CARPETA, exist_ok=True)
    marca = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = os.path.join(CARPETA, f"resultado_{marca}")

    print("\nResumen:", resumir(spec, resultado))

    resultado.to_csv(base + ".csv", index=False, encoding="utf-8-sig")
    print(f"Datos guardados en {base}.csv")

    if len(resultado) > 1:
        datos = resultado.copy()
        y = datos.columns[-1]
        if "anio" in datos.columns and "mes" in datos.columns:
            datos["periodo"] = datos["anio"].astype(str) + "-" + datos["mes"].astype(str).str.zfill(2)
            figura = px.line(datos, x="periodo", y=y, markers=True, title=spec["pregunta"])
        else:
            figura = px.bar(datos, x=datos.columns[0], y=y, title=spec["pregunta"])
        figura.write_html(base + ".html")
        webbrowser.open(os.path.abspath(base + ".html"))
        print(f"Gráfica guardada en {base}.html")