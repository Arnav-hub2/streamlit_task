import streamlit as st
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt

# ---------------- DB CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="123456789",
        database="student_performance"
    )

conn = get_connection()
cursor = conn.cursor(dictionary=True)

st.set_page_config(page_title="Student Performance System", layout="wide")
st.title("🎓 Student Performance Management System")

menu = st.sidebar.selectbox(
    "Menu",
    ["Add Student", "View Students", "Update Marks", "Delete Student", "Analytics"]
)

# ---------------- ADD STUDENT ----------------
if menu == "Add Student":
    st.subheader("➕ Add Student")

    with st.form("add_form"):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=1)
        subject = st.selectbox("Subject", ["Maths", "Science", "English"])
        marks = st.number_input("Marks", 0, 100)
        submit = st.form_submit_button("Add")

    if submit:
        cursor.execute(
            "INSERT INTO students (name, age, subject, marks) VALUES (%s,%s,%s,%s)",
            (name, age, subject, marks)
        )
        conn.commit()
        st.success("Student added successfully!")

# ---------------- VIEW STUDENTS ----------------
elif menu == "View Students":
    st.subheader("📋 All Students")

    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()
    df = pd.DataFrame(data)

    if not df.empty:
        df["Status"] = df["marks"].apply(lambda x: "Pass" if x >= 40 else "Fail")
        st.dataframe(df)
    else:
        st.warning("No records found.")

# ---------------- UPDATE MARKS ----------------
elif menu == "Update Marks":
    st.subheader("✏️ Update Student Marks")

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    if students:
        student = st.selectbox(
            "Select Student",
            students,
            format_func=lambda x: f"{x['name']} ({x['subject']})"
        )

        new_marks = st.number_input("New Marks", 0, 100)

        if st.button("Update"):
            cursor.execute(
                "UPDATE students SET marks=%s WHERE id=%s",
                (new_marks, student["id"])
            )
            conn.commit()
            st.success("Marks updated successfully!")
    else:
        st.warning("No students available.")

# ---------------- DELETE STUDENT ----------------
elif menu == "Delete Student":
    st.subheader("🗑 Delete Student")

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    if students:
        student = st.selectbox(
            "Select Student",
            students,
            format_func=lambda x: f"{x['name']} ({x['subject']})"
        )

        if st.button("Delete"):
            cursor.execute("DELETE FROM students WHERE id=%s", (student["id"],))
            conn.commit()
            st.success("Student record deleted!")
    else:
        st.warning("No students available.")

# ---------------- ANALYTICS ----------------
elif menu == "Analytics":
    st.subheader("📊 Performance Analytics")

    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()
    df = pd.DataFrame(data)

    if not df.empty:
        # Pass/Fail
        df["Status"] = df["marks"].apply(lambda x: "Pass" if x >= 40 else "Fail")

        avg_marks = df["marks"].mean()
        pass_percentage = (df[df["Status"] == "Pass"].shape[0] / len(df)) * 100
        top_scorer = df.loc[df["marks"].idxmax()]["name"]

        col1, col2, col3 = st.columns(3)
        col1.metric("Average Marks", f"{avg_marks:.2f}")
        col2.metric("Pass Percentage", f"{pass_percentage:.2f}%")
        col3.metric("Top Scorer", top_scorer)

        # Average marks per subject
        subject_avg = df.groupby("subject")["marks"].mean()

        st.write("### 📈 Subject vs Average Marks")
        fig1, ax1 = plt.subplots()
        subject_avg.plot(kind="bar", ax=ax1)
        st.pyplot(fig1)

        # Pass / Fail Pie
        st.write("### 🥧 Pass / Fail Ratio")
        status_count = df["Status"].value_counts()
        fig2, ax2 = plt.subplots()
        ax2.pie(status_count, labels=status_count.index, autopct="%1.1f%%")
        st.pyplot(fig2)

    else:
        st.warning("No data available for analysis.")
