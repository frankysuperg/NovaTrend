"""Comparación reproducible de sucursales con actividad comparable."""

import re

WORST_STORE_SQL = """
WITH periodo AS (
 SELECT MIN(date) AS desde, MAX(date) AS hasta FROM sales_daily
), actividad AS (
 SELECT store_id, COUNT(DISTINCT date) AS dias,
 SUM(net_sales) AS ventas, SUM(units_sold) AS unidades
 FROM sales_daily WHERE units_sold > 0 GROUP BY store_id
), totales AS (
 SELECT store_id, SUM(net_sales) AS ventas, SUM(units_sold) AS unidades
 FROM sales_daily GROUP BY store_id
)
SELECT s.store_name, t.ventas AS ventas_netas, t.unidades AS unidades_vendidas,
 a.dias AS dias_venta, p.desde, p.hasta
FROM actividad a JOIN stores s ON s.store_id = a.store_id
JOIN totales t ON t.store_id = a.store_id CROSS JOIN periodo p
WHERE a.dias >= 28 AND a.dias >= (SELECT MAX(dias) * 0.8 FROM actividad)
 AND NOT EXISTS (SELECT 1 FROM store_closures c WHERE c.store_id = a.store_id
                 AND c.start_date <= p.hasta AND COALESCE(c.end_date, p.hasta) >= p.desde)
ORDER BY t.ventas ASC, s.store_name ASC LIMIT 1
"""


def asks_worst_store(question: str) -> bool:
    return bool(re.search(r"\bpeor(?:es)?\s+(?:sucursal(?:es)?|tienda(?:s)?)\b", question, re.I))


def store_diagnosis(result: dict | None) -> str:
    if not result or not result.get("rows") or "ventas_netas" not in result.get("columns", []):
        return ""
    row = dict(zip(result["columns"], result["rows"][0]))
    if not row.get("store_name"):
        return ""
    def amount(value: object) -> str:
        number = float(value)
        if abs(number) >= 1_000_000:
            return f"{number / 1_000_000:.1f} millones"
        if abs(number) >= 1000:
            return f"{number / 1000:.1f} mil"
        return f"{number:.0f}"
    return (f"Entre las sucursales con actividad comparable y sin cierres en el periodo, "
            f"{row['store_name']} tiene las menores ventas netas: unos {amount(row['ventas_netas'])} dólares. "
            f"Del {row['desde']} al {row['hasta']} vendió unas {amount(row['unidades_vendidas'])} unidades "
            f"en {int(row['dias_venta'])} días de venta.")
