import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta

from backend.db import test_connection
from backend.inventory import (
    get_all_products,
    get_expiry_alerts,
    get_categories,
    get_suppliers,
    get_batches,
    get_movements,
    get_dashboard_summary,
    add_product,
    receive_stock,
    record_movement,
)


# -------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title="StockWise AI",
    page_icon="📦",
    layout="wide",
)

st.title("📦 StockWise AI")
st.caption("Smart Inventory and Expiry Management System")


# -------------------------------------------------
# HELPER FUNCTIONS
# -------------------------------------------------

def show_error(error):
    st.error(f"Something went wrong: {error}")


def money(value):
    return f"€{float(value or 0):,.2f}"


def load_products_df():
    """Convert product query results into a DataFrame."""
    rows = get_all_products()
    columns = [
        "Product ID",
        "Product Name",
        "SKU",
        "Category",
        "Selling Price",
        "Minimum Stock",
        "Available Stock",
    ]
    return pd.DataFrame(rows, columns=columns)


def load_movements_df():
    """Convert stock movement query results into a DataFrame."""
    rows = get_movements()
    columns = [
        "Movement ID",
        "Product Name",
        "Batch Code",
        "Movement Type",
        "Quantity",
        "Notes",
        "Date",
    ]
    return pd.DataFrame(rows, columns=columns)


# -------------------------------------------------
# DATABASE CONNECTION
# -------------------------------------------------

try:
    database_version = test_connection()
    database_connected = True
except Exception as error:
    database_connected = False
    st.error("Unable to connect to PostgreSQL.")
    st.exception(error)

if not database_connected:
    st.stop()


# -------------------------------------------------
# SIDEBAR NAVIGATION
# -------------------------------------------------

st.sidebar.title("StockWise AI")
st.sidebar.caption("Inventory Management")

page = st.sidebar.radio(
    "Go to",
    [
        "Dashboard",
        "Inventory",
        "Add Product",
        "Receive Stock",
        "Record Sale / Waste",
        "Expiry Management",
        "Reports & Insights",
    ],
)

st.sidebar.divider()
st.sidebar.success("PostgreSQL database connected")


# -------------------------------------------------
# DASHBOARD
# -------------------------------------------------

if page == "Dashboard":
    st.header("📊 Dashboard")

    try:
        summary = get_dashboard_summary()
        products = get_all_products()
        expiry_alerts = get_expiry_alerts()

        total_products = summary[0]
        total_stock = summary[1]
        low_stock_count = summary[2]
        inventory_value = summary[3]

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Products", total_products)
        col2.metric("Total Stock Units", total_stock)
        col3.metric("Low Stock Products", low_stock_count)
        col4.metric("Inventory Value", money(inventory_value))

        st.divider()

        left, right = st.columns(2)

        with left:
            st.subheader("📦 Stock by Product")
            if products:
                df = load_products_df()
                chart = px.bar(
                    df.sort_values("Available Stock", ascending=False),
                    x="Product Name",
                    y="Available Stock",
                    color="Category",
                    title="Available Inventory",
                )
                chart.update_layout(xaxis_tickangle=-45, height=420)
                st.plotly_chart(chart, use_container_width=True)
            else:
                st.info("No products have been added yet.")

        with right:
            st.subheader("📂 Products by Category")
            if products:
                df = load_products_df()
                category_df = (
                    df.groupby("Category", as_index=False)["Product ID"]
                    .count()
                    .rename(columns={"Product ID": "Products"})
                )
                chart = px.pie(
                    category_df,
                    names="Category",
                    values="Products",
                    hole=0.4,
                    title="Product Category Distribution",
                )
                st.plotly_chart(chart, use_container_width=True)
            else:
                st.info("Category information will appear here.")

        st.divider()
        st.subheader("⚠️ Low Stock Alerts")

        if products:
            df = load_products_df()
            low_stock_df = df[
                df["Available Stock"] <= df["Minimum Stock"]
            ]
            if low_stock_df.empty:
                st.success("No products are currently below their minimum stock.")
            else:
                st.dataframe(
                    low_stock_df[
                        ["Product Name", "SKU", "Available Stock", "Minimum Stock"]
                    ],
                    use_container_width=True,
                    hide_index=True,
                )
        else:
            st.info("No inventory data available.")

        st.subheader("⏰ Expiry Alerts")
        if expiry_alerts:
            expiry_df = pd.DataFrame(
                expiry_alerts,
                columns=[
                    "Product Name",
                    "Batch Code",
                    "Quantity",
                    "Expiry Date",
                    "Status",
                ],
            )
            st.dataframe(expiry_df, use_container_width=True, hide_index=True)
        else:
            st.success("No expiry alerts. Your stock looks good!")

    except Exception as error:
        show_error(error)


