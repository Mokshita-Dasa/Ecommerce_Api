
from flask import Blueprint, request, jsonify
from db import get_connection

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/orders", methods=["POST"])
def create_order():

    data = request.get_json()

    if not data or not isinstance(data.get("items"), list) or not data["items"]:
        return jsonify({"error": "Order items are required"}), 400

    # Validate and combine duplicate product IDs
    quantities = {}

    for item in data["items"]:
        if not isinstance(item, dict):
            return jsonify({"error": "Invalid order item"}), 400

        product_id = item.get("product_id")
        quantity = item.get("quantity")

        if type(product_id) is not int or product_id <= 0:
            return jsonify({"error": "Invalid product ID"}), 400

        if type(quantity) is not int or quantity <= 0:
            return jsonify({"error": "Invalid quantity"}), 400

        quantities[product_id] = quantities.get(product_id, 0) + quantity

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        total_amount = 0
        order_items = []

        # Lock products in ID order to prevent stock conflicts
        for product_id in sorted(quantities):
            quantity = quantities[product_id]

            cursor.execute(
                """SELECT product_id, product_name, price, stock_quantity
                   FROM products
                   WHERE product_id = %s
                   FOR UPDATE""",
                (product_id,)
            )

            product = cursor.fetchone()

            if product is None:
                raise ValueError(f"Product {product_id} not found")

            if product["stock_quantity"] < quantity:
                raise ValueError(
                    f"Insufficient stock for {product['product_name']}"
                )

            price = product["price"]
            total_amount += price * quantity

            order_items.append({
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": price
            })

        # Create order
        cursor.execute(
            """INSERT INTO orders (total_amount, order_status)
               VALUES (%s, 'Placed')""",
            (total_amount,)
        )

        order_id = cursor.lastrowid

        # Save items and reduce stock
        for item in order_items:
            cursor.execute(
                """INSERT INTO order_items
                   (order_id, product_id, quantity, unit_price)
                   VALUES (%s, %s, %s, %s)""",
                (
                    order_id,
                    item["product_id"],
                    item["quantity"],
                    item["unit_price"]
                )
            )

            cursor.execute(
                """UPDATE products
                   SET stock_quantity = stock_quantity - %s
                   WHERE product_id = %s""",
                (item["quantity"], item["product_id"])
            )

        connection.commit()

        return jsonify({
            "message": "Order created successfully!",
            "order_id": order_id,
            "total_amount": str(total_amount),
            "order_status": "Placed"
        }), 201

    except ValueError as error:
        connection.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception as error:
        connection.rollback()
        return jsonify({"error": "Failed to create order"}), 500

    finally:
        cursor.close()
        connection.close()


@orders_bp.route("/orders", methods=["GET"])
def get_orders():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                order_id,
                total_amount,
                order_status,
                created_at
            FROM orders
            ORDER BY order_id DESC
        """)

        orders = cursor.fetchall()

        return jsonify(orders), 200

    finally:
        cursor.close()
        connection.close()


@orders_bp.route("/orders/<int:order_id>", methods=["GET"])
def get_order_details(order_id):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT * FROM orders
            WHERE order_id = %s
        """, (order_id,))

        order = cursor.fetchone()

        if not order:
            return jsonify({"message": "Order not found"}), 404

        cursor.execute("""
            SELECT
                oi.product_id,
                p.product_name,
                oi.quantity,
                oi.unit_price
            FROM order_items oi
            JOIN products p ON oi.product_id = p.product_id
            WHERE oi.order_id = %s
        """, (order_id,))

        order["items"] = cursor.fetchall()

        return jsonify(order), 200

    finally:
        cursor.close()
        connection.close()


@orders_bp.route("/orders/<int:order_id>/cancel", methods=["PUT"])
def cancel_order(order_id):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        cursor.execute("""
            SELECT order_status
            FROM orders
            WHERE order_id = %s
            FOR UPDATE
        """, (order_id,))

        order = cursor.fetchone()

        if not order:
            connection.rollback()
            return jsonify({"message": "Order not found"}), 404

        if order["order_status"] != "Placed":
            connection.rollback()
            return jsonify({"message": "Order cannot be cancelled"}), 400

        cursor.execute("""
            SELECT product_id, quantity
            FROM order_items
            WHERE order_id = %s
        """, (order_id,))

        items = cursor.fetchall()

        for item in items:
            cursor.execute("""
                UPDATE products
                SET stock_quantity = stock_quantity + %s
                WHERE product_id = %s
            """, (item["quantity"], item["product_id"]))

        cursor.execute("""
            UPDATE orders
            SET order_status = 'Cancelled'
            WHERE order_id = %s
        """, (order_id,))

        connection.commit()

        return jsonify({
            "message": "Order cancelled successfully!",
            "order_id": order_id
        }), 200

    except Exception:
        connection.rollback()
        return jsonify({"error": "Failed to cancel order"}), 500

    finally:
        cursor.close()
        connection.close()
