def calculate_margin(cost, price):
    """
    Calculate gross margin percentage.
    """
    if price == 0:
        return 0

    return round((price - cost) / price, 4)


def calculate_sale_price(cost, margin_pct):
    """
    Calculate sale price using cost and margin percentage.
    """
    if margin_pct >= 1:
        margin_pct = margin_pct / 100

    if margin_pct >= 1:
        raise ValueError("Margin percentage must be lower than 100%.")

    return round(cost / (1 - margin_pct), 2)


def calculate_tax(amount, tax_rate):
    """
    Calculate tax amount.
    """
    if tax_rate >= 1:
        tax_rate = tax_rate / 100

    return round(amount * tax_rate, 2)


def calculate_inventory_value(stock_quantity, unit_cost):
    """
    Calculate inventory value.
    """
    return round(stock_quantity * unit_cost, 2)


def calculate_discount(amount, discount_pct):
    """
    Calculate discount amount.
    """
    if discount_pct >= 1:
        discount_pct = discount_pct / 100

    return round(amount * discount_pct, 2)