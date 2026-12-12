"""Escenario histórico de impacto, independiente de alertas y recomendaciones."""

import json
from datetime import date
from typing import Literal

import numpy as np
import pandas as pd
from pydantic import BaseModel


class ImpactComponent(BaseModel):
    nombre: str
    monto: float | None = None
    porcentaje: float | None = None
    base: str
    como_se_calcula: str
    motivo: str | None = None


class ImpactSummary(BaseModel):
    moneda: Literal["USD"] = "USD"
    fecha_inicial: date | None = None
    fecha_corte: date | None = None
    ventas_periodo: float | None = None
    componentes: list[ImpactComponent]
    total_estimado: float | None = None
    porcentaje_ventas: float | None = None
    equivalente_mensual: float | None = None
    parcial: bool = True
    productos_evaluados: int = 0
    productos_con_datos: int = 0
    top_sucursales: list[dict] = []
    top_productos: list[dict] = []


RECOVERY_HELP = (
    "Ventas por hora en días sin faltantes × horas sin producto; se limita a las ventas "
    "observadas de cada producto en el periodo. Supone disponibilidad durante esas horas, "
    "no demuestra que un pedido recupere todas esas ventas."
)


def _number(frame: pd.DataFrame, column: str) -> pd.Series:
    values = pd.to_numeric(frame.get(column, pd.Series(index=frame.index, dtype=float)), errors="coerce")
    return values.where(np.isfinite(values) & values.ge(0))


def _total(values: pd.Series) -> float | None:
    return float(values.sum()) if len(values) and values.notna().all() else None


def _percent(amount: float | None, base: float | None) -> float | None:
    return amount / base * 100 if amount is not None and base is not None and base > 0 else None


