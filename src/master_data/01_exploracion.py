# ==========================================
# Proyecto: Sistema de Gestión de Inventario
# Archivo: 01_exploracion.py
# Objetivo: revisar estructura, calidad y cardinalidad del dataset.
# ==========================================

import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw/retail_store_inventory_data.csv")

df = pd.read_csv(DATA_PATH)

print("Primeras filas")
print(df.head())

print("\nInformación del dataset")
print(df.info())

print("\nResumen estadístico")
print(df.describe())

print("\nResumen de variables categóricas")
print(df.describe(include="object"))

print("\nValores nulos")
print(df.isnull().sum())

print("\nDuplicados")
print(df.duplicated().sum())

print("\nCardinalidad")
print("Cantidad de tiendas:", df["Store ID"].nunique())
print("Cantidad de productos:", df["Product ID"].nunique())
print("Cantidad de categorías:", df["Category"].nunique())
print("Cantidad de regiones:", df["Region"].nunique())
print("Cantidad de fechas:", df["Date"].nunique())
