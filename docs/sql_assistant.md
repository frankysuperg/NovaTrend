# Asistente SQL de solo lectura (Parte B)

Actualización del chat: respuestas en texto plano, sin avisos de procedencia o
limpieza. `plain_text` elimina Markdown y avisos también en el respaldo. El campo
interno `warning` se conserva vacío. La pantalla mantiene Alcance como filtro.
Una regla local y el clasificador `intent.txt` rechazan preguntas vacías, sin
sentido, ofensivas o ajenas antes de abrir PostgreSQL, con la frase exacta
«No entiendo tu pregunta, ¿me podrías decir de nuevo?» y HTTP 200.

Se eliminó el rechazo de respuestas por cantidad de viñetas o signo final de
interrogación: antes podía descartar texto válido y perder el contexto sin log.
No hay registro del intento antiguo que permita atribuirlo a una condición
concreta. Ahora se registran motivos seguros en INFO y SQL con secretos redactados.
En la comprobación real de este cambio Gemini devolvió 429 RESOURCE_EXHAUSTED;
PostgreSQL respondió correctamente. Ante una caída del clasificador, una pregunta
claramente comercial puede continuar por una regla local; las ambiguas se rechazan
sin abrir PostgreSQL. El fallo de cuota no se presenta como incomprensión al
preguntar por ventas en la peor sucursal.
Para «peor sucursal», `store_context.py` calcula el menor ingreso neto total del
periodo completo disponible, exige al menos 28 días con unidades vendidas y el
80 % del máximo de días activos observado; excluye cualquier cierre solapado.
Son umbrales explícitos de comparabilidad, no estimaciones aprendidas. Devuelve
nombre comercial, ingresos, unidades, días y periodo. El diagnóstico se redacta
determinísticamente y se conserva incluso si falla Gemini. No se cambia el SQL
de otros módulos ni se alteran datos. Una consulta sin candidatas no identifica
una «peor» sucursal.

El chat ahora responde como asesor de cafetería: el resultado SQL es contexto
interno, nunca una respuesta cruda. La segunda llamada usa `profile="creative"`
(temperatura 0.9) con el prompt independiente `gemini/prompts/advisor.txt`, la
pregunta original y los datos obtenidos. Pide diagnóstico breve con cifras
redondeadas disponibles, cuatro o cinco ideas ejecutables y una pregunta final.

Archivos de esta actualización: `sql_assistant/questions.py`,
`sql_assistant/store_context.py`, `sql_assistant/conversation.py`,
`sql_assistant/assistant.py`, `sql_assistant/service.py`, `api/assistant.py`,
`api/app.py`, `api/models.py`, `api/static/index.html`, `gemini/client.py`,
`gemini/prompts/intent.txt`, `gemini/prompts/advisor.txt` (rutas dentro de
`glazedco/`), `tests/test_sql_assistant.py` y este documento.
Verificación: `uv run --no-sync pytest tests/test_sql_assistant.py -q`:
42 pruebas aprobadas, sin servidores iniciados.
Sin datos puede ofrecer consejos generales; no identifica sucursales ni inventa
cifras sin respaldo. Si Gemini falla o devuelve contenido técnico, el respaldo
son cuatro ideas generales en español, sin tablas, JSON ni nombres internos.
El contrato HTTP conserva `respuesta`. No se modifican las guardas del SELECT.

