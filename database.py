
import sqlite3
from datetime import datetime

def create_table():
    conn = sqlite3.connect("soil_history.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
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


def save_prediction(N, P, K, ph, temp, humidity,
                    fertility, recommendation):

    conn = sqlite3.connect("soil_history.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO predictions
        (nitrogen, phosphorus, potassium, ph,
         temperature, humidity, fertility,
         recommendation, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        N, P, K, ph, temp, humidity,
        fertility, recommendation,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_history():
    conn = sqlite3.connect("soil_history.db")

    import pandas as pd
    df = pd.read_sql_query(
        "SELECT * FROM predictions ORDER BY id DESC",
        conn
    )

    conn.close()
    return df
