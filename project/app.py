# app.py - VERSIÓN CORREGIDA CON MEJOR LINTING
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List
import math
from database import get_db
from datetime import datetime
from scipy.stats import norm

app = FastAPI(title="BMI Percentile Tracker")

# Configurar archivos estáticos y templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# --- Modelos Pydantic ---
class Patient(BaseModel):
    name: str
    age_years: float
    weight: float
    height: float
    sex: int  # 1: Masculino, 2: Femenino


class BMICalculation(BaseModel):
    weight: float
    height: float
    age_years: float
    sex: int


# --- WebSocket Manager ---
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)

    async def broadcast(self, message: dict):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except (WebSocketDisconnect, RuntimeError):
                disconnected.append(connection)
        
        for connection in disconnected:
            self.disconnect(connection)


manager = ConnectionManager()

# --- Funciones de utilidad ---
### Actualizada

def calculate_bmi(weight: float, height: float) -> float:
    """Calcula BMI: peso (kg) / altura (m)² con validaciones"""
    # Validaciones
    if not isinstance(weight, (int, float)) or not isinstance(height, (int, float)):
        raise TypeError("El peso y la altura deben ser números")
    
    if weight <= 0:
        raise ValueError(f"El peso debe ser positivo. Valor recibido: {weight}")
    
    if height <= 0:
        raise ValueError(f"La altura debe ser positiva. Valor recibido: {height}")
    
    # Altura muy pequeña o muy grande (validación adicional)
    if height < 30:  # Menos de 30 cm es irreal para BMI humano
        raise ValueError(f"La altura es demasiado pequeña: {height} cm")
    
    if height > 300:  # Más de 3 metros es irreal
        raise ValueError(f"La altura es demasiado grande: {height} cm")
    
    # Peso muy pequeño o muy grande
    if weight < 1:  # Menos de 1 kg es irreal
        raise ValueError(f"El peso es demasiado pequeño: {weight} kg")
    
    if weight > 300:  # Más de 300 kg es muy inusual
        raise ValueError(f"El peso es demasiado grande: {weight} kg")
    
    # Calcular BMI
    height_m = height / 100  # Convertir cm a metros
    bmi = weight / (height_m ** 2)
    
    # Validar resultado razonable
    if bmi < 10 or bmi > 70:  # BMI fuera de rango razonable
        raise ValueError(f"BMI calculado fuera de rango razonable: {bmi:.2f}")
    
    return bmi

def calculate_zscore(bmi: float, l_val: float, m_val: float, s_val: float) -> float:
    """Calcula Z-score usando fórmula LMS"""
    if bmi <= 0 or m_val <= 0 or s_val <= 0:
        return None
    
    try:
        if l_val != 0:
            z_score = ((bmi / m_val) ** l_val - 1) / (l_val * s_val)
        else:
            z_score = math.log(bmi / m_val) / s_val
        return z_score
    except (ValueError, ZeroDivisionError, OverflowError) as e:
        print(f"Error calculando Z-score: {e}")
        return None


