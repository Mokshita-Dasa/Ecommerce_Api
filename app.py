
from flask import Flask, jsonify, render_template, request, session, redirect, url_for

from db import get_connection
from routes.products import products_bp
from routes.orders import orders_bp
from routes.payments import payments_bp
from routes.customers import customers_bp

app = Flask(__name__)
app.secret_key = "ecommerce-development-key"

# Register API blueprints
app.register_blueprint(products_bp, url_prefix="/api")
app.register_blueprint(orders_bp, url_prefix="/api")
app.register_blueprint(payments_bp, url_prefix="/api")
app.register_blueprint(customers_bp, url_prefix="/api")


@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to E-Commerce API!",
        "status": "Running successfully"
    })


@app.route("/api")
def api_home():
    return jsonify({
        "project": "E-Commerce API",
        "version": "1.0",
        "status": "Active"
    })


@app.route("/home")
def frontend_home():
    return render_template("index.html")


@app.route("/products")
def frontend_products():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("products.html", products=products)


@app.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    quantity = request.form.get("quantity", type=int)

    if not quantity or quantity <= 0:
        return "Invalid quantity", 400

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT stock_quantity FROM products WHERE product_id = %s",
        (product_id,)
    )
    product = cursor.fetchone()

    cursor.close()
    connection.close()

    if not product or quantity > product["stock_quantity"]:
        return "Product unavailable or insufficient stock", 400

    cart = session.get("cart", {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + quantity
    session["cart"] = cart

    return redirect(url_for("view_cart"))


@app.route("/cart")
def view_cart():
    cart = session.get("cart", {})
    cart_items = []
    total = 0

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    for product_id, quantity in cart.items():
        cursor.execute(
            "SELECT * FROM products WHERE product_id = %s",
            (product_id,)
        )
        product = cursor.fetchone()

        if product:
            subtotal = product["price"] * quantity
            total += subtotal

            cart_items.append({
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal
            })

    cursor.close()
    connection.close()

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )


@app.route("/place-order", methods=["POST"])
def place_order():
    cart = session.get("cart", {})

    if not cart:
        return "Cart is empty", 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        connection.start_transaction()

        total = 0
        items = []

        for product_id, quantity in cart.items():
            cursor.execute("""
                SELECT price, stock_quantity
                FROM products
                WHERE product_id = %s
                FOR UPDATE
            """, (product_id,))

            product = cursor.fetchone()

            if not product or quantity > product[1]:
                connection.rollback()
                return "Insufficient stock", 400

            total += product[0] * quantity
            items.append((int(product_id), quantity, product[0]))

        cursor.execute("""
            INSERT INTO orders (total_amount, order_status)
            VALUES (%s, 'Placed')
        """, (total,))

        order_id = cursor.lastrowid

        for product_id, quantity, price in items:
            cursor.execute("""
                INSERT INTO order_items
                (order_id, product_id, quantity, unit_price)
                VALUES (%s, %s, %s, %s)
            """, (order_id, product_id, quantity, price))

            cursor.execute("""
                UPDATE products
                SET stock_quantity = stock_quantity - %s
                WHERE product_id = %s
            """, (quantity, product_id))

        connection.commit()
        session.pop("cart", None)

        return f"Order placed successfully! Order ID: {order_id}"

    except Exception:
        connection.rollback()
        return "Order failed", 500

    finally:
        cursor.close()
        connection.close()


@app.route("/my-orders")
def my_orders():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM orders ORDER BY order_id DESC")
    orders = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("orders.html", orders=orders)


if __name__ == "__main__":
    app.run(debug=True)
