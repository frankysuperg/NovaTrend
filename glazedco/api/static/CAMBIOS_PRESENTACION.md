# Cambios de presentación del dashboard

## Alcance

Solo se editaron o crearon archivos del frontend:
- `glazedco/api/static/index.html`: presentación, diccionarios de etiquetas `TEXT`, `FIELD_LABELS`, `VALUE_LABELS`, formato y caché de nombres en memoria. Los textos permanecen en este único archivo autocontenido: la aplicación solo sirve esta plantilla, sin ruta para recursos adicionales.
- `glazedco/api/static/frontend.test.cjs`: pruebas de presentación e interacción; no cambia pruebas del backend ni añade dependencias.
- `glazedco/api/static/CAMBIOS_PRESENTACION.md`: este informe.

Se conservaron endpoints, campos de respuesta, cálculos, ordenación de datos, colores y estructura general. Solo se ajustó el espacio y salto de línea necesarios para nombres, fechas y ejes. El selector inicia en Todas las sucursales. Los importes siguen en dólares estadounidenses conforme a `docs/dataset_context.md`. No se iniciaron servidores ni se consultó o modificó PostgreSQL. Las cifras de las capturas son fixtures ficticios de prueba, nunca resultados del negocio.

## Tabla de textos y formatos

Los cambios de fragmentos se aplican también dentro de frases y ayudas. Los textos no mencionados se conservan.

