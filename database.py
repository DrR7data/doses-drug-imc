import sqlite3


def get_db():
    conn = sqlite3.connect("children.db")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    # Tabla percentiles
    cur.execute(
        """
    CREATE TABLE IF NOT EXISTS weight_percentiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        age_months REAL,
        p3 REAL,
        p5 REAL,
        p10 REAL,
        p25 REAL,
        p50 REAL,
        p75 REAL,
        p90 REAL,
        p95 REAL
    );
    """
    )

    # Tabla pacientes
    cur.execute(
        """
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        age_years REAL,
        weight REAL,
        height REAL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """
    )

    conn.commit()
    conn.close()


init_db()
