"""Metadatos exclusivos de presentación; nunca modifica pedidos calculados."""

import pandas as pd


def presentation_fields(orders: pd.DataFrame, tables: dict[str, pd.DataFrame],
                        cutoff: str) -> pd.DataFrame:
    """Uniones vectorizadas después del cálculo; conserva filas y orden."""
    result = orders.copy()
    for table, key, name in (("products", "sku", "product_name"),
                             ("stores", "store_id", "store_name")):
        catalog = tables[table]
        if name in catalog:
            # Un nombre ambiguo se deja ausente, nunca se elige uno arbitrario.
            unique = catalog.loc[~catalog[key].duplicated(keep=False), [key, name]]
            result = result.merge(unique, on=key, how="left", sort=False, validate="many_to_one")
        else:
            result[name] = None
    cut = pd.Timestamp(cutoff)
    closures = tables.get("store_closures", pd.DataFrame())
    closed = pd.Index([])
    if not closures.empty:
        start = pd.to_datetime(closures.start_date, errors="coerce")
        end = pd.to_datetime(closures.end_date, errors="coerce")
        closed = pd.Index(closures.loc[start.le(cut) & (end.isna() | end.ge(cut)), "store_id"])
    stores = tables["stores"]
    if "closed_date" in stores:
        closed = closed.union(pd.Index(stores.loc[pd.to_datetime(stores.closed_date, errors="coerce").le(cut), "store_id"]))
    if "opened_date" in stores:
        closed = closed.union(pd.Index(stores.loc[pd.to_datetime(stores.opened_date, errors="coerce").gt(cut), "store_id"]))
    result["cierre_al_corte"] = result.store_id.isin(closed)
    return result