| Texto anterior | Texto nuevo |
|---|---|
| Dataset sintético del hackathon · datos al 2026-09-30 | Datos de ejemplo del hackathon · al 30 sep 2026 |
| Importes en USD · corte fijo | Importes en dólares estadounidenses · fecha de referencia fija |
| Riesgo de quiebre / Quiebre de stock | Falta de inventario |
| Próximas 4 semanas | Ventas esperadas: próximas 4 semanas |
| Impacto estimado primero · después, severidad | Ordenadas por impacto económico estimado y nivel de atención |
| Sin severidad | Sin nivel de atención |
| Caducidad: No disponible · no hay alertas de ese tipo en la API | Productos por caducar: no hay información disponible |
| Pronóstico semanal | Ventas por semana (unidades) |
| Reabastecimiento de hoy | Qué pedir y cuándo |
| Desempeño por sucursal | Margen bruto por sucursal |
| Margen bruto en USD · clic para seleccionar | Ventas menos costo de productos · dólares estadounidenses · clic para seleccionar |
| Tendencias | Tendencias del momento |
| Ideas basadas en evidencia · cada consulta consume cuota | Ideas de marketing sugeridas · cada consulta usa el servicio de tendencias |
| Ver tendencias | Consultar tendencias del momento |
| Consulta externa bajo demanda para el alcance activo. | Consulta ideas de marketing para las sucursales seleccionadas. |
| Las proyecciones representan ventas observadas, no demanda insatisfecha. | Las ventas esperadas estiman lo que se venderá; no incluyen compras que no se pudieron atender. |
| Activa JavaScript para consultar los datos de la API. | Activa JavaScript para consultar la información. |
| La API no devolvió una respuesta válida. | No se recibió una respuesta válida. |
| La API devolvió una página incompleta. | La lista recibida está incompleta. |
| Calculado · margen sobre ingresos con costo | Calculado · porcentaje de las ventas con costo conocido |
| Calculado (bajo el importe del margen) | Ventas menos costo de los productos |
| Cobertura de ingresos con costo | Ventas con costo conocido (%) |
| Ingresos netos totales | Ventas (después de descuentos) |
| Ingresos usados para margen | Ventas usadas para calcular el margen |
| COGS | Costo de los productos vendidos |
| Filas excluidas | Registros no incluidos |
| Filas con costo estimado | Registros con costo estimado |
| No disponible: la API no entrega una acción específica para este indicador. | No hay una acción sugerida para este indicador. |
| Alertas altas de quiebre | Alertas de falta de inventario con atención alta |
| Combinaciones SKU–sucursal | Productos por sucursal |
| Suma de impactos de quiebre disponibles | Suma de impactos disponibles por falta de inventario |
| No incluye capital inmovilizado. | No incluye dinero invertido en inventario sin vender. |
| Proyección semanal en unidades; escala desde cero | Ventas esperadas por semana (unidades); escala desde cero |
| Proyección / Pronóstico de ventas | Ventas esperadas |
| Proyección (cantidades y fechas de pedidos) | Pedido sugerido |
| Observado | Registrado |
| 4 anteriores: | 4 semanas anteriores: |
| Variación porcentual sin ayuda | Cambio respecto a las 4 semanas anteriores (%) (ayuda) |
| Consulta las recomendaciones de reabastecimiento. | Consulta qué pedir y cuándo. |
| Sobreinventario | Exceso de inventario |
| Anomalía · tipo técnico | Cambio inusual · tipo traducido |
| Anomalías | Cambios inusuales |
| Sin alertas ni anomalías devueltas para este alcance. | Sin alertas ni cambios inusuales para las sucursales seleccionadas. |
| Severidad | Nivel de atención |
| Métrica | Indicador |
| Valor observado | Valor registrado |
| Puntaje de anomalía | Medida del cambio inusual |
| La recomendación utiliza valores por defecto. | La recomendación usa valores de referencia cuando faltan datos. |
| No disponible: no hay una recomendación vinculada por SKU y sucursal. | No hay una recomendación para este producto y sucursal. |
| No disponible: la API no entrega impacto económico de la acción. | No hay una estimación del impacto económico de esta acción. |
| Banda de incertidumbre: No disponible. No se construye un intervalo global. | Rango posible de ventas: no disponible para el total. |
| Semana desde | Inicio de semana |
| Cobertura observada | Días con registros |
| Reabastecimiento · código | Qué pedir y cuándo · nombre (o Producto sin nombre) |
| Cantidad | Cantidad (unidades) |
| Punto de reorden | Inventario mínimo para volver a pedir (unidades) |
| Stock de seguridad | Inventario de reserva (unidades) |
| Fuente de desviación | Datos usados para estimar la variación de ventas |
| Valores por defecto | Usa valores de referencia |
| Hipótesis | Idea por comprobar |
| Evidencia verificada | Datos verificados |
| No hay historial para demostrar causalidad | No hay datos históricos que demuestren que la idea aumentará las ventas |
| No hay estrategias verificadas para este alcance. | No hay ideas con datos verificados para las sucursales seleccionadas. |
| Ninguno devuelto | Ninguna |
| Alcance: | Sucursales seleccionadas: |
| Para este alcance / consultar este alcance | Para las sucursales seleccionadas / consultar las sucursales seleccionadas |
| Calculado · margen bruto | Calculado · ventas menos costo de los productos |
| Unidades con pedido fechado hoy | Unidades que se recomienda pedir hoy |
| Fecha de corte (detalle) | Fecha de referencia |
| SKU / código como título de producto | Nombre del producto; si falta: Producto sin nombre, con Código: ID visible en pequeño |
| SKU (fila de detalle) | Producto y Código del producto (fila secundaria) |
| Sucursal con código como nombre principal | Nombre de sucursal; código secundario si falta el nombre o hay duplicados |
| Sucursal sin nombre resuelto | Sucursal sin nombre, con código secundario visible |
| Nombre · código (selector de sucursales) | Nombre; código entre paréntesis solo para nombres duplicados o faltantes |
| Anomalía sin producto (antes código nulo) | Todos los productos |
| Claves JSON o rutas de evidencia | Etiqueta del diccionario; Dato adicional si no está definida |
| Fechas AAAA-MM-DD o MM-DD | Fechas como 12 oct 2026 |
| Importes USD 1,234.50 | $1,234.50; moneda explicada como dólares estadounidenses |
| Valores monetarios de anomalías o evidencias sin formato | Importes con símbolo $, separador de miles y hasta dos decimales |
| Porcentajes de evidencias como números sin unidad | Porcentajes con % |
| Booleanos de evidencias true/false | Sí/No |
| Gráfica semanal sin nombres de ejes | Unidades vendidas; Inicio de semana (fecha) |
| Gráfica de cuatro semanas sin explicación de ejes | Unidades esperadas · inicio de semana (fecha) |
| Pronóstico semanal en unidades (título accesible de gráfica grande) | Ventas registradas y esperadas por semana (unidades) |
| Términos SKU / stock / stockout / footfall / API en mensajes | Producto / inventario / falta de inventario / visitas a la tienda / servicio de datos |
| Código de producto en recomendaciones escritas | Nombre (código: ID); el código permanece visible cuando se identifica el producto |

