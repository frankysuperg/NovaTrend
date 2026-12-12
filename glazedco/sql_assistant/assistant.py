"""Orquestación Gemini → herramientas MCP → explicación con evidencias."""

from functools import partial
import json
import logging
from pathlib import Path

from anyio import to_thread
from fastmcp import Client

from glazedco.gemini import GeminiClient
from glazedco.api.diagnostics import redact
from .conversation import advise, friendly_fallback
from .questions import NOT_UNDERSTOOD, invalid_question
from .store_context import WORST_STORE_SQL, asks_worst_store

UNANSWERABLE = "No tengo ese dato en el esquema permitido."
UNSAFE = "No se pudo contestar la pregunta con seguridad."
SQL_INSTRUCTION = """
Genera una consulta PostgreSQL SELECT o WITH SELECT para responder la pregunta,
sin Markdown. Intenta siempre consultar el esquema, incluso con preguntas amplias:
usa un resumen, COUNT o agregaciones pertinentes; si no se indica periodo, usa
el periodo disponible. No necesitas conocer los resultados antes de generar SQL.
No inventes datos mediante constantes: las respuestas deben proceder de tablas.
Usa todas las sucursales salvo que la pregunta especifique una. El esquema es
el catálogo real disponible. Usa sus nombres exactos de tablas y columnas.
Se permiten casts, fechas, CASE, joins, CTE, subconsultas y agregaciones de lectura.
No escribas datos ni uses funciones con efectos laterales. Solo si ninguna tabla
puede responder, devuelve SIN_TABLA. No asumas que ventas son demanda insatisfecha.
"""


def fallback(schema: dict, reason: str = "No se pudo generar o ejecutar la consulta") -> str:
    return friendly_fallback()


async def answer_question(question: str, *, gemini: GeminiClient, client: Client) -> str:
    """client debe estar conectado al servidor local mediante async with Client(...)."""
    schema: dict = {}
    if invalid_question(question):
        return NOT_UNDERSTOOD
    logging.getLogger("uvicorn.error").info("Pregunta SQL: %s", redact(question))
    try:
        schema = (await client.call_tool("get_schema", {})).data
        if not isinstance(schema, dict) or not schema or not any(schema.values()):
            return await advise(question, gemini=gemini)
        definitions = (Path(__file__).resolve().parents[2] / "docs" / "dataset_context.md").read_text(
            encoding="utf-8")
        prompt = SQL_INSTRUCTION + json.dumps(
            {"esquema": schema, "definiciones": definitions, "pregunta": question}, ensure_ascii=False)
        for attempt in range(3):
            sql = (WORST_STORE_SQL if asks_worst_store(question) and attempt == 0 else
                   await to_thread.run_sync(partial(gemini.generate, prompt, profile="sql")))
            logging.getLogger("uvicorn.error").info("Asistente SQL generado: %s", redact(sql))
            sql = sql.strip()
            if sql.startswith("```") and sql.endswith("```"):
                sql = "\n".join(sql.splitlines()[1:-1]).strip()
            if sql.casefold() in {"no tengo ese dato", "sin_tabla"}:
                return await advise(question, gemini=gemini, schema=schema)
            result = (await client.call_tool("run_readonly_sql", {"sql": sql})).structured_content
            if result["status"] != "ok":
                logging.getLogger("uvicorn.error").info("Asistente contexto: motivo=sql_%s intento=%d", result["status"], attempt)
                if attempt < 2:
                    prompt += "\nCorrige la consulta anterior. " + json.dumps({
                        "error": result.get("error") or "Consulta rechazada por seguridad; usa un SELECT válido.",
                        "sql_anterior": sql if result["status"] == "error" else "omitido por seguridad",
                    }, ensure_ascii=False)
                    continue
                return await advise(question, gemini=gemini, schema=schema)
            return await advise(question, gemini=gemini, result=result, schema=schema)
    except Exception as exc:
        logging.getLogger("uvicorn.error").info("Asistente contexto: motivo=fallo_contexto tipo=%s", type(exc).__name__)
        return await advise(question, gemini=gemini, schema=schema)
    return await advise(question, gemini=gemini, schema=schema)
