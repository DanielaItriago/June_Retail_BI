# ==========================================
# Proyecto: Sistema de Gestión de Inventario
# Archivo: 04_exportar_excel.py
# Objetivo: generar un Excel con tablas listas para dashboard.
# ==========================================

import pandas as pd
from pathlib import Path

INPUT_PATH = Path("data/processed")
OUTPUT_FILE = INPUT_PATH / "modelo_inventario_dashboard.xlsx"

tablas = {
    "dim_productos": pd.read_csv(INPUT_PATH / "dim_productos.csv"),
    "dim_tiendas": pd.read_csv(INPUT_PATH / "dim_tiendas.csv"),
    "dim_proveedores": pd.read_csv(INPUT_PATH / "dim_proveedores.csv"),
    "dim_fechas": pd.read_csv(INPUT_PATH / "dim_fechas.csv"),
    "fact_movimientos": pd.read_csv(INPUT_PATH / "fact_movimientos_enriquecida.csv")
}

with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
    for sheet_name, dataframe in tablas.items():
        dataframe.to_excel(writer, sheet_name=sheet_name, index=False)

print(f"Excel creado: {OUTPUT_FILE}")
