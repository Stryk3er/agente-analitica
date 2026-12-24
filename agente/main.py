import json
from generador_sql import construir_sql
from ejecutor import ejecutar
from revisor import revisar_resultado
from presentador import presentar

from interprete import interpretar
from validador import validar_spec

MAX_INTENTOS = 3


def mostrar(spec):
    print("\n--- Especificación propuesta ---")
    print(json.dumps(spec, indent=2, ensure_ascii=False))
    print("\nSupuestos:")
    for supuesto in spec.get("supuestos", []):
        print(f"  * {supuesto}")


def obtener_spec(texto):
    """Interpreta y valida; si hay errores, pide una corrección."""
    spec = interpretar(texto)
    errores = validar_spec(spec)
    if errores:
        print("La especificación tenía errores; pidiendo corrección...")
        spec = interpretar(texto + "\n\nTu especificación anterior tenía estos errores:\n- " + "\n- ".join(errores))
        errores = validar_spec(spec)
    return spec, errores


def main():
    pregunta = input("¿Qué quieres saber? ")
    texto = pregunta
    intentos = 0

    while intentos < MAX_INTENTOS:
        intentos += 1
        spec, errores = obtener_spec(texto)

        if errores:
            print("No se pudo obtener una especificación válida:")
            for error in errores:
                print(f"  - {error}")
            return

        mostrar(spec)
        respuesta = input("\n¿Confirmas esta especificación? (s/n) ")
        if respuesta.strip().lower() == "s":
            sql, valores = construir_sql(spec)
            print("\nSQL generado:")
            print(sql)
            print("Valores:", valores)
            resultado = ejecutar(sql, valores)
            print("\nResultado:")
            print(resultado)

            advertencias = revisar_resultado(spec, resultado)
            if advertencias:
                print("\n⚠ Advertencias sobre el resultado:")
                for advertencia in advertencias:
                    print(f"  - {advertencia}")
            else:
                print("\n✓ El resultado pasó todas las revisiones.")
            presentar(spec, resultado)
            return

        comentario = input("¿Qué hay que corregir? ")
        texto = (
            pregunta
            + "\n\nEspecificación anterior:\n" + json.dumps(spec, ensure_ascii=False)
            + "\n\nCorrección del usuario: " + comentario
        )

    print(f"Se alcanzó el máximo de {MAX_INTENTOS} intentos. Reformula la pregunta.")


if __name__ == "__main__":
    main()