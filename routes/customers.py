
from flask import Blueprint, request, jsonify
from db import get_connection

customers_bp = Blueprint("customers", __name__)

@customers_bp.route("/customers", methods=["POST"])
def add_customer():

    data = request.get_json() or {}

    name = data.get("customer_name")
    email = data.get("email")

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO customers
            (customer_name, email, phone, address)
            VALUES (%s, %s, %s, %s)
        """, (
            name,
            email,
            data.get("phone"),
            data.get("address")
        ))

        connection.commit()

        return jsonify({
            "message": "Customer registered successfully!",
            "customer_id": cursor.lastrowid
        }), 201

    except Exception:
        connection.rollback()
        return jsonify({"error": "Customer registration failed. Check email uniqueness."}), 400

    finally:
        cursor.close()
        connection.close()
