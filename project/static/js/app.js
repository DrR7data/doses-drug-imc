// static/js/app.js - Reemplaza todo el contenido con esta versión corregida

class BMIApp {
    constructor() {
        this.patients = [];
        this.currentBMI = null;
        this.currentChartData = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadPatients();
        this.setupWebSocket();
        this.loadStatistics();
        this.initializeDefaultChart();
    }

    bindEvents() {
        // Formulario de cálculo BMI
        document.getElementById('calculateBtn').addEventListener('click', () => this.calculateBMI());
        
        // Formulario de registro
        document.getElementById('registerBtn').addEventListener('click', () => this.registerPatient());
        
        // Actualizar gráfico cuando cambia sexo o edad
        document.querySelectorAll('input[name="sex"]').forEach(radio => {
            radio.addEventListener('change', () => this.updateChart());
        });
        
        document.getElementById('age').addEventListener('change', () => this.updateChart());
        document.getElementById('weight').addEventListener('change', () => this.updateChart());
        document.getElementById('height').addEventListener('change', () => this.updateChart());
    }

    async calculateBMI() {
        const weight = parseFloat(document.getElementById('weight').value);
        const height = parseFloat(document.getElementById('height').value);
        const age = parseFloat(document.getElementById('age').value);
        const sex = document.querySelector('input[name="sex"]:checked')?.value;
        
        if (!weight || !height || !age || !sex) {
            this.showAlert('Por favor complete todos los campos', 'error');
            return;
        }
        
        if (weight <= 0 || height <= 0 || age <= 0) {
            this.showAlert('Los valores deben ser mayores a 0', 'error');
            return;
        }
        
        this.showLoading('Calculando BMI...');
        
        try {
            const response = await fetch('/api/calculate-bmi', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ 
                    weight, 
                    height, 
                    age_years: age, 
                    sex: parseInt(sex) 
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.currentBMI = data;
                this.displayBMIResult(data);
                this.updateChart();
                this.showAlert('BMI calculado correctamente', 'success');
            } else {
                this.showAlert(data.message || 'Error al calcular BMI', 'error');
            }
        } catch (error) {
            this.showAlert('Error de conexión al calcular BMI', 'error');
            console.error('Error calculando BMI:', error);
        } finally {
            this.hideLoading();
        }
    }

    displayBMIResult(data) {
        const resultDiv = document.getElementById('bmiResult');
        const bmiValue = document.getElementById('bmiValue');
        const bmiCategory = document.getElementById('bmiCategory');
        const percentileInfo = document.getElementById('percentileInfo');
        
        // Mostrar el resultado
        resultDiv.style.display = 'block';
        bmiValue.textContent = data.bmi;
        
        // Determinar clase CSS según categoría
        let categoryClass = '';
        let categoryText = data.category;
        
        if (data.category === 'Bajo peso') {
            categoryClass = 'category-underweight';
        } else if (data.category === 'Peso normal') {
            categoryClass = 'category-normal';
        } else if (data.category === 'Sobrepeso') {
            categoryClass = 'category-overweight';
        } else if (data.category === 'Obesidad') {
            categoryClass = 'category-obese';
        } else {
            categoryClass = 'category-unknown';
            categoryText = 'Categoría desconocida';
        }
        
        bmiCategory.textContent = categoryText;
        bmiCategory.className = `bmi-category ${categoryClass}`;
        
        // Mostrar información del percentil
        let percentileHtml = '<div class="percentile-info fade-in">';
        percentileHtml += '<h4>📊 Información del Percentil</h4>';
        
        if (data.has_percentile_data) {
            percentileHtml += `<p><strong>BMI Calculado:</strong> ${data.bmi}</p>`;
            
            if (data.exact_percentile) {
                percentileHtml += `<p><strong>Percentil Exacto:</strong> ${data.exact_percentile}%</p>`;
            }
            
            if (data.closest_percentile) {
                percentileHtml += `<p><strong>Percentil Más Cercano:</strong> P${data.closest_percentile}</p>`;
            }
            
            if (data.z_score !== null) {
                percentileHtml += `<p><strong>Z-score:</strong> ${data.z_score}</p>`;
            }
            
            percentileHtml += `<p><strong>Percentil 50 (P50):</strong> ${data.percentile_data.P50}</p>`;
            percentileHtml += `<p><strong>En rango P50 (±5%):</strong> ${data.in_p50_range ? '✅ Sí' : '❌ No'}</p>`;
            
            // Mostrar tabla de percentiles
            percentileHtml += '<div style="margin-top: 15px; font-size: 12px;">';
            percentileHtml += '<strong>Referencia de Percentiles:</strong><br>';
            percentileHtml += `<span style="color: #3498db">P3: ${data.percentile_data.P3}</span> | `;
            percentileHtml += `<span style="color: #2ecc71">P25: ${data.percentile_data.P25}</span> | `;
            percentileHtml += `<span style="color: #f39c12">P50: ${data.percentile_data.P50}</span> | `;
            percentileHtml += `<span style="color: #e74c3c">P75: ${data.percentile_data.P75}</span> | `;
            percentileHtml += `<span style="color: #9b59b6">P97: ${data.percentile_data.P97}</span>`;
            percentileHtml += '</div>';
        } else {
            percentileHtml += '<p style="color: #e74c3c;">⚠️ No hay datos de percentil para esta edad y sexo</p>';
        }
        
        percentileHtml += '</div>';
        percentileInfo.innerHTML = percentileHtml;
    }