# -------------------------------------------------
# INVENTORY
# -------------------------------------------------

elif page == "Inventory":
    st.header("📋 Inventory Management")

    try:
        df = load_products_df()

        if df.empty:
            st.info("No products found. Add your first product.")
        else:
            search = st.text_input(
                "Search by product name or SKU",
                placeholder="Type a product name or SKU...",
            )

            filtered_df = df.copy()
            if search.strip():
                mask = (
                    filtered_df["Product Name"].str.contains(
                        search, case=False, na=False
                    )
                    | filtered_df["SKU"].str.contains(
                        search, case=False, na=False
                    )
                )
                filtered_df = filtered_df[mask]

            filtered_df["Stock Status"] = filtered_df.apply(
                lambda row: (
                    "Low Stock"
                    if row["Available Stock"] <= row["Minimum Stock"]
                    else "In Stock"
                ),
                axis=1,
            )

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True,
            )

            csv_data = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Download Inventory CSV",
                data=csv_data,
                file_name="stockwise_inventory.csv",
                mime="text/csv",
            )

    except Exception as error:
        show_error(error)


# -------------------------------------------------
# ADD PRODUCT
# -------------------------------------------------

elif page == "Add Product":
    st.header("➕ Add New Product")

    try:
        categories = get_categories()

        if not categories:
            st.warning("No categories found. Add categories to the database first.")
        else:
            category_options = {
                name: category_id
                for category_id, name in categories
            }

            with st.form("add_product_form", clear_on_submit=True):
                selected_category = st.selectbox(
                    "Category",
                    list(category_options.keys()),
                )
                product_name = st.text_input("Product Name")
                sku = st.text_input("SKU")
                selling_price = st.number_input(
                    "Selling Price (€)",
                    min_value=0.0,
                    value=1.00,
                    step=0.10,
                )
                minimum_stock = st.number_input(
                    "Minimum Stock Level",
                    min_value=0,
                    value=5,
                    step=1,
                )

                submitted = st.form_submit_button(
                    "Add Product",
                    use_container_width=True,
                )

            if submitted:
                if not product_name.strip() or not sku.strip():
                    st.error("Product name and SKU are required.")
                else:
                    try:
                        add_product(
                            category_options[selected_category],
                            product_name.strip(),
                            sku.strip(),
                            float(selling_price),
                            int(minimum_stock),
                        )
                        st.success(f"{product_name} added successfully!")
                        st.rerun()
                    except Exception as error:
                        st.error(f"Could not add product: {error}")

    except Exception as error:
        show_error(error)


# -------------------------------------------------
# RECEIVE STOCK
# -------------------------------------------------


# -------------------------------------------------
# RECEIVE STOCK
# -------------------------------------------------

