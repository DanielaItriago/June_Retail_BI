# ==========================================
# Proyecto: Sistema de Gestión de Inventario
# Archivo: 02_modelado.py
# Objetivo: crear tablas maestras y tabla de movimientos.
# ==========================================

import pandas as pd
from pathlib import Path

RAW_PATH = Path("data/raw/retail_store_inventory_data.csv")
OUTPUT_PATH = Path("data/processed")
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW_PATH)

productos_unicos = sorted(df["Product ID"].unique())

dim_productos = pd.DataFrame({
    "product_id": productos_unicos,
    "product_name": [
        "Laptop", "Rice Pack", "Toy Car", "Office Chair", "T-Shirt",
        "Headphones", "Olive Oil", "Board Game", "Desk", "Jeans",
        "Smartphone", "Coffee", "Doll", "Bookshelf", "Jacket",
        "Tablet", "Pasta Pack", "Puzzle", "Sofa", "Sneakers"
    ],
    "category": [
        "Electronics", "Groceries", "Toys", "Furniture", "Clothing",
        "Electronics", "Groceries", "Toys", "Furniture", "Clothing",
        "Electronics", "Groceries", "Toys", "Furniture", "Clothing",
        "Electronics", "Groceries", "Toys", "Furniture", "Clothing"
    ],
    "unit_cost": [500, 8, 12, 80, 10, 35, 6, 15, 70, 18, 300, 5, 14, 90, 25, 220, 4, 10, 250, 30],
    "sale_price": [750, 15, 25, 130, 22, 60, 12, 30, 120, 40, 500, 10, 28, 160, 55, 380, 9, 22, 400, 65],
    "stock_min": [20, 80, 40, 15, 50, 30, 90, 35, 12, 45, 20, 100, 40, 10, 35, 15, 100, 45, 8, 30]
})

dim_tiendas = pd.DataFrame({
    "store_id": ["S001", "S002", "S003", "S004", "S005"],
    "store_name": ["Tienda Centro", "Tienda Norte", "Tienda Sur", "Tienda Este", "Ecommerce"],
    "region": ["Centro", "Norte", "Sur", "Este", "Online"],
    "channel": ["Tienda Física", "Tienda Física", "Tienda Física", "Tienda Física", "Online"]
})

dim_proveedores = pd.DataFrame({
    "supplier_id": ["SUP001", "SUP002", "SUP003", "SUP004", "SUP005"],
    "supplier_name": ["Tech Global", "Food Distribution SA", "Kids World", "Home Supply", "Fashion Wholesale"],
    "category": ["Electronics", "Groceries", "Toys", "Furniture", "Clothing"]
})

dim_fechas = pd.DataFrame()
dim_fechas["date"] = pd.to_datetime(df["Date"].unique())
dim_fechas = dim_fechas.sort_values("date")
dim_fechas["year"] = dim_fechas["date"].dt.year
dim_fechas["month"] = dim_fechas["date"].dt.month
dim_fechas["month_name"] = dim_fechas["date"].dt.month_name()
dim_fechas["quarter"] = dim_fechas["date"].dt.quarter
dim_fechas["week"] = dim_fechas["date"].dt.isocalendar().week.astype(int)
dim_fechas["day"] = dim_fechas["date"].dt.day

fact_movimientos = df[[
    "Date", "Store ID", "Product ID", "Inventory Level", "Units Sold", "Units Ordered",
    "Demand Forecast", "Discount", "Weather Condition", "Holiday/Promotion",
    "Competitor Pricing", "Seasonality"
]].copy()

fact_movimientos = fact_movimientos.rename(columns={
    "Date": "date",
    "Store ID": "store_id",
    "Product ID": "product_id",
    "Inventory Level": "inventory_level",
    "Units Sold": "units_sold",
    "Units Ordered": "units_ordered",
    "Demand Forecast": "demand_forecast",
    "Discount": "discount",
    "Weather Condition": "weather_condition",
    "Holiday/Promotion": "holiday_promotion",
    "Competitor Pricing": "competitor_pricing",
    "Seasonality": "seasonality"
})

fact_movimientos["date"] = pd.to_datetime(fact_movimientos["date"])

print("Productos en movimientos:", fact_movimientos["product_id"].nunique())
print("Productos en dim_productos:", dim_productos["product_id"].nunique())
print("Tiendas en movimientos:", fact_movimientos["store_id"].nunique())
print("Tiendas en dim_tiendas:", dim_tiendas["store_id"].nunique())
print("Registros fact_movimientos:", len(fact_movimientos))

dim_productos.to_csv(OUTPUT_PATH / "dim_productos.csv", index=False)
dim_tiendas.to_csv(OUTPUT_PATH / "dim_tiendas.csv", index=False)
dim_proveedores.to_csv(OUTPUT_PATH / "dim_proveedores.csv", index=False)
dim_fechas.to_csv(OUTPUT_PATH / "dim_fechas.csv", index=False)
fact_movimientos.to_csv(OUTPUT_PATH / "fact_movimientos.csv", index=False)

print("\nTablas exportadas en data/processed/")