    async registerPatient() {
        if (!this.currentBMI) {
            this.showAlert('Por favor calcule el BMI primero', 'warning');
            return;
        }
        
        const name = document.getElementById('patientName').value.trim();
        const age = parseFloat(document.getElementById('age').value);
        const weight = parseFloat(document.getElementById('weight').value);
        const height = parseFloat(document.getElementById('height').value);
        const sex = document.querySelector('input[name="sex"]:checked')?.value;
        
        if (!name) {
            this.showAlert('Por favor ingrese el nombre del paciente', 'error');
            return;
        }
        
        this.showLoading('Registrando paciente...');
        
        try {
            const response = await fetch('/api/patients', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    name,
                    age_years: age,
                    weight,
                    height,
                    sex: parseInt(sex)
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showAlert('✅ Paciente registrado exitosamente', 'success');
                this.loadPatients();
                this.loadStatistics();
                
                // Limpiar solo el nombre, mantener otros datos
                document.getElementById('patientName').value = '';
                
                // Actualizar estadísticas en la UI
                this.updateStatsUI();
            } else {
                this.showAlert(data.message || 'Error al registrar paciente', 'error');
            }
        } catch (error) {
            this.showAlert('Error de conexión al registrar paciente', 'error');
            console.error('Error registrando paciente:', error);
        } finally {
            this.hideLoading();
        }
    }

    async loadPatients() {
        try {
            const response = await fetch('/api/patients');
            const data = await response.json();
            
            if (data.success) {
                this.patients = data.patients;
                this.renderPatientsTable();
            }
        } catch (error) {
            console.error('Error cargando pacientes:', error);
        }
    }

