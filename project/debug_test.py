# debug_tests.py
import pytest
import sys

def run_tests():
    """Ejecutar tests con opciones específicas"""
    # Ejecutar solo los tests que fallan
    test_args = [
        "test_app.py::test_calculate_bmi",
        "test_app.py::test_calculate_bmi_endpoint_invalid",
        "-v",
        "--tb=short"  # Traza corta para mejor legibilidad
    ]
    
    print("Ejecutando tests en modo debug...")
    result = pytest.main(test_args)
    
    if result == 0:
        print("\n✅ Todos los tests pasaron!")
    else:
        print("\n⚠️  Algunos tests fallaron")
    
    return result

if __name__ == "__main__":
    exit_code = run_tests()
    sys.exit(exit_code)