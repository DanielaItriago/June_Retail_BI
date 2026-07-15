"""
=================================================
June Retail BI Platform

Module:
Purchase Engine

Author:
Daniela Itriago

Version:
2.0.0

Description:
Generates purchase orders using a Min-Max inventory
policy based on current inventory levels.

Outputs:
    fact_purchase_orders.csv
=================================================
"""

# =====================================================
# Imports
# =====================================================

import logging
import random

from datetime import date
from datetime import timedelta

import pandas as pd

from src.config.paths import PROCESSED_DIR
from src.utils.helpers import load_csv
from src.utils.helpers import save_csv


# =====================================================
# Configuration
# =====================================================

INVENTORY_FILE = (
    PROCESSED_DIR / "fact_inventory_current.csv"
)

PRODUCT_FILE = (
    PROCESSED_DIR / "dim_productos_pricing.csv"
)

SUPPLIER_FILE = (
    PROCESSED_DIR / "dim_proveedores.csv"
)

OUTPUT_FILE = (
    PROCESSED_DIR / "fact_purchase_orders.csv"
)

PURCHASE_DATE = date(2026, 7, 10)

RANDOM_SEED = 42


# =====================================================
# Logging
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


# =====================================================
# Load Data
# =====================================================

def load_data():

    logging.info("Loading current inventory...")

    inventory = load_csv(INVENTORY_FILE)

    logging.info("Loading products...")

    products = load_csv(PRODUCT_FILE)

    logging.info("Loading suppliers...")

    suppliers = load_csv(SUPPLIER_FILE)

    return inventory, products, suppliers


# =====================================================
# Validation
# =====================================================

def validate_sources(
    inventory,
    products,
    suppliers
):

    inventory_columns = [
        "product_id",
        "store_id",
        "store_name",
        "available_stock",
        "stock_min",
        "stock_max",
        "reorder_qty",
        "stock_status",
    ]

    product_columns = [
        "product_id",
        "product_name",
        "supplier_id",
        "unit_cost_ars",
        "cost_currency",
    ]

    supplier_columns = [
        "supplier_id",
        "supplier_name",
        "supplier_type",
        "currency",
    ]

    for column in inventory_columns:

        if column not in inventory.columns:

            raise ValueError(
                f"Inventory missing column: {column}"
            )

    for column in product_columns:

        if column not in products.columns:

            raise ValueError(
                f"Products missing column: {column}"
            )

    for column in supplier_columns:

        if column not in suppliers.columns:

            raise ValueError(
                f"Suppliers missing column: {column}"
            )

    logging.info("Source validation completed.")


# =====================================================
# Helper Functions
# =====================================================

def calculate_order_quantity(row):

    missing = row.stock_max - row.available_stock

    return max(
        int(missing),
        int(row.reorder_qty)
    )


def calculate_lead_time(supplier_type):

    supplier_type = supplier_type.lower()

    if supplier_type == "internacional":

        return random.randint(20, 40)

    return random.randint(3, 7)


def generate_status():

    return random.choices(

        population=[
            "Pending",
            "Approved",
            "In Transit"
        ],

        weights=[
            60,
            25,
            15
        ],

        k=1

    )[0]


# =====================================================
# Merge Sources
# =====================================================