def get_percentile_data(sex: int, age_months: float):
    """Obtiene datos LMS para edad y sexo específicos"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Buscar el registro más cercano
            cursor.execute('''
                SELECT * FROM bmi_percentiles 
                WHERE sex = ? 
                ORDER BY ABS(agemos - ?)
                LIMIT 1
            ''', (sex, age_months))
            
            row = cursor.fetchone()
            
            if row:
                columns = ['id', 'sex', 'agemos', 'L', 'M', 'S', 
                          'P3', 'P5', 'P10', 'P25', 'P50', 
                          'P75', 'P85', 'P90', 'P95', 'P97']
                return dict(zip(columns, row))
            
            return None
            
    except Exception as e:
        print(f"Error en get_percentile_data: {e}")
        return None


def get_patient_percentile_info(patient_data: dict) -> dict:
    """Calcula toda la información de percentil para un paciente"""
    age_months = patient_data['age_years'] * 12
    bmi = calculate_bmi(patient_data['weight'], patient_data['height'])
    
    # Obtener datos LMS
    lms_data = get_percentile_data(patient_data['sex'], age_months)
    
    if not lms_data:
        return {
            'bmi': bmi,
            'error': 'No hay datos para esta edad y sexo',
            'percentile': None,
            'z_score': None,
            'in_p50_range': False
        }
    
    # Calcular Z-score
    z_score = calculate_zscore(bmi, lms_data['L'], lms_data['M'], lms_data['S'])
    
    # Calcular percentil
    percentile_val = calculate_percentile_from_z(z_score) if z_score is not None else None
    
    # Determinar si está en rango P50 (±5%)
    p50_value = lms_data['P50']
    margin = p50_value * 0.05  # 5% de margen
    in_p50_range = abs(bmi - p50_value) <= margin
    
    return {
        'bmi': round(bmi, 2),
        'z_score': round(z_score, 3) if z_score is not None else None,
        'percentile': round(percentile_val, 1) if percentile_val is not None else None,
        'in_p50_range': in_p50_range,
        'age_months': round(age_months, 1),
        'percentile_data': {
            'P3': lms_data['P3'],
            'P10': lms_data['P10'],
            'P25': lms_data['P25'],
            'P50': lms_data['P50'],
            'P75': lms_data['P75'],
            'P90': lms_data['P90'],
            'P97': lms_data['P97']
        }
    }


def calculate_percentile_from_z(z_score: float) -> float:
    """Convierte Z-score a percentil"""
    if z_score is None:
        return None
    return norm.cdf(z_score) * 100


def get_percentile_value(bmi: float, sex: int, age_months: float) -> dict:
    """Obtiene el percentil exacto para un BMI dado"""
    lms_data = get_percentile_data(sex, age_months)
    
    if not lms_data:
        return {
            'percentile': None,
            'z_score': None,
            'exact_percentile': None
        }
    
    # Calcular Z-score
    z_score = calculate_zscore(bmi, lms_data['L'], lms_data['M'], lms_data['S'])
    
    # Calcular percentil exacto
    if z_score is not None:
        try:
            exact_percentile = norm.cdf(z_score) * 100
        except (ValueError, TypeError):
            exact_percentile = None
    else:
        exact_percentile = None
    
    # Encontrar percentil más cercano
    percentiles = [3, 5, 10, 25, 50, 75, 85, 90, 95, 97]
    closest_percentile = 50
    min_diff = float('inf')
    
    for perc in percentiles:
        p_value = lms_data.get(f'P{perc}', None)
        if p_value is not None:
            diff = abs(bmi - p_value)
            if diff < min_diff:
                min_diff = diff
                closest_percentile = perc
    
    return {
        'z_score': z_score,
        'exact_percentile': exact_percentile,
        'closest_percentile': closest_percentile,
        'in_p50_range': abs(bmi - lms_data['P50']) <= (lms_data['P50'] * 0.05)
    }


# --- Endpoints API ---
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Página principal"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket para actualizaciones en tiempo real"""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Mantener conexión viva
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.post("/api/patients")
async def create_patient(patient: Patient):
    """Crear nuevo paciente"""
    try:
        # Validaciones
        if patient.age_years <= 0 or patient.age_years > 20:
            raise HTTPException(status_code=400, detail="Edad debe estar entre 0 y 20 años")
        if patient.weight <= 0 or patient.height <= 0:
            raise HTTPException(status_code=400, detail="Peso y altura deben ser positivos")
        if patient.sex not in [1, 2]:
            raise HTTPException(status_code=400, detail="Sexo debe ser 1 (masculino) o 2 (femenino)")
        
        # Calcular BMI
        bmi = calculate_bmi(patient.weight, patient.height)
        age_months = patient.age_years * 12
        
        # Guardar en base de datos
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO patients (name, age_years, weight, height, sex, bmi, age_months, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                patient.name,
                patient.age_years,
                patient.weight,
                patient.height,
                patient.sex,
                bmi,
                age_months,
                datetime.now().isoformat()
            ))
            patient_id = cursor.lastrowid
            conn.commit()
            
            # Obtener datos completos del paciente
            cursor.execute('SELECT * FROM patients WHERE id = ?', (patient_id,))
            row = cursor.fetchone()
            columns = [col[0] for col in cursor.description]
            patient_record = dict(zip(columns, row))
        
        # Calcular información de percentil
        percentile_info = get_patient_percentile_info({
            'age_years': patient.age_years,
            'weight': patient.weight,
            'height': patient.height,
            'sex': patient.sex
        })
        
        # Preparar respuesta
        response_data = {
            **patient_record,
            'percentile_info': percentile_info
        }
        
        # Notificar a todos los clientes vía WebSocket
        await manager.broadcast({
            'type': 'NEW_PATIENT',
            'data': response_data
        })
        
        return {
            'success': True,
            'message': 'Paciente registrado exitosamente',
            'patient': response_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}") from e


