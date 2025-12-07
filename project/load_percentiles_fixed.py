# load_percentiles_fixed.py
import csv
import sqlite3
import os
import sys


def create_database_schema():
    """Crear esquema de base de datos"""
    conn = sqlite3.connect("bmi_database.db")
    cursor = conn.cursor()

    # Crear tabla de percentiles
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

    # Índices
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sex ON bmi_percentiles(sex)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_age ON bmi_percentiles(agemos)")
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_sex_age ON bmi_percentiles(sex, agemos)"
    )

    conn.commit()
    conn.close()
    print("✓ Esquema de base de datos creado")


def load_percentiles_from_csv(csv_file):
    """Cargar datos desde CSV"""
    if not os.path.exists(csv_file):
        print(f"✗ Archivo {csv_file} no encontrado")
        return False

    create_database_schema()

    conn = sqlite3.connect("bmi_database.db")
    cursor = conn.cursor()

    # Limpiar tabla existente
    cursor.execute("DELETE FROM bmi_percentiles")

    records_loaded = 0

    try:
        with open(csv_file, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                try:
                    # Convertir valores
                    sex = int(float(row["Sex"]))  # Algunos CSV pueden tener decimales
                    agemos = float(row["Agemos"])

                    cursor.execute(
                        """
                        INSERT INTO bmi_percentiles 
                        (sex, agemos, L, M, S, P3, P5, P10, P25, P50, P75, P85, P90, P95, P97)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                        (
                            sex,
                            agemos,
                            float(row["L"]),
                            float(row["M"]),
                            float(row["S"]),
                            float(row["P3"]),
                            float(row["P5"]),
                            float(row["P10"]),
                            float(row["P25"]),
                            float(row["P50"]),
                            float(row["P75"]),
                            float(row["P85"]),
                            float(row["P90"]),
                            float(row["P95"]),
                            float(row["P97"]),
                        ),
                    )
                    records_loaded += 1

                except Exception as e:
                    print(f"  Advertencia: Error en fila - {str(e)[:50]}")
                    continue

        conn.commit()
        print(f"✓ {records_loaded} registros cargados exitosamente")

        # Verificar
        cursor.execute("SELECT COUNT(*) FROM bmi_percentiles")
        total = cursor.fetchone()[0]
        print(f"✓ Total en base de datos: {total} registros")

        return True

    except Exception as e:
        print(f"✗ Error general: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()


def create_sample_data():
    """Crear datos de muestra si no hay CSV"""
    print("\nCreando datos de muestra...")

    create_database_schema()

    conn = sqlite3.connect("bmi_database.db")
    cursor = conn.cursor()

    # Datos de muestra para edades comunes
    sample_data = [
        # Masculino (sex=1)
        (
            1,
            24,
            -2.01118107,
            16.57502768,
            0.080592465,
            14.52,
            14.74,
            15.09,
            15.74,
            16.58,
            17.56,
            18.16,
            18.61,
            19.34,
            19.86,
        ),
        (
            1,
            36,
            -1.419991255,
            16.00030401,
            0.072634432,
            14.12,
            14.33,
            14.66,
            15.26,
            16.00,
            16.83,
            17.33,
            17.68,
            18.24,
            18.62,
        ),
        (
            1,
            48,
            -1.714869347,
            15.62817269,
            0.071889214,
            13.84,
            14.03,
            14.35,
            14.92,
            15.63,
            16.44,
            16.93,
            17.28,
            17.84,
            18.23,
        ),
        (
            1,
            60,
            -2.61516595,
            15.41914163,
            0.07599225,
            13.66,
            13.84,
            14.14,
            14.70,
            15.42,
            16.29,
            16.84,
            17.25,
            17.94,
            18.44,
        ),
        (
            1,
            72,
            -3.21170511,
            15.38353217,
            0.083048178,
            13.55,
            13.74,
            14.04,
            14.61,
            15.38,
            16.36,
            17.01,
            17.52,
            18.41,
            19.11,
        ),
        # Femenino (sex=2)
        (
            2,
            24,
            -0.98660853,
            16.42339664,
            0.085451785,
            14.15,
            14.40,
            14.80,
            15.53,
            16.42,
            17.43,
            18.02,
            18.44,
            19.11,
            19.56,
        ),
        (
            2,
            36,
            -1.419991255,
            15.69924188,
            0.078605255,
            13.80,
            14.00,
            14.33,
            14.93,
            15.70,
            16.61,
            17.17,
            17.58,
            18.25,
            18.74,
        ),
        (
            2,
            48,
            -1.714869347,
            15.29854897,
            0.078713325,
            13.54,
            13.71,
            14.01,
            14.56,
            15.30,
            16.21,
            16.77,
            17.18,
            17.83,
            18.30,
        ),
        (
            2,
            60,
            -2.61516595,
            15.15188405,
            0.084300139,
            13.34,
            13.52,
            13.83,
            14.39,
            15.15,
            16.07,
            16.64,
            17.07,
            17.77,
            18.30,
        ),
        (
            2,
            72,
            -3.21170511,
            15.38353217,
            0.083048178,
            13.55,
            13.74,
            14.04,
            14.61,
            15.38,
            16.36,
            17.01,
            17.52,
            18.41,
            19.11,
        ),
    ]

    cursor.executemany(
        """
        INSERT INTO bmi_percentiles 
        (sex, agemos, L, M, S, P3, P5, P10, P25, P50, P75, P85, P90, P95, P97)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        sample_data,
    )

    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM bmi_percentiles")
    total = cursor.fetchone()[0]

    print(f"✓ {total} registros de muestra creados")
    print("✓ Edades disponibles: 24, 36, 48, 60, 72 meses (2-6 años)")
    print("✓ Ambos sexos: Masculino (1) y Femenino (2)")

    conn.close()


def main():
    print("=== Cargador de Datos de Percentiles BMI ===")
    print()

    # Buscar archivo CSV
    csv_files = ["bmiagerev.csv", "bmiagerev_sample.csv", "percentiles.csv"]
    csv_file = None

    for file in csv_files:
        if os.path.exists(file):
            csv_file = file
            print(f"✓ Archivo encontrado: {file}")
            break

    if csv_file:
        print(f"\n1. Cargar desde {csv_file}")
        print("2. Crear datos de muestra")
        print()

        choice = input("Seleccione opción (1/2): ").strip()

        if choice == "1":
            load_percentiles_from_csv(csv_file)
        else:
            create_sample_data()
    else:
        print("✗ No se encontró archivo CSV")
        print("\nCreando datos de muestra...")
        create_sample_data()

    # Verificar datos cargados
    print("\n=== Verificación de Datos ===")
    check_loaded_data()


def check_loaded_data():
    """Verificar datos cargados"""
    conn = sqlite3.connect("bmi_database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM bmi_percentiles")
    total = cursor.fetchone()[0]

    if total == 0:
        print("✗ No hay datos en la base de datos")
        return

    print(f"✓ Total registros: {total}")

    # Verificar algunos datos de prueba
    test_queries = [
        (1, 60, "Masculino 5 años"),
        (2, 60, "Femenino 5 años"),
        (1, 36, "Masculino 3 años"),
        (2, 36, "Femenino 3 años"),
    ]

    print("\nDatos de prueba disponibles:")
    for sex, age, label in test_queries:
        cursor.execute(
            "SELECT P50 FROM bmi_percentiles WHERE sex = ? AND agemos = ?", (sex, age)
        )
        result = cursor.fetchone()
        if result:
            print(f"  ✓ {label}: P50 = {result[0]:.2f}")
        else:
            # Buscar el más cercano
            cursor.execute(
                """
                SELECT agemos, P50 
                FROM bmi_percentiles 
                WHERE sex = ? 
                ORDER BY ABS(agemos - ?)
                LIMIT 1
            """,
                (sex, age),
            )
            result = cursor.fetchone()
            if result:
                print(f"  ≈ {label}: P50 = {result[1]:.2f} (edad {result[0]} meses)")

    conn.close()


if __name__ == "__main__":
    main()
