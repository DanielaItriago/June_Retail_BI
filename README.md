# June Retail BI

Sistema integral de Business Intelligence para una empresa retail multicanal.

El proyecto simula el flujo completo de una operación comercial:

- generación y administración de datos maestros;
- cálculo de precios y conversión de moneda;
- gestión de inventario por tienda y canal;
- generación de ventas y facturación;
- reposición de stock y órdenes de compra;
- análisis ejecutivo mediante Power BI.

El objetivo es transformar datos operativos en información útil para la toma de decisiones comerciales, financieras y logísticas.


![June Retail BI Banner](assets/banner.png)

## Power BI Dashboard

El reporte está compuesto por cuatro páginas analíticas:

### Executive Dashboard
![Executive Dashboard](assets/Executive_Dashboard.png)
Visión general del desempeño del negocio:

- ventas netas;
- ganancia neta;
- ticket promedio;
- unidades vendidas;
- valor del inventario;
- evolución mensual de ventas;
- productos y tiendas con mayor facturación.

### Sales Analysis
![Sales Analysis](assets/Sales_Analysis.png)
Análisis detallado del rendimiento comercial:

- ventas y ganancias por mes;
- margen neto por categoría;
- distribución por método de pago;
- ventas y rentabilidad por categoría.

### Inventory Analysis
![Inventory Analysis](assets/Inventory_Analysis.png)
Seguimiento operativo del inventario:

- valor total del inventario;
- unidades disponibles;
- posiciones con stock normal, bajo, sin stock y sobrestock;
- distribución del estado del inventario;
- concentración del valor por categoría, tienda y producto.

### Purchasing Analysis
![Purchasing Analysis](assets/Purchasing_Analysis.png)
Análisis de abastecimiento y compras:

- valor total de compras;
- órdenes y líneas de compra;
- unidades y productos comprados;
- productos y categorías con mayor inversión;
- resumen de compras por proveedor.

## Currency and Purchasing Logic

June Retail trabaja con proveedores nacionales e internacionales.

Los proveedores nacionales operan principalmente en ARS, mientras que los proveedores internacionales utilizan USD. El motor de pricing convierte los costos internacionales a pesos argentinos mediante una tasa de cambio centralizada antes de calcular precios, inventario, ventas y órdenes de compra.

Las compras internacionales concentran una parte significativa del valor total debido al mayor costo unitario de los productos tecnológicos importados. Por este motivo, los análisis de compras combinan métricas monetarias con indicadores de volumen, productos y líneas de compra.


## Data Model

The project follows a dimensional star schema designed for analytical reporting.

### Fact Tables

| Table | Description |
|--------|-------------|
| fact_sales | Sales transactions |
| fact_inventory_current | Current inventory by store and channel |
| fact_purchase_orders | Purchase orders generated for replenishment |
| fact_invoices | Invoice-level financial information |

### Dimension Tables

| Table | Description |
|--------|-------------|
| dim_productos_pricing | Product catalog and pricing information |
| dim_categorias | Product categories |
| dim_subcategorias | Product subcategories |
| dim_marcas | Brands |
| dim_clientes | Customers |
| dim_tiendas | Stores |
| dim_proveedores | Suppliers |
| dim_vendedores | Sales representatives |
| dim_payment_methods | Payment methods |
| Dim_Fecha | Calendar dimension |


## Data Model Diagram

![Data Model](assets/data_model.png)

## Technologies

- Power BI
- DAX
- Python
- Pandas
- SQL
- Excel
- VS Code
- Git
- GitHub

## Main KPIs

The dashboard tracks several business indicators including:

- Net Sales
- Gross Profit
- Net Profit
- Net Margin
- Average Ticket
- Inventory Value
- Available Units
- Purchase Value
- Purchase Orders
- Products Purchased
- Suppliers with Purchases

## Business Features

- Multi-store operation
- Physical stores and Ecommerce channel
- Inventory control
- Reorder logic
- Dynamic pricing engine
- Currency conversion
- Purchase planning
- Sales analytics
- Inventory analytics
- Purchasing analytics

## Repository Structure

```text
June_Retail_BI/
│
├── assets/
├── data/
│   ├── raw/
│   ├── processed/
│   └── master/
│
├── docs/
├── notebooks/
├── src/
│
├── dashboard/
│   └── June_Retail_BI.pbix
│
└── README.md
```

## Future Improvements

- Forecasting using time series models.
- Inventory turnover analysis.
- ABC inventory classification.
- Supplier performance scorecards.
- Customer segmentation.
- Demand forecasting.
- Power BI deployment with scheduled refresh.