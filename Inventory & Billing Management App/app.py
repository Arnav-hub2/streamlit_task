import streamlit as st
import mysql.connector
import pandas as pd

# ---------------- DB CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="123456789",
        database="inventory_db"
    )

conn = get_connection()
cursor = conn.cursor(dictionary=True)

st.set_page_config(page_title="Inventory Management", layout="wide")
st.title("📦 Inventory Management")

# ---------------- ADD PRODUCT ----------------
st.subheader("➕ Add Product")

with st.form("product_form"):
    name = st.text_input("Product Name")
    price = st.number_input("Price", min_value=0.0)
    stock = st.number_input("Stock", min_value=0, step=1)
    submit = st.form_submit_button("Add Product")

if submit:
    cursor.execute(
        "INSERT INTO products (name, price, stock) VALUES (%s,%s,%s)",
        (name, price, stock)
    )
    conn.commit()
    st.success("Product added successfully!")

# ---------------- VIEW INVENTORY ----------------
st.subheader("📊 Current Inventory")

cursor.execute("SELECT * FROM products")
products = cursor.fetchall()

if products:
    df = pd.DataFrame(products)
    st.dataframe(df)
else:
    st.warning("No products available.")
