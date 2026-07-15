import random
import pandas as pd

from src.config.paths import PROCESSED_DIR


INPUT_PATH = PROCESSED_DIR
OUTPUT_PATH = PROCESSED_DIR

marcas = pd.read_csv(INPUT_PATH / "dim_marcas.csv")
subcategorias = pd.read_csv(INPUT_PATH / "dim_subcategorias.csv")
proveedores = pd.read_csv(INPUT_PATH / "dim_proveedores.csv")

productos_base = {
    "Lenovo": ["ThinkPad E14", "IdeaPad Slim 3", "Yoga 7", "Legion 5", "ThinkBook 15"],
    "HP": ["Pavilion 15", "Victus 16", "Envy x360", "EliteBook 840", "LaserJet Pro"],
    "Samsung": ["Odyssey G5", "Smart Monitor M5", "Galaxy A54", "Galaxy S23", "Galaxy Tab A9"],
    "Logitech": ["MX Master 3S", "K380", "MX Keys Mini", "G502 Hero", "Brio 500"],
    "JBL": ["Flip 6", "Charge 5", "Tune 720BT", "Go 3", "Wave Buds"],
    "Kingston": ["SSD NV2 1TB", "Pendrive 64GB", "RAM Fury 16GB", "SSD A400 480GB", "MicroSD 128GB"],
    "Xiaomi": ["Redmi Note 12", "Redmi Pad SE", "Smart Band 8", "Mi Router 4A", "Power Bank 10000"],
    "June Home": [
        "Escritorio Oslo", "Silla Ergo", "Sofá Roma", "Biblioteca Nordic", "Lámpara LED",
        "Mesa Auxiliar", "Cajonera Office", "Estante Metálico", "Silla Comfort", "Organizador Home",
        "Escritorio Nordic", "Sillón Relax", "Mesa Ratona", "Lámpara Floor", "Biblioteca Oslo",
        "Rack TV", "Perchero Minimal", "Set Organizadores", "Mesa Comedor", "Silla Dining"
    ],
    "June Wear": [
        "Remera Basic", "Remera Premium", "Jean Slim", "Jean Regular", "Campera Urban",
        "Campera Puffer", "Hoodie Essential", "Jogger Urban", "Zapatillas Street", "Zapatillas Running",
        "Mochila Urbana", "Gorra Classic", "Camisa Oxford", "Short Deportivo", "Medias Pack",
        "Buzo Oversize", "Pantalón Cargo", "Cinturón Leather", "Top Active", "Campera Denim"
    ],
    "LEGO": ["Classic Box", "City Police", "Creator House", "Technic Car", "Friends Set"],
    "Mattel": ["Barbie Dream", "Barbie Fashion", "UNO Classic", "Pictionary", "Scrabble"],
    "Hasbro": ["Monopoly", "Jenga", "Risk", "Clue", "Twister"],
    "Hot Wheels": ["Premium Car", "Track Builder", "Monster Truck", "City Set", "Race Pack"],
    "Nerf": ["Elite 2.0", "Ultra One", "N-Strike", "DinoSquad", "Fortnite Blaster"]
}

costos_categoria = {
    "CAT001": (25, 900),     # Electrónica
    "CAT002": (30, 600),     # Hogar
    "CAT003": (8, 120),      # Indumentaria
    "CAT004": (5, 180)       # Juguetes
}

productos = []
product_number = 1

for _, marca in marcas.iterrows():
    brand_id = marca["brand_id"]
    brand_name = marca["brand_name"]
    category_id = marca["category_id"]

    subcats_categoria = subcategorias[
        subcategorias["category_id"] == category_id
    ]

    lista_productos = productos_base.get(brand_name, [])

    for nombre in lista_productos:
        subcat = subcats_categoria.sample(1).iloc[0]

        costo_min, costo_max = costos_categoria[category_id]
        unit_cost = round(random.uniform(costo_min, costo_max), 2)

        margin = random.uniform(1.35, 1.90)
        sale_price = round(unit_cost * margin, 2)

        productos.append({
            "product_id": f"PROD{product_number:05d}",
            "sku": f"SKU{product_number:05d}",
            "barcode": f"779{random.randint(1000000000, 9999999999)}",
            "product_name": f"{brand_name} {nombre}",
            "brand_id": brand_id,
            "category_id": category_id,
            "subcategory_id": subcat["subcategory_id"],
            "supplier_id": random.choice(proveedores["supplier_id"].tolist()),
            "unit_cost": unit_cost,
            "sale_price": sale_price,
            "margin_pct": round((sale_price - unit_cost) / sale_price, 2),
            "tax_rate": 0.21,
            "weight_kg": round(random.uniform(0.1, 15), 2),
            "stock_min": random.randint(10, 40),
            "stock_max": random.randint(100, 300),
            "reorder_qty": random.randint(30, 120),
            "status": "Activo",
            "created_at": "2026-06-24"
        })

        product_number += 1

dim_productos = pd.DataFrame(productos)

dim_productos.to_csv(
    OUTPUT_PATH / "dim_productos.csv",
    index=False
)

print("=" * 50)
print("JUNE RETAIL - PRODUCT CATALOG GENERATED")
print("=" * 50)
print("Productos generados:", len(dim_productos))
print("Archivo creado:", OUTPUT_PATH / "dim_productos.csv")
print(dim_productos.head())