# Agente de análisis de datos

Sistema de agentes en Python que responde preguntas de negocio sobre una base de datos: interpreta la pregunta, la convierte en una consulta SQL segura, revisa el resultado y lo presenta con un resumen, una gráfica y un CSV.

Está diseñado para **no depender de un proveedor de IA ni de una base de datos específicos**: el proveedor, el modelo y la conexión se configuran en un archivo `.env`, y el conocimiento del negocio vive en un catálogo JSON. El código no cambia entre organizaciones.

> Proyecto personal. Se probó con **dos bases distintas sin cambiar el código**: la del proyecto [Olist: de SQL a Power BI](https://github.com/Stryk3er/Olist-ecommerce-analysis), un e-commerce brasileño con datos públicos de Kaggle, y AdventureWorks2022, la base de ejemplo de Microsoft de una empresa de bicicletas.

## Ejemplo

```
¿Qué quieres saber? ¿Cuánto vendimos por mes en 2017?

--- Especificación propuesta ---
  metrica: venta total
  tabla: model.fact_ventas
  calculo: SUM(precio)
  agrupar_por: [mes]
  filtros: fecha >= 2017-01-01, fecha < 2018-01-01
  supuestos: se incluyen todas las ventas, sin excluir ningún estado de pedido

¿Confirmas esta especificación? (s/n) s

SQL generado:
SELECT YEAR(fecha) AS anio, MONTH(fecha) AS mes, SUM(precio) AS venta_total
FROM model.fact_ventas WHERE fecha >= :v0 AND fecha < :v1
GROUP BY YEAR(fecha), MONTH(fecha) ORDER BY YEAR(fecha), MONTH(fecha)

✓ El resultado pasó todas las revisiones.

Resumen: venta total en 12 periodos o grupos. Máximo: 1,010,271.37 (2017-11). Mínimo: 120,312.87 (2017-1).
```

![Ventas por mes en 2017](docs/img/grafica_ventas_2017.png)

## Cómo funciona

```
Pregunta
  │
  ▼
1. Intérprete (IA) ──► especificación en JSON: métrica, tabla, cálculo, agrupación, filtros y supuestos
  │
  ▼
Validador (código) ──► si hay errores, se los devuelve a la IA para que corrija
  │
  ▼
Confirmación humana ──► el usuario aprueba o escribe qué corregir
  │
  ▼
2. Generador SQL (código) ──► arma la consulta desde la especificación, con parámetros
  │
  ▼
Ejecutor (código) ──► solo permite SELECT
  │
  ▼
3. Revisor (código) ──► advierte de resultados sospechosos
  │
  ▼
4. Presentador (código) ──► resumen, gráfica Plotly y CSV para Power BI
```

La IA solo interviene en el primer paso. Todo lo que puede calcularse o revisarse con reglas se hace en código.

## Decisiones de diseño

- **Independiente del proveedor.** El agente habla con el modelo por HTTP estándar (`httpx`), usando la API compatible con OpenAI que ofrecen Ollama, OpenAI, Azure OpenAI, vLLM y otros. No usa el SDK de ningún proveedor: toda la conexión vive en `agente/llm.py`. Cambiar de modelo es cambiar el `.env`. Con Ollama, el sistema corre **en local, sin enviar datos a la nube**.
- **Sin dependencias compiladas para hablar con el modelo.** La primera versión usaba LiteLLM y después la librería `openai`; en Windows, el Control de aplicaciones bloqueó las DLL compiladas de ambas (`_rust` y `jiter`). Con `httpx`, escrito solo en Python, el agente corre también en equipos con políticas de seguridad estrictas, sin tener que relajarlas.
- **Nada del negocio escrito en el código.** Al preparar la prueba con otra base apareció una suposición escondida: el generador usaba la columna `fecha` de Olist para agrupar por mes. Ahora cada tabla indica su `columna_fecha` en el catálogo.
- **La IA no escribe el SQL.** Al principio el modelo generaba la consulta, pero cambiaba los filtros por su cuenta (por ejemplo, `YEAR(fecha) = 2018` en lugar del rango confirmado) e ignoraba reglas. Ahora el código arma el SQL a partir de la especificación: lo que el usuario confirma es exactamente lo que se ejecuta.
- **Lo importante se revisa en código, no se pide en el prompt.** Con un modelo de 7B, agregar reglas al texto tenía un límite. El validador rechaza filtros sobre la columna que se mide, agrupaciones que la pregunta no pidió, tablas o columnas inexistentes y operadores no permitidos.
- **El contexto importa más que el código.** La mayoría de las mejoras vinieron del catálogo: al definir las métricas de negocio (por ejemplo, que la venta total no incluye flete), el modelo dejó de inventar definiciones.
- **Seguridad.** Consultas parametrizadas para evitar inyección de SQL y un ejecutor que se niega a correr cualquier cosa que no sea `SELECT`.
- **Supuestos explícitos.** Cada especificación incluye lo que la IA tuvo que interpretar, para que el usuario lo vea antes de confiar en el número.

## Evaluación

`agente/evaluar.py` corre un conjunto de preguntas con resultado conocido, comprobado en SQL Server y contra los CSV originales, sin confirmación humana.

| Pregunta | Tipo | Resultado esperado |
|---|---|---|
| ¿Qué porcentaje de pedidos llegó a tiempo en 2017? | Porcentaje | 0.9337 |
| ¿Cuántos clientes distintos compraron en 2018? | Conteo de distintos | 52,473 |
| ¿Cuánto vendimos en 2017? | Suma | 6,155,806.98 |
| ¿Cuánto vendimos por mes en 2017? | Suma con desglose | 12 filas, total 6,155,806.98 |

**Resultado actual: 4 de 4.** La línea base fue 1 de 2: el modelo agrupaba por mes sin que se le pidiera y filtraba por la columna que medía, lo que daba 100% falso. Las validaciones en código y el reintento automático lo corrigieron.

La evaluación también encontró un error real: en SQL Server, `AVG` sobre una columna entera devuelve un entero, así que el porcentaje salía 0. El generador convierte esos promedios a `float`.

### Prueba con una segunda base: AdventureWorks

Para comprobar que el agente no depende de Olist, se usó con AdventureWorks2022: otro negocio, nombres de columnas en inglés y con mayúsculas, montos en tipo `MONEY` y un porcentaje sobre una columna `BIT`.

| Pregunta | Tipo | Resultado esperado |
|---|---|---|
| ¿Cuánto vendimos en 2013? | Suma | 43,622,479.05 |
| ¿Cuántos clientes distintos compraron en 2013? | Conteo de distintos | 11,095 |
| ¿Qué porcentaje de pedidos fue en línea en 2013? | Porcentaje sobre `BIT` | 0.8873 |
| ¿Cuánto vendimos por mes en 2013? | Suma con desglose | 12 filas, total 43,622,479.05 |

**Resultado: 4 de 4 al primer intento**, cambiando solo el `.env` y la carpeta de contexto. El catálogo partió de un borrador generado por `agente/generar_catalogo.py`.

Preparar la prueba sirvió más que el resultado. Antes de correrla aparecieron suposiciones escondidas que se corrigieron:

- El generador tenía escrita la columna `fecha` de Olist; ahora la lee del catálogo (`columna_fecha`).
- Las rutas del contexto estaban fijas; ahora cada base tiene su carpeta.
- El script sugirió `ModifiedDate` como fecha de `SalesOrderDetail`, una columna de auditoría y no de compra. Por eso el borrador se revisa a mano: una regla automática no sabe qué significa cada columna.
- En Olist, `customer_id` cambia en cada pedido; en AdventureWorks, `CustomerID` sí identifica a la persona. El catálogo de cada base lo dice, y el modelo contó bien en las dos.

## Estructura

```
├── agente/
│   ├── main.py            Flujo completo con confirmación humana
│   ├── interprete.py      Agente 1: pregunta → especificación
│   ├── validador.py       Revisa la especificación contra el catálogo
│   ├── generador_sql.py   Agente 2: especificación → SQL con parámetros
│   ├── ejecutor.py        Ejecuta solo consultas SELECT
│   ├── revisor.py         Agente 3: revisa el resultado
│   ├── presentador.py     Agente 4: resumen, gráfica y CSV
│   ├── catalogo.py        Lee el catálogo
│   ├── llm.py             Única conexión con el modelo (HTTP)
│   ├── evaluar.py         Corre el conjunto de evaluación
│   └── generar_catalogo.py  Genera el borrador del catálogo leyendo la base
├── contexto/
│   ├── olist/             Una carpeta por base de datos
│   │   ├── catalogo.json      Tablas, columnas y métricas del negocio
│   │   ├── ejemplo_spec.json  Ejemplo de especificación correcta
│   │   └── evaluacion.json    Preguntas con SQL y resultado esperados
│   └── adventureworks/    Segunda base de prueba, misma estructura
└── .env.ejemplo           Plantilla de configuración
```

## Cómo usarlo

1. Crea el entorno e instala las dependencias:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Copia `.env.ejemplo` como `.env` y ajusta la conexión y el modelo. Con un modelo local en CPU, la primera respuesta puede tardar minutos; el tiempo de espera se ajusta con `LLM_TIMEOUT`.
3. Si usas un modelo local, instala [Ollama](https://ollama.com) y descarga el modelo: `ollama pull qwen2.5:7b`.
4. Ejecuta desde la raíz del proyecto:

   ```bash
   python agente/main.py       # hacer preguntas
   python agente/evaluar.py    # medir el agente
   ```

## Usarlo con otra base de datos

El código no cambia. Cada base tiene su propia carpeta dentro de `contexto/`, y el `.env` indica cuál usar. Hay que:

1. Crear una carpeta, por ejemplo `contexto/mi_base/`, y apuntar a ella con `CONTEXTO` en el `.env`.
2. Cambiar `DB_URL` en el `.env`.
3. Generar un borrador del catálogo con las tablas que interesan:

   ```bash
   python agente/generar_catalogo.py Esquema.Tabla Esquema.Tabla
   ```

   Crea `catalogo_borrador.json` con columnas y tipos, y sugiere la `columna_fecha`.
4. Completar el borrador como `catalogo.json` con las tablas, columnas y métricas de ese negocio. Las descripciones deben decir qué valores tiene cada columna y cuándo **no** usarla; los nombres deben ser idénticos a los de la base. Cada tabla con fecha indica cuál es en `columna_fecha`, para poder agrupar por mes.
5. Escribir `ejemplo_spec.json` y algunas preguntas de evaluación con resultado comprobado en `evaluacion.json`.

## Limitaciones y siguientes pasos

- La especificación cubre una métrica por pregunta sobre una sola tabla; preguntas que requieran unir tablas aún no se pueden expresar.
- La detección de "pregunta con desglose" es una regla de palabras clave y puede fallar con redacciones poco comunes.
- El conjunto de evaluación es pequeño; el siguiente paso es ampliarlo.
- La fecha de compra está en una tabla y el detalle por producto en otra: sin uniones, no se pueden pedir ventas por producto en un año.

## Herramientas

Python, SQLAlchemy + pyodbc, pandas, httpx (API compatible con OpenAI), Ollama con `qwen2.5:7b`, Plotly y SQL Server.

---

Julian Eduardo Martínez Navarro · [GitHub](https://github.com/Stryk3er) · [Blog](https://itadminmx.hashnode.dev)
