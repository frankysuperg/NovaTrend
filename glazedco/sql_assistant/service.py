"""Catálogo acotado y ejecución exclusiva del SQL regenerado por el validador."""

from dataclasses import dataclass, field
from datetime import date, datetime, time
from decimal import Decimal
import math
import json
import logging
from time import perf_counter
from typing import Literal, TypeAlias

from psycopg import Connection

from glazedco.db import Database
from glazedco.sql_validator import SQLPolicy, ValidatedSQL
from glazedco.api.diagnostics import redact
from .query import validate_sql

logger = logging.getLogger("uvicorn.error")
MAX_RESULT_BYTES = 65536

Cell: TypeAlias = str | int | float | bool | None
RAW_WARNING = ""
CATALOG_SQL = """
SELECT c.table_name, c.column_name, c.data_type
FROM information_schema.columns AS c
JOIN information_schema.tables AS t
  ON t.table_schema = c.table_schema AND t.table_name = c.table_name
WHERE c.table_schema = %s
  AND t.table_type = 'BASE TABLE'
ORDER BY c.table_name, c.ordinal_position
"""


def _cell(value: object) -> Cell:
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float) and math.isfinite(value):
        return value
    if isinstance(value, Decimal) and value.is_finite():
        return str(value)  # No convertir importes a float.
    if isinstance(value, (date, datetime, time)):
        return value.isoformat()
    raise ValueError("Tipo de resultado no admitido.")


@dataclass(frozen=True)
class QueryResult:
    status: Literal["ok", "rejected", "error"]
    columns: list[str] = field(default_factory=list)
    rows: list[list[Cell]] = field(default_factory=list)
    warning: str = RAW_WARNING
    error: str | None = None


def _configure_transaction(connection: Connection, timeout_ms: int) -> None:
    # Solo valores enteros validados; SET no admite placeholders PostgreSQL.
    if type(timeout_ms) is not int or not 1 <= timeout_ms <= 2_147_483_647:
        raise ValueError("Timeout inválido.")
    connection.execute("SET TRANSACTION READ ONLY")
    connection.execute(f"SET LOCAL statement_timeout = {timeout_ms}")
    connection.execute("SET LOCAL search_path = pg_catalog")


class SQLService:
    def __init__(self, database: Database, policy: SQLPolicy) -> None:
        self._database = database
        self.policy = policy
        # Catálogo real visible para el rol de conexión, una lectura por servicio.
        with database.transaction() as connection:
            _configure_transaction(connection, policy.statement_timeout_ms)
            records = connection.execute(
                CATALOG_SQL, (policy.schema_name,),
            ).fetchall()
        self._schema: dict[str, dict[str, str]] = {}
        for table, column, data_type in records:
            self._schema.setdefault(table, {})[column] = data_type
        logger.info("Catálogo SQL: tablas=%d columnas=%d", len(self._schema),
                    sum(map(len, self._schema.values())))
        if not self._schema:
            raise ValueError("Esquema SQL vacío: cero tablas/columnas accesibles; revisa SQL_SCHEMA y permisos.")

    def get_schema(self) -> dict[str, dict[str, str]]:
        return {table: dict(columns) for table, columns in self._schema.items()}

    def run_readonly_sql(self, sql: str) -> QueryResult:
        started = perf_counter()
        try:
            validated = validate_sql(sql, self.get_schema(), policy=self.policy)
            if not isinstance(validated, ValidatedSQL):
                raise ValueError("Resultado de validación inválido.")
        except Exception:
            # Incluye fallos imprevistos del parser: no adquirir conexión ni ejecutar.
            return QueryResult(status="rejected", error="SELECT único requerido; usa tablas del esquema y solo lectura.")
        logger.info("SQL generado: %s", redact(validated.sql))
        try:
            with self._database.transaction() as connection:
                _configure_transaction(connection, validated.statement_timeout_ms)
                cursor = connection.execute(validated.sql)  # Exactamente esto, sin parámetros.
                columns = [column.name for column in cursor.description]
                rows = [[_cell(value) for value in row]
                        for row in cursor.fetchmany(min(self.policy.max_rows, 200))]
            if len(json.dumps(columns, ensure_ascii=False).encode("utf-8")) > MAX_RESULT_BYTES // 2:
                return QueryResult(status="error", error="El resultado contiene demasiadas columnas; selecciona menos.")
            while rows and len(json.dumps({"columns": columns, "rows": rows}, ensure_ascii=False).encode("utf-8")) > MAX_RESULT_BYTES:
                rows.pop()
            logger.info("SQL resultado: filas=%d duracion_ms=%.1f", len(rows), (perf_counter() - started) * 1000)
            return QueryResult(status="ok", columns=columns, rows=rows)
        except Exception as exc:
            codes = {"42703": "Columna inexistente: revisa el esquema y los alias.",
                     "42P01": "Tabla inexistente: revisa el esquema.",
                     "42883": "Función o tipos incompatibles: revisa casts y argumentos.",
                     "42601": "Sintaxis PostgreSQL inválida.",
                     "42803": "Agregación inválida: revisa GROUP BY.",
                     "57014": "Timeout: simplifica la consulta.",
                     "42501": "Permisos insuficientes para esta consulta."}
            cause = exc
            while cause.__cause__ or cause.__context__:
                cause = cause.__cause__ or cause.__context__
            error = codes.get(getattr(cause, "sqlstate", None), "Error de ejecución: revisa nombres, tipos y agregaciones con el esquema.")
            logger.info("SQL fallo: motivo=%s duracion_ms=%.1f", error, (perf_counter() - started) * 1000)
            return QueryResult(status="error", error=error)
