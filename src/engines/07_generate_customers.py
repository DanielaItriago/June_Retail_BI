"""
=================================================
June Retail BI Platform

Module:
Customer Generator

Author:
Daniela Itriago

Version:
1.0.0

Description:
Generates a realistic customer dimension for
the June Retail sales and analytics processes.
=================================================
"""

# Standard Library Imports
import logging
import random
import re
import unicodedata
from datetime import date, timedelta

# Third-Party Imports
import pandas as pd

# Local Imports
from src.config.paths import PROCESSED_DIR
from src.utils.helpers import save_csv


# ============================
# Configuration
# ============================

OUTPUT_FILE = PROCESSED_DIR / "dim_clientes.csv"

CUSTOMER_COUNT = 500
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

FEMALE_NAMES = [
    "María",
    "Ana",
    "Sofía",
    "Valentina",
    "Camila",
    "Lucía",
    "Martina",
    "Daniela",
    "Carolina",
    "Gabriela",
    "Paula",
    "Florencia",
    "Julieta",
    "Victoria",
    "Antonella",
    "Micaela",
    "Agustina",
    "Romina",
    "Natalia",
    "Laura",
]

MALE_NAMES = [
    "Juan",
    "Martín",
    "Lucas",
    "Nicolás",
    "Santiago",
    "Mateo",
    "Joaquín",
    "Tomás",
    "Franco",
    "Facundo",
    "Diego",
    "Pablo",
    "Federico",
    "Andrés",
    "Gonzalo",
    "Sebastián",
    "Manuel",
    "Alejandro",
    "Matías",
    "Leandro",
]

LAST_NAMES = [
    "González",
    "Rodríguez",
    "Fernández",
    "López",
    "Martínez",
    "Pérez",
    "Gómez",
    "Sánchez",
    "Romero",
    "Díaz",
    "Álvarez",
    "Ruiz",
    "Torres",
    "Ramírez",
    "Flores",
    "Acosta",
    "Benítez",
    "Medina",
    "Herrera",
    "Castro",
    "Suárez",
    "Molina",
    "Ortiz",
    "Silva",
    "Vega",
]

LOCATIONS = [
    {
        "city": "Córdoba",
        "province": "Córdoba",
        "area_code": "351",
        "weight": 45,
    },
    {
        "city": "Villa María",
        "province": "Córdoba",
        "area_code": "353",
        "weight": 12,
    },
    {
        "city": "Río Cuarto",
        "province": "Córdoba",
        "area_code": "358",
        "weight": 12,
    },
    {
        "city": "San Francisco",
        "province": "Córdoba",
        "area_code": "3564",
        "weight": 8,
    },
    {
        "city": "Villa Carlos Paz",
        "province": "Córdoba",
        "area_code": "3541",
        "weight": 9,
    },
    {
        "city": "Alta Gracia",
        "province": "Córdoba",
        "area_code": "3547",
        "weight": 7,
    },
    {
        "city": "Jesús María",
        "province": "Córdoba",
        "area_code": "3525",
        "weight": 4,
    },
    {
        "city": "Villa Allende",
        "province": "Córdoba",
        "area_code": "3543",
        "weight": 3,
    },
]

EMAIL_DOMAINS = [
    "gmail.com",
    "hotmail.com",
    "outlook.com",
    "yahoo.com.ar",
]


# ============================
# Helper Functions
# ============================

def remove_accents(text):
    """
    Remove accents and special characters from text.
    """
    normalized = unicodedata.normalize(
        "NFKD",
        str(text),
    )

    return "".join(
        character
        for character in normalized
        if not unicodedata.combining(character)
    )


def normalize_for_email(text):
    """
    Convert a name into an email-safe string.
    """
    text = remove_accents(text).lower()
    text = re.sub(r"[^a-z0-9]+", ".", text)
    return text.strip(".")


def generate_birth_date():
    """
    Generate a birth date for a customer aged 18 to 75.
    """
    today = date.today()

    minimum_birth_date = today - timedelta(
        days=75 * 365,
    )

    maximum_birth_date = today - timedelta(
        days=18 * 365,
    )

    total_days = (
        maximum_birth_date - minimum_birth_date
    ).days

    return minimum_birth_date + timedelta(
        days=random.randint(0, total_days),
    )


def calculate_age(birth_date):
    """
    Calculate age based on birth date.
    """
    today = date.today()

    return (
        today.year
        - birth_date.year
        - (
            (today.month, today.day)
            < (birth_date.month, birth_date.day)
        )
    )


def generate_registration_date():
    """
    Generate a customer registration date.
    """
    start_date = date(2022, 1, 1)
    end_date = date.today()

    total_days = (
        end_date - start_date
    ).days

    return start_date + timedelta(
        days=random.randint(0, total_days),
    )


def select_location():
    """
    Select a location using realistic weights.
    """
    return random.choices(
        population=LOCATIONS,
        weights=[
            location["weight"]
            for location in LOCATIONS
        ],
        k=1,
    )[0]


