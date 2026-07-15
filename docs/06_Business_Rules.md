# Business Rules

## June Retail BI Platform

Version 1.0

---

# Purpose

This document defines the business rules that govern the operation of June Retail.

Every ETL process, Python script, database table and dashboard must comply with these rules.

These rules represent the business logic of the company and serve as the functional specification for the project.

---

# 1. Master Data Rules

## Categories

* Every product must belong to one and only one category.
* Categories cannot be deleted if products are assigned to them.
* Category names must be unique.

---

## Subcategories

* Every subcategory belongs to one category.
* A product can belong to only one subcategory.
* Subcategory names must be unique within their category.

---

## Brands

* Every product belongs to one brand.
* A brand may have multiple products.
* Brands may be associated with national or international suppliers.

---

## Suppliers

* Every product must have one supplier.
* Suppliers are classified as:

  * National
  * International
* National suppliers operate in ARS.
* International suppliers operate in USD.
* Supplier information must remain active while products are assigned.

---

## Products

Every product must have:

* Product ID
* SKU
* Barcode
* Category
* Subcategory
* Brand
* Supplier
* Cost
* Sale Price
* Currency
* Stock Minimum
* Stock Maximum
* Reorder Quantity
* Status

No product can exist without these attributes.

---

# 2. Pricing Rules

June Retail uses centralized pricing.

Product prices are never modified manually.

Prices are calculated using the Pricing Engine.

---

## Currency Rules

National suppliers:

Currency = ARS

International suppliers:

Currency = USD

---

## Exchange Rate

The exchange rate is maintained only in the FX_Rates table.

No Python script may contain a hardcoded exchange rate.

Any change to the exchange rate automatically affects:

* Product Cost
* Sale Price
* Inventory Value
* Gross Margin

---

## Margin Rules

Sale Price must always be greater than Product Cost.

Default margin is defined in System Parameters.

The margin may vary by category in future versions.

---

# 3. Inventory Rules

Inventory is managed per product and per location.

Locations include:

* Distribution Center
* Physical Stores
* Ecommerce

---

## Stock Rules

Stock cannot be negative.

Stock Maximum must always be greater than Stock Minimum.

Current Stock cannot exceed Stock Maximum after replenishment unless authorized.

---

## Replenishment Rules

If Current Stock is below Stock Minimum:

Generate Stock Alert.

If Distribution Center has inventory:

Generate Internal Transfer.

Otherwise:

Generate Purchase Order.

---

## Inventory Valuation

Inventory Value =

Current Stock × Unit Cost

Inventory valuation is recalculated automatically after every inventory movement.

---

# 4. Sales Rules

Every sale:

* Must belong to one customer.
* Must belong to one store.
* Must generate one invoice.
* Must decrease inventory.

Products without stock cannot be sold.

---

## Sales Channels

Sales may occur through:

* Physical Store
* Ecommerce

Sales channel must always be identified.

---

# 5. Purchase Rules

Every Purchase Order must:

* Have one supplier.
* Have one expected delivery date.
* Have one status.

Purchase Order Status:

* Open
* Sent
* In Transit
* Received
* Cancelled

Receiving merchandise automatically updates inventory.

---

# 6. Transfer Rules

Internal transfers are allowed only between:

Distribution Center

↓

Stores

Inventory is updated immediately after transfer confirmation.

---

# 7. KPI Rules

Executive KPIs include:

* Total Sales
* Inventory Value
* Inventory Turnover
* Gross Margin
* Stock Coverage
* Products Below Minimum Stock
* Out-of-Stock Products
* Purchase Volume
* Sales by Category
* Sales by Store

---

# 8. System Parameters

The following values are maintained centrally:

* USD Exchange Rate
* VAT Rate
* Default Margin
* Low Stock Threshold
* Default Reorder Quantity

Business rules must always use these parameters.

Hardcoded values are not allowed.

---

# 9. Data Quality Rules

Primary Keys must be unique.

Foreign Keys must exist in their corresponding master tables.

Duplicate SKUs are not allowed.

Negative prices are not allowed.

Negative costs are not allowed.

Products cannot have inactive categories.

---

# 10. Future Enhancements

Future versions of June Retail will include:

* Automatic pricing updates
* Promotional pricing
* Multiple currencies
* Inventory forecasting
* Demand forecasting
* Supplier performance scoring
* ABC Inventory Classification
* Purchase optimization
* AI-based replenishment recommendations

---

End of Document
