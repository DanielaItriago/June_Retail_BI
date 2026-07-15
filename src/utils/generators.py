import random
import string
from datetime import datetime


def generate_sku(category_code="GEN"):
    """
    Generate a unique SKU.
    Example:
    ELE-8F4K2A
    """
    random_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"{category_code}-{random_code}"


def generate_barcode():
    """
    Generate a random 13-digit barcode.
    """
    return ''.join(random.choices(string.digits, k=13))


def generate_product_name(brand, model):
    """
    Generate a product name.
    """
    return f"{brand} {model}"


def generate_invoice_number():
    """
    Generate invoice number.
    Example:
    INV-20260625-000123
    """
    today = datetime.now().strftime("%Y%m%d")
    sequence = random.randint(100000, 999999)

    return f"INV-{today}-{sequence}"