### Diccionario de campos y evidencias

Estas claves se conservan en los datos y solo se traducen al presentarlas. Las rutas JSON se resuelven por su campo final.

| Clave anterior | Etiqueta visible |
|---|---|
| `product_id` | Producto |
| `sku` | Producto |
| `product_name` | Producto |
| `store_id` | Sucursal |
| `store_name` | Sucursal |
| `total_net_sales` | Ventas (después de descuentos) |
| `net_sales` | Ventas (después de descuentos) |
| `ingresos_netos_total` | Ventas (después de descuentos) |
| `total_gross_sales` | Ventas (antes de descuentos) |
| `gross_sales` | Ventas (antes de descuentos) |
| `total_discount_amount` | Descuentos aplicados |
| `discount_amount` | Descuentos aplicados |
| `total_units_sold_sales` | Unidades vendidas |
| `units_sold` | Unidades vendidas |
| `ventas_unidades` | Unidades vendidas |
| `sales_days_count` | Días con ventas |
| `total_stockout_hours` | Horas sin producto disponible |
| `stockout_hours` | Horas sin producto disponible |
| `days_with_stockouts` | Días con faltante de producto |
| `total_footfall` | Visitas a la tienda |
| `footfall` | Visitas a la tienda |
| `total_transactions` | Número de compras |
| `transactions` | Número de compras |
| `total_staff_hours` | Horas de personal |
| `staff_hours` | Horas de personal |
| `total_open_hours` | Horas con la tienda abierta |
| `open_hours` | Horas con la tienda abierta |
| `margen_bruto_monto` | Margen bruto (dólares estadounidenses) |
| `monto` | Margen bruto (dólares estadounidenses) |
| `margen_bruto_porcentaje` | Margen bruto (%) |
| `cobertura_ingresos_pct` | Ventas con costo conocido (%) |
| `cobertura_costo_pct` | Ventas con costo conocido (%) |
| `ingresos_base_margen` | Ventas usadas para calcular el margen |
| `cogs` | Costo de los productos vendidos |
| `filas_totales` | Total de registros |
| `filas_validas` | Registros incluidos |
| `filas_excluidas` | Registros no incluidos |
| `filas_costo_estimado` | Registros con costo estimado |
| `hashtag` | Tema del momento |
| `categoria` | Categoría |
| `posicion_ranking` | Posición entre tendencias |
| `fecha_consulta` | Fecha de consulta |
| `fuente` | Fuente de información |
| `moneda` | Moneda |
| `desde` | Inicio del periodo |
| `hasta` | Fin del periodo |
| `fecha_corte_interno` | Fecha de referencia |
| `semana` | Inicio de semana |
| `existencias_observadas` | Inventario registrado (unidades) |
| `en_pedido_observado` | Pedidos pendientes (unidades) |
| `posicion_observada` | Inventario y pedidos pendientes (unidades) |
| `registros_observados` | Registros disponibles |
| `cobertura` | Datos disponibles |
| `riesgo_quiebre` | Falta de inventario |
| `riesgo_exceso` | Exceso de inventario |
| `cantidad` | Cantidad (unidades) |
| `fecha_pedido` | Fecha de pedido |
| `stock_seguridad` | Inventario de reserva (unidades) |
| `fuente_desviacion` | Datos usados para estimar la variación de ventas |
| `valores_por_defecto` | Usa valores de referencia |
| `unidades` | Unidades |
| `series_observadas` | Productos por sucursal con datos |
| `motivo` | Explicación |
| `entidad` | Tipo de información |
| `metrica` | Indicador |
| `unidad` | Unidad de medida |
| `valor_observado` | Valor registrado |
| `valor_esperado` | Valor esperado |
| `puntaje` | Medida del cambio inusual |
| `impacto_usd_estimado` | Impacto estimado (dólares estadounidenses) |
| `dias_en_riesgo` | Días en riesgo |
| `unidades_en_riesgo` | Unidades en riesgo |
| `unidades_exceso` | Unidades de más |
| `margen_unitario` | Margen por unidad (dólares estadounidenses) |
| `closing_qty` | Inventario al cierre (unidades) |
| `on_order_qty` | Pedidos pendientes (unidades) |

