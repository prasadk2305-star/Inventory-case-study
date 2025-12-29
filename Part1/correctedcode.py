from decimal import Decimal
from flask import Flask, request, jsonify
from models import db, Product, Inventory

@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.get_json()

    if not data:
        return {"error": "Invalid JSON"}, 400

    # fields validation
    for field in ['name', 'sku', 'price', 'warehouse_id']:
        if field not in data:
            return {"error": f"{field} is required"}, 400

    # SKU are unique or not is checked
    if Product.query.filter_by(sku=data['sku']).first():
        return {"error": "SKU already exists"}, 409

   # exception handling to handle uncomplete table insertion
    try:
    
        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=Decimal(str(data['price']))
        )
        db.session.add(product)
        db.session.flush()  # Get product.id before committing

        # Inventory quantity validation
        initial_qty = data.get('initial_quantity', 0)
        if initial_qty < 0:
            return {"error": "Initial quantity cannot be negative"}, 400

        # Create inventory record
        inventory = Inventory(
            product_id=product.id,
            warehouse_id=data['warehouse_id'],
            quantity=initial_qty
        )
        db.session.add(inventory)

        # Commit both together
        db.session.commit()

        return {
            "message": "Product created",
            "product_id": product.id
        }, 201

    except Exception:
        db.session.rollback()
        return {"error": "Failed to create product"}, 500
