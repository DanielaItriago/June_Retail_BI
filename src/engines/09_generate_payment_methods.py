"""
=================================================
June Retail BI Platform

Module:
Payment Methods Generator

Author:
Daniela Itriago

Version:
1.0.0

Description:
Generates the payment methods dimension used
by the Sales Engine.
=================================================
"""

import logging
import pandas as pd

from src.config.paths import PROCESSED_DIR
from src.utils.helpers import save_csv

OUTPUT_FILE = PROCESSED_DIR / "dim_payment_methods.csv"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def generate_payment_methods():
    """
    Generate payment methods dimension.
    """

    data = [

        {
            "payment_method_id": "PM001",
            "payment_method": "Cash",
            "category": "Cash",
            "installments": 1,
            "processing_fee_pct": 0.00,
            "status": "Active"
        },

        {
            "payment_method_id": "PM002",
            "payment_method": "Debit Card",
            "category": "Card",
            "installments": 1,
            "processing_fee_pct": 1.20,
            "status": "Active"
        },

        {
            "payment_method_id": "PM003",
            "payment_method": "Visa Credit",
            "category": "Credit Card",
            "installments": 1,
            "processing_fee_pct": 2.50,
            "status": "Active"
        },

        {
            "payment_method_id": "PM004",
            "payment_method": "Mastercard Credit",
            "category": "Credit Card",
            "installments": 3,
            "processing_fee_pct": 3.20,
            "status": "Active"
        },

        {
            "payment_method_id": "PM005",
            "payment_method": "Bank Transfer",
            "category": "Transfer",
            "installments": 1,
            "processing_fee_pct": 0.80,
            "status": "Active"
        },

        {
            "payment_method_id": "PM006",
            "payment_method": "Mercado Pago",
            "category": "Digital Wallet",
            "installments": 1,
            "processing_fee_pct": 2.90,
            "status": "Active"
        },

        {
            "payment_method_id": "PM007",
            "payment_method": "MODO",
            "category": "Digital Wallet",
            "installments": 1,
            "processing_fee_pct": 2.20,
            "status": "Active"
        },

        {
            "payment_method_id": "PM008",
            "payment_method": "American Express",
            "category": "Credit Card",
            "installments": 6,
            "processing_fee_pct": 4.00,
            "status": "Active"
        }

    ]

    return pd.DataFrame(data)


def export_payment_methods(df):

    save_csv(df, OUTPUT_FILE)

    logging.info(
        "Payment methods exported to %s",
        OUTPUT_FILE
    )


def print_summary(df):

    print("\n========================================")
    print("JUNE RETAIL - PAYMENT METHODS")
    print("========================================")

    print(f"Payment Methods: {len(df)}")

    print("\nCategories:")

    print(
        df["category"]
        .value_counts()
        .to_string()
    )

    print(f"\nOutput file: {OUTPUT_FILE}")


def main():

    logging.info(
        "Generating payment methods..."
    )

    df = generate_payment_methods()

    export_payment_methods(df)

    print_summary(df)

    logging.info(
        "Payment Method Generator finished successfully."
    )


if __name__ == "__main__":
    main()