from engines.pricing_engine import update_prices
from engines.inventory_engine import update_inventory

print("===================================")
print("     JUNE RETAIL BI PLATFORM")
print("===================================")

update_prices()
update_inventory()

print("Proceso finalizado correctamente.")