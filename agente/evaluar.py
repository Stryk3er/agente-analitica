import json

from main import obtener_spec
from generador_sql import construir_sql
from ejecutor import ejecutar
from catalogo import ruta_contexto

TOLERANCIA = 0.001   # diferencia máxima aceptada entre resultado y esperado


def evaluar():
    ruta = ruta_contexto("evaluacion.json")
    with open(ruta, encoding="utf-8") as archivo:
        preguntas = json.load(archivo)["preguntas"]

    aciertos = 0
    for caso in preguntas:
        print(f"\nPregunta: {caso['pregunta']}")
        try:
            spec, errores = obtener_spec(caso["pregunta"])
            if errores:
                print(f"  FALLÓ: especificación inválida: {errores}")
                continue

            sql, valores = construir_sql(spec)
            resultado = ejecutar(sql, valores)
            filas_esperadas = caso.get("filas_esperadas", 1)
            obtenido = float(resultado.iloc[:, -1].sum())   # suma de la última columna
            esperado = float(caso["resultado_esperado"])

            if len(resultado) == filas_esperadas and abs(obtenido - esperado) <= TOLERANCIA * max(1, abs(esperado)):
                aciertos += 1
                print(f"  OK: {obtenido}")
            else:
                print(f"  FALLÓ: obtuvo {obtenido} en {len(resultado)} fila(s), esperaba {esperado}")
                print(f"  SQL: {sql}")
        except Exception as error:
            print(f"  FALLÓ con error: {error}")

    print(f"\nResultado: {aciertos} de {len(preguntas)} preguntas correctas")


if __name__ == "__main__":
    evaluar()