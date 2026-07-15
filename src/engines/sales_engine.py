"""
=================================================
June Retail BI Platform

Module:
Sales Engine

Author:
Daniela Itriago

Version:
1.0.0

Description:
Simulates omnichannel retail sales, validates
inventory availability, generates invoices,
calculates profitability and updates inventory.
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

CUSTOMER_FILE = PROCESSED_DIR / "dim_clientes.csv"
SALESPERSON_FILE = PROCESSED_DIR / "dim_vendedores.csv"
PAYMENT_METHOD_FILE = (
    PROCESSED_DIR / "dim_payment_methods.csv"
)
STORE_FILE = PROCESSED_DIR / "dim_tiendas.csv"
PRODUCT_FILE = (
    PROCESSED_DIR / "dim_productos_pricing.csv"
)
INVENTORY_FILE = (
    PROCESSED_DIR / "fact_inventory.csv"
)

SALES_OUTPUT_FILE = (
    PROCESSED_DIR / "fact_sales.csv"
)
INVOICE_OUTPUT_FILE = (
    PROCESSED_DIR / "fact_invoices.csv"
)
INVENTORY_OUTPUT_FILE = (
    PROCESSED_DIR / "fact_inventory_current.csv"
)

INVOICE_COUNT = 2500
MAX_LINES_PER_INVOICE = 4
RANDOM_SEED = 42

SALES_START_DATE = date(2025, 1, 1)
SALES_END_DATE = date(2026, 6, 30)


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
    Load all datasets required by the Sales Engine.
    """
    logging.info("Loading customer data...")
    customers = load_csv(CUSTOMER_FILE)

    logging.info("Loading salesperson data...")
    salespersons = load_csv(SALESPERSON_FILE)

    logging.info("Loading payment methods...")
    payment_methods = load_csv(
        PAYMENT_METHOD_FILE
    )

    logging.info("Loading store data...")
    stores = load_csv(STORE_FILE)

    logging.info("Loading product pricing data...")
    products = load_csv(PRODUCT_FILE)

    logging.info("Loading inventory data...")
    inventory = load_csv(INVENTORY_FILE)

    datasets = {
        "customers": customers,
        "salespersons": salespersons,
        "payment_methods": payment_methods,
        "stores": stores,
        "products": products,
        "inventory": inventory,
    }

    for dataset_name, dataframe in datasets.items():
        if dataframe.empty:
            raise ValueError(
                f"Dataset '{dataset_name}' is empty."
            )

    return (
        customers,
        salespersons,
        payment_methods,
        stores,
        products,
        inventory,
    )


# ============================
# Validation
# ============================

def validate_columns(
    customers,
    salespersons,
    payment_methods,
    stores,
    products,
    inventory,
):
    """
    Validate required columns in source datasets.
    """
    required_columns = {
        "customers": {
            "customer_id",
            "customer_segment",
            "loyalty_level",
        },
        "salespersons": {
            "salesperson_id",
            "store_id",
        },
        "payment_methods": {
            "payment_method_id",
            "payment_method",
            "processing_fee_pct",
        },
        "stores": {
            "store_id",
            "store_name",
            "channel",
        },
        "products": {
            "product_id",
            "product_name",
            "category_id",
            "unit_cost_ars",
            "sale_price_ars",
        },
        "inventory": {
            "inventory_id",
            "product_id",
            "store_id",
            "stock_on_hand",
            "reserved_stock",
            "available_stock",
            "stock_status",
        },
    }

    datasets = {
        "customers": customers,
        "salespersons": salespersons,
        "payment_methods": payment_methods,
        "stores": stores,
        "products": products,
        "inventory": inventory,
    }

    for dataset_name, columns in required_columns.items():
        missing_columns = (
            columns - set(datasets[dataset_name].columns)
        )

        if missing_columns:
            raise ValueError(
                f"Missing columns in {dataset_name}: "
                f"{sorted(missing_columns)}"
            )

    logging.info(
        "Sales Engine source validation completed."
    )


# ============================
# Helper Functions
# ============================

def generate_sale_date():
    """
    Generate a sale date with basic seasonality.
    """
    total_days = (
        SALES_END_DATE - SALES_START_DATE
    ).days

    while True:
        generated_date = (
            SALES_START_DATE
            + timedelta(
                days=random.randint(0, total_days)
            )
        )

        month_weight = {
            1: 0.85,
            2: 0.80,
            3: 0.95,
            4: 1.00,
            5: 1.10,
            6: 1.00,
            7: 1.05,
            8: 1.20,
            9: 1.00,
            10: 1.15,
            11: 1.35,
            12: 1.55,
        }

        if random.random() <= (
            month_weight[generated_date.month]
            / 1.55
        ):
            return generated_date


