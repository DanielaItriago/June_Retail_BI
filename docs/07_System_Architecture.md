# System Architecture

## June Retail BI Platform

Version 1.0

---

# 1. Purpose

The purpose of this document is to describe the technical architecture of the June Retail BI Platform.

The platform simulates a complete retail business, including inventory, purchasing, pricing, sales and business intelligence processes.

---

# 2. System Overview

June Retail is designed as a modular Business Intelligence platform.

The system is divided into four layers:

Business Layer

↓

Data Layer

↓

Processing Layer

↓

Analytics Layer

Each layer has a specific responsibility.

---

# 3. Architecture Layers

## Business Layer

Represents business operations.

Main processes:

* Purchasing
* Inventory
* Sales
* Pricing
* Logistics
* Reporting

---

## Master Data Layer

Stores all business master information.

Master entities:

* Categories
* Subcategories
* Brands
* Suppliers
* Products
* Stores
* FX Rates
* System Parameters

Source:

master_product_catalog.xlsx

This file is the Single Source of Truth.

---

## Processing Layer

Implemented in Python.

Modules:

05_master_data.py

Reads and validates Master Data.

---

06_generate_product_catalog.py

Generates the complete Product Dimension.

---

07_inventory_engine.py

Creates and manages inventory records.

---

08_pricing_engine.py

Calculates product costs and prices.

---

09_sales_engine.py

Processes sales transactions.

---

10_purchase_engine.py

Processes purchase orders.

---

11_dashboard_dataset.py

Builds datasets optimized for Business Intelligence.

---

## Data Storage Layer

Current Version

CSV Files

Future Version

SQLite Database

Future expansion:

PostgreSQL

BigQuery

Snowflake

---

## Analytics Layer

Business Intelligence

Looker Studio

Executive Dashboards

Operational Dashboards

Inventory Dashboards

Sales Dashboards

Purchasing Dashboards

---

# 4. Data Flow

Master Product Catalog

↓

Master Data Validation

↓

Dimension Generation

↓

Business Engines

↓

Fact Tables

↓

Business Database

↓

Dashboards

↓

Business Decisions

---

# 5. Business Engines

Inventory Engine

Responsibilities

* Inventory generation
* Stock calculation
* Inventory valuation
* Low stock detection

---

Pricing Engine

Responsibilities

* Currency conversion
* Cost calculation
* Margin calculation
* Sale price calculation

---

Sales Engine

Responsibilities

* Sales generation
* Invoice generation
* Customer purchases
* Inventory deduction

---

Purchase Engine

Responsibilities

* Purchase Orders
* Supplier management
* Inventory replenishment

---

Transfer Engine

Responsibilities

* Warehouse transfers
* Store replenishment

---

# 6. Configuration Management

Business configuration is centralized.

No business values are hardcoded.

Configuration includes:

Exchange Rates

VAT

Margins

Stock Thresholds

System Parameters

Any configuration change automatically affects all business processes.

---

# 7. Security Principles

Unique Primary Keys

Referential Integrity

Validated Master Data

Controlled Business Rules

Centralized Configuration

Modular Architecture

---

# 8. Scalability

The architecture supports future implementation of:

REST APIs

Cloud Databases

Power BI

Machine Learning

Demand Forecasting

Inventory Optimization

Real-Time Analytics

AI Recommendations

Without redesigning the core architecture.

---

# 9. Technologies

Python

Pandas

OpenPyXL

CSV

SQLite (Next Phase)

Looker Studio

Git

GitHub

VS Code

---

# 10. Architecture Principles

Single Source of Truth

Master Data Management

Dimensional Modeling

Business Rule Separation

Configuration Driven Design

Reusable ETL Processes

Modular Python Development

Scalable Business Intelligence Architecture

---

End of Document
