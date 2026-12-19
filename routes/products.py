
from flask import Blueprint, request, jsonify
from db import get_connection

products_bp = Blueprint("products", __name__)

# Add Product API
@products_bp.route("/products", methods=["POST"])
def add_product():
    data = request.get_json()

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query = """
        INSERT INTO products
        (product_name, description, price, stock_quantity, category)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            data["product_name"],
            data.get("description"),
            data["price"],
            data["stock_quantity"],
            data.get("category")
        )

        cursor.execute(query, values)
        connection.commit()

        product_id = cursor.lastrowid

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Product added successfully!",
            "product_id": product_id
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# View All Products API
@products_bp.route("/products", methods=["GET"])
def get_products():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(products)


# Update Product API
@products_bp.route("/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    data = request.get_json()

    connection = get_connection()
    cursor = connection.cursor()

    query = """
    UPDATE products
    SET product_name = %s,
        description = %s,
        price = %s,
        stock_quantity = %s,
        category = %s
    WHERE product_id = %s
    """

    values = (
        data["product_name"],
        data.get("description"),
        data["price"],
        data["stock_quantity"],
        data.get("category"),
        product_id
    )

    cursor.execute(query, values)
    connection.commit()

    updated = cursor.rowcount

    cursor.close()
    connection.close()

    if updated == 0:
        return jsonify({"message": "Product not found"}), 404

    return jsonify({"message": "Product updated successfully!"})


# Delete Product API
@products_bp.route("/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM products WHERE product_id = %s",
        (product_id,)
    )

    connection.commit()

    deleted = cursor.rowcount

    cursor.close()
    connection.close()

    if deleted == 0:
        return jsonify({"message": "Product not found"}), 404

    return jsonify({
        "message": "Product deleted successfully!"
    })


# Search Product API
@products_bp.route("/products/search", methods=["GET"])
def search_product():

    name = request.args.get("name")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT * FROM products
    WHERE product_name LIKE %s
    """

    cursor.execute(query, ("%" + name + "%",))
    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(products)


# Update Inventory API

@products_bp.route("/products/<int:product_id>/stock", methods=["PUT"])
def update_stock(product_id):

    data = request.get_json()
    quantity = data.get("stock_quantity")

    if not isinstance(quantity, int) or quantity < 0:
        return jsonify({"error": "Invalid stock quantity"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT product_id FROM products WHERE product_id = %s",
        (product_id,)
    )

    product = cursor.fetchone()

    if product is None:
        cursor.close()
        connection.close()
        return jsonify({"message": "Product not found"}), 404

    cursor.execute(
        "UPDATE products SET stock_quantity = %s WHERE product_id = %s",
        (quantity, product_id)
    )

    connection.commit()
    cursor.close()
    connection.close()

    return jsonify({
        "message": "Inventory updated successfully!",
        "product_id": product_id,
        "stock_quantity": quantity
    })
