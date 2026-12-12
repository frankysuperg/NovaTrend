# Presentación de reabastecimiento: Qué hacer / Qué pedir y cuándo

## Archivos y alcance

Modificados en esta tarea:
- `glazedco/replenishment/recommend.py`: `recommend_replenishment` solo adjunta valores ya calculados y un motivo estructurado; `OUTPUT_COLUMNS` conserva todos los campos anteriores y añade los de presentación. No cambió ninguna fórmula, condición, cantidad, fecha, prioridad ni presupuesto.
- `glazedco/api/models.py`: campos opcionales nuevos únicamente en `Replenishment`.
- `glazedco/api/app.py`: únicamente el endpoint de reabastecimiento añade nombres después de calcular.
- `glazedco/api/static/index.html`: `loadOrders`, `orderDetail`, el contenido de reabastecimiento de `loadRisk`/`alertDetail` y una rama optativa en `openDetail`. Nuevas funciones `orderMessage`, `orderedReplenishment` y `renderReplenishment`. No cambia el comportamiento del panel compartido para otras secciones.
- `glazedco/api/static/frontend.test.cjs`: casos de esta sección y ajuste del caso anterior que esperaba el texto técnico visible.

Creados:
- `glazedco/api/replenishment_view.py`: uniones vectorizadas de nombres y cierre al corte, después del cálculo. No recorre filas con funciones Python.
- `tests/test_replenishment_presentation.py`: siete casos de preservación de cantidades, fechas, campos originales, nombres y motivos.
- `glazedco/api/static/REABASTECIMIENTO.md`: este informe.

No se tocaron social, Gemini, asistente SQL, estrategias, carga de CSV, precalentamiento ni base de datos. La auditoría SHA-256 respecto al inicio confirmó que ningún archivo existente ajeno a esta lista cambió. El repositorio ya tenía modificaciones anteriores, que se conservaron. No hubo cambios fuera de alcance que revertir.

## Resultado visible

Productos con pedido primero, ordenados por fecha, con resumen de productos y unidades. Los productos sin pedido quedan al final, dentro de «No necesitan pedido (N productos)», cerrado por defecto. El código es secundario; nombres reales provienen de products/stores. Si falta un nombre, se conserva «Producto sin nombre» sin inventarlo.

Se muestra «Pedir N unidades antes del [fecha]» y la fecha de corte del plan. No se comparan fechas de pedido con el reloj del navegador, ni se añade una marca de vencimiento o urgencia. El original técnico permanece íntegro, escapado y cerrado en «Ver detalle técnico». Los textos principales se generan desde campos estructurados; no se analizan ni reemplazan cadenas técnicas.

## Tres ejemplos reales, antes → después

Ejemplos leídos de los Parquet locales para Arrivals Hall – Shop-in-Shop 2. Los textos nuevos se generaron ejecutando la función real `orderMessage` del frontend.

| Producto | Texto anterior | Texto nuevo |
|---|---|---|
| Spicy Omlet Flatbread | Pedir 30 (ROP=36.5, SS=0.0, LT=2d); desviacion por defecto (sin residuos de categoría); cobertura limitada por vida útil=3d | Pedir 30 unidades antes del 1 oct 2026. El inventario y los pedidos pendientes están en el punto de pedido (36.54 unidades) o por debajo. El proveedor tarda 2 días en entregar. El producto dura solo 3 días, por eso no conviene pedir más. La recomendación usa datos de referencia porque el historial disponible es insuficiente. |
| 2 Donut Holes | Sin pedido: sin demanda esperada (SS=0, cobertura infinita); desviacion relativa de categoría=Bakery (coef=0.164749); cobertura limitada por vida útil=1d | No hace falta pedir. No se espera que se venda en este periodo. El producto dura solo 1 días, por eso no conviene pedir más. La recomendación usa datos de referencia porque el historial disponible es insuficiente. |
| Americana Tumbler 24Oz | Exceso de cobertura (18.2 sem > 6); no pedir | No hace falta pedir. Hay inventario y pedidos pendientes para unas 18 semanas. |

## Motivos y notas revisados

