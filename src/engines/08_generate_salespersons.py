"""
=================================================
June Retail BI Platform

Module:
Salesperson Generator

Author:
Daniela Itriago

Version:
1.0.0

Description:
Generates the salesperson dimension and assigns
salespeople to June Retail physical stores.
=================================================
"""

# Standard Library Imports
import logging
import random
from datetime import date, timedelta

# Third-Party Imports
import pandas as pd

# Local Imports
from src.config.paths import PROCESSED_DIR
from src.utils.helpers import load_csv, save_csv


# ============================
# Configuration
# ============================

STORE_FILE = PROCESSED_DIR / "dim_tiendas.csv"
OUTPUT_FILE = PROCESSED_DIR / "dim_vendedores.csv"

SALESPERSONS_PER_STORE = 4
RANDOM_SEED = 42


# ============================
# Logging
# ============================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


# ============================
# Master Lists
# ============================

FIRST_NAMES = [
    "María",
    "Juan",
    "Ana",
    "Lucas",
    "Sofía",
    "Martín",
    "Valentina",
    "Nicolás",
    "Camila",
    "Federico",
    "Lucía",
    "Tomás",
    "Carolina",
    "Mateo",
    "Florencia",
    "Santiago",
    "Julieta",
    "Gonzalo",
    "Agustina",
    "Franco",
    "Daniela",
    "Pablo",
    "Victoria",
    "Leandro",
]

LAST_NAMES = [
    "Gómez",
    "Pérez",
    "Rodríguez",
    "Fernández",
    "López",
    "Martínez",
    "Sánchez",
    "Romero",
    "Díaz",
    "Álvarez",
    "Torres",
    "Ruiz",
    "Herrera",
    "Castro",
    "Suárez",
    "Molina",
    "Flores",
    "Medina",
    "Ortiz",
    "Vega",
]


# ============================
# Data Loading
# ============================

def load_stores():
    """
    Load and validate the store dimension.
    """
    logging.info("Loading store data...")

    stores = load_csv(STORE_FILE)

    required_columns = {
        "store_id",
        "store_name",
        "channel",
    }

    missing_columns = (
        required_columns - set(stores.columns)
    )

    if missing_columns:
        raise ValueError(
            "Missing store columns: "
            f"{sorted(missing_columns)}"
        )

    if stores.empty:
        raise ValueError(
            "dim_tiendas.csv is empty. "
            "Run the Master Data Loader first."
        )

    return stores