def generate_phone(area_code):
    """
    Generate a fictional Argentine phone number.
    """
    subscriber_number = random.randint(
        1000000,
        9999999,
    )

    return (
        f"+54 9 {area_code} "
        f"{subscriber_number}"
    )


def generate_email(
    first_name,
    last_name,
    sequence,
):
    """
    Generate a unique fictional email.
    """
    first = normalize_for_email(first_name)
    last = normalize_for_email(last_name)
    domain = random.choice(EMAIL_DOMAINS)

    return (
        f"{first}.{last}{sequence:03d}"
        f"@{domain}"
    )


def select_customer_segment():
    """
    Select a customer segment using weighted probabilities.
    """
    return random.choices(
        population=[
            "Retail",
            "Business",
            "Wholesale",
        ],
        weights=[
            82,
            12,
            6,
        ],
        k=1,
    )[0]


def select_loyalty_level():
    """
    Select a loyalty level using weighted probabilities.
    """
    return random.choices(
        population=[
            "Bronze",
            "Silver",
            "Gold",
            "Platinum",
        ],
        weights=[
            55,
            27,
            14,
            4,
        ],
        k=1,
    )[0]


# ============================
# Customer Generation
# ============================

def generate_customers(
    customer_count=CUSTOMER_COUNT,
):
    """
    Generate the customer dimension.
    """
    logging.info(
        "Generating %s customers...",
        customer_count,
    )

    random.seed(RANDOM_SEED)

    customer_records = []

    for sequence in range(
        1,
        customer_count + 1,
    ):
        gender = random.choices(
            population=[
                "Female",
                "Male",
            ],
            weights=[
                52,
                48,
            ],
            k=1,
        )[0]

        if gender == "Female":
            first_name = random.choice(
                FEMALE_NAMES
            )
        else:
            first_name = random.choice(
                MALE_NAMES
            )

        last_name = random.choice(
            LAST_NAMES
        )

        birth_date = generate_birth_date()
        registration_date = (
            generate_registration_date()
        )

        location = select_location()

        customer_records.append({
            "customer_id": (
                f"CUS{sequence:06d}"
            ),
            "first_name": first_name,
            "last_name": last_name,
            "full_name": (
                f"{first_name} {last_name}"
            ),
            "gender": gender,
            "birth_date": (
                birth_date.isoformat()
            ),
            "age": calculate_age(
                birth_date
            ),
            "email": generate_email(
                first_name=first_name,
                last_name=last_name,
                sequence=sequence,
            ),
            "phone": generate_phone(
                location["area_code"]
            ),
            "city": location["city"],
            "province": (
                location["province"]
            ),
            "customer_segment": (
                select_customer_segment()
            ),
            "loyalty_level": (
                select_loyalty_level()
            ),
            "registration_date": (
                registration_date.isoformat()
            ),
            "status": "Activo",
        })

    return pd.DataFrame(
        customer_records
    )


# ============================
# Validation
# ============================

def validate_customers(customers):
    """
    Validate the generated customer dimension.
    """
    required_columns = {
        "customer_id",
        "first_name",
        "last_name",
        "email",
        "city",
        "province",
        "customer_segment",
        "loyalty_level",
        "status",
    }

    missing_columns = (
        required_columns
        - set(customers.columns)
    )

    if missing_columns:
        raise ValueError(
            "Missing customer columns: "
            f"{sorted(missing_columns)}"
        )

    if customers.empty:
        raise ValueError(
            "The customer dataset is empty."
        )

    if customers["customer_id"].duplicated().any():
        raise ValueError(
            "Duplicate customer IDs detected."
        )

    if customers["email"].duplicated().any():
        raise ValueError(
            "Duplicate customer emails detected."
        )

    if (
        customers["age"]
        .lt(18)
        .any()
    ):
        raise ValueError(
            "Customers under 18 were detected."
        )

    logging.info(
        "Customer validation completed."
    )


# ============================
# Export
# ============================

def export_customers(customers):
    """
    Export the customer dimension.
    """
    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    save_csv(
        customers,
        OUTPUT_FILE,
    )

    logging.info(
        "Customer dimension exported to: %s",
        OUTPUT_FILE,
    )


def print_summary(customers):
    """
    Print customer generation summary.
    """
    print("\n========================================")
    print("JUNE RETAIL - CUSTOMER GENERATOR")
    print("========================================")
    print(
        f"Customers generated:       "
        f"{len(customers):,}"
    )
    print(
        f"Average customer age:      "
        f"{customers['age'].mean():.1f}"
    )
    print(
        f"Cities represented:        "
        f"{customers['city'].nunique()}"
    )

    print("\nCustomer segments:")
    print(
        customers["customer_segment"]
        .value_counts()
        .to_string()
    )

    print("\nLoyalty levels:")
    print(
        customers["loyalty_level"]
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
    Execute the Customer Generator.
    """
    logging.info(
        "Starting Customer Generator..."
    )

    customers = generate_customers()

    validate_customers(
        customers
    )

    export_customers(
        customers
    )

    print_summary(
        customers
    )

    logging.info(
        "Customer Generator "
        "finished successfully."
    )


# ============================
# Run
# ============================

if __name__ == "__main__":
    main()