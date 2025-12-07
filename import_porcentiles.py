import pandas as pd
from database import get_db

df = pd.read_csv("wtage.csv")

conn = get_db()
cur = conn.cursor()

for _, row in df.iterrows():
    cur.execute(
        """
        INSERT INTO weight_percentiles (age_months, p3, p5, p10, p25, p50, p75, p90, p95)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        (
            row["Agemos"],
            row["P3"],
            row["P5"],
            row["P10"],
            row["P25"],
            row["P50"],
            row["P75"],
            row["P90"],
            row["P95"],
        ),
    )

conn.commit()
conn.close()

print("Percentiles cargados correctamente.")
