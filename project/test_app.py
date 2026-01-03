# test_app.py - Tests unitarios para app.py
import pytest
from fastapi.testclient import TestClient
from app import app, calculate_bmi, calculate_zscore, get_percentile_data
import sqlite3
import json

client = TestClient(app)

# Tests para funciones de utilidad
def test_calculate_bmi():
    """Test para calcular BMI"""
    # Caso normal
    assert round(calculate_bmi(70, 175), 2) == 22.86
    
    # Altura cero (debe lanzar excepción)
    with pytest.raises(ValueError):
        calculate_bmi(70, 0)
    
    # Valores negativos
    with pytest.raises(ValueError):
        calculate_bmi(-70, 175)
    with pytest.raises(ValueError):
        calculate_bmi(70, -175)


def test_calculate_zscore():
    """Test para calcular Z-score"""
    # Caso normal con L != 0
    z = calculate_zscore(16.5, -2.0, 16.0, 0.08)
    assert z is not None
    assert isinstance(z, float)
    
    # Caso con L = 0
    z = calculate_zscore(16.5, 0, 16.0, 0.08)
    assert z is not None
    
    # Casos inválidos
    assert calculate_zscore(0, -2.0, 16.0, 0.08) is None  # BMI <= 0
    assert calculate_zscore(16.5, -2.0, 0, 0.08) is None   # M <= 0
    assert calculate_zscore(16.5, -2.0, 16.0, 0) is None   # S <= 0


