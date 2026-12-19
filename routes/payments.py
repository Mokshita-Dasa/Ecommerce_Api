
from flask import Blueprint, request, jsonify
from db import get_connection

payments_bp = Blueprint("payments", __name__)


@payments_bp.route("/payments", methods=["POST"])
def make_payment():

    data = request.get_json() or {}
    order_id = data.get("order_id")
    status = data.get("payment_status")

    if type(order_id) is not int or order_id <= 0:
        return jsonify({"error": "Invalid order ID"}), 400

    if status not in ["Success", "Failed"]:
        return jsonify({"error": "Invalid payment status"}), 400

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        cursor.execute("""
            SELECT total_amount, order_status
            FROM orders
            WHERE order_id = %s
            FOR UPDATE
        """, (order_id,))

        order = cursor.fetchone()

        if not order or order["order_status"] != "Placed":
            connection.rollback()
            return jsonify({"error": "Invalid or cancelled order"}), 400

        cursor.execute("""
            INSERT INTO payments
            (order_id, payment_method, payment_status, amount)
            VALUES (%s, 'Mock Payment', %s, %s)
        """, (order_id, status, order["total_amount"]))

        if status == "Success":
            cursor.execute("""
                UPDATE orders
                SET order_status = 'Paid'
                WHERE order_id = %s
            """, (order_id,))

        connection.commit()

        return jsonify({
            "message": "Payment processed successfully",
            "order_id": order_id,
            "payment_status": status
        }), 201

    except Exception:
        connection.rollback()
        return jsonify({"error": "Payment processing failed"}), 500

    finally:
        cursor.close()
        connection.close()


@payments_bp.route("/payments", methods=["GET"])
def get_payments():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT * FROM payments
            ORDER BY payment_id DESC
        """)

        payments = cursor.fetchall()

        return jsonify(payments), 200

    finally:
        cursor.close()
        connection.close()
