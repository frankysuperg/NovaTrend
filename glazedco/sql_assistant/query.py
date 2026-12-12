"""Guardas mínimas del modo demo: SELECT único, catálogo real y límite."""

import sqlglot
from sqlglot import exp
from sqlglot.optimizer.scope import Scope, traverse_scope

from glazedco.sql_validator import SQLPolicy, SQLValidationError, ValidatedSQL


def validate_sql(sql: str, schema: dict, *, policy: SQLPolicy) -> ValidatedSQL:
    statements = [node for node in sqlglot.parse(sql, read="postgres") if node is not None]
    if len(statements) != 1 or not isinstance(statements[0], (exp.Select, exp.SetOperation)):
        raise SQLValidationError("Se requiere una sola sentencia SELECT.")
    query = statements[0]
    for node in query.walk():
        if isinstance(node, (exp.DDL, exp.DML, exp.Command, exp.Into, exp.Lock)):
            raise SQLValidationError("Solo se permite lectura, sin escrituras ni bloqueos.")
        if isinstance(node, exp.Func):
            name = node.name.lower() if isinstance(node, exp.Anonymous) else node.sql_name().lower()
            if name.startswith(("pg_", "dblink", "lo_")) or name in {"set_config", "nextval", "setval"}:
                raise SQLValidationError("Función con efectos laterales no permitida.")
        if isinstance(node, exp.Dot) and any(node.find_all(exp.Func)):
            raise SQLValidationError("No se permiten funciones de otros esquemas.")
    for scope in traverse_scope(query):
        for source in scope.sources.values():
            if isinstance(source, Scope):
                continue
            if (not isinstance(source, exp.Table) or not isinstance(source.this, exp.Identifier)
                    or source.catalog or source.db not in ("", policy.schema_name)
                    or source.name not in schema):
                raise SQLValidationError("La tabla no existe en el catálogo disponible.")
            source.set("db", exp.to_identifier(policy.schema_name, quoted=True))
    limit = min(policy.max_rows, 200)
    original = query.args.get("limit")
    if original and isinstance(original.expression, exp.Literal) and original.expression.this.isdigit():
        limit = min(limit, int(original.expression.this))
    query.set("limit", exp.Limit(expression=exp.Literal.number(limit)))
    return ValidatedSQL(query.sql(dialect="postgres", comments=False), policy.statement_timeout_ms)
