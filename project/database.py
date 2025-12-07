# database.py
import sqlite3
import json
from contextlib import contextmanager

DB_NAME = "bmi_database.db"


def init_database():
    """Inicializar base de datos con tablas necesarias"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Tabla de pacientes
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age_years REAL NOT NULL,
        weight REAL NOT NULL,
        height REAL NOT NULL,
        sex INTEGER NOT NULL,
        bmi REAL,
        age_months REAL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """
    )

    # Tabla de percentiles (será poblada por load_percentiles.py)
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS bmi_percentiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sex INTEGER NOT NULL,
        agemos REAL NOT NULL,
        L REAL NOT NULL,
        M REAL NOT NULL,
        S REAL NOT NULL,
        P3 REAL NOT NULL,
        P5 REAL NOT NULL,
        P10 REAL NOT NULL,
        P25 REAL NOT NULL,
        P50 REAL NOT NULL,
        P75 REAL NOT NULL,
        P85 REAL NOT NULL,
        P90 REAL NOT NULL,
        P95 REAL NOT NULL,
        P97 REAL NOT NULL
    )
    """
    )

    # Índices para mejor performance
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_patients_created ON patients(created_at)"
    )
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_patients_sex ON patients(sex)")
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_percentiles_sex_age ON bmi_percentiles(sex, agemos)"
    )

    conn.commit()
    conn.close()
    print("Base de datos inicializada")


@contextmanager
def get_db():
    """Context manager para conexiones a la base de datos"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


# Inicializar al importar
init_database()