def prepare_purchase_dataset(
    inventory,
    products,
    suppliers
):
    """
    Prepare the replenishment dataset by combining
    inventory, product and supplier information.
    """

    inventory = inventory.copy()

    inventory["available_stock"] = pd.to_numeric(
        inventory["available_stock"],
        errors="raise",
    )

    inventory["stock_min"] = pd.to_numeric(
        inventory["stock_min"],
        errors="raise",
    )

    inventory["stock_max"] = pd.to_numeric(
        inventory["stock_max"],
        errors="raise",
    )

    inventory["reorder_qty"] = pd.to_numeric(
        inventory["reorder_qty"],
        errors="raise",
    )

    candidates = inventory.loc[
        (
            inventory["available_stock"]
            <= inventory["stock_min"]
        )
        |
        (
            inventory["stock_status"].isin(
                [
                    "Stock Bajo",
                    "Sin Stock",
                ]
            )
        )
    ].copy()

    logging.info(
        "Products requiring replenishment: %s",
        len(candidates),
    )

    if candidates.empty:
        raise ValueError(
            "No inventory records require replenishment."
        )

    # Traemos únicamente la información que no existe
    # todavía en fact_inventory_current.csv.
    product_columns = [
        "product_id",
        "supplier_id",
        "cost_currency",
    ]

    purchase_data = candidates.merge(
        products[product_columns],
        on="product_id",
        how="left",
        validate="many_to_one",
    )

    if purchase_data["supplier_id"].isna().any():
        missing_products = (
            purchase_data.loc[
                purchase_data["supplier_id"].isna(),
                "product_id",
            ]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        raise ValueError(
            "Products without supplier information: "
            f"{missing_products}"
        )

    supplier_columns = [
        "supplier_id",
        "supplier_name",
        "supplier_type",
        "currency",
    ]

    purchase_data = purchase_data.merge(
        suppliers[supplier_columns],
        on="supplier_id",
        how="left",
        validate="many_to_one",
    )

    if purchase_data["supplier_name"].isna().any():
        missing_suppliers = (
            purchase_data.loc[
                purchase_data["supplier_name"].isna(),
                "supplier_id",
            ]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        raise ValueError(
            "Supplier records not found: "
            f"{missing_suppliers}"
        )

    purchase_data["unit_cost_ars"] = pd.to_numeric(
        purchase_data["unit_cost_ars"],
        errors="raise",
    )

    return purchase_data

# =====================================================
# Generate Purchase Orders
# =====================================================

def generate_purchase_orders(purchase_data):

    """
    Generate purchase orders for products
    requiring replenishment.
    """

    logging.info("Generating purchase orders...")

    random.seed(RANDOM_SEED)

    purchase_orders = []

    order_counter = 1

    line_counter = 1

    grouped = purchase_data.groupby("supplier_id")

    for supplier_id, supplier_df in grouped:

        purchase_order_id = (
            f"PO{order_counter:06d}"
        )

        supplier_name = (
            supplier_df.iloc[0]["supplier_name"]
        )

        supplier_type = (
            supplier_df.iloc[0]["supplier_type"]
        )

        currency = (
            supplier_df.iloc[0]["currency"]
        )

        lead_time = calculate_lead_time(
            supplier_type
        )

        purchase_date = PURCHASE_DATE

        expected_delivery = (
            purchase_date
            + timedelta(days=lead_time)
        )

        status = generate_status()

        for _, row in supplier_df.iterrows():

            quantity = calculate_order_quantity(
                row
            )

            unit_cost = round(
                float(row["unit_cost_ars"]),
                2
            )

            total_cost = round(
                quantity * unit_cost,
                2
            )

            purchase_orders.append(

                {

                    "purchase_order_id":
                        purchase_order_id,

                    "purchase_line":
                        line_counter,

                    "purchase_date":
                        purchase_date,

                    "expected_delivery_date":
                        expected_delivery,

                    "supplier_id":
                        supplier_id,

                    "supplier_name":
                        supplier_name,

                    "supplier_type":
                        supplier_type,

                    "currency":
                        currency,

                    "store_id":
                        row["store_id"],

                    "store_name":
                        row["store_name"],

                    "product_id":
                        row["product_id"],

                    "product_name":
                        row["product_name"],

                    "available_stock":
                        int(row["available_stock"]),

                    "stock_min":
                        int(row["stock_min"]),

                    "stock_max":
                        int(row["stock_max"]),

                    "reorder_qty":
                        int(row["reorder_qty"]),

                    "purchase_qty":
                        quantity,

                    "unit_cost_ars":
                        unit_cost,

                    "total_cost_ars":
                        total_cost,

                    "purchase_status":
                        status

                }

            )

            line_counter += 1

        order_counter += 1

    purchase_orders = pd.DataFrame(
        purchase_orders
    )

    logging.info(

        f"Purchase order lines: "
        f"{len(purchase_orders)}"

    )

    logging.info(

        f"Purchase orders created: "
        f"{purchase_orders['purchase_order_id'].nunique()}"

    )

    return purchase_orders


# =====================================================
# Summary
# =====================================================

def print_summary(df):

    print()

    print("=" * 40)
    print("JUNE RETAIL - PURCHASE ENGINE")
    print("=" * 40)

    print(
        f"Purchase Orders:      "
        f"{df['purchase_order_id'].nunique():>8,}"
    )

    print(
        f"Purchase Lines:       "
        f"{len(df):>8,}"
    )

    print(
        f"Suppliers:            "
        f"{df['supplier_id'].nunique():>8,}"
    )

    print(
        f"Products Purchased:   "
        f"{df['product_id'].nunique():>8,}"
    )

    print(
        f"Stores:               "
        f"{df['store_id'].nunique():>8,}"
    )

    print(
        f"Units Purchased:      "
        f"{df['purchase_qty'].sum():>8,}"
    )

    print(
        f"Purchase Value ARS:   "
        f"{df['total_cost_ars'].sum():>15,.2f}"
    )

    print()

    print("Purchase Status:")

    print(

        df["purchase_status"]
        .value_counts()

    )

    print()

    print("Suppliers:")

    print(

        df.groupby(
            "supplier_name"
        )["total_cost_ars"]
        .sum()
        .sort_values(
            ascending=False
        )

    )

# =====================================================
# Export Results
# =====================================================

def export_results(df):
    """
    Export purchase orders to CSV.
    """

    save_csv(
        df,
        OUTPUT_FILE
    )

    logging.info(
        f"Purchase orders exported to: {OUTPUT_FILE}"
    )


# =====================================================
# Final Validation
# =====================================================

def validate_purchase_orders(df):
    """
    Validate generated purchase orders.
    """

    if df.empty:
        raise ValueError(
            "No purchase orders were generated."
        )

    if df["purchase_order_id"].isna().any():
        raise ValueError(
            "Missing purchase_order_id."
        )

    if df["supplier_id"].isna().any():
        raise ValueError(
            "Missing supplier_id."
        )

    if df["product_id"].isna().any():
        raise ValueError(
            "Missing product_id."
        )

    if (df["purchase_qty"] <= 0).any():
        raise ValueError(
            "Invalid purchase quantity."
        )

    if (df["unit_cost_ars"] <= 0).any():
        raise ValueError(
            "Invalid unit cost."
        )

    if (df["total_cost_ars"] <= 0).any():
        raise ValueError(
            "Invalid purchase value."
        )

    logging.info(
        "Purchase order validation completed."
    )


# =====================================================
# Main
# =====================================================

def main():

    logging.info(
        "Starting Purchase Engine..."
    )

    inventory, products, suppliers = load_data()

    validate_sources(
        inventory,
        products,
        suppliers
    )

    purchase_data = prepare_purchase_dataset(
        inventory,
        products,
        suppliers
    )

    purchase_orders = generate_purchase_orders(
        purchase_data
    )

    validate_purchase_orders(
        purchase_orders
    )

    export_results(
        purchase_orders
    )

    print_summary(
        purchase_orders
    )

    logging.info(
        "Purchase Engine finished successfully."
    )


# =====================================================
# Run
# =====================================================

if __name__ == "__main__":
    main()
