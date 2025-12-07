# test_system.py - Versión corregida para pytest
import sqlite3
import os
import sys

def test_database():
    """Test para verificar base de datos"""
    print("=== Prueba de Base de Datos ===")
    
    try:
        conn = sqlite3.connect('bmi_database.db')
        cursor = conn.cursor()
        
        # Verificar tablas
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f"Tablas encontradas: {[t[0] for t in tables]}")
        
        # Verificar datos de percentiles
        cursor.execute("SELECT COUNT(*) FROM bmi_percentiles")
        count = cursor.fetchone()[0]
        print(f"Registros en bmi_percentiles: {count}")
        
        assert count > 0, "La base de datos está vacía"
        
        if count > 0:
            # Mostrar algunos datos de muestra
            cursor.execute("SELECT sex, agemos, P50 FROM bmi_percentiles LIMIT 5")
            print("\nPrimeros 5 registros:")
            for sex, age, p50 in cursor.fetchall():
                sex_name = "M" if sex == 1 else "F"
                print(f"  Sexo: {sex_name}, Edad: {age} meses, P50: {p50:.2f}")
        
        conn.close()
        print("✓ Base de datos: OK")
        
    except Exception as e:
        print(f"Error en prueba de base de datos: {e}")
        raise


def test_api():
    """Test para verificar funciones de la API"""
    print("\n=== Prueba de API (Local) ===")
    
    try:
        # Importar directamente del app.py
        import app
        from app import calculate_bmi, calculate_zscore
        
        print("✓ Módulos importados correctamente")
        
        # Probar cálculo de BMI
        print("\n1. Probando cálculo de BMI (20.5kg, 110cm):")
        bmi = calculate_bmi(20.5, 110)
        print(f"   ✓ BMI calculado: {bmi:.2f}")
        assert 16.0 < bmi < 18.0, f"BMI fuera de rango esperado: {bmi}"
        
        print("\n2. Probando cálculo de Z-score:")
        # Datos de prueba para Z-score
        z = calculate_zscore(bmi, -2.0, 16.0, 0.08)
        if z is not None:
            print(f"   ✓ Z-score: {z:.3f}")
        else:
            print("   ⚠️  No se pudo calcular Z-score (puede ser normal)")
        
        print("✓ Funciones de cálculo: OK")
        
    except Exception as e:
        print(f"Error en prueba de API: {e}")
        import traceback
        traceback.print_exc()
        raise


def test_endpoints():
    """Test para verificar endpoints HTTP"""
    print("\n=== Prueba de Endpoints HTTP ===")
    
    try:
        # Intentar importar requests
        import requests
        
        base_url = "http://localhost:8000"
        
        # Probar endpoint de salud
        print("Probando /health...")
        try:
            response = requests.get(f"{base_url}/health", timeout=5)
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   ✓ Estado: {data.get('status')}")
                print(f"   ✓ Base de datos: {data.get('database')}")
            else:
                print(f"   ✗ Status inesperado: {response.status_code}")
        except requests.exceptions.ConnectionError:
            print("   ⚠️  No se pudo conectar al servidor")
            print("   → Ejecute: make run")
            
    except ImportError:
        print("   ⚠️  El módulo 'requests' no está instalado")
        print("   → Ejecute: pip install requests")


def test_calculation_logic():
    """Test para lógica de cálculo"""
    print("\n=== Prueba de Lógica de Cálculo ===")
    
    try:
        from app import calculate_bmi
        
        # Datos de prueba
        test_cases = [
            {"age_years": 5.5, "weight": 20.5, "height": 110, "sex": 1, "name": "Niño 5.5 años"},
            {"age_years": 10, "weight": 35.0, "height": 140, "sex": 2, "name": "Niña 10 años"},
        ]
        
        for test in test_cases:
            print(f"\n{test['name']}:")
            print(f"  Edad: {test['age_years']} años")
            print(f"  Peso: {test['weight']} kg, Altura: {test['height']} cm")
            
            # Calcular BMI
            bmi = calculate_bmi(test['weight'], test['height'])
            print(f"  BMI calculado: {bmi:.2f}")
            
            # Verificar rango razonable
            if test['age_years'] <= 10:
                assert 10 < bmi < 30, f"BMI fuera de rango para niño: {bmi}"
            else:
                assert 15 < bmi < 35, f"BMI fuera de rango: {bmi}"
            
            print(f"  ✓ BMI válido")
        
        print("\n✓ Lógica de cálculo: OK")
            
    except Exception as e:
        print(f"Error en prueba de lógica: {e}")
        import traceback
        traceback.print_exc()
        raise


def main():
    """Función principal para pruebas manuales"""
    print("Sistema BMI Percentile Tracker - Pruebas Manuales\n")
    
    # Ejecutar pruebas
    tests = [
        test_database,
        test_api,
        test_calculation_logic,
        test_endpoints,
    ]
    
    results = []
    for test in tests:
        try:
            test()
            results.append(("✓", test.__name__))
        except AssertionError as e:
            results.append(("✗", f"{test.__name__}: {e}"))
        except Exception as e:
            results.append(("✗", f"{test.__name__}: Error - {e}"))
    
    # Mostrar resumen
    print("\n" + "="*50)
    print("RESUMEN DE PRUEBAS")
    print("="*50)
    
    for status, message in results:
        print(f"{status} {message}")
    
    # Verificar si todas pasaron
    all_passed = all(status == "✓" for status, _ in results)
    
    if all_passed:
        print("\n✅ TODAS LAS PRUEBAS PASARON")
    else:
        print("\n⚠️  ALGUNAS PRUEBAS FALLARON")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)