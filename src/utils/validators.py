import pandas as pd


def validate_product(df):
    """
    Validate product dataframe.
    """

    required_columns = [
        "product_id",
        "product_name",
        "category_id",
        "supplier_id"
    ]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        raise ValueError(f"Missing product columns: {missing}")

    return True


def validate_supplier(df):
    """
    Validate supplier dataframe.
    """

    required_columns = [
        "supplier_id",
        "supplier_name",
        "currency"
    ]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        raise ValueError(f"Missing supplier columns: {missing}")

    return True


def validate_store(df):
    """
    Validate store dataframe.
    """

    required_columns = [
        "store_id",
        "store_name"
    ]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        raise ValueError(f"Missing store columns: {missing}")

    return True


def validate_fx_rate(df):
    """
    Validate FX Rates table.
    """

    required_columns = [
        "currency",
        "rate_to_ars"
    ]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        raise ValueError(f"Missing FX columns: {missing}")

    return True