@app.get("/api/patients")
async def get_patients():
    """Obtener todos los pacientes"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM patients ORDER BY created_at DESC')
            rows = cursor.fetchall()
            columns = [col[0] for col in cursor.description]
            
            patients = []
            for row in rows:
                patient_dict = dict(zip(columns, row))
                
                # Calcular percentil para cada paciente
                percentile_info = get_patient_percentile_info({
                    'age_years': patient_dict['age_years'],
                    'weight': patient_dict['weight'],
                    'height': patient_dict['height'],
                    'sex': patient_dict.get('sex', 1)
                })
                
                patient_dict['percentile_info'] = percentile_info
                patients.append(patient_dict)
            
            return {
                'success': True,
                'count': len(patients),
                'patients': patients
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}") from e

## Modificado
@app.post("/api/calculate-bmi")
async def calculate_bmi_endpoint(data: BMICalculation):
    """Calcular BMI y percentil sin guardar"""
    try:
        # Validaciones básicas antes de calcular
        if data.weight <= 0:
            raise HTTPException(status_code=400, detail="El peso debe ser positivo")
        if data.height <= 0:
            raise HTTPException(status_code=400, detail="La altura debe ser positiva")
        if data.age_years <= 0 or data.age_years > 20:
            raise HTTPException(status_code=400, detail="La edad debe estar entre 0 y 20 años")
        if data.sex not in [1, 2]:
            raise HTTPException(status_code=400, detail="El sexo debe ser 1 (masculino) o 2 (femenino)")
        
        bmi = calculate_bmi(data.weight, data.height)
        age_months = data.age_years * 12
        
        # Obtener datos de percentil
        lms_data = get_percentile_data(data.sex, age_months)
        
        if not lms_data:
            return {
                'success': True,
                'bmi': round(bmi, 2),
                'message': 'BMI calculado, pero no hay datos de percentil para esta edad/sexo',
                'has_percentile_data': False
            }
        
        # Calcular información detallada del percentil
        percentile_info = get_percentile_value(bmi, data.sex, age_months)
        
        # Determinar categoría basada en percentiles de BMI
        category = "Desconocido"
        if percentile_info['exact_percentile'] is not None:
            exact_perc = percentile_info['exact_percentile']
            if exact_perc < 5:
                category = "Bajo peso"
            elif exact_perc < 85:
                category = "Peso normal"
            elif exact_perc < 95:
                category = "Sobrepeso"
            else:
                category = "Obesidad"
        elif percentile_info['closest_percentile']:
            # Usar percentil más cercano si no hay exacto
            if percentile_info['closest_percentile'] < 5:
                category = "Bajo peso"
            elif percentile_info['closest_percentile'] < 85:
                category = "Peso normal"
            elif percentile_info['closest_percentile'] < 95:
                category = "Sobrepeso"
            else:
                category = "Obesidad"
        
        # Determinar si está en rango P50
        p50_value = lms_data['P50']
        margin = p50_value * 0.05
        in_p50_range = abs(bmi - p50_value) <= margin
        
        return {
            'success': True,
            'bmi': round(bmi, 2),
            'z_score': round(percentile_info['z_score'], 3) if percentile_info['z_score'] is not None else None,
            'exact_percentile': round(percentile_info['exact_percentile'], 1) if percentile_info['exact_percentile'] is not None else None,
            'closest_percentile': percentile_info['closest_percentile'],
            'category': category,
            'in_p50_range': in_p50_range,
            'has_percentile_data': True,
            'percentile_data': {
                'P3': round(lms_data['P3'], 2),
                'P10': round(lms_data['P10'], 2),
                'P25': round(lms_data['P25'], 2),
                'P50': round(lms_data['P50'], 2),
                'P75': round(lms_data['P75'], 2),
                'P90': round(lms_data['P90'], 2),
                'P97': round(lms_data['P97'], 2)
            },
            'current_bmi': round(bmi, 2)
        }
        
    except HTTPException:
        raise
    except ValueError as e:
        # Capturar errores de validación de calculate_bmi
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}") from e

@app.get("/api/percentiles/{sex}/{age_months}")
async def get_percentile_curve(sex: int, age_months: float):
    """Obtener curva de percentiles para gráfico"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            # Buscar datos cercanos
            cursor.execute('''
                SELECT * FROM bmi_percentiles 
                WHERE sex = ? 
                ORDER BY ABS(agemos - ?)
                LIMIT 1
            ''', (sex, age_months))
            
            row = cursor.fetchone()
            if row:
                columns = [col[0] for col in cursor.description]
                data = dict(zip(columns, row))
                
                # Preparar datos para gráfico
                percentile_curve = [
                    {'percentile': 3, 'value': data['P3']},
                    {'percentile': 10, 'value': data['P10']},
                    {'percentile': 25, 'value': data['P25']},
                    {'percentile': 50, 'value': data['P50']},
                    {'percentile': 75, 'value': data['P75']},
                    {'percentile': 90, 'value': data['P90']},
                    {'percentile': 97, 'value': data['P97']}
                ]
                
                return {
                    'success': True,
                    'age_months': age_months,
                    'sex': sex,
                    'curve': percentile_curve,
                    'lms_data': {
                        'L': data['L'],
                        'M': data['M'],
                        'S': data['S']
                    }
                }
            else:
                return {
                    'success': False,
                    'message': 'No hay datos para esta edad y sexo'
                }
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}") from e