elif page == "Receive Stock":

    st.header("📥 Receive New Stock")

    try:
        products = get_all_products()
        suppliers = get_suppliers()

        if not products:
            st.warning("Add products before receiving stock.")

        elif not suppliers:
            st.warning("No suppliers are available.")

        else:
            product_options = {
                f"{p[1]} ({p[2]})": p[0]
                for p in products
            }

            supplier_options = {
                name: supplier_id
                for supplier_id, name in suppliers
            }

            with st.form("receive_stock_form"):
                selected_product = st.selectbox(
                    "Select Product",
                    list(product_options.keys())
                )

                selected_supplier = st.selectbox(
                    "Select Supplier",
                    list(supplier_options.keys())
                )

                batch_code = st.text_input("Batch Code")

                quantity = st.number_input(
                    "Quantity Received",
                    min_value=1,
                    value=10,
                    step=1
                )

                unit_cost = st.number_input(
                    "Purchase Cost per Unit (€)",
                    min_value=0.01,
                    value=2.00,
                    step=0.10
                )

                expiry_date = st.date_input(
                    "Expiry Date",
                    value=date.today() + timedelta(days=365),
                    min_value=date.today()
                )

                submitted = st.form_submit_button(
                    "Receive Stock",
                    use_container_width=True
                )

            if submitted:
                if not batch_code.strip():
                    st.error("Batch code is required.")

                else:
                    try:
                        receive_stock(
                            product_options[selected_product],
                            supplier_options[selected_supplier],
                            batch_code.strip(),
                            int(quantity),
                            float(unit_cost),
                            expiry_date
                        )

                        st.success(
                            f"✅ Successfully received {quantity} units!"
                        )

                        st.info(
                            "Your stock has been saved successfully."
                        )

                    except Exception as error:
                        st.error(
                            f"Stock receiving failed: {error}"
                        )

    except Exception as error:
        st.error(f"Unable to load receiving page: {error}")

# -------------------------------------------------
# EXPIRY MANAGEMENT
# -------------------------------------------------


elif page == "Expiry Management":

    st.header("📅 Expiry Management")
    st.write("Monitor expired and upcoming-expiry inventory batches.")

    try:
        expiry_alerts = get_expiry_alerts()

        if not expiry_alerts:
            st.success("No expired or upcoming-expiry stock batches found.")
        else:
            expired = [
                row for row in expiry_alerts
                if row[4] == "EXPIRED"
            ]

            expiring_soon = [
                row for row in expiry_alerts
                if row[4] == "EXPIRING SOON"
            ]

            col1, col2 = st.columns(2)

            col1.metric("Expired Batches", len(expired))
            col2.metric("Expiring Soon", len(expiring_soon))

            st.divider()

            if expired:
                st.subheader("🔴 Expired Products")
                expired_df = pd.DataFrame(
                    expired,
                    columns=[
                        "Product Name",
                        "Batch Code",
                        "Available Quantity",
                        "Expiry Date",
                        "Status"
                    ]
                )
                st.dataframe(expired_df, use_container_width=True)

            if expiring_soon:
                st.subheader("🟡 Upcoming Expiry")
                soon_df = pd.DataFrame(
                    expiring_soon,
                    columns=[
                        "Product Name",
                        "Batch Code",
                        "Available Quantity",
                        "Expiry Date",
                        "Status"
                    ]
                )
                st.dataframe(soon_df, use_container_width=True)

            st.subheader("All Expiry Alerts")
            all_df = pd.DataFrame(
                expiry_alerts,
                columns=[
                    "Product Name",
                    "Batch Code",
                    "Available Quantity",
                    "Expiry Date",
                    "Status"
                ]
            )
            st.dataframe(all_df, use_container_width=True)

    except Exception as error:
        st.error(f"Unable to load expiry information: {error}")


# -------------------------------------------------
# RECORD SALE / WASTE
# -------------------------------------------------

