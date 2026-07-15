"""
=================================================
June Retail BI Platform

Module:
Inventory Engine

Author:
Daniela Itriago

Version:
1.0.0

Description:
Generates and evaluates inventory by product
and location, including available stock,
reserved stock, inventory valuation and
replenishment recommendations.
=================================================
"""

# Standard Library Imports
import logging
import random
from datetime import datetime

# Third-Party Imports
import pandas as pd

# Local Imports
from src.config.paths import PROCESSED_DIR
from src.config.constants import (
    ECOMMERCE,
    PHYSICAL_STORE,
    WAREHOUSE,
)
from src.utils.helpers import load_csv, save_csv
from src.utils.calculations import calculate_inventory_value


# ============================
# Configuration
# ============================

PRODUCT_FILE = PROCESSED_DIR / "dim_productos_pricing.csv"
STORE_FILE = PROCESSED_DIR / "dim_tiendas.csv"
OUTPUT_FILE = PROCESSED_DIR / "fact_inventory.csv"

RANDOM_SEED = 42


# ============================
# Logging
# ============================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


# ============================
# Data Loading
# ============================

def load_data():
    """
    Load and validate product and store datasets.
    """
    logging.info("Loading product pricing data...")
    products = load_csv(PRODUCT_FILE)

    logging.info("Loading store data...")
    stores = load_csv(STORE_FILE)

    required_product_columns = {
        "product_id",
        "sku",
        "product_name",
        "category_id",
        "unit_cost_ars",
        "sale_price_ars",
        "stock_min",
        "stock_max",
        "reorder_qty",
    }

    required_store_columns = {
        "store_id",
        "store_name",
        "channel",
    }

    missing_product_columns = (
        required_product_columns - set(products.columns)
    )

    if missing_product_columns:
        raise ValueError(
            "Missing product columns: "
            f"{sorted(missing_product_columns)}"
        )

    missing_store_columns = (
        required_store_columns - set(stores.columns)
    )

    if missing_store_columns:
        raise ValueError(
            "Missing store columns: "
            f"{sorted(missing_store_columns)}"
        )

    if products.empty:
        raise ValueError(
            "dim_productos_pricing.csv is empty. "
            "Run the Pricing Engine first."
        )

    if stores.empty:
        raise ValueError(
            "dim_tiendas.csv is empty. "
            "Run the Master Data Loader first."
        )

    return products, stores


# ============================
# Inventory Generation
# ============================

def generate_initial_stock(channel, stock_min, stock_max):
    """
    Generate initial stock according to the location type.
    """
    stock_min = int(stock_min)
    stock_max = int(stock_max)

    if channel == WAREHOUSE:
        lower_limit = max(stock_min * 3, 50)
        upper_limit = max(stock_max, lower_limit)

    elif channel == ECOMMERCE:
        lower_limit = max(stock_min, 10)
        upper_limit = max(int(stock_max * 0.60), lower_limit)

    elif channel == PHYSICAL_STORE:
        lower_limit = max(int(stock_min * 0.50), 0)
        upper_limit = max(int(stock_max * 0.40), lower_limit)

    else:
        lower_limit = 0
        upper_limit = max(stock_max, 1)

    return random.randint(lower_limit, upper_limit)


def calculate_stock_status(
    available_stock,
    stock_min,
    stock_max,
):
    """
    Classify inventory status according to stock levels.
    """
    if available_stock <= 0:
        return "Sin Stock"

    if available_stock <= stock_min:
        return "Stock Bajo"

    if available_stock >= stock_max:
        return "Sobrestock"

    return "Stock Normal"


def calculate_suggested_reorder(
    available_stock,
    stock_min,
    stock_max,
    reorder_qty,
):
    """
    Calculate suggested replenishment quantity.
    """
    if available_stock > stock_min:
        return 0

    quantity_to_max = max(
        int(stock_max) - int(available_stock),
        0,
    )

    return max(
        quantity_to_max,
        int(reorder_qty),
    )