@app.get("/api/statistics")
async def get_statistics():
    """Obtener estadísticas generales"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Conteo total
            cursor.execute("SELECT COUNT(*) FROM patients")
            total_patients = cursor.fetchone()[0]
            
            # BMI promedio
            cursor.execute("SELECT AVG(bmi) FROM patients WHERE bmi IS NOT NULL")
            avg_bmi = cursor.fetchone()[0]
            
            # Conteo por sexo
            cursor.execute("SELECT sex, COUNT(*) FROM patients GROUP BY sex")
            sex_counts = cursor.fetchall()
            sex_distribution = []
            for sex, count in sex_counts:
                sex_name = "Masculino" if sex == 1 else "Femenino"
                sex_distribution.append({'sex': sex_name, 'count': count})
            
            # Distribución por categoría usando percentiles reales
            cursor.execute('''
                SELECT id, bmi, age_months, sex 
                FROM patients 
                WHERE bmi IS NOT NULL AND age_months IS NOT NULL AND sex IS NOT NULL
            ''')
            patients = cursor.fetchall()
            
            category_counts = {
                'Bajo peso': 0,
                'Peso normal': 0,
                'Sobrepeso': 0,
                'Obesidad': 0,
                'Desconocido': 0
            }
            
            for patient in patients:
                try:
                    percentile_info = get_percentile_value(
                        patient[1],  # bmi
                        patient[3],  # sex
                        patient[2]   # age_months
                    )
                    
                    if percentile_info['exact_percentile'] is not None:
                        exact_perc = percentile_info['exact_percentile']
                        if exact_perc < 5:
                            category_counts['Bajo peso'] += 1
                        elif exact_perc < 85:
                            category_counts['Peso normal'] += 1
                        elif exact_perc < 95:
                            category_counts['Sobrepeso'] += 1
                        else:
                            category_counts['Obesidad'] += 1
                    else:
                        category_counts['Desconocido'] += 1
                except Exception:
                    category_counts['Desconocido'] += 1
            
            # Conteo en percentil 50
            cursor.execute('''
                SELECT COUNT(*) FROM patients 
                WHERE bmi IS NOT NULL AND age_months IS NOT NULL AND sex IS NOT NULL
            ''')
            total_with_data = cursor.fetchone()[0]
            
            p50_count = 0
            if total_with_data > 0:
                for patient in patients:
                    try:
                        p50_value = get_percentile_data(patient[3], patient[2])['P50']
                        margin = p50_value * 0.05
                        if abs(patient[1] - p50_value) <= margin:
                            p50_count += 1
                    except Exception:
                        pass
            
            # Últimos 10 pacientes
            cursor.execute('''
                SELECT name, age_years, bmi, created_at 
                FROM patients 
                ORDER BY created_at DESC 
                LIMIT 10
            ''')
            recent_patients = cursor.fetchall()
            
            recent_data = []
            for patient in recent_patients:
                recent_data.append({
                    'name': patient[0],
                    'age': patient[1],
                    'bmi': patient[2],
                    'date': patient[3]
                })
            
            return {
                'success': True,
                'total_patients': total_patients,
                'avg_bmi': round(avg_bmi, 2) if avg_bmi else 0,
                'sex_distribution': sex_distribution,
                'category_distribution': [
                    {'category': k, 'count': v} for k, v in category_counts.items()
                ],
                'in_p50_count': p50_count,
                'in_p50_percentage': round((p50_count / total_with_data * 100), 1) if total_with_data > 0 else 0,
                'recent_patients': recent_data
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}") from e


@app.get("/api/chart-data/{sex}/{age_months}")
async def get_chart_data(sex: int, age_months: float):
    """Obtener datos para gráfico de percentil"""
    try:
        lms_data = get_percentile_data(sex, age_months)
        
        if not lms_data:
            return {
                'success': False,
                'message': 'No hay datos para esta edad y sexo'
            }
        
        # Preparar datos para el gráfico
        percentiles = [3, 10, 25, 50, 75, 90, 97]
        chart_data = []
        
        for perc in percentiles:
            chart_data.append({
                'percentile': perc,
                'value': lms_data[f'P{perc}'],
                'label': f'P{perc}'
            })
        
        return {
            'success': True,
            'data': chart_data,
            'lms': {
                'L': lms_data['L'],
                'M': lms_data['M'],
                'S': lms_data['S']
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}") from e


@app.get("/health")
async def health_check():
    """Endpoint de salud"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            db_ok = cursor.fetchone() is not None
        
        return {
            "status": "healthy",
            "database": "connected" if db_ok else "disconnected",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }, 500


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)