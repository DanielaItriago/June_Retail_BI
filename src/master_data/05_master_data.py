"""
=================================================
June Retail BI Platform

Module:
Master Data Loader

Author:
Daniela Itriago

Version:
2.0.0

Description:
Loads the Master Product Catalog,
validates master data,
and generates all dimension tables.
=================================================
"""

import logging
import pandas as pd

from src.config.paths import MASTER_DIR, PROCESSED_DIR
from src.utils.helpers import save_csv

MASTER_FILE = MASTER_DIR / "master_product_catalog.xlsx"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


REQUIRED_SHEETS = {
    "Categorias": [
        "category_id", "category_name", "description", "manager", "status"
    ],
    "Subcategorias": [
        "subcategory_id", "category_id", "subcategory_name", "description", "status"
    ],
    "Marcas": [
        "brand_id", "brand_name", "category_id", "country", "status"
    ],
    "Proveedores": [
        "supplier_id", "supplier_name", "contact_name", "email", "phone",
        "country", "supplier_type", "currency", "status"
    ],
    "Tiendas": [
        "store_id", "store_name", "city", "province", "channel", "manager", "status"
    ],
    "Productos": [
    "product_id",
    "sku",
    "product_name",
    "brand_id",
    "category_id",
    "subcategory_id",
    "supplier_id",
    "tax_rate",
    "weight_kg",
    "stock_min",
    "stock_max",
    "status",
    "created_at",
],
}


OUTPUT_FILES = {
    "Categorias": "dim_categorias.csv",
    "Subcategorias": "dim_subcategorias.csv",
    "Marcas": "dim_marcas.csv",
    "Proveedores": "dim_proveedores.csv",
    "Tiendas": "dim_tiendas.csv",
}


def load_master_catalog():
    """
    Load every worksheet from the Master Product Catalog.
    """
    logging.info("Loading Master Product Catalog...")

    workbook = pd.ExcelFile(MASTER_FILE)
    data = {}

    for sheet in workbook.sheet_names:
        logging.info(f"Reading sheet: {sheet}")
        data[sheet] = pd.read_excel(workbook, sheet_name=sheet)

    logging.info("Master Product Catalog loaded successfully.")
    return data


def validate_required_sheets(master_data):
    """
    Validate that all required sheets exist.
    """
    missing_sheets = [
        sheet for sheet in REQUIRED_SHEETS
        if sheet not in master_data
    ]

    if missing_sheets:
        raise ValueError(f"Missing required sheets: {missing_sheets}")

    logging.info("All required sheets are present.")


def validate_required_columns(master_data):
    """
    Validate that each sheet has the required columns.
    """
    for sheet, required_columns in REQUIRED_SHEETS.items():
        df = master_data[sheet]

        missing_columns = [
            column for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Sheet '{sheet}' is missing columns: {missing_columns}"
            )

    logging.info("All required columns are present.")


def validate_unique_keys(master_data):
    """
    Validate unique primary keys in master data.
    """
    key_columns = {
        "Categorias": "category_id",
        "Subcategorias": "subcategory_id",
        "Marcas": "brand_id",
        "Proveedores": "supplier_id",
        "Tiendas": "store_id",
    }

    for sheet, key in key_columns.items():
        df = master_data[sheet]

        if df[key].duplicated().any():
            duplicates = df.loc[df[key].duplicated(), key].tolist()
            raise ValueError(
                f"Duplicate primary keys found in '{sheet}': {duplicates}"
            )

    logging.info("Primary key validation completed.")


def export_dimensions(master_data):
    """
    Export master data sheets as dimension CSV files.
    """
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    for sheet, output_file in OUTPUT_FILES.items():
        output_path = PROCESSED_DIR / output_file
        save_csv(master_data[sheet], output_path)
        logging.info(f"Exported {sheet} to {output_path}")


def print_summary(master_data):
    """
    Print execution summary.
    """
    print("\n==============================")
    print("JUNE RETAIL - MASTER DATA")
    print("==============================")

    for sheet in OUTPUT_FILES:
        df = master_data[sheet]
        print(f"{sheet:<20} {len(df):>5} records")


def main():
    """
    Execute Master Data Loader.
    """
    logging.info("Starting Master Data Loader...")

    master_data = load_master_catalog()

    validate_required_sheets(master_data)
    validate_required_columns(master_data)
    validate_unique_keys(master_data)

    export_dimensions(master_data)
    print_summary(master_data)

    logging.info("Master Data Loader finished successfully.")


if __name__ == "__main__":
    main()