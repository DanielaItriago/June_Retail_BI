"""
=================================================
June Retail BI Platform

Module:
Pricing Engine

Author:
Daniela Itriago

Version:
1.0.1

Description:
Calculates product costs, currency conversion,
pricing strategy, margins and sale prices.
=================================================
"""

# Standard Library Imports
import logging

# Third-Party Imports
import pandas as pd

# Local Imports
from src.config.paths import MASTER_DIR, PROCESSED_DIR
from src.config.constants import ARS
from src.utils.helpers import load_csv, save_csv
from src.utils.calculations import calculate_margin, calculate_sale_price
from src.utils.validators import (
    validate_fx_rate,
    validate_product,
    validate_supplier,
)


# ============================
# Configuration
# ============================

PRODUCT_FILE = PROCESSED_DIR / "dim_productos.csv"
SUPPLIER_FILE = PROCESSED_DIR / "dim_proveedores.csv"
FX_FILE = MASTER_DIR / "fx_rates.csv"
CATEGORY_PRICING_FILE = MASTER_DIR / "category_pricing.csv"

OUTPUT_FILE = PROCESSED_DIR / "dim_productos_pricing.csv"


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
    Load and validate all datasets required by the Pricing Engine.
    """
    logging.info("Loading product data...")
    products = load_csv(PRODUCT_FILE)

    logging.info("Loading supplier data...")
    suppliers = load_csv(SUPPLIER_FILE)

    logging.info("Loading FX rates...")
    fx_rates = load_csv(FX_FILE)

    logging.info("Loading category pricing rules...")
    category_pricing = load_csv(CATEGORY_PRICING_FILE)

    validate_product(products)
    validate_supplier(suppliers)
    validate_fx_rate(fx_rates)

    required_category_columns = {
        "category_id",
        "margin_pct",
        "tax_rate",
    }

    missing_category_columns = (
        required_category_columns - set(category_pricing.columns)
    )

    if missing_category_columns:
        raise ValueError(
            "Missing category pricing columns: "
            f"{sorted(missing_category_columns)}"
        )

    if products.empty:
        raise ValueError(
            "dim_productos.csv is empty. Run "
            "'python -m src.master_data.06_generate_product_catalog' first."
        )

    return products, suppliers, fx_rates, category_pricing


# ============================
# Business Logic
# ============================

def get_fx_rate(fx_rates, currency):
    """
    Return the active exchange rate for the supplied currency.
    """
    currency = str(currency).strip().upper()

    if currency == ARS:
        return 1.0

    matches = fx_rates.loc[
        fx_rates["currency"].astype(str).str.strip().str.upper() == currency
    ].copy()

    if "status" in matches.columns:
        active_matches = matches.loc[
            matches["status"]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(["activa", "activo"])
        ]

        if not active_matches.empty:
            matches = active_matches

    if matches.empty:
        raise ValueError(
            f"No FX rate found for currency: {currency}"
        )

    rate = pd.to_numeric(
        matches["rate_to_ars"],
        errors="coerce",
    ).dropna()

    if rate.empty:
        raise ValueError(
            f"Invalid FX rate for currency: {currency}"
        )

    if len(rate) > 1:
        logging.warning(
            "Multiple FX rates found for %s. Using the first valid rate.",
            currency,
        )

    return float(rate.iloc[0])


def apply_pricing_rules(
    products,
    suppliers,
    fx_rates,
    category_pricing,
):
    """
    Apply supplier currency, exchange rates and category margins.
    """
    logging.info("Applying pricing rules...")

    supplier_columns = [
        "supplier_id",
        "supplier_type",
        "currency",
    ]

    df = products.merge(
        suppliers[supplier_columns],
        on="supplier_id",
        how="left",
        validate="many_to_one",
    )

    df = df.merge(
        category_pricing[
            ["category_id", "margin_pct", "tax_rate"]
        ],
        on="category_id",
        how="left",
        validate="many_to_one",
        suffixes=("", "_pricing"),
    )

    missing_suppliers = df["currency"].isna()

    if missing_suppliers.any():
        supplier_ids = (
            df.loc[missing_suppliers, "supplier_id"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        raise ValueError(
            "Products with supplier data not found: "
            f"{supplier_ids}"
        )

    missing_pricing = df["margin_pct"].isna()

    if missing_pricing.any():
        category_ids = (
            df.loc[missing_pricing, "category_id"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        raise ValueError(
            "Categories without pricing rules: "
            f"{category_ids}"
        )

    if "unit_cost" not in df.columns:
        raise ValueError(
            "dim_productos.csv must contain the column 'unit_cost'."
        )

    df["cost_currency"] = (
        df["currency"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    df["unit_cost_original"] = pd.to_numeric(
        df["unit_cost"],
        errors="coerce",
    )

    invalid_costs = df["unit_cost_original"].isna()

    if invalid_costs.any():
        invalid_products = (
            df.loc[
                invalid_costs,
                ["product_id", "product_name", "unit_cost"],
            ]
            .to_dict("records")
        )

        raise ValueError(
            "Products with invalid unit_cost values: "
            f"{invalid_products[:10]}"
        )

    if (df["unit_cost_original"] < 0).any():
        raise ValueError(
            "Negative product costs are not allowed."
        )

    df["margin_pct"] = pd.to_numeric(
        df["margin_pct"],
        errors="coerce",
    )

    invalid_margins = df["margin_pct"].isna()

    if invalid_margins.any():
        category_ids = (
            df.loc[invalid_margins, "category_id"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        raise ValueError(
            "Invalid margins for categories: "
            f"{category_ids}"
        )

    df["tax_rate"] = pd.to_numeric(
        df["tax_rate"],
        errors="coerce",
    )

    if df["tax_rate"].isna().any():
        category_ids = (
            df.loc[df["tax_rate"].isna(), "category_id"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        raise ValueError(
            "Invalid tax rates for categories: "
            f"{category_ids}"
        )

    df["fx_rate"] = df["cost_currency"].apply(
        lambda currency: get_fx_rate(
            fx_rates,
            currency,
        )
    )

    df["fx_rate"] = pd.to_numeric(
        df["fx_rate"],
        errors="coerce",
    )

    if df["fx_rate"].isna().any():
        currencies = (
            df.loc[df["fx_rate"].isna(), "cost_currency"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        raise ValueError(
            "Invalid FX rates for currencies: "
            f"{currencies}"
        )

    df["unit_cost_ars"] = (
        df["unit_cost_original"] * df["fx_rate"]
    ).round(2)

    df["sale_price_ars"] = df.apply(
        lambda row: calculate_sale_price(
            row["unit_cost_ars"],
            row["margin_pct"],
        ),
        axis=1,
    )

    df["gross_margin_pct"] = df.apply(
        lambda row: calculate_margin(
            row["unit_cost_ars"],
            row["sale_price_ars"],
        ),
        axis=1,
    )

    if "tax_rate_pricing" in df.columns:
        df = df.drop(columns=["tax_rate_pricing"])

    return df


# ============================
# Export
# ============================

def export_results(df):
    """
    Export the complete pricing dataset.
    """
    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    save_csv(
        df,
        OUTPUT_FILE,
    )

    logging.info(
        "Pricing dataset exported to: %s",
        OUTPUT_FILE,
    )


def print_summary(df):
    """
    Print a compact execution summary.
    """
    imported_products = (
        df["cost_currency"]
        .eq("USD")
        .sum()
    )

    national_products = (
        df["cost_currency"]
        .eq("ARS")
        .sum()
    )

    print("\n========================================")
    print("JUNE RETAIL - PRICING ENGINE")
    print("========================================")
    print(f"Products processed:       {len(df)}")
    print(f"Products in ARS:          {national_products}")
    print(f"Products in USD:          {imported_products}")
    print(
        "Average sale price ARS:  "
        f"{df['sale_price_ars'].mean():,.2f}"
    )
    print(
        "Average gross margin:    "
        f"{df['gross_margin_pct'].mean():.2%}"
    )
    print(f"Output file:              {OUTPUT_FILE}")


# ============================
# Main
# ============================

def main():
    """
    Execute the Pricing Engine.
    """
    logging.info("Starting Pricing Engine...")

    products, suppliers, fx_rates, category_pricing = load_data()

    pricing_df = apply_pricing_rules(
        products,
        suppliers,
        fx_rates,
        category_pricing,
    )

    export_results(pricing_df)
    print_summary(pricing_df)

    logging.info(
        "Pricing Engine finished successfully."
    )


# ============================
# Run
# ============================

if __name__ == "__main__":
    main()