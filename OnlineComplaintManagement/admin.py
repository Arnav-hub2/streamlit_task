import streamlit as st
import mysql.connector
import pandas as pd

# ---------------- DB CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="123456789",
        database="complaint_system"
    )

conn = get_connection()
cursor = conn.cursor(dictionary=True)

st.set_page_config(page_title="Admin Dashboard", layout="wide")

st.sidebar.title("🛠 Admin Panel")
menu = st.sidebar.selectbox(
    "Menu",
    ["View All Complaints", "Search by Complaint ID"]
)

st.title("📊 Complaint Management Dashboard")

# ---------------- VIEW ALL COMPLAINTS ----------------
if menu == "View All Complaints":
    cursor.execute("SELECT * FROM complaints ORDER BY created_at DESC")
    complaints = cursor.fetchall()

    if complaints:
        for comp in complaints:
            with st.expander(f"🆔 Complaint ID: {comp['id']} | Status: {comp['status']}"):
                st.write(f"**Name:** {comp['name']}")
                st.write(f"**Email:** {comp['email']}")
                st.write(f"**Category:** {comp['category']}")
                st.write(f"**Description:** {comp['description']}")
                st.write(f"**Created At:** {comp['created_at']}")

                new_status = st.selectbox(
                    "Update Status",
                    ["Open", "In Progress", "Closed"],
                    index=["Open", "In Progress", "Closed"].index(comp["status"]),
                    key=comp["id"]
                )

                if st.button("Update Status", key=f"btn{comp['id']}"):
                    cursor.execute(
                        "UPDATE complaints SET status=%s WHERE id=%s",
                        (new_status, comp["id"])
                    )
                    conn.commit()
                    st.success("Status updated successfully!")
    else:
        st.warning("No complaints found!")

# ---------------- SEARCH BY ID ----------------
elif menu == "Search by Complaint ID":
    comp_id = st.number_input("Enter Complaint ID", min_value=1, step=1)

    if st.button("Search"):
        cursor.execute(
            "SELECT * FROM complaints WHERE id=%s",
            (comp_id,)
        )
        comp = cursor.fetchone()

        if comp:
            st.subheader("Complaint Details")
            st.write(comp)
        else:
            st.error("Complaint not found!")
