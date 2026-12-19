
from database import get_connection


# =========================
# ADD PRODUCT
# =========================

def add_product(name, category, price, quantity, min_stock):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO products
        (
            name,
            category,
            price,
            quantity,
            min_stock
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            name,
            category,
            price,
            quantity,
            min_stock
        )
    )

    connection.commit()
    connection.close()


# =========================
# GET PRODUCTS
# =========================

def get_products():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            name,
            category,
            price,
            quantity,
            min_stock
        FROM products
        ORDER BY id DESC
        """
    )

    products = cursor.fetchall()

    connection.close()

    return products


# =========================
# UPDATE PRODUCT
# =========================

def update_product(
    product_id,
    name,
    category,
    price,
    quantity,
    min_stock
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE products
        SET
            name = ?,
            category = ?,
            price = ?,
            quantity = ?,
            min_stock = ?
        WHERE id = ?
        """,
        (
            name,
            category,
            price,
            quantity,
            min_stock,
            product_id
        )
    )

    connection.commit()
    connection.close()


# =========================
# DELETE PRODUCT
# =========================

def delete_product(product_id):

    connection = get_connection()
    cursor = connection.cursor()

    # Delete related sales first
    cursor.execute(
        """
        DELETE FROM sales
        WHERE product_id = ?
        """,
        (product_id,)
    )

    # Delete product
    cursor.execute(
        """
        DELETE FROM products
        WHERE id = ?
        """,
        (product_id,)
    )

    connection.commit()
    connection.close()


# =========================
# UPDATE EXPIRY DATE
# =========================

def update_expiry_date(
    product_id,
    expiry_date
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE products
        SET expiry_date = ?
        WHERE id = ?
        """,
        (
            expiry_date,
            product_id
        )
    )

    connection.commit()
    connection.close()


# =========================
# GET EXPIRY DATE
# =========================

def get_expiry_date(product_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT expiry_date
        FROM products
        WHERE id = ?
        """,
        (product_id,)
    )

    result = cursor.fetchone()

    connection.close()

    if result:
        return result[0]

    return None

