import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date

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

st.set_page_config(page_title="Billing System", layout="wide")
st.title("🧾 Billing System")

# ---------------- SESSION CART ----------------
if "cart" not in st.session_state:
    st.session_state.cart = []

# ---------------- FETCH PRODUCTS ----------------
cursor.execute("SELECT * FROM products WHERE stock > 0")
products = cursor.fetchall()

# ---------------- ADD TO CART ----------------
st.subheader("🛒 Add to Cart")

if products:
    product = st.selectbox(
        "Select Product",
        products,
        format_func=lambda x: f"{x['name']} (₹{x['price']})"
    )

    qty = st.number_input("Quantity", min_value=1, max_value=product["stock"])

    if st.button("Add to Cart"):
        st.session_state.cart.append({
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "qty": qty
        })
        st.success("Added to cart!")
else:
    st.error("No products in stock!")

# ---------------- CART DISPLAY ----------------
st.subheader("🧺 Cart")

if st.session_state.cart:
    cart_df = pd.DataFrame(st.session_state.cart)
    cart_df["Total"] = cart_df["price"] * cart_df["qty"]
    st.dataframe(cart_df)

    total_amount = cart_df["Total"].sum()

    col1, col2 = st.columns(2)
    col1.metric("Total Amount", f"₹{total_amount}")
    col2.metric("Items", len(cart_df))

    # ---------------- GENERATE BILL ----------------
    if st.button("Generate Bill"):
        cursor.execute(
            "INSERT INTO bills (bill_date, total_amount) VALUES (%s,%s)",
            (date.today(), total_amount)
        )
        conn.commit()
        bill_id = cursor.lastrowid

        for item in st.session_state.cart:
            cursor.execute(
                "INSERT INTO bill_items (bill_id, product_id, quantity) VALUES (%s,%s,%s)",
                (bill_id, item["id"], item["qty"])
            )
            cursor.execute(
                "UPDATE products SET stock = stock - %s WHERE id = %s",
                (item["qty"], item["id"])
            )

        conn.commit()
        st.session_state.cart = []

        bill_text = f"Bill ID: {bill_id}\nTotal: ₹{total_amount}"
        st.download_button(
            "Download Bill",
            bill_text,
            file_name="bill.txt"
        )

        st.success("Bill generated successfully!")
else:
    st.info("Cart is empty.")

# ---------------- DAILY SALES ----------------
st.subheader("📈 Daily Sales Summary")

cursor.execute(
    "SELECT SUM(total_amount) as total FROM bills WHERE bill_date=%s",
    (date.today(),)
)
result = cursor.fetchone()

if result["total"]:
    st.metric("Today's Sales", f"₹{result['total']}")
else:
    st.metric("Today's Sales", "₹0")