def generate_inventory(products, stores):
    """
    Generate inventory records for every product and location.
    """
    logging.info("Generating inventory records...")

    random.seed(RANDOM_SEED)

    inventory_records = []
    inventory_sequence = 1
    execution_timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    for _, product in products.iterrows():
        for _, store in stores.iterrows():

            stock_on_hand = generate_initial_stock(
                channel=store["channel"],
                stock_min=product["stock_min"],
                stock_max=product["stock_max"],
            )

            reserved_stock = random.randint(
                0,
                min(stock_on_hand, 10),
            )

            stock_in_transit = random.randint(0, 20)

            available_stock = max(
                stock_on_hand - reserved_stock,
                0,
            )

            stock_status = calculate_stock_status(
                available_stock=available_stock,
                stock_min=product["stock_min"],
                stock_max=product["stock_max"],
            )

            suggested_reorder_qty = (
                calculate_suggested_reorder(
                    available_stock=available_stock,
                    stock_min=product["stock_min"],
                    stock_max=product["stock_max"],
                    reorder_qty=product["reorder_qty"],
                )
            )

            inventory_value_ars = (
                calculate_inventory_value(
                    stock_quantity=stock_on_hand,
                    unit_cost=product["unit_cost_ars"],
                )
            )

            inventory_records.append({
                "inventory_id": (
                    f"INV{inventory_sequence:06d}"
                ),
                "product_id": product["product_id"],
                "sku": product["sku"],
                "product_name": product["product_name"],
                "category_id": product["category_id"],
                "store_id": store["store_id"],
                "store_name": store["store_name"],
                "channel": store["channel"],
                "stock_on_hand": stock_on_hand,
                "reserved_stock": reserved_stock,
                "stock_in_transit": stock_in_transit,
                "available_stock": available_stock,
                "stock_min": int(product["stock_min"]),
                "stock_max": int(product["stock_max"]),
                "reorder_qty": int(product["reorder_qty"]),
                "suggested_reorder_qty": (
                    suggested_reorder_qty
                ),
                "unit_cost_ars": round(
                    float(product["unit_cost_ars"]),
                    2,
                ),
                "sale_price_ars": round(
                    float(product["sale_price_ars"]),
                    2,
                ),
                "inventory_value_ars": (
                    inventory_value_ars
                ),
                "stock_status": stock_status,
                "last_update": execution_timestamp,
            })

            inventory_sequence += 1

    return pd.DataFrame(inventory_records)


# ============================
# Export
# ============================

def export_results(inventory_df):
    """
    Export inventory fact table.
    """
    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    save_csv(
        inventory_df,
        OUTPUT_FILE,
    )

    logging.info(
        "Inventory dataset exported to: %s",
        OUTPUT_FILE,
    )


def print_summary(inventory_df):
    """
    Print inventory execution summary.
    """
    total_stock = inventory_df[
        "stock_on_hand"
    ].sum()

    available_stock = inventory_df[
        "available_stock"
    ].sum()

    inventory_value = inventory_df[
        "inventory_value_ars"
    ].sum()

    low_stock_records = (
        inventory_df["stock_status"]
        .eq("Stock Bajo")
        .sum()
    )

    out_of_stock_records = (
        inventory_df["stock_status"]
        .eq("Sin Stock")
        .sum()
    )

    print("\n========================================")
    print("JUNE RETAIL - INVENTORY ENGINE")
    print("========================================")
    print(
        f"Inventory records:          "
        f"{len(inventory_df):,}"
    )
    print(
        f"Total stock units:          "
        f"{total_stock:,}"
    )
    print(
        f"Available stock units:      "
        f"{available_stock:,}"
    )
    print(
        f"Inventory value ARS:        "
        f"{inventory_value:,.2f}"
    )
    print(
        f"Low-stock records:          "
        f"{low_stock_records:,}"
    )
    print(
        f"Out-of-stock records:       "
        f"{out_of_stock_records:,}"
    )

    print("\nStock status distribution:")
    print(
        inventory_df["stock_status"]
        .value_counts()
        .to_string()
    )

    print(f"\nOutput file: {OUTPUT_FILE}")


# ============================
# Main
# ============================

def main():
    """
    Execute the Inventory Engine.
    """
    logging.info("Starting Inventory Engine...")

    products, stores = load_data()

    inventory_df = generate_inventory(
        products,
        stores,
    )

    export_results(inventory_df)
    print_summary(inventory_df)

    logging.info(
        "Inventory Engine finished successfully."
    )


# ============================
# Run
# ============================

if __name__ == "__main__":
    main()