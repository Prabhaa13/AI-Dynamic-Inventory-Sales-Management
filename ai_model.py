from database import get_connection
import pandas as pd
from sklearn.ensemble import RandomForestRegressor


def predict_demand(product_id):

    connection = get_connection()

    df = pd.read_sql_query(
        """
        SELECT sale_date, quantity
        FROM sales
        WHERE product_id = ?
        ORDER BY id
        """,
        connection,
        params=(product_id,)
    )

    connection.close()

    # No sales data
    if df.empty:
        return 0

    # Convert quantity to numeric
    df["quantity"] = pd.to_numeric(
        df["quantity"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["quantity"]
    )

    if df.empty:
        return 0

    # Create sequential day number
    daily_sales = (
        df.groupby("sale_date")["quantity"]
        .sum()
        .reset_index()
    )

    daily_sales["day_number"] = range(
        len(daily_sales)
    )

    # Minimum data
    if len(daily_sales) < 5:

        prediction = daily_sales[
            "quantity"
        ].mean()

        return max(
            0,
            round(prediction)
        )

    # Features
    X = daily_sales[
        ["day_number"]
    ]

    y = daily_sales[
        "quantity"
    ]

    # Random Forest AI model
    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )

    model.fit(X, y)

    # Predict next day
    next_day = pd.DataFrame({
        "day_number": [len(daily_sales)]
    })

    prediction = model.predict(
        next_day
    )[0]

    return max(
        0,
        round(prediction)
    )


# ==================================
# SALES ANOMALY DETECTION
# ==================================

def detect_sales_anomalies(product_id):

    connection = get_connection()

    df = pd.read_sql_query(
        """
        SELECT sale_date, quantity
        FROM sales
        WHERE product_id = ?
        ORDER BY id
        """,
        connection,
        params=(product_id,)
    )

    connection.close()

    if df.empty:
        return []

    # Convert quantity to numeric
    df["quantity"] = pd.to_numeric(
        df["quantity"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["quantity"]
    )

    if len(df) < 5:
        return []

    # Calculate average
    mean_sales = df["quantity"].mean()

    # Calculate standard deviation
    std_sales = df["quantity"].std()

    # If all sales are same
    if std_sales == 0:
        return []

    # Anomaly threshold
    upper_limit = (
        mean_sales + (2 * std_sales)
    )

    # Find unusual sales
    anomalies = df[
        df["quantity"] > upper_limit
    ]

    return anomalies.to_dict(
        orient="records"
    )