Revisión previa de documentación de FastMCP el 2026-10-10:
[herramientas](https://gofastmcp.com/servers/tools),
[lifespan](https://gofastmcp.com/servers/lifespan),
[cliente en memoria](https://gofastmcp.com/clients/client) y
[ejecución del servidor](https://gofastmcp.com/deployment/running-server).
Implementado y probado con FastMCP 3.4.8, sin endpoints HTTP.

## Uso

Instalar dependencias con `uv sync`. Configurar `DATABASE_URL_READONLY`
(preferida) o `DATABASE_URL`, y para preguntas `GEMINI_API_KEY` y `GEMINI_MODEL`.
Las herramientas MCP no necesitan Gemini. No se registran llaves ni URLs.

- Servidor MCP por stdio: `uv run python -m glazedco.sql_assistant`
- Pregunta mediante Gemini y MCP en memoria:
  `uv run python -m glazedco.sql_assistant --question "¿Cuáles son los ingresos netos por sucursal?"`

Estos comandos conectan a los servicios configurados. Se verificó el catálogo
real: 13 tablas y 118 columnas en public, usando DATABASE_URL y transacción
READ ONLY. Un SELECT agregado real devolvió 589602 registros de sales_daily
y 26298303.64 de ingresos netos; son datos sintéticos del hackathon.
El pool se abre en el lifespan
del servidor y se cierra al terminar o fallar la carga del catálogo.

## Esquema y seguridad

El servicio descubre tablas base y columnas accesibles desde information_schema
en SQL_SCHEMA (public por defecto), sin filtrar por la lista fija de config.py.
Se registran en INFO los conteos al crear SQLService; cero tablas produce un
error claro. En MCP se crea en el lifespan; en HTTP, por solicitud. El rol es
el de DATABASE_URL_READONLY si existe, o DATABASE_URL; no se cambian permisos.

`SQL_MAX_ROWS` (1000), `SQL_STATEMENT_TIMEOUT_MS` (5000) y `SQL_SCHEMA`
(`public`) configuran la política; el modelo no puede cambiarlos.
`run_readonly_sql` devuelve `status`, `columns`, `rows`, `warning` y `error`.
Un rechazo del validador, incluso por excepción inesperada, devuelve `rejected`
sin adquirir conexión. Errores de ejecución devuelven una categoría segura del
error PostgreSQL para corregir SQL, sin mensajes privados ni credenciales.

Solo se ejecuta `ValidatedSQL.sql`, sin parámetros. La lectura del catálogo
es una consulta fija y parametrizada independiente del SQL del modelo.
Se reutiliza `Database(assistant=True)`: transacción READ ONLY, rollback forzado,
`SET TRANSACTION READ ONLY`, `SET LOCAL statement_timeout` con el valor validado
y `SET LOCAL search_path = pg_catalog`. Las tablas del SQL validado ya están
calificadas por esquema. El validador demo query.py admite una sola sentencia
SELECT, rechaza escrituras incluso dentro de CTE y fuerza LIMIT y fetchmany
a min(SQL_MAX_ROWS, 200). El JSON de columnas y filas se limita a 65536 bytes,
omitiendo filas completas que excedan el presupuesto. Las sentencias SET solo configuran la transacción;
no se modifica ningún dato ni esquema.

El fallback a `DATABASE_URL` no convierte sus permisos en un rol restringido;
la transacción sigue siendo de solo lectura. Es preferible provisionar
externamente un rol dedicado con permisos mínimos. Esta tarea no crea roles,
otorga permisos ni verifica privilegios en la base real.

## Flujo y explicación verificable

`answer_question` consulta `get_schema` mediante MCP y envía a Gemini el esquema,
la pregunta y las definiciones de `dataset_context.md` usando `profile="sql"`
(temperatura 0). La frase antigua procedía del cierre inmediato en assistant.py
cuando Gemini rechazaba la pregunta, promovido por el prompt sql.txt; el catálogo
real estaba completo. Ahora intenta generar SQL incluso para preguntas amplias.
Hay hasta dos reintentos para rechazos o errores SQL, con categorías de error
seguras. Si Gemini no puede generar SQL, se pasa a la asesoría creativa sin
contexto numérico, manteniendo HTTP 200 y el campo respuesta.
El flujo invoca las herramientas MCP explícitamente desde Python; no depende
del puente automático generate_with_mcp. Pregunta, SQL, filas y duración se
registran en INFO con redacción de secretos; no se registran errores privados.
Si no hay resultados, el asesor ofrece ideas generales sin fingir un diagnóstico.

El texto creativo se publica como prosa y viñetas; se rechazan respuestas con
JSON, bloques de código o nombres técnicos conocidos. Las cifras redondeadas
dependen de que Gemini respete el contexto: ya no se verifican mediante índices
de celdas. El prompt exige distinguir ideas de hechos y no garantizar impactos.

El prompt recuerda que el contexto es histórico y sintético; no equivale a
ventas actuales. Las consultas usan datos sin limpiar, por lo que pueden diferir
del dashboard. Las advertencias técnicas permanecen fuera de la respuesta.
La Parte A conserva su validador original; este flujo usa el validador demo.

## Pruebas

`uv run --offline --no-sync pytest tests/test_sql_assistant.py tests/test_sql_validator.py tests/test_db.py tests/test_gemini.py -q`

Base y Gemini simulados; el contrato MCP se prueba con `Client(server)` en
memoria. Se bloquean conexiones de red después de crear el socketpair interno
que asyncio necesita en Windows. Se cubren rechazos sin ejecución, fallos del
validador, texto SQL regenerado, timeout/solo lectura/rollback, límites, selección
de URL, filtrado del esquema, lifespan, reintento único, resultados vacíos,
errores redactados y explicaciones sin cifras fabricadas.
