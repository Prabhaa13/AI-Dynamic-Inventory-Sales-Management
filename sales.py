from datetime import datetime, timedelta
from database import get_connection
import random


def record_sale(product_id, quantity, price):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT name, quantity FROM products WHERE id=?",
        (product_id,)
    )

    product = cursor.fetchone()

    if not product:
        connection.close()
        return False, "Product not found."

    name, stock = product

    if quantity > stock:
        connection.close()
        return False, f"Insufficient stock. Available: {stock}"

    total = quantity * price

    sale_date = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO sales
        (product_id, quantity, total, sale_date)
        VALUES (?, ?, ?, ?)
        """,
        (product_id, quantity, total, sale_date)
    )

    cursor.execute(
        """
        UPDATE products
        SET quantity = quantity - ?
        WHERE id = ?
        """,
        (quantity, product_id)
    )

    connection.commit()
    connection.close()

    return True, f"Sale completed for {name}. Total: ₹{total:,.2f}"


def get_sales():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT sales.id,
               products.name,
               sales.quantity,
               sales.total,
               sales.sale_date
        FROM sales
        JOIN products
        ON sales.product_id = products.id
        ORDER BY sales.id DESC
        """
    )

    rows = cursor.fetchall()

    connection.close()

    return rows


def get_today_sales():

    connection = get_connection()
    cursor = connection.cursor()

    today = datetime.now().strftime("%Y-%m-%d")

    cursor.execute(
        """
        SELECT COALESCE(SUM(total), 0)
        FROM sales
        WHERE sale_date LIKE ?
        """,
        (today + "%",)
    )

    total = cursor.fetchone()[0]

    connection.close()

    return total


def generate_demo_sales():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM sales
        WHERE sale_date LIKE '%-%-%'
        """
    )

    existing_sales = cursor.fetchone()[0]

    if existing_sales > 0:
        connection.close()
        return False

    products = cursor.execute(
        "SELECT id, price FROM products"
    ).fetchall()

    for days_ago in range(30, 0, -1):

        sale_date = (
            datetime.now() - timedelta(days=days_ago)
        ).strftime("%Y-%m-%d")

        for product_id, price in products:

            quantity = random.randint(1, 8)

            total = quantity * price

            cursor.execute(
                """
                INSERT INTO sales
                (product_id, quantity, total, sale_date)
                VALUES (?, ?, ?, ?)
                """,
                (
                    product_id,
                    quantity,
                    total,
                    sale_date
                )
            )

    connection.commit()
    connection.close()

    return True