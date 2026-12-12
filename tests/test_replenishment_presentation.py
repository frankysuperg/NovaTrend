"""Presentación de pedidos: metadatos aditivos, sin cambiar sus decisiones."""

import pandas as pd
import pytest

from glazedco.api.data import records
from glazedco.api.models import Replenishment
from glazedco.api.replenishment_view import presentation_fields
from glazedco.replenishment.recommend import recommend_replenishment
from test_replenishment import _cfg, _errors, _forecast, _inventory, _orders, _products, _suppliers


@pytest.mark.parametrize("store,forecast,expected", [("S1", 70, 70), ("S2", 140, 140), ("S3", 7, 7)])
def test_names_are_added_after_calculation_without_changing_orders(store, forecast, expected):
    config = _cfg(z=0, cobertura_objetivo_dias=7, presupuesto=None)
    products = _products(case_size=1).assign(product_name="Producto de prueba")
    original = recommend_replenishment(
        _forecast(store=store, yhat=forecast), _errors(store=store), _inventory(store=store),
        products, _orders(), _suppliers(), config)
    original_copy = original.copy(deep=True)
    result = presentation_fields(original, {"products": products, "stores": pd.DataFrame(
        [{"store_id": store, "store_name": "Sucursal " + store}])}, config.as_of_date)
    pd.testing.assert_frame_equal(original, original_copy)
    pd.testing.assert_frame_equal(result[original.columns], original)
    assert result.cantidad.tolist() == [expected]
    assert result.fecha_pedido.tolist() == ["2026-10-01"]
    response = Replenishment.model_validate(records(result)[0])
    assert response.product_name == "Producto de prueba"
    assert response.store_name == "Sucursal " + store


@pytest.mark.parametrize("config,stock,forecast,reason", [
    ({"presupuesto": 0}, 0, 70, "presupuesto"),
    ({}, 1000, 70, "exceso"),
    ({}, 0, 0, "sin_demanda"),
])
def test_structured_reason_does_not_require_parsing_technical_text(config, stock, forecast, reason):
    result = recommend_replenishment(_forecast(yhat=forecast), _errors(), _inventory(closing=stock),
                                    _products(), _orders(), _suppliers(), _cfg(**config))
    assert result.iloc[0].cantidad == 0
    assert result.iloc[0].razon_pedido == reason


def test_unknown_product_and_closure_are_metadata_only():
    orders = pd.DataFrame([{"sku": "missing", "store_id": "S1", "cantidad": 3, "fecha_pedido": "2026-10-01"}])
    tables = {"products": _products().assign(product_name="Dona"),
              "stores": pd.DataFrame([{"store_id": "S1", "store_name": "Centro"}]),
              "store_closures": pd.DataFrame([{"store_id": "S1", "start_date": "2026-09-29", "end_date": "2026-10-02"}])}
    result = presentation_fields(orders, tables, "2026-09-30")
    assert pd.isna(result.iloc[0].product_name)
    assert result.iloc[0].cierre_al_corte
    pd.testing.assert_frame_equal(result[orders.columns], orders)
