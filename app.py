import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, datetime

from database import (
    create_tables,
    add_stock,
    update_expiry_date,
    get_expiry_date,
    get_connection
)

from products import (
    add_product,
    get_products,
    update_product,
    delete_product
)

from sales import (
    record_sale,
    get_sales,
    get_today_sales,
    generate_demo_sales
)

from ai_model import (
    predict_demand,
    detect_sales_anomalies
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI Inventory & Sales Management",
    page_icon="📦",
    layout="wide"
)


# =========================================================
# CREATE DATABASE TABLES
# =========================================================

create_tables()


# =========================================================
# USER LOGIN SYSTEM - CORRECTED
# =========================================================

def check_login(username, password):
    """
    Verify username and password using the SQLite users table.
    Username matching ignores letter case and extra spaces.
    Password matching remains exact.
    """

    clean_username = (username or "").strip()

    if not clean_username or not password:
        return None

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT username, role
            FROM users
            WHERE username = ? COLLATE NOCASE
              AND password = ?
            LIMIT 1
            """,
            (clean_username, password)
        )

        return cursor.fetchone()

    finally:
        connection.close()


# =========================================================
# LOGIN SESSION
# =========================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "role" not in st.session_state:
    st.session_state.role = ""


# =========================================================
# LOGIN / REGISTER PAGE
# =========================================================

if not st.session_state.logged_in:

    st.title("📦 AI-POWERED DYNAMIC INVENTORY AND SALES MANAGEMENT SYSTEM")

    login_tab, register_tab = st.tabs(
        ["🔑 Login", "📝 Register"]
    )

    # -----------------------------------------------------
    # LOGIN
    # -----------------------------------------------------

    with login_tab:

        st.subheader("User Login")

        username = st.text_input(
            "Username",
            key="login_username"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", key="login_button"):

            user = check_login(username, password)

            if user:

                st.session_state.logged_in = True
                st.session_state.username = user[0]
                st.session_state.role = user[1]

                st.success("✅ Login successful!")
                st.rerun()

            else:

                st.error(
                    "❌ Invalid username or password. "
                    "Check your registered account and database."
                )

    # -----------------------------------------------------
    # REGISTER
    # -----------------------------------------------------

    with register_tab:

        st.subheader("Create New Account")

        new_username = st.text_input(
            "Username",
            key="register_username"
        )

        new_password = st.text_input(
            "Password",
            type="password",
            key="register_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="confirm_password"
        )

        selected_role = st.selectbox(
            "Select Role",
            ["Staff", "Admin"],
            key="register_role"
        )

        if st.button("Register", key="register_button"):

            clean_new_username = new_username.strip()

            if not clean_new_username:
                st.error("❌ Please enter a username.")

            elif not new_password:
                st.error("❌ Please enter a password.")

            elif new_password != confirm_password:
                st.error("❌ Passwords do not match.")

            else:

                connection = get_connection()

                try:
                    cursor = connection.cursor()

                    cursor.execute(
                        """
                        INSERT INTO users
                            (username, password, role)
                        VALUES (?, ?, ?)
                        """,
                        (
                            clean_new_username,
                            new_password,
                            selected_role
                        )
                    )

                    connection.commit()

                    st.success(
                        f"✅ Registration successful as {selected_role}!"
                    )

                    st.info(
                        "You can now log in using your new account."
                    )

                except Exception:
                    st.error(
                        "❌ Username already exists, "
                        "or the account could not be created."
                    )

                finally:
                    connection.close()

    # Stop the app until the user logs in.
    st.stop()


# =========================================================
# MAIN TITLE
# =========================================================

st.title("📦 AI-Powered Dynamic Inventory & Sales Management")


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.success(
    f"👤 User: {st.session_state.username}"
)

st.sidebar.info(
    f"🔐 Role: {st.session_state.role}"
)


# =========================================================
# LOGOUT
# =========================================================

if st.sidebar.button("🚪 Logout"):

    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = ""

    st.rerun()


# =========================================================
# NAVIGATION
# =========================================================

menu_options = {
    "📊 Dashboard": "Dashboard",
    "📦 Products": "Products",
    "🛒 Sales": "Sales",
    "📥 Stock-In": "Stock-In",
    "📈 Reports": "Reports",
    "🤖 AI Data": "AI Data",
    "🔮 AI Demand Prediction": "AI Demand Prediction",
    "🔄 Smart Restock": "Smart Restock",
    "🏷️ Demand Classification": "Demand Classification",
    "🚨 Sales Anomaly Detection": "Sales Anomaly Detection"
}

selected_menu = st.sidebar.radio(
    "🧭 Navigation",
    list(menu_options.keys())
)

menu = menu_options[selected_menu]

# =========================================================
# DASHBOARD
# =========================================================

if menu == "Dashboard":

    st.header("📊 Dashboard")

    products = get_products()

    total_products = len(products)

    total_stock = sum(
        product[4] for product in products
    )

    low_stock = sum(
        1 for product in products
        if product[4] <= product[5]
    )

    today_sales = get_today_sales()

    # Dashboard metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Products", total_products)
    col2.metric("Total Stock", total_stock)
    col3.metric("Low Stock Products", low_stock)
    col4.metric("Today's Sales", f"₹{today_sales:,.2f}")

    # Low stock alerts
    low_stock_products = [
        product for product in products
        if product[4] <= product[5]
    ]

    if low_stock_products:

        st.warning("⚠️ Low Stock Alert")

        for product in low_stock_products:

            st.write(
                f"🔔 **{product[1]}** — "
                f"Current Stock: {product[4]} | "
                f"Minimum Stock: {product[5]}"
            )

    else:

        st.success("✅ All products have sufficient stock.")

    # Expiry alerts
    st.subheader("⏳ Expiry Alerts")

    today = date.today()
    expiry_alerts = []

    for product in products:

        expiry_value = get_expiry_date(product[0])

        if expiry_value:

            try:
                expiry_date = datetime.strptime(
                    expiry_value, "%Y-%m-%d"
                ).date()

                days_left = (expiry_date - today).days

                if days_left < 0:

                    expiry_alerts.append({
                        "Product": product[1],
                        "Expiry Date": expiry_value,
                        "Status": "🔴 Expired",
                        "Days": abs(days_left)
                    })

                elif days_left <= 30:

                    expiry_alerts.append({
                        "Product": product[1],
                        "Expiry Date": expiry_value,
                        "Status": "🟠 Expiring Soon",
                        "Days": days_left
                    })

            except ValueError:
                pass

    if expiry_alerts:

        for item in expiry_alerts:

            if item["Status"] == "🔴 Expired":

                st.error(
                    f"🚨 **{item['Product']}** — "
                    f"Expired on {item['Expiry Date']}"
                )

            else:

                st.warning(
                    f"⚠️ **{item['Product']}** — "
                    f"Expires on {item['Expiry Date']} "
                    f"({item['Days']} days left)"
                )

    else:

        st.success(
            "✅ No products are expired or expiring within 30 days."
        )

    # Current inventory
    st.subheader("📦 Current Inventory")

    if products:

        inventory_data = []

        for product in products:

            expiry_value = get_expiry_date(product[0])

            inventory_data.append({
                "ID": product[0],
                "Product": product[1],
                "Category": product[2],
                "Price": product[3],
                "Stock": product[4],
                "Minimum Stock": product[5],
                "Expiry Date": (
                    expiry_value if expiry_value else "Not Set"
                )
            })

        st.dataframe(
            inventory_data,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No products available. Go to Products and add a product."
        )


# =========================================================
# PRODUCTS
# =========================================================

elif menu == "Products":

    st.header("📦 Product Management")

    tab1, tab2, tab3 = st.tabs(
        ["➕ Add Product", "✏️ Update Product", "🗑️ Delete Product"]
    )

    # -----------------------------------------------------
    # ADD PRODUCT
    # -----------------------------------------------------

    with tab1:

        st.subheader("Add New Product")

        with st.form("add_product_form"):

            product_name = st.text_input("Product Name")
            category = st.text_input("Category")

            price = st.number_input(
                "Selling Price",
                min_value=0.0,
                step=0.01
            )

            quantity = st.number_input(
                "Initial Stock",
                min_value=0,
                step=1
            )

            min_stock = st.number_input(
                "Minimum Stock Level",
                min_value=0,
                step=1
            )

            expiry_date = st.date_input(
                "Expiry Date",
                min_value=date.today()
            )

            submit = st.form_submit_button("Add Product")

            if submit:

                if product_name.strip() and category.strip():

                    add_product(
                        product_name.strip(),
                        category.strip(),
                        price,
                        int(quantity),
                        int(min_stock)
                    )

                    products_after_add = get_products()

                    if products_after_add:

                        new_product_id = products_after_add[0][0]

                        update_expiry_date(
                            new_product_id,
                            str(expiry_date)
                        )

                    st.success(
                        f"✅ {product_name} added successfully!"
                    )

                    st.rerun()

                else:

                    st.error(
                        "Please enter Product Name and Category."
                    )

    products = get_products()

    # -----------------------------------------------------
    # UPDATE PRODUCT
    # -----------------------------------------------------

    with tab2:

        st.subheader("Update Product")

        if products:

            product_options = {
                f"{p[0]} - {p[1]}": p for p in products
            }

            selected = st.selectbox(
                "Select Product",
                list(product_options.keys())
            )

            product = product_options[selected]

            existing_expiry = get_expiry_date(product[0])

            if existing_expiry:

                try:

                    existing_expiry_date = datetime.strptime(
                        existing_expiry, "%Y-%m-%d"
                    ).date()

                except ValueError:

                    existing_expiry_date = date.today()

            else:

                existing_expiry_date = date.today()

            with st.form("update_product_form"):

                new_name = st.text_input(
                    "Product Name",
                    value=product[1]
                )

                new_category = st.text_input(
                    "Category",
                    value=product[2]
                )

                new_price = st.number_input(
                    "Selling Price",
                    value=float(product[3]),
                    min_value=0.0,
                    step=0.01
                )

                new_quantity = st.number_input(
                    "Stock Quantity",
                    value=int(product[4]),
                    min_value=0,
                    step=1
                )

                new_min_stock = st.number_input(
                    "Minimum Stock Level",
                    value=int(product[5]),
                    min_value=0,
                    step=1
                )

                new_expiry_date = st.date_input(
                    "Expiry Date",
                    value=existing_expiry_date
                )

                update_button = st.form_submit_button("Update Product")

                if update_button:

                    update_product(
                        product[0],
                        new_name.strip(),
                        new_category.strip(),
                        new_price,
                        int(new_quantity),
                        int(new_min_stock)
                    )

                    update_expiry_date(
                        product[0],
                        str(new_expiry_date)
                    )

                    st.success("✅ Product updated successfully!")
                    st.rerun()

        else:

            st.info("No products available.")

    # -----------------------------------------------------
    # DELETE PRODUCT
    # -----------------------------------------------------

    with tab3:

        st.subheader("Delete Product")

        if products:

            product_options = {
                f"{p[0]} - {p[1]}": p for p in products
            }

            selected_delete = st.selectbox(
                "Select Product",
                list(product_options.keys()),
                key="delete_product"
            )

            product = product_options[selected_delete]

            if st.button("Delete Product", type="secondary"):

                delete_product(product[0])

                st.success("✅ Product deleted successfully!")
                st.rerun()

        else:

            st.info("No products available.")
    # =========================================================
# SALES
# =========================================================

elif menu == "Sales":

    st.header("🛒 Sales Management")

    products = get_products()

    if products:

        product_options = {
            f"{p[0]} - {p[1]} (Stock: {p[4]})": p
            for p in products
        }

        selected = st.selectbox(
            "Select Product",
            list(product_options.keys())
        )

        product = product_options[selected]

        product_id = product[0]
        product_name = product[1]
        price = product[3]
        stock = product[4]

        st.write(f"**Product:** {product_name}")
        st.write(f"**Price:** ₹{price:,.2f}")
        st.write(f"**Available Stock:** {stock}")

        if stock > 0:

            quantity = st.number_input(
                "Quantity",
                min_value=1,
                max_value=int(stock),
                value=1,
                step=1
            )

            total = quantity * price

            st.info(f"Total Amount: ₹{total:,.2f}")

            if st.button("💰 Complete Sale"):

                success, message = record_sale(
                    product_id,
                    int(quantity),
                    price
                )

                if success:

                    st.success(f"✅ {message}")

                    st.info(
                        "📦 Stock has been updated successfully."
                    )

                    st.rerun()

                else:

                    st.error(f"❌ {message}")

        else:

            st.warning(
                "This product is out of stock. "
                "Please add stock before making a sale."
            )

    else:

        st.warning(
            "No products available. Please add products first."
        )

    st.divider()

    st.subheader("📋 Sales History")

    sales = get_sales()

    if sales:

        st.dataframe(
            [
                {
                    "Sale ID": sale[0],
                    "Product": sale[1],
                    "Quantity": sale[2],
                    "Total": f"₹{sale[3]:,.2f}",
                    "Date": sale[4]
                }
                for sale in sales
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No sales recorded yet.")


# =========================================================
# STOCK-IN
# =========================================================

elif menu == "Stock-In":

    st.header("📥 Stock-In Management")

    products = get_products()

    if products:

        product_options = {
            f"{p[0]} - {p[1]} (Current Stock: {p[4]})": p
            for p in products
        }

        selected = st.selectbox(
            "Select Product",
            list(product_options.keys())
        )

        product = product_options[selected]

        product_id = product[0]
        product_name = product[1]
        current_stock = product[4]

        st.write(f"**Product:** {product_name}")
        st.write(f"**Current Stock:** {current_stock}")

        purchase_quantity = st.number_input(
            "Purchase Quantity",
            min_value=1,
            step=1
        )

        if st.button("📥 Add Stock"):

            add_stock(
                product_id,
                int(purchase_quantity)
            )

            st.success(
                f"✅ {purchase_quantity} units added to "
                f"{product_name} successfully!"
            )

            st.rerun()

    else:

        st.warning(
            "No products available. Please add products first."
        )


# =========================================================
# REPORTS & ANALYTICS
# =========================================================

elif menu == "Reports":

    st.header("📊 Reports & Analytics")

    sales = get_sales()

    if sales:

        df = pd.DataFrame(
            sales,
            columns=[
                "Sale ID",
                "Product",
                "Quantity",
                "Total",
                "Date"
            ]
        )

        total_revenue = df["Total"].sum()
        total_units = df["Quantity"].sum()
        total_transactions = len(df)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "💰 Total Revenue",
            f"₹{total_revenue:,.2f}"
        )

        col2.metric(
            "📦 Units Sold",
            int(total_units)
        )

        col3.metric(
            "🧾 Transactions",
            total_transactions
        )

        st.divider()

        st.subheader("📦 Product-wise Sales")

        product_sales = (
            df.groupby("Product")["Quantity"]
            .sum()
            .reset_index()
        )

        fig1 = px.bar(
            product_sales,
            x="Product",
            y="Quantity",
            title="Units Sold by Product"
        )

        st.plotly_chart(
            fig1,
            use_container_width=True
        )

        st.subheader("💰 Revenue by Product")

        product_revenue = (
            df.groupby("Product")["Total"]
            .sum()
            .reset_index()
        )

        fig2 = px.pie(
            product_revenue,
            names="Product",
            values="Total",
            title="Revenue Distribution"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

        st.subheader("📋 Detailed Sales Report")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No sales data available yet. Complete some sales first."
        )


# =========================================================
# AI DATA
# =========================================================

elif menu == "AI Data":

    st.header("🤖 AI Training Data")

    st.write(
        "Generate 30 days of demo sales history "
        "for AI demand prediction."
    )

    st.warning(
        "⚠️ This creates synthetic/demo sales data "
        "for project demonstration and AI model training."
    )

    if st.button("📊 Generate Demo Sales Data"):

        result = generate_demo_sales()

        if result:

            st.success(
                "✅ 30 days of demo sales data generated successfully!"
            )

            st.info(
                "You can now use this sales history "
                "for AI demand prediction."
            )

        else:

            st.warning(
                "⚠️ Demo sales data already exists. "
                "New duplicate data was not generated."
            )


# =========================================================
# AI DEMAND PREDICTION
# =========================================================

elif menu == "AI Demand Prediction":

    st.header("🤖 AI Demand Prediction")

    st.write(
        "Predict the expected sales demand for the next day "
        "using historical sales data."
    )

    products = get_products()

    if products:

        product_options = {
            f"{p[0]} - {p[1]}": p for p in products
        }

        selected_product = st.selectbox(
            "Select Product",
            list(product_options.keys())
        )

        product = product_options[selected_product]

        product_id = product[0]
        product_name = product[1]
        current_stock = product[4]
        minimum_stock = product[5]

        col1, col2 = st.columns(2)

        col1.metric("📦 Current Stock", current_stock)
        col2.metric("⚠️ Minimum Stock", minimum_stock)

        if st.button("🔮 Predict Demand"):

            prediction = predict_demand(product_id)

            st.divider()

            st.subheader("🤖 AI Prediction Result")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Predicted Next-Day Demand",
                f"{prediction} units"
            )

            col2.metric(
                "Current Stock",
                f"{current_stock} units"
            )

            if current_stock < prediction:

                col3.metric(
                    "Stock Status",
                    "⚠️ Restock Needed"
                )

                st.warning(
                    f"⚠️ **{product_name}** may need restocking. "
                    f"Predicted demand is {prediction} units, "
                    f"while current stock is only {current_stock} units."
                )

            else:

                col3.metric(
                    "Stock Status",
                    "✅ Stock Available"
                )

                st.success(
                    f"✅ Current stock appears sufficient "
                    f"for the predicted demand of {prediction} units."
                )

            st.info(
                "ℹ️ Prediction uses historical sales data "
                "and the project's demand-prediction model."
            )

    else:

        st.warning(
            "No products available. Please add products first."
        )


# =========================================================
# SMART RESTOCK
# =========================================================

elif menu == "Smart Restock":

    st.header("📦 Smart Restock Recommendation")

    st.write(
        "AI predicted demand is compared with current stock "
        "to identify products that may need restocking."
    )

    products = get_products()

    if products:

        restock_data = []

        for product in products:

            product_id = product[0]
            product_name = product[1]
            category = product[2]
            current_stock = product[4]
            minimum_stock = product[5]

            predicted_demand = predict_demand(product_id)

            target_stock = max(
                predicted_demand,
                minimum_stock
            )

            recommended_quantity = max(
                0,
                target_stock - current_stock
            )

            if current_stock <= minimum_stock:

                status = "⚠️ Low Stock"

            elif current_stock < predicted_demand:

                status = "🔴 Restock Needed"

            else:

                status = "✅ Sufficient"

            restock_data.append({
                "Product": product_name,
                "Category": category,
                "Current Stock": current_stock,
                "AI Predicted Demand": predicted_demand,
                "Recommended Restock": recommended_quantity,
                "Status": status
            })

        restock_df = pd.DataFrame(restock_data)

        st.subheader("🤖 AI-Based Restock Analysis")

        st.dataframe(
            restock_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        products_to_restock = restock_df[
            restock_df["Recommended Restock"] > 0
        ]

        if not products_to_restock.empty:

            st.warning(
                "⚠️ Some products may require restocking."
            )

            for _, row in products_to_restock.iterrows():

                st.write(
                    f"📦 **{row['Product']}** → "
                    f"Recommended Restock: "
                    f"**{row['Recommended Restock']} units**"
                )

        else:

            st.success(
                "✅ Current stock is sufficient for predicted demand."
            )

    else:

        st.warning(
            "No products available. Please add products first."
        )


# =========================================================
# DEMAND CLASSIFICATION
# =========================================================

elif menu == "Demand Classification":

    st.header("📊 AI Demand Classification")

    st.write(
        "Classify products into High, Medium, or Low "
        "demand based on AI predicted sales."
    )

    products = get_products()

    if products:

        demand_data = []

        for product in products:

            product_id = product[0]
            product_name = product[1]
            category = product[2]
            current_stock = product[4]

            predicted_demand = predict_demand(product_id)

            if predicted_demand >= 6:

                demand_level = "🔴 High Demand"

            elif predicted_demand >= 3:

                demand_level = "🟡 Medium Demand"

            else:

                demand_level = "🟢 Low Demand"

            demand_data.append({
                "Product": product_name,
                "Category": category,
                "Current Stock": current_stock,
                "AI Predicted Demand": predicted_demand,
                "Demand Level": demand_level
            })

        demand_df = pd.DataFrame(demand_data)

        st.subheader("🤖 AI Demand Classification")

        st.dataframe(
            demand_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        high_demand = sum(
            demand_df["Demand Level"] == "🔴 High Demand"
        )

        medium_demand = sum(
            demand_df["Demand Level"] == "🟡 Medium Demand"
        )

        low_demand = sum(
            demand_df["Demand Level"] == "🟢 Low Demand"
        )

        st.subheader("📈 Demand Summary")

        col1, col2, col3 = st.columns(3)

        col1.metric("🔴 High Demand", high_demand)
        col2.metric("🟡 Medium Demand", medium_demand)
        col3.metric("🟢 Low Demand", low_demand)

    else:

        st.warning(
            "No products available. Please add products first."
        )


# =========================================================
# SALES ANOMALY DETECTION
# =========================================================

elif menu == "Sales Anomaly Detection":

    st.header("🚨 Sales Anomaly Detection")

    st.write(
        "AI identifies unusual sales quantities "
        "that are significantly higher than normal sales."
    )

    products = get_products()

    if products:

        product_options = {
            f"{p[0]} - {p[1]}": p for p in products
        }

        selected_product = st.selectbox(
            "Select Product",
            list(product_options.keys())
        )

        product = product_options[selected_product]

        product_id = product[0]
        product_name = product[1]

        if st.button("🔍 Detect Anomalies"):

            anomalies = detect_sales_anomalies(product_id)

            st.divider()

            if anomalies:

                st.error(
                    f"🚨 {len(anomalies)} unusual sale(s) detected!"
                )

                anomaly_df = pd.DataFrame(anomalies)

                anomaly_df = anomaly_df.rename(
                    columns={
                        "sale_date": "Sale Date",
                        "quantity": "Quantity Sold"
                    }
                )

                st.dataframe(
                    anomaly_df,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.success(
                    f"✅ No unusual sales detected for {product_name}."
                )

    else:

        st.warning(
            "No products available. Please add products first."
        )