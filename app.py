 
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from supabase import create_client, Client

# ==========================================
# 🔐 SUPABASE CONNECTION (HARDCODED)
# ==========================================

SUPABASE_URL = "https://kxcltyezggofekssyhbi.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imt4Y2x0eWV6Z2dvZmVrc3N5aGJpIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzIzNzk0MDYsImV4cCI6MjA4Nzk1NTQwNn0.GhDSjZ0HE0JzdD2n6a6CtYm_gL95nmaaY9ukh05yadM"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ==========================================
# 💰 SESSION BUDGET
# ==========================================

if "budget" not in st.session_state:
    st.session_state.budget = 5000

# ==========================================
# 📦 DATABASE FUNCTIONS
# ==========================================

def add_item_db(category, quantity, min_level, price):
    supabase.table("products").insert({
        "category": category,
        "quantity": quantity,
        "min_level": min_level,
        "price": price
    }).execute()

def get_all_items():
    response = supabase.table("products").select("*").execute()
    return response.data

def update_item(item_id, quantity, price):
    supabase.table("products").update({
        "quantity": quantity,
        "price": price,
        "updated_at": "now()"
    }).eq("id", item_id).execute()

def delete_item(item_id):
    supabase.table("products").delete().eq("id", item_id).execute()

def calculate_total_inventory_value():
    data = get_all_items()
    if data:
        df = pd.DataFrame(data)
        df["total_value"] = df["quantity"] * df["price"]
        return df["total_value"].sum()
    return 0

# ==========================================
# 🎨 USER INTERFACE
# ==========================================

st.title("📦 Smart Inventory Management System")

# Sidebar Budget
st.sidebar.subheader("💰 Budget Settings")
st.session_state.budget = st.sidebar.number_input(
    "Set Monthly Budget", min_value=0, value=st.session_state.budget
)

menu = st.sidebar.selectbox(
    "Menu",
    ["Add Item", "View Inventory", "Manage Inventory", "Expense Dashboard"]
)

# ==========================================
# ➕ ADD ITEM
# ==========================================

if menu == "Add Item":
    st.subheader("Add New Item")

    category = st.text_input("Category")
    quantity = st.number_input("Quantity", min_value=0)
    min_level = st.number_input("Minimum Level", min_value=0)
    price = st.number_input("Price", min_value=0.0)

    if st.button("Add Item"):
        add_item_db(category, quantity, min_level, price)
        st.success("Item Added Successfully!")

# ==========================================
# 📊 VIEW INVENTORY
# ==========================================

elif menu == "View Inventory":
    st.subheader("Current Inventory")

    data = get_all_items()

    if data:
        df = pd.DataFrame(data)

        # Format timestamps
        if "created_at" in df.columns:
            df["created_at"] = pd.to_datetime(df["created_at"]).dt.strftime("%Y-%m-%d %H:%M:%S")
        if "updated_at" in df.columns:
            df["updated_at"] = pd.to_datetime(df["updated_at"]).dt.strftime("%Y-%m-%d %H:%M:%S")

        st.dataframe(df)

        # Low stock alert
        low_stock = df[df["quantity"] <= df["min_level"]]
        if not low_stock.empty:
            st.warning("⚠ Low Stock Alert!")
            st.dataframe(low_stock)

        # Quantity Chart
        st.subheader("Inventory Quantity Chart")
        fig, ax = plt.subplots()
        ax.bar(df["id"].astype(str), df["quantity"])
        ax.set_xlabel("Item ID")
        ax.set_ylabel("Quantity")
        st.pyplot(fig)

    else:
        st.info("No items in inventory.")

# ==========================================
# ✏ MANAGE INVENTORY
# ==========================================

elif menu == "Manage Inventory":
    st.subheader("Update / Delete Item")

    data = get_all_items()

    if data:
        df = pd.DataFrame(data)

        item_ids = df["id"].tolist()
        selected_id = st.selectbox("Select Item ID", item_ids)

        selected_data = df[df["id"] == selected_id].iloc[0]

        new_quantity = st.number_input(
            "New Quantity",
            value=int(selected_data["quantity"]),
            min_value=0
        )

        new_price = st.number_input(
            "New Price",
            value=float(selected_data["price"]),
            min_value=0.0
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Update Item"):
                update_item(selected_id, new_quantity, new_price)
                st.success("Item Updated Successfully!")

        with col2:
            if st.button("Delete Item"):
                delete_item(selected_id)
                st.error("Item Deleted Successfully!")

    else:
        st.info("No items available.")

# ==========================================
# 💰 EXPENSE DASHBOARD
# ==========================================

elif menu == "Expense Dashboard":
    st.header("💰 Financial Dashboard")

    total_expense = calculate_total_inventory_value()

    st.metric("Total Inventory Value", f"₹ {total_expense:.2f}")
    st.metric("Monthly Budget", f"₹ {st.session_state.budget}")

    if total_expense > st.session_state.budget:
        st.error("⚠ Budget Exceeded!")
    else:
        st.success("Within Budget Limit")

    # Category Expense Chart
    data = get_all_items()
    if data:
        df = pd.DataFrame(data)
        df["total_value"] = df["quantity"] * df["price"]
        category_expense = df.groupby("category")["total_value"].sum()

        st.subheader("Expense by Category")
        fig, ax = plt.subplots()
        ax.bar(category_expense.index, category_expense.values)
        ax.set_xlabel("Category")
        ax.set_ylabel("Total Expense")
        st.pyplot(fig)