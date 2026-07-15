import pandas as pd
from datetime import datetime


def load_csv(file_path):
    """
    Load a CSV file into a pandas DataFrame.
    """
    return pd.read_csv(file_path)


def save_csv(dataframe, file_path):
    """
    Save a pandas DataFrame as a CSV file.
    """
    dataframe.to_csv(file_path, index=False)


def current_timestamp():
    """
    Return current timestamp as string.
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def format_currency(value, currency="ARS"):
    """
    Format a numeric value as currency.
    """
    return f"{currency} {value:,.2f}"