def get_physical_stores(stores):
    """
    Return only physical retail stores.
    """
    channel_normalized = (
        stores["channel"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    physical_stores = stores.loc[
        channel_normalized.str.contains(
            "tienda",
            na=False,
        )
    ].copy()

    if physical_stores.empty:
        raise ValueError(
            "No physical stores were found in dim_tiendas.csv."
        )

    return physical_stores


# ============================
# Helper Functions
# ============================

def generate_hire_date():
    """
    Generate a hire date between 2021 and today.
    """
    start_date = date(2021, 1, 1)
    end_date = date.today()

    total_days = (
        end_date - start_date
    ).days

    return start_date + timedelta(
        days=random.randint(0, total_days)
    )


def generate_sales_target():
    """
    Generate a realistic monthly sales target in ARS.
    """
    return random.randrange(
        8_000_000,
        20_000_001,
        500_000,
    )


def generate_commission_pct():
    """
    Generate salesperson commission percentage.
    """
    return random.choice([
        1.0,
        1.25,
        1.5,
        1.75,
        2.0,
    ])


def generate_email(
    first_name,
    last_name,
    salesperson_id,
):
    """
    Generate a corporate fictional email.
    """
    first = (
        first_name
        .lower()
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
    )

    last = (
        last_name
        .lower()
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
    )

    return (
        f"{first}.{last}."
        f"{salesperson_id.lower()}"
        "@juneretail.com"
    )


# ============================
# Salesperson Generation
# ============================

def generate_salespersons(
    physical_stores,
):
    """
    Generate salespeople for every physical store.
    """
    logging.info(
        "Generating salespeople for %s physical stores...",
        len(physical_stores),
    )

    random.seed(RANDOM_SEED)

    salesperson_records = []
    salesperson_sequence = 1

    for _, store in physical_stores.iterrows():

        for _ in range(
            SALESPERSONS_PER_STORE
        ):
            salesperson_id = (
                f"SP{salesperson_sequence:04d}"
            )

            first_name = random.choice(
                FIRST_NAMES
            )

            last_name = random.choice(
                LAST_NAMES
            )

            hire_date = generate_hire_date()

            salesperson_records.append({
                "salesperson_id": salesperson_id,
                "first_name": first_name,
                "last_name": last_name,
                "full_name": (
                    f"{first_name} {last_name}"
                ),
                "email": generate_email(
                    first_name=first_name,
                    last_name=last_name,
                    salesperson_id=salesperson_id,
                ),
                "store_id": store["store_id"],
                "store_name": store["store_name"],
                "hire_date": hire_date.isoformat(),
                "sales_target_ars": (
                    generate_sales_target()
                ),
                "commission_pct": (
                    generate_commission_pct()
                ),
                "status": "Activo",
            })

            salesperson_sequence += 1

    return pd.DataFrame(
        salesperson_records
    )


# ============================
# Validation
# ============================

def validate_salespersons(salespersons):
    """
    Validate the generated salesperson dimension.
    """
    required_columns = {
        "salesperson_id",
        "full_name",
        "email",
        "store_id",
        "sales_target_ars",
        "commission_pct",
        "status",
    }

    missing_columns = (
        required_columns
        - set(salespersons.columns)
    )

    if missing_columns:
        raise ValueError(
            "Missing salesperson columns: "
            f"{sorted(missing_columns)}"
        )

    if salespersons.empty:
        raise ValueError(
            "The salesperson dataset is empty."
        )

    if (
        salespersons["salesperson_id"]
        .duplicated()
        .any()
    ):
        raise ValueError(
            "Duplicate salesperson IDs detected."
        )

    if (
        salespersons["email"]
        .duplicated()
        .any()
    ):
        raise ValueError(
            "Duplicate salesperson emails detected."
        )

    if (
        salespersons["sales_target_ars"]
        .le(0)
        .any()
    ):
        raise ValueError(
            "Sales targets must be greater than zero."
        )

    if (
        salespersons["commission_pct"]
        .le(0)
        .any()
    ):
        raise ValueError(
            "Commission percentages must be greater than zero."
        )

    logging.info(
        "Salesperson validation completed."
    )


# ============================
# Export
# ============================

def export_salespersons(
    salespersons,
):
    """
    Export the salesperson dimension.
    """
    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    save_csv(
        salespersons,
        OUTPUT_FILE,
    )

    logging.info(
        "Salesperson dimension exported to: %s",
        OUTPUT_FILE,
    )


def print_summary(
    salespersons,
):
    """
    Print salesperson generation summary.
    """
    print("\n========================================")
    print("JUNE RETAIL - SALESPERSON GENERATOR")
    print("========================================")
    print(
        f"Salespeople generated:     "
        f"{len(salespersons):,}"
    )
    print(
        f"Physical stores covered:  "
        f"{salespersons['store_id'].nunique()}"
    )
    print(
        f"Average sales target ARS:  "
        f"{salespersons['sales_target_ars'].mean():,.2f}"
    )
    print(
        f"Average commission:        "
        f"{salespersons['commission_pct'].mean():.2f}%"
    )

    print("\nSalespeople by store:")
    print(
        salespersons["store_name"]
        .value_counts()
        .to_string()
    )

    print(
        f"\nOutput file: {OUTPUT_FILE}"
    )


# ============================
# Main
# ============================

def main():
    """
    Execute the Salesperson Generator.
    """
    logging.info(
        "Starting Salesperson Generator..."
    )

    stores = load_stores()

    physical_stores = get_physical_stores(
        stores
    )

    salespersons = generate_salespersons(
        physical_stores
    )

    validate_salespersons(
        salespersons
    )

    export_salespersons(
        salespersons
    )

    print_summary(
        salespersons
    )

    logging.info(
        "Salesperson Generator "
        "finished successfully."
    )


# ============================
# Run
# ============================

if __name__ == "__main__":
    main()