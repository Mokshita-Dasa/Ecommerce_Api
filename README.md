# E-Commerce API

A web-based e-commerce application built with **Python, Flask, MySQL,
HTML, CSS, and Jinja**. Users can browse products, add items to a
shopping cart, place orders, and simulate payments. The application also
updates product stock when orders are placed.

## Features

-   Product management: add, view, update, delete, and search products.
-   Inventory management: view and update available stock.
-   Customer registration API.
-   Shopping cart with quantity and total calculation.
-   Order placement, order details, and order cancellation.
-   Mock payment processing for demonstration purposes.
-   Frontend pages for the home page, product listing, cart, and order
    history.
-   MySQL database integration.

## Technologies

  Technology               Usage
 -------------------------------
  Python                   Backend programming
  Flask                    Web application and REST APIs
  MySQL                    Relational database
  HTML                     Frontend structure
  CSS                      Styling
  Jinja                    Dynamic HTML templates
  mysql-connector-python   Python--MySQL connectivity

## Database Structure

The project uses these main tables:

-   `products` -- product details, prices, categories, and stock
    quantities.
-   `customers` -- customer information.
-   `orders` -- order totals, statuses, and dates.
-   `order_items` -- products and quantities included in each order.
-   `payments` -- payment method, status, and amount.

## Project Structure

ecommerce_api/
├── routes/
│   ├── products.py
│   ├── orders.py
│   ├── payments.py
│   └── customers.py
├── templates/
│   ├── index.html
│   ├── products.html
│   ├── cart.html
│   └── orders.html
├── static/
│   └── css/
│       └── style.css
├── app.py
├── db.py
├── .env
└── requirements.txt


## Setup and Run

### 1. Clone the repository


git clone <https://github.com/Mokshita-Dasa/Ecommerce_Api>
cd ecommerce_api


### 2. Create and activate a virtual environment (Windows PowerShell)


python -m venv .venv
.venv\Scripts\Activate.ps1


If PowerShell blocks activation, you can run commands using the virtual
environment's Python directly:

.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py


### 3. Install dependencies


pip install -r requirements.txt

### 4. Create the MySQL database

Create a database in MySQL Workbench:

CREATE DATABASE ecommerce_db;

Create the tables listed in the Database Structure section using the
table definitions from the project.

### 5. Configure environment variables

Create a `.env` file in the project root:

DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=ecommerce_db


Replace `your_mysql_password` with your local MySQL password. Do not
upload `.env` or real credentials to GitHub.

### 6. Start the application

python app.py

Open the website at:

-   Home: http://127.0.0.1:5000/home
-   Products: http://127.0.0.1:5000/products
-   Cart: http://127.0.0.1:5000/cart
-   My Orders: http://127.0.0.1:5000/my-orders

The server must be running for these local links to work.

## Main API Endpoints

Base URL: `http://127.0.0.1:5000`

  Method   Endpoint                             Purpose
  -------- ------------------------------------ ---------------------------------
  GET      `/api/products`                      List products
  POST     `/api/products`                      Add a product
  PUT      `/api/products/<product_id>`         Update a product
  DELETE   `/api/products/<product_id>`         Delete a product
  GET      `/api/products/search?name=<name>`   Search products
  PUT      `/api/products/<product_id>/stock`   Update product stock
  POST     `/api/customers`                     Register a customer
  POST     `/api/orders`                        Create an order through the API
  GET      `/api/orders`                        List orders
  GET      `/api/orders/<order_id>`             Get order details
  PUT      `/api/orders/<order_id>/cancel`      Cancel an order
  POST     `/api/payments`                      Process a mock payment

## Payment Note

This project uses a **mock payment system** for demonstration and
learning. It does not process real payments or collect actual card or
banking details. A real payment gateway must be integrated separately
before accepting payments.

## Future Improvements

-   Add customer login and authentication.
-   Link each order to the customer who placed it.
-   Display customer-specific order history.
-   Integrate a real payment gateway.
-   Add automated tests and deployment.

## Learning Outcomes

This project provided practical experience with Python backend
development, REST API design, Flask routing, MySQL database operations,
inventory and order workflows, and frontend integration using Jinja
templates.
"# Ecommerce_Api" 
