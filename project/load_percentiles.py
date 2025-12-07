# load_percentiles.py
import csv
import sqlite3
import os


def load_percentiles_data(csv_file="bmiagerev.csv"):
    """Cargar datos de percentiles desde CSV a SQLite"""

    if not os.path.exists(csv_file):
        print(f"Error: Archivo {csv_file} no encontrado")
        return False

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
                    cursor.execute(
                        """
                        INSERT INTO bmi_percentiles 
                        (sex, agemos, L, M, S, P3, P5, P10, P25, P50, P75, P85, P90, P95, P97)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                        (
                            int(row["Sex"]),
                            float(row["Agemos"]),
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
                    print(f"Error cargando fila: {e}")
                    continue

        conn.commit()
        print(f"✓ {records_loaded} registros cargados exitosamente")

        # Verificar datos cargados
        cursor.execute("SELECT COUNT(*) FROM bmi_percentiles")
        total = cursor.fetchone()[0]
        print(f"✓ Total en base de datos: {total} registros")

        # Mostrar distribución por sexo
        cursor.execute("SELECT sex, COUNT(*) FROM bmi_percentiles GROUP BY sex")
        for sex, count in cursor.fetchall():
            sex_name = "Masculino" if sex == 1 else "Femenino"
            print(f"  - {sex_name}: {count} registros")

        return True

    except Exception as e:
        print(f"Error general: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()


if __name__ == "__main__":
    print("=== Cargando datos de percentiles ===")
    success = load_percentiles_data()

    if success:
        print("✓ Carga completada exitosamente")
    else:
        print("✗ Error en la carga de datos")