def select_customer(customers):
    """
    Select one customer.
    """
    return customers.sample(
        n=1,
        random_state=random.randint(
            1,
            1_000_000,
        ),
    ).iloc[0]


def select_store(stores):
    """
    Select a sales location using channel weights.
    """
    channel_text = (
        stores["channel"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    sales_stores = stores.loc[
        ~channel_text.str.contains(
            "depósito|deposito",
            regex=True,
            na=False,
        )
    ].copy()

    if sales_stores.empty:
        raise ValueError(
            "No valid sales stores were found."
        )

    store_weights = []

    for _, store in sales_stores.iterrows():
        channel = str(
            store["channel"]
        ).strip().lower()

        if (
            "ecommerce" in channel
            or "e-commerce" in channel
            or "online" in channel
        ):
            store_weights.append(35)
        else:
            store_weights.append(65)

    return random.choices(
        population=[
            row
            for _, row in sales_stores.iterrows()
        ],
        weights=store_weights,
        k=1,
    )[0]


def select_salesperson(
    salespersons,
    store_id,
    channel,
):
    """
    Select a salesperson for physical stores.
    Ecommerce sales are assigned to SYSTEM.
    """
    normalized_channel = (
        str(channel)
        .strip()
        .lower()
    )

    if (
        "ecommerce" in normalized_channel
        or "e-commerce" in normalized_channel
        or "online" in normalized_channel
    ):
        return "SYSTEM"

    store_salespersons = salespersons.loc[
        salespersons["store_id"] == store_id
    ]

    if store_salespersons.empty:
        return "UNASSIGNED"

    return random.choice(
        store_salespersons[
            "salesperson_id"
        ].tolist()
    )


def select_payment_method(payment_methods):
    """
    Select a payment method using realistic weights.
    """
    weights_by_method = {
        "Cash": 10,
        "Debit Card": 22,
        "Visa Credit": 22,
        "Mastercard Credit": 16,
        "Bank Transfer": 8,
        "Mercado Pago": 14,
        "MODO": 5,
        "American Express": 3,
    }

    weights = [
        weights_by_method.get(
            payment_method,
            1,
        )
        for payment_method
        in payment_methods["payment_method"]
    ]

    return random.choices(
        population=[
            row
            for _, row
            in payment_methods.iterrows()
        ],
        weights=weights,
        k=1,
    )[0]


def determine_discount_pct(
    loyalty_level,
    customer_segment,
):
    """
    Determine sale discount according to customer profile.
    """
    loyalty_discounts = {
        "Bronze": 0,
        "Silver": 3,
        "Gold": 7,
        "Platinum": 12,
    }

    segment_discounts = {
        "Retail": 0,
        "Business": 4,
        "Wholesale": 8,
    }

    base_discount = (
        loyalty_discounts.get(
            loyalty_level,
            0,
        )
        + segment_discounts.get(
            customer_segment,
            0,
        )
    )

    promotional_discount = random.choices(
        population=[
            0,
            5,
            10,
        ],
        weights=[
            75,
            20,
            5,
        ],
        k=1,
    )[0]

    return min(
        base_discount + promotional_discount,
        20,
    )


def update_stock_status(row):
    """
    Recalculate stock status after sales.
    """
    available_stock = row["available_stock"]
    stock_min = row["stock_min"]
    stock_max = row["stock_max"]

    if available_stock <= 0:
        return "Sin Stock"

    if available_stock <= stock_min:
        return "Stock Bajo"

    if available_stock >= stock_max:
        return "Sobrestock"

    return "Stock Normal"


# ============================
# Sales Generation
# ============================

def generate_sales(
    customers,
    salespersons,
    payment_methods,
    stores,
    products,
    inventory,
):
    """
    Generate sales transactions and update inventory.
    """
    logging.info(
        "Generating %s sales invoices...",
        INVOICE_COUNT,
    )

    random.seed(RANDOM_SEED)

    inventory = inventory.copy()

    numeric_inventory_columns = [
        "stock_on_hand",
        "reserved_stock",
        "available_stock",
        "stock_min",
        "stock_max",
    ]

    for column in numeric_inventory_columns:
        inventory[column] = pd.to_numeric(
            inventory[column],
            errors="raise",
        )

    product_lookup = (
        products
        .set_index("product_id")
        .to_dict("index")
    )

    sales_records = []
    invoice_records = []

    sale_line_sequence = 1
    completed_invoices = 0
    rejected_invoices = 0

    for invoice_sequence in range(
        1,
        INVOICE_COUNT + 1,
    ):
        customer = select_customer(customers)
        store = select_store(stores)
        payment_method = select_payment_method(
            payment_methods
        )

        sale_date = generate_sale_date()

        invoice_id = (
            f"INV{invoice_sequence:07d}"
        )
        sale_id = (
            f"SALE{invoice_sequence:07d}"
        )

        salesperson_id = select_salesperson(
            salespersons=salespersons,
            store_id=store["store_id"],
            channel=store["channel"],
        )

        available_inventory = inventory.loc[
            (inventory["store_id"] == store["store_id"])
            & (inventory["available_stock"] > 0)
        ]

        if available_inventory.empty:
            rejected_invoices += 1
            continue

        requested_lines = random.randint(
            1,
            MAX_LINES_PER_INVOICE,
        )

        line_count = min(
            requested_lines,
            len(available_inventory),
        )

        selected_inventory = (
            available_inventory.sample(
                n=line_count,
                random_state=random.randint(
                    1,
                    1_000_000,
                ),
            )
        )

        invoice_gross_revenue = 0.0
        invoice_discount = 0.0
        invoice_net_revenue = 0.0
        invoice_cost = 0.0
        invoice_gross_profit = 0.0
        invoice_processing_fee = 0.0
        invoice_net_profit = 0.0
        invoice_units = 0

        valid_lines = 0

        for inventory_index, inventory_row \
                in selected_inventory.iterrows():

            product_id = inventory_row[
                "product_id"
            ]

            if product_id not in product_lookup:
                continue

            product = product_lookup[product_id]

            maximum_quantity = min(
                int(
                    inventory.at[
                        inventory_index,
                        "available_stock",
                    ]
                ),
                3,
            )

            if maximum_quantity <= 0:
                continue

            quantity = random.randint(
                1,
                maximum_quantity,
            )

            unit_price = float(
                product["sale_price_ars"]
            )
            unit_cost = float(
                product["unit_cost_ars"]
            )

            gross_revenue = round(
                quantity * unit_price,
                2,
            )

            discount_pct = determine_discount_pct(
                loyalty_level=customer[
                    "loyalty_level"
                ],
                customer_segment=customer[
                    "customer_segment"
                ],
            )

            discount_amount = round(
                gross_revenue
                * discount_pct
                / 100,
                2,
            )

            net_revenue = round(
                gross_revenue
                - discount_amount,
                2,
            )

            total_cost = round(
                quantity * unit_cost,
                2,
            )

            gross_profit = round(
                net_revenue - total_cost,
                2,
            )

            fee_pct = float(
                payment_method[
                    "processing_fee_pct"
                ]
            )

            processing_fee = round(
                net_revenue
                * fee_pct
                / 100,
                2,
            )

            net_profit = round(
                gross_profit
                - processing_fee,
                2,
            )

            inventory.at[
                inventory_index,
                "stock_on_hand",
            ] -= quantity

            inventory.at[
                inventory_index,
                "available_stock",
            ] -= quantity

            inventory.at[
                inventory_index,
                "inventory_value_ars",
            ] = round(
                inventory.at[
                    inventory_index,
                    "stock_on_hand",
                ]
                * unit_cost,
                2,
            )

            sales_records.append({
                "sale_line_id": (
                    f"SL{sale_line_sequence:08d}"
                ),
                "sale_id": sale_id,
                "invoice_id": invoice_id,
                "sale_date": (
                    sale_date.isoformat()
                ),
                "customer_id": customer[
                    "customer_id"
                ],
                "store_id": store["store_id"],
                "channel": store["channel"],
                "salesperson_id": salesperson_id,
                "payment_method_id": (
                    payment_method[
                        "payment_method_id"
                    ]
                ),
                "product_id": product_id,
                "category_id": product[
                    "category_id"
                ],
                "quantity": quantity,
                "unit_price_ars": unit_price,
                "gross_revenue_ars": (
                    gross_revenue
                ),
                "discount_pct": discount_pct,
                "discount_amount_ars": (
                    discount_amount
                ),
                "net_revenue_ars": net_revenue,
                "unit_cost_ars": unit_cost,
                "total_cost_ars": total_cost,
                "gross_profit_ars": (
                    gross_profit
                ),
                "processing_fee_pct": fee_pct,
                "processing_fee_ars": (
                    processing_fee
                ),
                "net_profit_ars": net_profit,
            })

            invoice_gross_revenue += gross_revenue
            invoice_discount += discount_amount
            invoice_net_revenue += net_revenue
            invoice_cost += total_cost
            invoice_gross_profit += gross_profit
            invoice_processing_fee += processing_fee
            invoice_net_profit += net_profit
            invoice_units += quantity

            valid_lines += 1
            sale_line_sequence += 1

        if valid_lines == 0:
            rejected_invoices += 1
            continue

        invoice_records.append({
            "invoice_id": invoice_id,
            "sale_id": sale_id,
            "invoice_date": (
                sale_date.isoformat()
            ),
            "customer_id": customer[
                "customer_id"
            ],
            "store_id": store["store_id"],
            "channel": store["channel"],
            "salesperson_id": salesperson_id,
            "payment_method_id": (
                payment_method[
                    "payment_method_id"
                ]
            ),
            "line_count": valid_lines,
            "units_sold": invoice_units,
            "gross_revenue_ars": round(
                invoice_gross_revenue,
                2,
            ),
            "discount_amount_ars": round(
                invoice_discount,
                2,
            ),
            "net_revenue_ars": round(
                invoice_net_revenue,
                2,
            ),
            "total_cost_ars": round(
                invoice_cost,
                2,
            ),
            "gross_profit_ars": round(
                invoice_gross_profit,
                2,
            ),
            "processing_fee_ars": round(
                invoice_processing_fee,
                2,
            ),
            "net_profit_ars": round(
                invoice_net_profit,
                2,
            ),
            "invoice_status": "Completed",
        })

        completed_invoices += 1

    inventory["stock_status"] = inventory.apply(
        update_stock_status,
        axis=1,
    )

    inventory["last_update"] = (
        SALES_END_DATE.isoformat()
    )

    sales_df = pd.DataFrame(
        sales_records
    )

    invoices_df = pd.DataFrame(
        invoice_records
    )

    logging.info(
        "Completed invoices: %s",
        completed_invoices,
    )

    logging.info(
        "Rejected invoices: %s",
        rejected_invoices,
    )

    return (
        sales_df,
        invoices_df,
        inventory,
    )


# ============================
# Export
# ============================

def export_results(
    sales,
    invoices,
    inventory,
):
    """
    Export sales, invoices and updated inventory.
    """
    save_csv(
        sales,
        SALES_OUTPUT_FILE,
    )

    save_csv(
        invoices,
        INVOICE_OUTPUT_FILE,
    )

    save_csv(
        inventory,
        INVENTORY_OUTPUT_FILE,
    )

    logging.info(
        "Sales exported to: %s",
        SALES_OUTPUT_FILE,
    )

    logging.info(
        "Invoices exported to: %s",
        INVOICE_OUTPUT_FILE,
    )

    logging.info(
        "Updated inventory exported to: %s",
        INVENTORY_OUTPUT_FILE,
    )


def print_summary(
    sales,
    invoices,
    inventory,
):
    """
    Print Sales Engine execution summary.
    """
    total_units = sales["quantity"].sum()
    net_revenue = sales[
        "net_revenue_ars"
    ].sum()
    gross_profit = sales[
        "gross_profit_ars"
    ].sum()
    net_profit = sales[
        "net_profit_ars"
    ].sum()

    average_ticket = (
        invoices["net_revenue_ars"].mean()
    )

    remaining_stock = inventory[
        "available_stock"
    ].sum()

    print("\n========================================")
    print("JUNE RETAIL - SALES ENGINE")
    print("========================================")
    print(
        f"Invoices generated:       "
        f"{len(invoices):,}"
    )
    print(
        f"Sales lines generated:    "
        f"{len(sales):,}"
    )
    print(
        f"Units sold:               "
        f"{total_units:,}"
    )
    print(
        f"Net revenue ARS:          "
        f"{net_revenue:,.2f}"
    )
    print(
        f"Gross profit ARS:         "
        f"{gross_profit:,.2f}"
    )
    print(
        f"Net profit ARS:           "
        f"{net_profit:,.2f}"
    )
    print(
        f"Average ticket ARS:       "
        f"{average_ticket:,.2f}"
    )
    print(
        f"Remaining stock units:    "
        f"{remaining_stock:,}"
    )

    print("\nInvoices by channel:")
    print(
        invoices["channel"]
        .value_counts()
        .to_string()
    )

    print(
        f"\nSales output: {SALES_OUTPUT_FILE}"
    )
    print(
        f"Invoice output: {INVOICE_OUTPUT_FILE}"
    )
    print(
        "Updated inventory: "
        f"{INVENTORY_OUTPUT_FILE}"
    )


# ============================
# Main
# ============================

def main():
    """
    Execute the Sales Engine.
    """
    logging.info("Starting Sales Engine...")

    (
        customers,
        salespersons,
        payment_methods,
        stores,
        products,
        inventory,
    ) = load_data()

    validate_columns(
        customers,
        salespersons,
        payment_methods,
        stores,
        products,
        inventory,
    )

    (
        sales,
        invoices,
        updated_inventory,
    ) = generate_sales(
        customers,
        salespersons,
        payment_methods,
        stores,
        products,
        inventory,
    )

    if sales.empty or invoices.empty:
        raise ValueError(
            "The Sales Engine did not generate "
            "valid transactions."
        )

    export_results(
        sales,
        invoices,
        updated_inventory,
    )

    print_summary(
        sales,
        invoices,
        updated_inventory,
    )

    logging.info(
        "Sales Engine finished successfully."
    )


# ============================
# Run
# ============================

if __name__ == "__main__":
    main()