    renderPatientsTable() {
        const tableBody = document.getElementById('patientsTableBody');
        
        if (this.patients.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="8" style="text-align: center; padding: 40px;">
                        No hay pacientes registrados aún. 
                        <br>¡Calcula un BMI y registra el primer paciente!
                    </td>
                </tr>
            `;
            return;
        }
        
        tableBody.innerHTML = '';
        
        this.patients.slice(0, 10).forEach(patient => {
            const row = document.createElement('tr');
            
            // Determinar badge según categoría
            let badgeClass = '';
            let badgeText = 'Desconocido';
            
            if (patient.percentile_info?.category) {
                badgeText = patient.percentile_info.category;
                if (badgeText === 'Bajo peso') badgeClass = 'badge-warning';
                else if (badgeText === 'Peso normal') badgeClass = 'badge-normal';
                else if (badgeText === 'Sobrepeso') badgeClass = 'badge-warning';
                else if (badgeText === 'Obesidad') badgeClass = 'badge-danger';
            } else if (patient.bmi) {
                // Fallback a categorías tradicionales de BMI
                if (patient.bmi < 18.5) {
                    badgeClass = 'badge-warning';
                    badgeText = 'Bajo peso';
                } else if (patient.bmi < 25) {
                    badgeClass = 'badge-normal';
                    badgeText = 'Normal';
                } else if (patient.bmi < 30) {
                    badgeClass = 'badge-warning';
                    badgeText = 'Sobrepeso';
                } else {
                    badgeClass = 'badge-danger';
                    badgeText = 'Obesidad';
                }
            }
            
            // Formatear fecha
            let dateStr = 'N/A';
            if (patient.created_at) {
                const date = new Date(patient.created_at);
                dateStr = date.toLocaleDateString('es-ES');
            }
            
            row.innerHTML = `
                <td>${patient.name}</td>
                <td>${patient.age_years}</td>
                <td>${patient.weight}</td>
                <td>${patient.height}</td>
                <td>${patient.bmi?.toFixed(2) || 'N/A'}</td>
                <td>
                    <span class="badge ${badgeClass}">
                        ${badgeText}
                    </span>
                </td>
                <td>
                    ${patient.percentile_info?.exact_percentile ? 
                      `${patient.percentile_info.exact_percentile}%` : 
                      (patient.percentile_info?.closest_percentile ? 
                       `P${patient.percentile_info.closest_percentile}` : 'N/A')}
                </td>
                <td>
                    ${patient.percentile_info?.in_p50_range ? '✅' : '❌'}
                </td>
            `;
            
            tableBody.appendChild(row);
        });
    }

    async updateChart() {
        const age = parseFloat(document.getElementById('age').value);
        const sex = document.querySelector('input[name="sex"]:checked')?.value;
        const weight = parseFloat(document.getElementById('weight').value);
        const height = parseFloat(document.getElementById('height').value);
        
        if (!age || !sex) {
            return;
        }
        
        try {
            // Obtener datos del gráfico
            const response = await fetch(`/api/chart-data/${sex}/${age * 12}`);
            const data = await response.json();
            
            if (data.success) {
                this.currentChartData = data.data;
                
                // Calcular BMI actual si hay peso y altura
                let currentBMI = null;
                if (weight && height) {
                    currentBMI = weight / ((height / 100) ** 2);
                }
                
                // Actualizar gráfico
                if (window.updatePercentileChart) {
                    window.updatePercentileChart(data.data, currentBMI);
                }
            } else {
                console.warn('No hay datos de gráfico:', data.message);
            }
        } catch (error) {
            console.error('Error actualizando gráfico:', error);
        }
    }

    async loadStatistics() {
        try {
            const response = await fetch('/api/statistics');
            const data = await response.json();
            
            if (data.success) {
                this.updateStatsUI(data);
                this.updateCharts(data);
            }
        } catch (error) {
            console.error('Error cargando estadísticas:', error);
        }
    }

    updateStatsUI(stats) {
        if (!stats) return;
        
        // Actualizar tarjetas de estadísticas
        document.getElementById('totalPatients').textContent = stats.total_patients || 0;
        document.getElementById('avgBMI').textContent = stats.avg_bmi ? stats.avg_bmi.toFixed(2) : '0.00';
        document.getElementById('inP50').textContent = 
            stats.in_p50_percentage ? `${stats.in_p50_percentage}%` : '0%';
    }

    updateCharts(stats) {
        // Actualizar gráfico de distribución por categoría
        if (stats.category_distribution && window.createCategoryChart) {
            window.createCategoryChart(stats.category_distribution);
        }
        
        // Actualizar gráfico de distribución por sexo
        if (stats.sex_distribution && window.createSexDistributionChart) {
            window.createSexDistributionChart(stats.sex_distribution);
        }
    }

    initializeDefaultChart() {
        // Inicializar gráfico con datos por defecto
        setTimeout(() => {
            this.updateChart();
        }, 500);
    }

    setupWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const ws = new WebSocket(`${protocol}//${window.location.host}/ws`);
        
        ws.onopen = () => {
            console.log('✅ WebSocket conectado');
            setInterval(() => ws.send('ping'), 30000);
        };
        
        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                
                if (data.type === 'NEW_PATIENT') {
                    this.showAlert('🆕 Nuevo paciente registrado', 'info');
                    this.loadPatients();
                    this.loadStatistics();
                }
            } catch (error) {
                // Ignorar mensajes que no son JSON
            }
        };
        
        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
        };
        
        ws.onclose = () => {
            console.log('WebSocket desconectado');
            setTimeout(() => this.setupWebSocket(), 3000);
        };
    }

    showAlert(message, type = 'info') {
        // Remover alertas anteriores
        const existingAlerts = document.querySelectorAll('.custom-alert');
        existingAlerts.forEach(alert => alert.remove());
        
        const alertDiv = document.createElement('div');
        alertDiv.className = `custom-alert fade-in`;
        alertDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            background: ${type === 'error' ? '#e74c3c' : 
                        type === 'success' ? '#2ecc71' : 
                        type === 'warning' ? '#f39c12' : '#3498db'};
            color: white;
            border-radius: 8px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            z-index: 1000;
            max-width: 300px;
            font-weight: 500;
        `;
        alertDiv.textContent = message;
        
        document.body.appendChild(alertDiv);
        
        setTimeout(() => {
            alertDiv.style.opacity = '0';
            alertDiv.style.transform = 'translateX(20px)';
            setTimeout(() => alertDiv.remove(), 300);
        }, 3000);
    }

    showLoading(message) {
        // Remover loadings anteriores
        const existingLoadings = document.querySelectorAll('.custom-loading');
        existingLoadings.forEach(loading => loading.remove());
        
        const loadingDiv = document.createElement('div');
        loadingDiv.className = 'custom-loading';
        loadingDiv.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(255, 255, 255, 0.8);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 2000;
            backdrop-filter: blur(3px);
        `;
        
        loadingDiv.innerHTML = `
            <div style="
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 5px 20px rgba(0,0,0,0.1);
                text-align: center;
                max-width: 300px;
            ">
                <div style="
                    width: 40px;
                    height: 40px;
                    border: 3px solid #f3f3f3;
                    border-top: 3px solid #3498db;
                    border-radius: 50%;
                    animation: spin 1s linear infinite;
                    margin: 0 auto 15px;
                "></div>
                <p style="margin: 0; color: #333; font-weight: 500;">${message}</p>
            </div>
        `;
        
        // Añadir estilos para animación
        const style = document.createElement('style');
        style.textContent = `
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        `;
        document.head.appendChild(style);
        
        document.body.appendChild(loadingDiv);
    }

    hideLoading() {
        const loadings = document.querySelectorAll('.custom-loading');
        loadings.forEach(loading => {
            loading.style.opacity = '0';
            setTimeout(() => loading.remove(), 300);
        });
    }
}

// Inicializar aplicación cuando se carga el DOM
document.addEventListener('DOMContentLoaded', () => {
    window.bmiApp = new BMIApp();
    
    // Añadir valores por defecto para pruebas
    document.getElementById('patientName').value = 'Paciente de Prueba';
});