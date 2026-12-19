import sqlite3

DB_NAME = "inventory.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_tables():

    connection = get_connection()
    cursor = connection.cursor()

    # =========================
    # PRODUCTS TABLE
    # =========================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0,
            min_stock INTEGER NOT NULL DEFAULT 5,
            expiry_date TEXT
        )
    """)

    # =========================
    # SALES TABLE
    # =========================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            total REAL NOT NULL,
            sale_date TEXT NOT NULL
        )
    """)

    # =========================
    # CHECK EXPIRY COLUMN
    # =========================

    cursor.execute("PRAGMA table_info(products)")

    columns = [row[1] for row in cursor.fetchall()]

    if "expiry_date" not in columns:

        cursor.execute(
            """
            ALTER TABLE products
            ADD COLUMN expiry_date TEXT
            """
        )

    # =========================
    # USERS TABLE
    # =========================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Staff'
        )
    """)

    # =========================
    # DEFAULT ADMIN USER
    # =========================

    cursor.execute("""
        INSERT OR IGNORE INTO users
        (username, password, role)
        VALUES (?, ?, ?)
    """, (
        "admin",
        "admin123",
        "Admin"
    ))

    # =========================
    # DEFAULT STAFF USER
    # =========================

    cursor.execute("""
        INSERT OR IGNORE INTO users
        (username, password, role)
        VALUES (?, ?, ?)
    """, (
        "staff",
        "staff123",
        "Staff"
    ))

    connection.commit()
    connection.close()


# =========================
# ADD STOCK
# =========================

def add_stock(product_id, quantity):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE products
        SET quantity = quantity + ?
        WHERE id = ?
        """,
        (
            quantity,
            product_id
        )
    )

    connection.commit()
    connection.close()


# =========================
# UPDATE EXPIRY DATE
# =========================

def update_expiry_date(product_id, expiry_date):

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