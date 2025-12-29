"""
    API Endpoint: Get low-stock alerts for a company
    
    - Alerts only include products with quantity <= threshold.
    - Only products with recent sales activity (last 30 days) are included.
    - Supplier info included for reordering.
    - Multiple warehouses per company handled.
    
    Assumptions:
    - recent_sales_window_days = 30
    - average_daily_sales calculated over last 30 days
    - low_stock_threshold stored in inventory table
    - is_low_stock + last_alerted_at used to avoid duplicate alerts
 """


from flask import Flask, jsonify, request
from datetime import datetime, timedelta
from sqlalchemy import func
from models import db, Company, Warehouse, Product, Inventory, Order, OrderItem, Supplier

app = Flask(__name__)

@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def get_low_stock_alerts(company_id):
   

    # 1️ Validate company
    company = Company.query.get(company_id)
    if not company:
        return jsonify({"message": "Company not found"}), 404

    # 2️ Recent sales window
    recent_window = datetime.utcnow() - timedelta(days=30)

    # 3️ Get inventory with low stock
    inventory_query = (
        db.session.query(
            Inventory,
            Product,
            Warehouse,
            Supplier
        )
        .join(Product, Product.id == Inventory.product_id)
        .join(Warehouse, Warehouse.id == Inventory.warehouse_id)
        .outerjoin(Supplier, Supplier.id == Product.primary_supplier_id)
        .filter(Warehouse.company_id == company_id)
        .filter(Inventory.quantity <= Inventory.low_stock_threshold)
        .filter(Inventory.is_low_stock == True)
    )

    alerts = []

    for inventory, product, warehouse, supplier in inventory_query.all():
        # 4️ Total sold in last 30 days
        total_sold = (
            db.session.query(func.sum(OrderItem.quantity))
            .join(Order, Order.id == OrderItem.order_id)
            .filter(OrderItem.product_id == product.id)
            .filter(Order.company_id == company_id)
            .filter(Order.created_at >= recent_window)
            .scalar() or 0
        )

        if total_sold == 0:
            # no recent sales, skip alert
            continue

        average_daily_sales = total_sold / 30
        days_until_stockout = inventory.quantity / average_daily_sales if average_daily_sales > 0 else None

        # 5️ Build alert object as per given requirement
        alert = {
            "product_id": product.id,
            "product_name": product.name,
            "sku": product.sku,
            "warehouse_id": warehouse.id,
            "warehouse_name": warehouse.name,
            "current_stock": inventory.quantity,
            "threshold": inventory.low_stock_threshold,
            "days_until_stockout": round(days_until_stockout, 1) if days_until_stockout else None,
            "supplier": {
                "id": supplier.id if supplier else None,
                "name": supplier.name if supplier else None,
                "contact_email": supplier.contact_email if supplier else None
            }
        }

        alerts.append(alert)

    response = {
        "alerts": alerts,
        "total_alerts": len(alerts)
    }

    # 6️ Return response
    return jsonify(response), 200