def test_health_endpoint():
    """Test para endpoint de salud"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "database" in data


def test_index_endpoint():
    """Test para endpoint raíz"""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_calculate_bmi_endpoint():
    """Test para endpoint de cálculo de BMI"""
    # Datos válidos
    payload = {
        "weight": 20.5,
        "height": 110,
        "age_years": 5.5,
        "sex": 1
    }
    
    response = client.post("/api/calculate-bmi", json=payload)
    assert response.status_code == 200
    data = response.json()
    
    assert data["success"] is True
    assert "bmi" in data
    assert "category" in data
    assert "percentile_data" in data
    
    # BMI debe ser aproximadamente 16.94
    assert 16.0 < data["bmi"] < 18.0


def test_calculate_bmi_endpoint_invalid():
    """Test para endpoint de cálculo con datos inválidos"""
    # Peso negativo
    payload = {
        "weight": -20.5,
        "height": 110,
        "age_years": 5.5,
        "sex": 1
    }
    response = client.post("/api/calculate-bmi", json=payload)
    assert response.status_code == 400  # Edit(500)Porque calculate_bmi lanza ValueError
    
    # Altura cero
    payload = {
        "weight": 20.5,
        "height": 0,
        "age_years": 5.5,
        "sex": 1
    }
    response = client.post("/api/calculate-bmi", json=payload)
    assert response.status_code == 400 #(edit 500)
    
    # Sexo inválido
    payload = {
        "weight": 20.5,
        "height": 110,
        "age_years": 5.5,
        "sex": 3  # Sexo inválido
    }
    response = client.post("/api/calculate-bmi", json=payload)
    assert response.status_code == 400  # Edit(200)La función no valida sexo directamente


def test_percentiles_endpoint():
    """Test para endpoint de percentiles"""
    # Parámetros válidos
    response = client.get("/api/percentiles/1/60")
    assert response.status_code == 200
    data = response.json()
    
    if data["success"]:
        assert "curve" in data
        assert "lms_data" in data
        assert len(data["curve"]) == 7  # 7 percentiles


def test_chart_data_endpoint():
    """Test para endpoint de datos de gráfico"""
    response = client.get("/api/chart-data/1/60")
    assert response.status_code == 200
    data = response.json()
    
    if data["success"]:
        assert "data" in data
        assert "lms" in data


def test_statistics_endpoint():
    """Test para endpoint de estadísticas"""
    response = client.get("/api/statistics")
    assert response.status_code == 200
    data = response.json()
    
    assert data["success"] is True
    assert "total_patients" in data
    assert "avg_bmi" in data
    assert "sex_distribution" in data
    assert "category_distribution" in data


def test_patients_endpoints():
    """Test para endpoints de pacientes"""
    # Obtener pacientes (debe estar vacío inicialmente)
    response = client.get("/api/patients")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "patients" in data
    
    # Crear un paciente de prueba
    patient_data = {
        "name": "Paciente Test",
        "age_years": 5.5,
        "weight": 20.5,
        "height": 110,
        "sex": 1
    }
    
    response = client.post("/api/patients", json=patient_data)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Paciente registrado exitosamente"
    assert "patient" in data
    
    # Verificar que se creó el paciente
    response = client.get("/api/patients")
    data = response.json()
    assert len(data["patients"]) > 0
    
    # Limpiar: eliminar paciente de prueba (necesitaríamos un endpoint DELETE)
    # Por ahora no implementamos esta limpieza automática


def test_invalid_routes():
    """Test para rutas inválidas"""
    response = client.get("/ruta-inexistente")
    assert response.status_code == 404
    
    response = client.post("/api/invalid", json={})
    assert response.status_code == 404


# Tests para manejo de errores
def test_error_handling():
    """Test para manejo de errores"""
    # Intentar crear paciente con datos inválidos
    invalid_patient = {
        "name": "",
        "age_years": -5,  # Edad negativa
        "weight": 0,      # Peso cero
        "height": 0,      # Altura cero
        "sex": 3          # Sexo inválido
    }
    
    response = client.post("/api/patients", json=invalid_patient)
    # Debe retornar 400 por validaciones
    assert response.status_code in [400, 500]


# Tests de integración
class TestIntegration:
    """Tests de integración del sistema completo"""
    
    def test_complete_flow(self):
        """Test del flujo completo: calcular -> registrar -> ver estadísticas"""
        # 1. Calcular BMI
        calc_response = client.post("/api/calculate-bmi", json={
            "weight": 25.0,
            "height": 120,
            "age_years": 6.0,
            "sex": 1
        })
        assert calc_response.status_code == 200
        calc_data = calc_response.json()
        assert calc_data["success"] is True
        
        # 2. Registrar paciente
        patient_response = client.post("/api/patients", json={
            "name": "Juan Pérez",
            "age_years": 6.0,
            "weight": 25.0,
            "height": 120,
            "sex": 1
        })
        assert patient_response.status_code == 200
        
        # 3. Verificar que aparece en la lista
        patients_response = client.get("/api/patients")
        patients_data = patients_response.json()
        assert patients_data["success"] is True
        assert len(patients_data["patients"]) > 0
        
        # 4. Verificar estadísticas
        stats_response = client.get("/api/statistics")
        stats_data = stats_response.json()
        assert stats_data["success"] is True
        assert stats_data["total_patients"] > 0
    
    def test_websocket_connection(self):
        """Test de conexión WebSocket"""
        # Nota: TestClient no soporta WebSocket completamente
        # Este test verifica que la ruta existe
        with client.websocket_connect("/ws") as websocket:
            # Solo verificar que se puede conectar
            pass


# Fixtures para setup y teardown
@pytest.fixture(autouse=True)
def setup_database():
    """Setup para tests: crear base de datos de prueba"""
    import os
    test_db = "test_bmi_database.db"
    
    # Crear base de datos de prueba
    conn = sqlite3.connect(test_db)
    cursor = conn.cursor()
    
    # Crear tablas
    cursor.execute('''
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
    ''')
    
    cursor.execute('''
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
    ''')
    
    # Insertar datos de prueba para percentiles
    cursor.execute('''
        INSERT INTO bmi_percentiles 
        (sex, agemos, L, M, S, P3, P5, P10, P25, P50, P75, P85, P90, P95, P97)
        VALUES 
        (1, 60, -2.61516595, 15.41914163, 0.07599225, 13.66, 13.84, 14.14, 14.70, 15.42, 16.29, 16.84, 17.25, 17.94, 18.44),
        (2, 60, -2.61516595, 15.15188405, 0.084300139, 13.34, 13.52, 13.83, 14.39, 15.15, 16.07, 16.64, 17.07, 17.77, 18.30)
    ''')
    
    conn.commit()
    conn.close()
    
    # Reemplazar temporalmente la base de datos
    original_get_db = None
    try:
        # Monkey patch para usar base de datos de prueba
        import app
        import database
        
        # Guardar original
        original_db = database.DB_NAME
        
        # Usar base de datos de prueba
        database.DB_NAME = test_db
        database.init_database()
        
        yield
        
        # Restaurar
        database.DB_NAME = original_db
        
    finally:
        # Limpiar archivo de prueba
        if os.path.exists(test_db):
            os.remove(test_db)


if __name__ == "__main__":
    pytest.main(["-v", __file__])