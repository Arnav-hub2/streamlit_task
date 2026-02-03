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
        database="student_portal"
    )

conn = get_connection()
cursor = conn.cursor(dictionary=True)

st.set_page_config(page_title="Student Attendance Portal", layout="wide")

# ---------------- SESSION ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = True   # simple session handling

# ---------------- TITLE ----------------
st.title("🎓 Student Attendance & Marks Portal")

menu = st.sidebar.selectbox(
    "Menu",
    ["Add Student", "Mark Attendance", "Add Marks", "View Records"]
)

# ---------------- ADD STUDENT ----------------
if menu == "Add Student":
    st.subheader("➕ Add Student")

    with st.form("student_form"):
        roll = st.text_input("Roll No")
        name = st.text_input("Name")
        class_name = st.selectbox("Class", ["A", "B", "C"])
        submit = st.form_submit_button("Add Student")

    if submit:
        try:
            cursor.execute(
                "INSERT INTO students (roll_no, name, class) VALUES (%s,%s,%s)",
                (roll, name, class_name)
            )
            conn.commit()
            st.success("Student added successfully!")
        except:
            st.error("Roll number already exists!")

# ---------------- MARK ATTENDANCE ----------------
elif menu == "Mark Attendance":
    st.subheader("📅 Mark Attendance")

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    if students:
        student = st.selectbox(
            "Select Student",
            students,
            format_func=lambda x: f"{x['roll_no']} - {x['name']}"
        )

        att_status = st.radio("Status", ["Present", "Absent"])
        att_date = st.date_input("Date", date.today())

        if st.button("Submit Attendance"):
            cursor.execute(
                "INSERT INTO attendance (student_id, date, status) VALUES (%s,%s,%s)",
                (student["id"], att_date, att_status)
            )
            conn.commit()
            st.success("Attendance marked successfully!")
    else:
        st.error("No students found!")

# ---------------- ADD MARKS ----------------
elif menu == "Add Marks":
    st.subheader("📝 Add Marks")

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    if students:
        student = st.selectbox(
            "Select Student",
            students,
            format_func=lambda x: f"{x['roll_no']} - {x['name']}"
        )

        subject = st.selectbox("Subject", ["Maths", "Science", "English"])
        marks = st.number_input("Marks", 0, 100)

        if st.button("Add Marks"):
            cursor.execute(
                "INSERT INTO marks (student_id, subject, marks) VALUES (%s,%s,%s)",
                (student["id"], subject, marks)
            )
            conn.commit()
            st.success("Marks added successfully!")
    else:
        st.error("No students available!")

# ---------------- VIEW RECORDS ----------------
elif menu == "View Records":
    st.subheader("📊 View Student Records")

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    if students:
        student = st.selectbox(
            "Select Student",
            students,
            format_func=lambda x: f"{x['roll_no']} - {x['name']}"
        )

        # Attendance History
        cursor.execute(
            "SELECT date, status FROM attendance WHERE student_id=%s",
            (student["id"],)
        )
        att_df = pd.DataFrame(cursor.fetchall())

        if not att_df.empty:
            st.write("### Attendance History")
            st.dataframe(att_df)

            total = len(att_df)
            present = len(att_df[att_df["status"] == "Present"])
            percentage = (present / total) * 100

            st.info(f"Attendance Percentage: {percentage:.2f}%")
        else:
            st.warning("No attendance records!")

        # Marks
        cursor.execute(
            "SELECT subject, marks FROM marks WHERE student_id=%s",
            (student["id"],)
        )
        marks_df = pd.DataFrame(cursor.fetchall())

        if not marks_df.empty:
            st.write("### Marks")
            st.dataframe(marks_df)

            avg_marks = marks_df["marks"].mean()
            status = "Pass" if avg_marks >= 40 else "Fail"

            if status == "Pass":
                st.success(f"Status: {status}")
            else:
                st.error(f"Status: {status}")
        else:
            st.warning("No marks records!")
    else:
        st.error("No students found!")
