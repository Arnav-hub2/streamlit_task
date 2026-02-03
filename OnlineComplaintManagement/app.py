import streamlit as st
import mysql.connector
import re

# ---------------- DB CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="123456789",
        database="complaint_system"
    )

conn = get_connection()
cursor = conn.cursor()

st.set_page_config(page_title="Complaint Registration", layout="centered")

st.title("📢 Online Complaint Registration System")

# ---------------- FORM ----------------
with st.form("complaint_form"):
    name = st.text_input("Name")
    email = st.text_input("Email")
    category = st.selectbox(
        "Complaint Category",
        ["Infrastructure", "Academic", "Hostel", "Examination", "Other"]
    )
    description = st.text_area("Complaint Description")
    submit = st.form_submit_button("Submit Complaint")

# ---------------- VALIDATION & INSERT ----------------
if submit:
    if not name or not email or not description:
        st.error("All fields are required!")
    elif not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        st.error("Invalid email format!")
    else:
        cursor.execute(
            """
            INSERT INTO complaints (name, email, category, description)
            VALUES (%s, %s, %s, %s)
            """,
            (name, email, category, description)
        )
        conn.commit()
        complaint_id = cursor.lastrowid
        st.success(f"Complaint submitted successfully! 🆔 ID: {complaint_id}")