### Valores técnicos

| Valor anterior | Texto visible |
|---|---|
| `serie` | Historial del producto en la sucursal |
| `categoria_relativa` | Historial de productos de la misma categoría |
| `default_config` | Valores de referencia por falta de datos |
| `quiebre_stock` | Falta de inventario |
| `sobreinventario` | Exceso de inventario |
| `pico` | Aumento inusual |
| `caída` | Disminución inusual |
| `cambio de margen` | Cambio de margen |
| `abierta` | Pendiente |
| `alto` | Alto |
| `medio` | Medio |
| `bajo` | Bajo |
| `desconocido` | Sin información |
| `USD` | dólares estadounidenses |
| `unidades` | unidades |

## Nombres que la API no proporciona

| Vista o lugar | Endpoint existente | Campo esperado que falta |
|---|---|---|
| Alertas y prioridades, detalle de alerta | `GET /api/alertas` | `items[].product_name` asociado a `sku` |
| Alertas y prioridades, detalle de cambio inusual | `GET /api/anomalias` | `items[].product_name` cuando `sku` no es nulo; un registro de sucursal sin producto muestra Todos los productos |
| Qué pedir y cuándo, detalle del pedido, recomendaciones de la tarjeta Falta de inventario | `GET /api/reabastecimiento` | `items[].product_name` asociado a `sku` |
| Tendencias del momento, evidencia de riesgos y pedidos | `POST /api/tendencias/estrategias` | `product_name` en `hechos.hechos_tendencias[].riesgo_stock[]` y `reabastecimiento[]`; las referencias en `estrategias[].evidencia_verificada` pueden contener solo el código |
| Asistente (texto libre) | `POST /api/asistente` | Solo ofrece `respuesta`; no hay un mapa estructurado de productos y nombres. Se sustituyen códigos ya conocidos en memoria, sin poder garantizar resolver cualquier código nuevo de texto libre |

No existe una ruta pública de catálogo de productos en la aplicación revisada. No se crearon llamadas a endpoints supuestos. Cuando llega `product_name`, se usa y conserva en memoria; si no, se muestra Producto sin nombre y el código visible como dato secundario en listas y detalles. Las recomendaciones escritas mantienen el código entre paréntesis. Nunca se inventan nombres.

Las sucursales sí se resuelven desde `GET /api/sucursales`, campos `items[].store_id` y `items[].store_name`: una consulta paginada compartida por filtro, tarjetas y comparación, con caché durante la vida de la página. El código se mantiene en la búsqueda, en opciones duplicadas o sin nombre y en detalles secundarios. Si falla el catálogo o no contiene una sucursal, se muestra Sucursal sin nombre y su código en las vistas detalladas. No queda una carencia estructural de nombres de sucursales en los contratos revisados.

`/api/margen`, `/api/dashboard/resumen` y `/api/pronostico/semanal` muestran agregados, no productos individuales. El dashboard actual no tiene exportaciones ni selector de productos: no se añadieron funciones nuevas.

## Verificación

- `uv run --no-sync pytest tests/test_dashboard_html.py -q`: **4 aprobadas**; aviso preexistente de deprecación Starlette/httpx. Se ejecutó fuera del sandbox porque uv no podía persistir su caché.
- `node --test glazedco/api/static/frontend.test.cjs`: **5 aprobadas**, **1 omitida** si no se configura Playwright.
- Comando completo de verificación visual (PowerShell; usa el Playwright ya instalado, sin dependencias nuevas):

```powershell
$env:PLAYWRIGHT_MODULE='C:\Users\npg13\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules\playwright'; $env:FRONTEND_SCREENSHOTS='C:\Users\npg13\.codex\visualizations\2026\10\10\01a127f6-6be0-72f3-8739-55ae5a771912'; node --test glazedco/api/static/frontend.test.cjs
```

