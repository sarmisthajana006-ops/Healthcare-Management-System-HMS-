import streamlit as st
import sqlite3

st.set_page_config(page_title="Healthcare Pro", layout="wide")

st.markdown("""
<style>
body {background-color: #0f172a;}
.main {background-color: #0f172a;}
h1, h2, h3 {color: #e2e8f0;}
.stButton>button {
    background: linear-gradient(90deg,#22c55e,#16a34a);
    color:white;border-radius:8px;height:3em;width:100%;
}
</style>
""", unsafe_allow_html=True)

def get_db():
    return sqlite3.connect("healthcare.db", check_same_thread=False)

conn = get_db()
cursor = conn.cursor()

# ---------- TABLES ----------
cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
cursor.execute("CREATE TABLE IF NOT EXISTS patients (id INTEGER PRIMARY KEY, name TEXT, age INTEGER, disease TEXT)")
cursor.execute("CREATE TABLE IF NOT EXISTS doctors (id INTEGER PRIMARY KEY, name TEXT, specialization TEXT)")
cursor.execute("CREATE TABLE IF NOT EXISTS appointments (id INTEGER PRIMARY KEY, patient TEXT, doctor TEXT, date TEXT)")
conn.commit()

# ✅ AUTO CREATE ADMIN USER (FIXED POSITION)
cursor.execute("SELECT * FROM users WHERE username=?", ("admin",))
if not cursor.fetchone():
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", "admin"))
    conn.commit()

# ---------- LOGIN ----------
if "login" not in st.session_state:
    st.session_state.login = False

if not st.session_state.login:
    st.title("🏥 Healthcare Pro Login")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")

    if st.button("Login"):
        res = cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (user, pwd)
        ).fetchone()

        if res:
            st.session_state.login = True
            st.success("Welcome 👋")
            st.rerun()
        else:
            st.error("Invalid Credentials")

    st.stop()

# ---------- SIDEBAR ----------
menu = st.sidebar.radio("Menu", ["Dashboard","Patients","Doctors","Appointments","Logout"])

# ---------- DASHBOARD ----------
if menu == "Dashboard":
    st.title("📊 Dashboard")

    p = cursor.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
    d = cursor.execute("SELECT COUNT(*) FROM doctors").fetchone()[0]
    a = cursor.execute("SELECT COUNT(*) FROM appointments").fetchone()[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Patients", p)
    col2.metric("Doctors", d)
    col3.metric("Appointments", a)

# ---------- PATIENTS ----------
elif menu == "Patients":
    st.title("👨 Patients")

    name = st.text_input("Name")
    age = st.number_input("Age",1,120)
    disease = st.text_input("Disease")

    if st.button("Add Patient"):
        cursor.execute(
            "INSERT INTO patients (name, age, disease) VALUES (?,?,?)",
            (name, age, disease)
        )
        conn.commit()
        st.success("Patient Added")

    st.subheader("All Patients")
    st.dataframe(cursor.execute("SELECT * FROM patients").fetchall())

# ---------- DOCTORS ----------
elif menu == "Doctors":
    st.title("🩺 Doctors")

    name = st.text_input("Doctor Name")
    spec = st.text_input("Specialization")

    if st.button("Add Doctor"):
        cursor.execute(
            "INSERT INTO doctors (name, specialization) VALUES (?,?)",
            (name, spec)
        )
        conn.commit()
        st.success("Doctor Added")

    st.subheader("All Doctors")
    st.dataframe(cursor.execute("SELECT * FROM doctors").fetchall())

# ---------- APPOINTMENTS ----------
elif menu == "Appointments":
    st.title("📅 Appointments")

    p = st.text_input("Patient Name")
    d = st.text_input("Doctor Name")
    date = st.date_input("Date")

    if st.button("Book Appointment"):
        cursor.execute(
            "INSERT INTO appointments (patient, doctor, date) VALUES (?,?,?)",
            (p, d, str(date))
        )
        conn.commit()
        st.success("Appointment Booked")

    st.subheader("All Appointments")
    st.dataframe(cursor.execute("SELECT * FROM appointments").fetchall())

# ---------- LOGOUT ----------
elif menu == "Logout":
    st.session_state.login = False
    st.rerun()
