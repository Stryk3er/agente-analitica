import json


def leer_catalogo(ruta="contexto/catalogo.json"):
    """Lee el catálogo y lo devuelve como datos de Python."""
    with open(ruta, encoding="utf-8") as archivo:
        return json.load(archivo)


def cargar_catalogo(ruta="contexto/catalogo.json"):
    """Convierte el catálogo en texto para el modelo."""
    catalogo = leer_catalogo(ruta)            

    lineas = []                                     # aquí juntamos el texto
    for tabla in catalogo["tablas"]:                # recorre cada tabla
        lineas.append(f"Tabla {tabla['nombre']}: {tabla['descripcion']}")
        for columna, descripcion in tabla["columnas"].items():   # recorre cada columna
            lineas.append(f"  - {columna}: {descripcion}")
        lineas.append("")                           # línea en blanco entre tablas

    for metrica, descripcion in catalogo["metricas"].items():
        lineas.append(f"Métrica {metrica}: {descripcion}")

    return "\n".join(lineas)                        # une todo en un solo texto


if __name__ == "__main__":
    print(cargar_catalogo())