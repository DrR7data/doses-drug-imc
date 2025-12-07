# check_data.py
import sqlite3


def check_percentile_data():
    """Verificar datos de percentiles en la base de datos"""
    conn = sqlite3.connect("bmi_database.db")
    cursor = conn.cursor()

    # Verificar conteo total
    cursor.execute("SELECT COUNT(*) FROM bmi_percentiles")
    total = cursor.fetchone()[0]
    print(f"Total de registros en bmi_percentiles: {total}")

    # Verificar distribución por sexo
    cursor.execute("SELECT sex, COUNT(*) FROM bmi_percentiles GROUP BY sex")
    print("\nDistribución por sexo:")
    for sex, count in cursor.fetchall():
        sex_name = "Masculino" if sex == 1 else "Femenino"
        print(f"  {sex_name}: {count} registros")

    # Verificar rangos de edad
    cursor.execute(
        "SELECT sex, MIN(agemos), MAX(agemos) FROM bmi_percentiles GROUP BY sex"
    )
    print("\nRangos de edad por sexo (en meses):")
    for sex, min_age, max_age in cursor.fetchall():
        sex_name = "Masculino" if sex == 1 else "Femenino"
        print(f"  {sex_name}: {min_age} a {max_age} meses")
        print(f"    ({min_age/12:.1f} a {max_age/12:.1f} años)")

    # Buscar datos específicos para edad común (5.5 años = 66 meses)
    print("\nBuscando datos para 5.5 años (66 meses):")
    cursor.execute(
        """
        SELECT sex, agemos, P50 
        FROM bmi_percentiles 
        WHERE agemos BETWEEN 60 AND 72
        ORDER BY agemos
        LIMIT 10
    """
    )

    for row in cursor.fetchall():
        sex_name = "Masculino" if row[0] == 1 else "Femenino"
        print(f"  Sexo: {sex_name}, Edad: {row[1]} meses, P50: {row[2]:.2f}")

    conn.close()


if __name__ == "__main__":
    check_percentile_data()
