# ==========================================
# Proyecto: Sistema de Gestión de Inventario
# Archivo: 03_kpis.py
# Objetivo: enriquecer movimientos y calcular KPIs de inventario/ventas.
# ==========================================

import pandas as pd
from pathlib import Path

INPUT_PATH = Path("data/processed")
OUTPUT_PATH = Path("data/processed")

fact_movimientos = pd.read_csv(INPUT_PATH / "fact_movimientos.csv", parse_dates=["date"])
dim_productos = pd.read_csv(INPUT_PATH / "dim_productos.csv")
dim_tiendas = pd.read_csv(INPUT_PATH / "dim_tiendas.csv")

fact_movimientos = fact_movimientos.merge(
    dim_productos[["product_id", "product_name", "category", "unit_cost", "sale_price", "stock_min"]],
    on="product_id",
    how="left"
)

fact_movimientos = fact_movimientos.merge(
    dim_tiendas[["store_id", "store_name", "region", "channel"]],
    on="store_id",
    how="left"
)

fact_movimientos["sales_amount"] = fact_movimientos["units_sold"] * fact_movimientos["sale_price"]
fact_movimientos["cost_amount"] = fact_movimientos["units_sold"] * fact_movimientos["unit_cost"]
fact_movimientos["profit"] = fact_movimientos["sales_amount"] - fact_movimientos["cost_amount"]
fact_movimientos["inventory_value"] = fact_movimientos["inventory_level"] * fact_movimientos["unit_cost"]

def estado_stock(stock, minimo):
    if stock == 0:
        return "Sin Stock"
    elif stock <= minimo:
        return "Stock Bajo"
    else:
        return "Stock Normal"

fact_movimientos["stock_status"] = fact_movimientos.apply(
    lambda x: estado_stock(x["inventory_level"], x["stock_min"]),
    axis=1
)

fact_movimientos.to_csv(OUTPUT_PATH / "fact_movimientos_enriquecida.csv", index=False)

print("Archivo creado: data/processed/fact_movimientos_enriquecida.csv")
print(fact_movimientos.head())