| Motivo del cálculo / contexto | Presentación |
|---|---|
| Pedido normal | Pedir N unidades antes del [fecha]. Plazo del proveedor si está disponible; punto de pedido solo si la comparación con inventario y pendientes lo confirma. |
| Exceso | No hace falta pedir. Hay inventario y pedidos pendientes para unas N semanas. La cobertura existente incluye ambos. |
| Sin demanda esperada | No hace falta pedir. No se espera que se venda en este periodo. No afirma que no hubo ventas históricas. |
| Inventario proyectado cubre la política | No hace falta pedir por ahora. |
| Cubierto con unidades en camino | No hace falta pedir por ahora. El inventario y los pedidos en camino cubren lo previsto en el plan. |
| Presupuesto insuficiente | El presupuesto disponible no alcanza para este pedido. Revisa el presupuesto antes de comprar. |
| Riesgo no evaluable | No se puede confirmar cuánto pedir: faltan datos válidos de inventario o del plazo de entrega. |
| Vida útil que limita la cobertura | El producto dura solo N días, por eso no conviene pedir más. |
| Vida útil conocida sin limitar cobertura | El producto dura N días. |
| Perecedero sin vida útil válida | No inventa una duración; la nota original queda en Ver detalle técnico. |
| Sin costo o margen confiable | Revisa el costo y el margen antes de comprar; no hay datos confiables para priorizar este pedido. |
| Historial insuficiente / respaldo por categoría o por defecto | La recomendación usa datos de referencia porque el historial disponible es insuficiente. Desviación, categoría y coeficiente quedan solo en el detalle técnico. |
| Cierre al corte, cierre permanente o apertura posterior al corte | Hay un cierre registrado en la fecha de referencia; confirma la reapertura antes de comprar. Es metadato de presentación, no modifica el pedido. |
| Lote mínimo, plazo por defecto/estándar, cumplimiento por defecto | El resultado y plazo ya calculados se conservan. Los detalles de estimación y valores por defecto permanecen ocultos. |
| Inventario ausente, negativo o no finito; tránsito ausente, negativo o no finito; plazo inválido | Si el cálculo no puede evaluar el riesgo, se usa la frase de datos faltantes. Cada diagnóstico original queda en detalle técnico. |
| Motivo nuevo/desconocido | Pedir N unidades si la cantidad es positiva; en otro caso, No hace falta pedir por ahora. El motivo original siempre se conserva oculto. |
| Sucursal sin productos para pedir | No hay productos para pedir en esta sucursal |

## Comparación antes/después

Se guardó el código del cálculo anterior antes de editar. Se ejecutó esa versión y la nueva sobre los mismos archivos locales, misma configuración y mismo historial. Se compararon **todos los campos originales**, no solo cantidad y fecha, mediante `pandas.testing.assert_frame_equal`. También se comprobó que añadir los nombres no cambiara esas columnas.

| Sucursal | Filas de recomendación | Resultado |
|---|---:|---|
| Arrivals Hall – Shop-in-Shop 2 (S002) | 34 | Idénticos todos los campos anteriores, incluidas cantidades y fechas |
| Gate Area West – Shop-in-Shop 1 (S030) | 39 | Idénticos todos los campos anteriores, incluidas cantidades y fechas |
| Gate Area East – Full Counter 2 (S029) | 45 | Idénticos todos los campos anteriores, incluidas cantidades y fechas |

Gate Area West – Shop-in-Shop 1 fue seleccionada por ser la sucursal con menores unidades vendidas acumuladas en los archivos locales. **Sucursales con diferencias: ninguna.** Las pruebas unitarias también cubren tres sucursales ficticias, incluida una con pronóstico bajo.

## Pruebas

- `uv run --no-sync pytest -q`: **481 aprobadas, 9 fallidas**, un aviso preexistente Starlette/httpx. Las siete pruebas nuevas aprobaron. Los nueve fallos son los mismos de la ejecución anterior: ocho en asistente/tendencias (`tests/test_api.py`) y uno en `tests/test_dashboard_html.py` que sigue esperando Glazed Co. tras el cambio previo a NovaTrend. No se alteraron esas áreas ni sus pruebas.
- `node --test glazedco/api/static/frontend.test.cjs`: **10 aprobadas y 1 omitida** sin navegador; **11 aprobadas** con la configuración de Playwright siguiente. Se revisaron 1440, 390 y 320 píxeles, textos largos, detalles cerrados y la sección Qué hacer del panel lateral. No hubo desbordamiento horizontal ni errores JavaScript.

```powershell
$env:PLAYWRIGHT_MODULE='C:\Users\npg13\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\playwright'; $env:FRONTEND_SCREENSHOTS='C:\Users\npg13\.codex\visualizations\2026\10\10\01a127f6-6be0-72f3-8739-55ae5a771912'; node --test glazedco/api/static/frontend.test.cjs
```

- `git diff --check -- glazedco/api/app.py glazedco/api/models.py glazedco/api/static/index.html glazedco/replenishment/recommend.py`: sin errores de espacios.
- No se iniciaron servidores. Las pruebas de navegador usan respuestas interceptadas; la comparación real usa solo Parquet/CSV locales, sin renovar caché ni consultar PostgreSQL.

## Salida de git diff --stat

La salida incluye modificaciones previas del usuario y tareas anteriores; Git no separa cambios por turno y no incluye archivos nuevos sin seguimiento. El alcance real de este turno se verificó además con hashes guardados antes de editar y se lista arriba.

```text
 docs/sql_assistant.md               | 113 +++++++++++-----
 glazedco/api/app.py                 |  10 +-
 glazedco/api/assistant.py           |  27 +++-
 glazedco/api/models.py              |  17 ++-
 glazedco/api/static/index.html      | 263 +++++++++++++++++++++++++++++-------
 glazedco/gemini/client.py           |   7 +-
 glazedco/gemini/prompts/sql.txt     |   4 +-
 glazedco/replenishment/recommend.py |  20 +++
 glazedco/sql_assistant/__main__.py  |   2 +
 glazedco/sql_assistant/assistant.py |  77 ++++++-----
 glazedco/sql_assistant/service.py   |  62 ++++++---
 tests/test_gemini.py                |  14 +-
 tests/test_sql_assistant.py         | 139 ++++++++++++++-----
 13 files changed, 579 insertions(+), 176 deletions(-)
```