elif page == "Record Sale / Waste":

    st.header("💳 Record Sale / Waste")

    try:
        batches = get_batches()

        if not batches:
            st.warning("No available stock batches found.")

        else:
            batch_options = {
                f"{b[1]} | Batch: {b[2]} | Available: {b[3]} units": b[0]
                for b in batches
            }

            with st.form("record_movement_form"):

                selected_batch = st.selectbox(
                    "Select Product Batch",
                    list(batch_options.keys())
                )

                movement_type = st.selectbox(
                    "Movement Type",
                    ["SELL", "WASTE"]
                )

                quantity = st.number_input(
                    "Quantity",
                    min_value=1,
                    value=1,
                    step=1
                )

                notes = st.text_input("Notes")

                submitted = st.form_submit_button(
                    "Record Movement",
                    use_container_width=True
                )

            if submitted:
                try:
                    record_movement(
                        batch_options[selected_batch],
                        movement_type,
                        int(quantity),
                        notes.strip()
                    )

                    st.success(
                        f"Successfully recorded {movement_type}: "
                        f"{quantity} units!"
                    )

                except Exception as error:
                    st.error(f"Movement failed: {error}")

    except Exception as error:
        st.error(f"Unable to load Record Sale / Waste: {error}")




# -------------------------------------------------
# REPORTS & INSIGHTS
# -------------------------------------------------

elif page == "Reports & Insights":
    st.header("📈 Reports & Insights")

    try:
        products_df = load_products_df()
        movements_df = load_movements_df()

        if products_df.empty:
            st.info("Add products and stock to generate reports.")
        else:
            products_df["Inventory Value (€)"] = (
                products_df["Available Stock"]
                * products_df["Selling Price"]
            )

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Inventory Value by Product")
                value_chart = px.bar(
                    products_df.sort_values(
                        "Inventory Value (€)", ascending=False
                    ),
                    x="Product Name",
                    y="Inventory Value (€)",
                    color="Category",
                    title="Estimated Value at Selling Price",
                )
                value_chart.update_layout(
                    xaxis_tickangle=-45,
                    height=420,
                )
                st.plotly_chart(value_chart, use_container_width=True)

            with col2:
                st.subheader("Stock Status Distribution")
                status_df = products_df.copy()
                status_df["Stock Status"] = status_df.apply(
                    lambda row: (
                        "Low Stock"
                        if row["Available Stock"] <= row["Minimum Stock"]
                        else "In Stock"
                    ),
                    axis=1,
                )
                status_counts = (
                    status_df["Stock Status"]
                    .value_counts()
                    .rename_axis("Status")
                    .reset_index(name="Products")
                )
                status_chart = px.pie(
                    status_counts,
                    names="Status",
                    values="Products",
                    hole=0.4,
                )
                st.plotly_chart(status_chart, use_container_width=True)

            st.divider()
            st.subheader("Recent Stock Movements")

            if movements_df.empty:
                st.info("No stock movements have been recorded.")
            else:
                st.dataframe(
                    movements_df.sort_values(
                        "Date", ascending=False
                    ).head(20),
                    use_container_width=True,
                    hide_index=True,
                )

            st.download_button(
                "⬇️ Download Movement Report",
                data=movements_df.to_csv(index=False).encode("utf-8"),
                file_name="stockwise_movements.csv",
                mime="text/csv",
            )

            st.divider()
            st.subheader("🤖 AI-Assisted Inventory Insights")
            st.caption(
                "These are rule-based recommendations using current inventory data; "
                "they are not predictions from a trained machine-learning model."
            )

            low_stock_df = products_df[
                products_df["Available Stock"]
                <= products_df["Minimum Stock"]
            ]

            if low_stock_df.empty:
                st.success("Current stock levels meet all minimum-stock thresholds.")
            else:
                for _, row in low_stock_df.iterrows():
                    recommended_order = max(
                        int(row["Minimum Stock"] * 2)
                        - int(row["Available Stock"]),
                        0,
                    )
                    st.warning(
                        f"Reorder **{row['Product Name']}**. "
                        f"Available: {row['Available Stock']}; "
                        f"minimum: {row['Minimum Stock']}. "
                        f"Suggested order quantity: {recommended_order}."
                    )

            expiry_alerts = get_expiry_alerts()
            if expiry_alerts:
                st.info(
                    f"There are {len(expiry_alerts)} batches with expired or "
                    "upcoming expiry dates. Review the Expiry Management page."
                )

    except Exception as error:
        show_error(error)