def summarize_impact(tables: dict[str, pd.DataFrame], cutoff: str,
                     store: str | None = None) -> ImpactSummary:
    """Agrupa columnas, nunca ejecuta funciones Python por fila ni cambia las tablas."""
    sales = tables["sales_daily"]
    dates = pd.to_datetime(sales.date, errors="coerce").dt.normalize()
    selected = dates.le(pd.Timestamp(cutoff)) & (sales.store_id.eq(store) if store else True)
    last = dates.loc[selected].max()
    start = max(last - pd.Timedelta(days=27), dates.loc[selected].min()) if pd.notna(last) else pd.NaT
    sales = sales.loc[selected & dates.between(start, last), ["store_id", "sku", "date", "units_sold", "net_sales"]].copy()
    sales["date"] = pd.to_datetime(sales.date).dt.normalize()
    sales["units_sold"], sales["net_sales"] = _number(sales, "units_sold"), _number(sales, "net_sales")
    base_sales = _total(sales.net_sales)
    keys = ["store_id", "sku"]
    daily_keys = [*keys, "date"]
    # Duplicados no se interpretan como ventas adicionales ni se multiplican en uniones.
    sales.loc[sales.duplicated(daily_keys, keep=False), ["units_sold", "net_sales"]] = np.nan
    if sales.net_sales.isna().any():
        base_sales = None
    inventory = tables["inventory_daily"]
    inv_dates = pd.to_datetime(inventory.date, errors="coerce").dt.normalize()
    inv = inventory.loc[inv_dates.between(start, last) & (inventory.store_id.eq(store) if store else True),
                        [*daily_keys, *(["stockout_hours"] if "stockout_hours" in inventory else [])]].copy()
    inv["date"] = pd.to_datetime(inv.date).dt.normalize()
    inv["stockout_hours"] = _number(inv, "stockout_hours")
    inv.loc[inv.duplicated(daily_keys, keep=False), "stockout_hours"] = np.nan
    inv = inv.drop_duplicates(daily_keys)
    hours = tables.get("store_daily_kpis", pd.DataFrame(columns=["store_id", "date"]))
    hours = hours.loc[:, ["store_id", "date", *(["open_hours"] if "open_hours" in hours else [])]].copy()
    hours["date"] = pd.to_datetime(hours.date, errors="coerce").dt.normalize()
    hours = hours.loc[hours.date.between(start, last) & (hours.store_id.eq(store) if store else True)]
    hours["open_hours"] = _number(hours, "open_hours").where(lambda value: value.le(24))
    hours.loc[hours.duplicated(["store_id", "date"], keep=False), "open_hours"] = np.nan
    hours = hours.drop_duplicates(["store_id", "date"])
    frame = inv.merge(sales.drop_duplicates(daily_keys), on=daily_keys, how="left", validate="one_to_one")
    frame = frame.merge(hours, on=["store_id", "date"], how="left", validate="many_to_one")
    valid = frame.open_hours.gt(0) & frame.stockout_hours.le(frame.open_hours)
    # Las horas cerradas no cuentan como oportunidad perdida; una ausencia no es cero.
    frame["lost_hours"] = frame.stockout_hours.where(valid | (frame.open_hours.eq(0) & frame.stockout_hours.eq(0)))
    normal = valid & frame.stockout_hours.eq(0) & frame.units_sold.gt(0) & frame.net_sales.notna()
    frame["normal_hours"] = frame.open_hours.where(normal)
    frame["normal_revenue"] = frame.net_sales.where(normal)
    grouped = frame.groupby(keys, sort=False)
    totals = grouped[["lost_hours", "normal_hours", "normal_revenue"]].sum(min_count=1)
    totals["lost_hours"] = totals.lost_hours.where(grouped.lost_hours.count().eq(grouped.size()))
    revenues = sales.groupby(keys).net_sales.agg(["sum", "count", "size"])
    totals["ventas"] = revenues["sum"].where(revenues["count"].eq(revenues["size"]))
    # Ingreso horario = unidades/hora × precio neto medio; forma algebraicamente equivalente.
    hourly = totals.normal_revenue / totals.normal_hours.where(totals.normal_hours.gt(0))
    estimate = hourly * totals.lost_hours
    estimate = estimate.mask(totals.lost_hours.eq(0) & totals.ventas.notna(), 0)
    # Límite conservador explícito: no extrapolar más que las ventas registradas del producto.
    totals["impacto"] = np.minimum(estimate, totals.ventas).clip(lower=0)
    recoverable = float(totals.impacto.sum()) if totals.impacto.notna().any() else None
    known = int(totals.impacto.notna().sum())
    components = [
        ImpactComponent(nombre="Ventas potencialmente recuperables", monto=recoverable,
                        porcentaje=_percent(recoverable, base_sales), base="Ventas del periodo", como_se_calcula=RECOVERY_HELP,
                        motivo="Solo incluye productos con historial suficiente; es un escenario, no un resultado conseguido."),
        ImpactComponent(nombre="Ahorro por exceso de inventario", base="Valor del inventario actual",
                        como_se_calcula="Compras que se realizarían sin la recomendación menos compras con ella, valoradas al costo y sin duplicar merma.",
                        motivo="Falta una comparación de compras con y sin la recomendación. Inventario de sobra no equivale a una compra evitada."),
        ImpactComponent(nombre="Merma evitada", base="Costo de la merma sin la recomendación",
                        como_se_calcula="Costo de la merma sin la recomendación menos costo con ella, excluyendo compras ya contadas como ahorro.",
                        motivo="Falta una comparación de desperdicio con y sin la recomendación. La caducidad histórica no demuestra merma evitada."),
    ]
    # Solo suma componentes disponibles. Faltantes se mantienen nulos y el total es parcial.
    available = [part.monto for part in components if part.monto is not None]
    total = sum(available) if available else None
    result = ImpactSummary(fecha_inicial=start.date() if pd.notna(start) else None,
                           fecha_corte=last.date() if pd.notna(last) else None,
                           ventas_periodo=base_sales, componentes=components, total_estimado=total,
                           porcentaje_ventas=_percent(total, base_sales), productos_evaluados=len(totals),
                           productos_con_datos=known,
                           equivalente_mensual=total * 30 / ((last - start).days + 1) if total is not None else None)
    stores = tables["stores"]
    products = tables["products"]
    ranking = totals.reset_index()
    for catalog, key, label in ((stores, "store_id", "store_name"), (products, "sku", "product_name")):
        if label in catalog:
            names = catalog.loc[~catalog[key].duplicated(keep=False), [key, label]]
            ranking = ranking.merge(names, on=key, how="left", validate="many_to_one")
        else:
            ranking[label] = None
    ranking["store_name"] = ranking.store_name.fillna("Sucursal sin nombre")
    ranking["product_name"] = ranking.product_name.fillna("Producto sin nombre")
    product_top = ranking.loc[ranking.impacto.notna()].sort_values("impacto", ascending=False, kind="stable").head(5)
    by_store = ranking.groupby(["store_id", "store_name"], as_index=False).impacto.sum(min_count=1)
    store_top = by_store.loc[by_store.impacto.notna()].sort_values("impacto", ascending=False, kind="stable").head(5)
    result.top_productos = json.loads(product_top[["product_name", "store_name", "impacto"]].to_json(orient="records"))
    result.top_sucursales = json.loads(store_top[["store_name", "impacto"]].to_json(orient="records"))
    return result
