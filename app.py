

import streamlit as st
import pandas as pd
import joblib
import sqlite3
import matplotlib.pyplot as plt
import hashlib
import os
from datetime import datetime

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Smart Soil Fertility AI",
    page_icon="🌱",
    layout="wide"
)

st.markdown("""
<style>
.main {
    background-color: #f5f9f4;
}
h1, h2, h3 {
    color: #245c36;
}
.stButton>button {
    background-color: #267344;
    color: white;
    border-radius: 8px;
    height: 45px;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

# ---------------- DATABASE ----------------

DB_NAME = "soil_history.db"

def connect_db():
    return sqlite3.connect(DB_NAME)

def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            nitrogen REAL,
            phosphorus REAL,
            potassium REAL,
            ph REAL,
            temperature REAL,
            humidity REAL,
            fertility TEXT,
            recommendation TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()

create_tables()

# ---------------- PASSWORD HASHING ----------------

def hash_password(password):
    return hashlib.sha256(
        password.encode()
    ).hexdigest()

# ---------------- USER REGISTRATION ----------------

def register_user(username, password):
    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users(username,password) VALUES (?,?)",
            (username, hash_password(password))
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

# ---------------- USER LOGIN ----------------

def login_user(username, password):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, hash_password(password))
    )

    user = cursor.fetchone()
    conn.close()

    return user is not None

# ---------------- SAVE PREDICTION ----------------

def save_prediction(username, values, result, recommendation):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO predictions(
            username, nitrogen, phosphorus, potassium,
            ph, temperature, humidity, fertility,
            recommendation, created_at
        )
        VALUES(?,?,?,?,?,?,?,?,?,?)
    """, (
        username,
        values[0], values[1], values[2],
        values[3], values[4], values[5],
        result, recommendation,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()

# ---------------- GET HISTORY ----------------

def get_history(username):

    conn = connect_db()

    df = pd.read_sql_query(
        "SELECT * FROM predictions WHERE username=? ORDER BY id DESC",
        conn,
        params=(username,)
    )

    conn.close()
    return df

# ---------------- MODEL LOADING ----------------

MODEL_PATH = "models/soil_model.pkl"

if not os.path.exists(MODEL_PATH):
    st.error("ML model not found. Please run: python train_model.py")
    st.stop()

model = joblib.load(MODEL_PATH)

# ---------------- SESSION STATE ----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

# ---------------- LOGIN PAGE ----------------

if not st.session_state.logged_in:

    st.title("🌱 Smart Soil Fertility AI")
    st.write("AI-Based Soil Fertility Prediction and Fertilizer Recommendation System")

    login_tab, register_tab = st.tabs(
        ["Login", "Register"]
    )

    with login_tab:

        st.subheader("User Login")

        username = st.text_input(
            "Username",
            key="login_user"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login"):

            if login_user(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.rerun()
            else:
                st.error("Invalid username or password")

    with register_tab:

        st.subheader("Create New Account")

        new_username = st.text_input(
            "Create Username",
            key="register_user"
        )

        new_password = st.text_input(
            "Create Password",
            type="password",
            key="register_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        if st.button("Register"):

            if not new_username or not new_password:
                st.warning("Please enter username and password")

            elif new_password != confirm_password:
                st.error("Passwords do not match")

            elif len(new_password) < 6:
                st.error("Password must contain at least 6 characters")

            elif register_user(new_username, new_password):
                st.success("Registration successful! Please login.")

            else:
                st.error("Username already exists")

# ---------------- MAIN APPLICATION ----------------

else:

    username = st.session_state.username

    st.sidebar.title("🌱 Soil Fertility AI")

    st.sidebar.write(
        f"Welcome, {username}"
    )

    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Soil Prediction",
            "Prediction History",
            "About Project"
        ]
    )

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

    # ---------------- DASHBOARD ----------------

    if page == "Dashboard":

        st.title("🌱 Smart Soil Fertility Dashboard")

        st.write(
            "Welcome to the AI-Based Soil Fertility Prediction System."
        )

        history = get_history(username)

        total = len(history)

        low = (
            history["fertility"] == "Low"
        ).sum() if total else 0

        medium = (
            history["fertility"] == "Medium"
        ).sum() if total else 0

        high = (
            history["fertility"] == "High"
        ).sum() if total else 0

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Predictions", total)
        c2.metric("Low Fertility", int(low))
        c3.metric("Medium Fertility", int(medium))
        c4.metric("High Fertility", int(high))

        st.subheader("System Features")

        st.write("""
        - Soil nutrient analysis
        - Machine Learning prediction
        - Fertilizer recommendations
        - Prediction history
        - Graphical analysis
        - Downloadable reports
        """)

        if total > 0:
            st.subheader("Fertility Distribution")

            st.bar_chart(
                history["fertility"].value_counts()
            )

    # ---------------- SOIL PREDICTION ----------------

    elif page == "Soil Prediction":

        st.title("🔬 Soil Fertility Prediction")

        st.write(
            "Enter soil parameters to predict fertility."
        )

        col1, col2 = st.columns(2)

        with col1:

            N = st.number_input(
                "Nitrogen (N)",
                min_value=0.0,
                max_value=200.0,
                value=40.0
            )

            P = st.number_input(
                "Phosphorus (P)",
                min_value=0.0,
                max_value=200.0,
                value=30.0
            )

            K = st.number_input(
                "Potassium (K)",
                min_value=0.0,
                max_value=200.0,
                value=25.0
            )

        with col2:

            ph = st.number_input(
                "Soil pH",
                min_value=0.0,
                max_value=14.0,
                value=6.5
            )

            temperature = st.number_input(
                "Temperature (°C)",
                min_value=0.0,
                max_value=60.0,
                value=28.0
            )

            humidity = st.number_input(
                "Humidity (%)",
                min_value=0.0,
                max_value=100.0,
                value=55.0
            )

        if st.button("Predict Soil Fertility"):

            values = [N, P, K, ph, temperature, humidity]

            input_data = pd.DataFrame(
                [values],
                columns=[
                    "N", "P", "K", "pH",
                    "temperature", "humidity"
                ]
            )

            result = str(model.predict(input_data)[0])

            if result == "Low":

                recommendation = (
                    "Consider soil testing and suitable organic "
                    "manure or fertilizer based on nutrient deficiency."
                )

                st.warning("Low Soil Fertility")

            elif result == "Medium":

                recommendation = (
                    "Maintain nutrient balance using soil-test-based "
                    "fertilizer and organic compost."
                )

                st.info("Medium Soil Fertility")

            else:

                recommendation = (
                    "Maintain soil health and avoid unnecessary "
                    "fertilizer application."
                )

                st.success("High Soil Fertility")

            st.subheader("Prediction Result")

            st.write("Predicted Fertility:", result)

            st.subheader("Fertilizer Recommendation")

            st.write(recommendation)

            save_prediction(
                username,
                values,
                result,
                recommendation
            )

            st.success("Prediction saved successfully!")

    # ---------------- HISTORY ----------------

    elif page == "Prediction History":

        st.title("📊 Prediction History")

        history = get_history(username)

        if not history.empty:

            st.dataframe(
                history,
                use_container_width=True
            )

            st.subheader("Fertility Analysis")

            counts = history["fertility"].value_counts()

            fig, ax = plt.subplots()

            counts.plot(
                kind="bar",
                ax=ax
            )

            ax.set_xlabel("Fertility")
            ax.set_ylabel("Number of Predictions")
            ax.set_title("Soil Fertility Distribution")

            st.pyplot(fig)

            csv = history.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "Download Prediction Report",
                csv,
                "soil_prediction_report.csv",
                "text/csv"
            )

        else:

            st.info("No prediction history available.")

    # ---------------- ABOUT PROJECT ----------------

    elif page == "About Project":

        st.title("About Our Project")

        st.write("""
        Project Title:
        AI-Based Soil Fertility Prediction and
        Fertilizer Recommendation System.

        Objective:
        To predict soil fertility using Machine Learning
        and provide basic fertilizer management suggestions.

        Machine Learning Algorithm:
        Random Forest Classifier.

        Technologies Used:
        - Python
        - Streamlit
        - Machine Learning
        - Scikit-learn
        - Pandas
        - SQLite Database
        - Matplotlib

        Main Modules:
        - User Registration
        - User Login
        - Soil Fertility Prediction
        - Fertilizer Recommendation
        - Prediction History
        - Data Visualization
        """)

        st.success("Thank you for using Smart Soil Fertility AI!")
