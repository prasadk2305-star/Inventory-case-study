StockFlow – Database Schema
1. companies

Stores B2B customer (tenant) information.

Column	Type	Notes
id	BIGINT PK	Unique company identifier
name	VARCHAR	Company name
created_at	TIMESTAMP	Audit / creation time
2. warehouses

Each company can have multiple warehouses.

Column	Type	Notes
id	BIGINT PK	Unique warehouse ID
company_id	BIGINT FK	References companies(id)
name	VARCHAR	Warehouse name
location	VARCHAR	Optional
created_at	TIMESTAMP	Audit / creation time

Relationship: One company → many warehouses

3. products

Products are global and not tied to a single warehouse.

Column	Type	Notes
id	BIGINT PK	Product ID
company_id	BIGINT FK	Owner company
name	VARCHAR	Product name
sku	VARCHAR	Globally unique SKU
price	DECIMAL	Decimal pricing
product_type	VARCHAR	NORMAL / BUNDLE
created_at	TIMESTAMP	Audit / creation time

Constraint: UNIQUE(sku)

4. inventory

Tracks stock of products per warehouse.

Column	Type	Notes
id	BIGINT PK	Inventory record ID
product_id	BIGINT FK	References products(id)
warehouse_id	BIGINT FK	References warehouses(id)
quantity	INT	Current stock
low_stock_threshold	INT	Threshold for triggering low-stock alert
is_low_stock	BOOLEAN	Default false, prevents duplicate alerts
last_alerted_at	TIMESTAMP	Last alert sent
updated_at	TIMESTAMP	Last update timestamp

Constraints: UNIQUE(product_id, warehouse_id)

5. inventory_movements

Tracks every stock change.

Column	Type	Notes
id	BIGINT PK	Movement ID
inventory_id	BIGINT FK	References inventory(id)
change_qty	INT	+ / − quantity
reason	VARCHAR	SALE / PURCHASE / ADJUSTMENT
created_at	TIMESTAMP	Timestamp of change
6. suppliers

Company-specific suppliers for products.

Column	Type	Notes
id	BIGINT PK	Supplier ID
company_id	BIGINT FK	References companies(id)
name	VARCHAR	Supplier name
contact_email	VARCHAR	Reordering contact email
created_at	TIMESTAMP	Audit / creation time
7. product_suppliers

Many-to-many mapping of products to suppliers.

Column	Type	Notes
product_id	BIGINT FK	References products(id)
supplier_id	BIGINT FK	References suppliers(id)
lead_time_days	INT	Optional lead time

Primary Key: (product_id, supplier_id)

8. product_bundles

Defines bundles and their components.

Column	Type	Notes
bundle_product_id	BIGINT FK	Parent product
child_product_id	BIGINT FK	Component product
quantity	INT	Required quantity

Primary Key: (bundle_product_id, child_product_id)

9. orders

Tracks recent sales activity.

Column	Type	Notes
id	BIGINT PK	Order ID
company_id	BIGINT FK	References companies(id)
created_at	TIMESTAMP	Order date
10. order_items

Products sold in each order.

Column	Type	Notes
order_id	BIGINT FK	References orders(id)
product_id	BIGINT FK	References products(id)
quantity	INT	Quantity sold