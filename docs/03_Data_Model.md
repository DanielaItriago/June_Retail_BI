# Data Model

## Dimensions

* dim_categories
* dim_subcategories
* dim_brands
* dim_suppliers
* dim_products
* dim_stores
* dim_dates

---

## Fact Tables

* fact_inventory
* fact_sales
* fact_purchase_orders
* fact_invoices

---

## Relationship Model

dim_categories

↓

dim_subcategories

↓

dim_products

↓

fact_inventory

↓

fact_sales

↓

fact_purchase_orders

---

## Master Data Source

master_product_catalog.xlsx

This file is the single source of truth for all master data used by the project.