Resultado: **6 aprobadas**, incluido navegador Edge sin ventana, con respuestas interceptadas en memoria y sin servidor. Revisa 1440, 390 y 320 píxeles, nombre de sucursal largo, ausencia de desbordamiento horizontal, producto sin nombre con código, filtros, cambio de sucursal, caché sin llamadas repetidas, paneles de detalle, etiquetas de evidencias y errores de JavaScript. Se inspeccionaron capturas de escritorio y móvil.

- `git diff --check -- glazedco/api/static`: sin errores de espacios.

Limitaciones pendientes: faltan nombres de productos en los contratos enumerados; las claves de evidencia no reconocidas se presentan como Dato adicional y pueden añadirse al diccionario. El texto libre del asistente o de futuras respuestas puede requerir nuevas equivalencias de vocabulario; no se modificó la generación del backend.

## Estado de Git

No modifiqué archivos fuera del frontend. El repositorio ya tenía modificaciones de backend, documentación y pruebas, además de cambios previos en `index.html`; se conservaron. Por eso `git status` no muestra únicamente archivos de esta tarea. Los únicos archivos nuevos de esta tarea son la prueba de frontend y este informe.

Salida de `git status --short` al finalizar:

```text
 M docs/sql_assistant.md
 M glazedco/api/app.py
 M glazedco/api/assistant.py
 M glazedco/api/models.py
 M glazedco/api/static/index.html
 M glazedco/gemini/client.py
 M glazedco/gemini/prompts/sql.txt
 M glazedco/sql_assistant/__main__.py
 M glazedco/sql_assistant/assistant.py
 M glazedco/sql_assistant/service.py
 M tests/test_gemini.py
 M tests/test_sql_assistant.py
?? glazedco/api/static/CAMBIOS_PRESENTACION.md
?? glazedco/api/static/frontend.test.cjs
?? glazedco/gemini/prompts/advisor.txt
?? glazedco/gemini/prompts/intent.txt
?? glazedco/sql_assistant/conversation.py
?? glazedco/sql_assistant/query.py
?? glazedco/sql_assistant/questions.py
?? glazedco/sql_assistant/store_context.py
```

## Ajuste para el demo: unidades recomendadas para reponer

Se cambió únicamente la presentación de la tarjeta Falta de inventario y su detalle, junto con tres pruebas de frontend. No se modificaron campos, endpoints, fórmulas, backend, Gemini ni social. La métrica suma las cantidades positivas existentes de `/api/reabastecimiento` para el alcance seleccionado, sin exigir que `fecha_pedido` coincida con la fecha del navegador. La fecha pequeña proviene de `fecha_corte_alertas` de `/api/dashboard/resumen`.

| Texto anterior | Texto nuevo |
|---|---|
| Para hoy: N unidades | Unidades recomendadas para reponer: N unidades |
| Unidades que se recomienda pedir hoy | Unidades recomendadas para reponer |
| Combinaciones de productos por sucursal | Suma de los pedidos sugeridos del plan para las sucursales seleccionadas. |
| Fecha de hoy | Eliminada de esta métrica; se conserva la fecha de referencia del plan |
| Cero al no encontrar pedidos fechados hoy | Se muestran las unidades de todo el plan; sin datos, Sin recomendaciones disponibles |
| Cantidades cero sin explicación en esta tarjeta | Sin pedido sugerido; los motivos recibidos de la API se conservan en el detalle |

La fórmula de la cantidad no cambió. No se añadieron ventas de siete días ni días de cobertura: el usuario sustituyó esa propuesta por mostrar otra métrica existente para el demo. El dato sigue siendo una recomendación histórica del plan, no inventario actual ni ventas realizadas.

Verificaciones de este ajuste:
- `node --test glazedco/api/static/frontend.test.cjs`: 8 aprobadas y 1 visual omitida sin Playwright; con las variables del comando visual documentado arriba: **9 aprobadas**, incluida revisión de escritorio y móvil.
- `uv run --no-sync pytest -q`: **474 aprobadas, 9 fallidas**, 1 aviso de deprecación. Ocho fallos en `tests/test_api.py` corresponden al asistente/tendencias del backend no modificado; el noveno, en `tests/test_dashboard_html.py`, todavía espera Glazed Co. tras el cambio previo a NovaTrend. No se alteraron esas pruebas ni el backend para ocultar los fallos.
- `git diff --check -- glazedco/api/static`: sin errores de espacios. No se iniciaron servidores.
