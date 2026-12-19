from database import get_connection

expiry_dates = {
    "Rice 5kg": "2027-09-24",
    "Cooking Oil 1L": "2027-06-24",
    "Tea Powder": "2027-03-24",
    "Coffee Powder": "2027-03-24",
    "Sugar 1kg": "2027-09-24",

    "Shampoo": "2028-09-24",
    "Toothpaste": "2028-06-24",
    "Face Wash": "2028-03-24",
    "Soap": "2028-09-24",
    "Hair Oil": "2028-06-24",

    "Detergent Powder": "2028-09-24",
    "Dish Wash Liquid": "2028-06-24",
    "Floor Cleaner": "2028-09-24",
    "Toilet Cleaner": "2028-06-24",
    "Laundry Bleach": "2027-09-24",

    "Notebook": "2030-09-24",
    "Ball Pen": "2030-09-24",
    "Pencil": "2030-09-24",
    "Eraser": "2030-09-24",
    "Marker Pen": "2029-09-24",

    "Biscuits": "2027-01-24",
    "Bread": "2026-09-27",
    "Tomato Sauce": "2027-09-24",
    "Chips": "2027-02-24",

    "Test Milk": "2026-10-04"
}

connection = get_connection()
cursor = connection.cursor()

for product_name, expiry_date in expiry_dates.items():
    cursor.execute(
        """
        UPDATE products
        SET expiry_date = ?
        WHERE name = ?
        """,
        (expiry_date, product_name)
    )

connection.commit()
connection.close()

print("✅ Expiry dates updated successfully!")

for product_name, expiry_date in expiry_dates.items():
    print(f"{product_name} -> {expiry_date}")