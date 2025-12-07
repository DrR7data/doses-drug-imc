// static/js/d3-charts.js - Reemplaza todo el contenido con esta versión mejorada

// Variables globales para los gráficos
let percentileChart, categoryChart, sexChart;

// Configuración común
const chartConfig = {
    margin: { top: 40, right: 40, bottom: 60, left: 70 },
    colors: {
        primary: '#3498db',
        secondary: '#2ecc71',
        accent: '#e74c3c',
        warning: '#f39c12',
        success: '#27ae60',
        background: '#f8f9fa'
    }
};

// Gráfico de curvas de percentil - VERSIÓN MEJORADA
function initPercentileChart() {
    const container = d3.select('#percentileChart');
    
    // Obtener dimensiones reales
    const containerWidth = container.node().getBoundingClientRect().width;
    const width = containerWidth - chartConfig.margin.left - chartConfig.margin.right;
    const height = 350 - chartConfig.margin.top - chartConfig.margin.bottom;
    
    // Limpiar contenedor
    container.html('');
    
    const svg = container.append('svg')
        .attr('width', '100%')
        .attr('height', '100%')
        .attr('viewBox', `0 0 ${containerWidth} 350`)
        .attr('preserveAspectRatio', 'xMidYMid meet')
        .append('g')
        .attr('transform', `translate(${chartConfig.margin.left},${chartConfig.margin.top})`);
    
    // Escalas
    const xScale = d3.scaleLinear()
        .range([0, width]);
    
    const yScale = d3.scaleLinear()
        .range([height, 0]);
    
    // Línea para curvas
    const line = d3.line()
        .x(d => xScale(d.percentile))
        .y(d => yScale(d.value))
        .curve(d3.curveMonotoneX);
    
    // Configurar ejes
    const xAxis = d3.axisBottom(xScale)
        .ticks(7)
        .tickFormat(d => `P${d}%`);
    
    const yAxis = d3.axisLeft(yScale)
        .ticks(8);
    
    // Agregar ejes
    svg.append('g')
        .attr('class', 'x-axis')
        .attr('transform', `translate(0,${height})`);
    
    svg.append('g')
        .attr('class', 'y-axis');
    
    // Línea de grid horizontal
    svg.append('g')
        .attr('class', 'grid')
        .call(d3.axisLeft(yScale)
            .tickSize(-width)
            .tickFormat('')
        )
        .selectAll('line')
        .style('stroke', '#e0e0e0')
        .style('stroke-width', 0.5);
    
    // Título
    svg.append('text')
        .attr('x', width / 2)
        .attr('y', -15)
        .attr('text-anchor', 'middle')
        .style('font-size', '14px')
        .style('font-weight', 'bold')
        .style('fill', '#2c3e50')
        .text('Curva de Percentiles de BMI');
    
    // Etiqueta eje Y
    svg.append('text')
        .attr('transform', 'rotate(-90)')
        .attr('y', -50)
        .attr('x', -height / 2)
        .attr('text-anchor', 'middle')
        .style('font-size', '12px')
        .style('fill', '#666')
        .text('BMI (kg/m²)');
    
    // Etiqueta eje X
    svg.append('text')
        .attr('x', width / 2)
        .attr('y', height + 40)
        .attr('text-anchor', 'middle')
        .style('font-size', '12px')
        .style('fill', '#666')
        .text('Percentil');
    
    // Guardar referencias
    percentileChart = {
        svg, xScale, yScale, line, xAxis, yAxis,
        width, height, container
    };
}

// Actualizar gráfico de percentiles con datos - VERSIÓN MEJORADA
function updatePercentileChart(percentileData, currentBMI = null) {
    if (!percentileChart) initPercentileChart();
    
    const { svg, xScale, yScale, line, xAxis, yAxis, width, height } = percentileChart;
    
    if (!percentileData || percentileData.length === 0) {
        // Mostrar mensaje si no hay datos
        svg.selectAll('.no-data').remove();
        svg.append('text')
            .attr('class', 'no-data')
            .attr('x', width / 2)
            .attr('y', height / 2)
            .attr('text-anchor', 'middle')
            .style('font-size', '14px')
            .style('fill', '#95a5a6')
            .text('No hay datos disponibles');
        return;
    }
    
    // Limpiar elementos anteriores
    svg.selectAll('.percentile-area, .p50-line, .percentile-point, .percentile-label, .current-bmi, .current-bmi-label, .no-data').remove();
    
    // Actualizar escalas
    const percentiles = percentileData.map(d => d.percentile);
    const values = percentileData.map(d => d.value);
    
    xScale.domain([d3.min(percentiles) - 5, d3.max(percentiles) + 5]);
    yScale.domain([d3.min(values) * 0.9, d3.max(values) * 1.1]);
    
    // Actualizar ejes
    svg.select('.x-axis')
        .transition()
        .duration(500)
        .call(xAxis);
    
    svg.select('.y-axis')
        .transition()
        .duration(500)
        .call(yAxis);
    
    // Área entre P25 y P75 (rango normal)
    const areaData = percentileData.filter(d => d.percentile >= 25 && d.percentile <= 75);
    if (areaData.length > 1) {
        svg.append('path')
            .datum(areaData)
            .attr('class', 'percentile-area')
            .attr('fill', '#e3f2fd')
            .attr('stroke', 'none')
            .attr('opacity', 0.8)
            .attr('d', d3.area()
                .x(d => xScale(d.percentile))
                .y0(height)
                .y1(d => yScale(d.value))
                .curve(d3.curveMonotoneX)
            );
    }
    
    // Dibujar línea de percentiles
    svg.append('path')
        .datum(percentileData)
        .attr('class', 'p50-line')
        .attr('fill', 'none')
        .attr('stroke', chartConfig.colors.primary)
        .attr('stroke-width', 3)
        .attr('d', line);
    
    // Agregar puntos en percentiles clave
    svg.selectAll('.percentile-point')
        .data(percentileData)
        .enter()
        .append('circle')
        .attr('class', 'percentile-point')
        .attr('cx', d => xScale(d.percentile))
        .attr('cy', d => yScale(d.value))
        .attr('r', 6)
        .attr('fill', chartConfig.colors.primary)
        .style('stroke', 'white')
        .style('stroke-width', 2)
        .on('mouseover', function(event, d) {
            // Resaltar punto
            d3.select(this)
                .transition()
                .duration(200)
                .attr('r', 8)
                .attr('fill', chartConfig.colors.accent);
            
            // Mostrar tooltip
            showChartTooltip(event, `
                <strong>Percentil ${d.percentile}%</strong><br/>
                BMI: ${d.value.toFixed(2)} kg/m²
            `);
        })
        .on('mouseout', function(event, d) {
            d3.select(this)
                .transition()
                .duration(200)
                .attr('r', 6)
                .attr('fill', chartConfig.colors.primary);
            
            hideChartTooltip();
        });
    
    // Agregar etiquetas a percentiles importantes
    const importantPercentiles = [3, 25, 50, 75, 97];
    percentileData.filter(d => importantPercentiles.includes(d.percentile))
        .forEach(d => {
            svg.append('text')
                .attr('class', 'percentile-label')
                .attr('x', xScale(d.percentile))
                .attr('y', yScale(d.value) - 12)
                .attr('text-anchor', 'middle')
                .style('font-size', '11px')
                .style('font-weight', 'bold')
                .style('fill', d.percentile === 50 ? chartConfig.colors.success : '#666')
                .text(`P${d.percentile}`);
        });
    
    // Si hay BMI actual, mostrar punto
    if (currentBMI && !isNaN(currentBMI)) {
        // Encontrar posición en la curva
        let closestPoint = percentileData[0];
        let minDistance = Infinity;
        
        percentileData.forEach(d => {
            const distance = Math.abs(d.value - currentBMI);
            if (distance < minDistance) {
                minDistance = distance;
                closestPoint = d;
            }
        });
        
        // Calcular percentil aproximado
        const approxPercentile = closestPoint.percentile;
        
        // Dibujar línea vertical al eje X
        svg.append('line')
            .attr('class', 'current-bmi-line')
            .attr('x1', xScale(approxPercentile))
            .attr('y1', yScale(currentBMI))
            .attr('x2', xScale(approxPercentile))
            .attr('y2', height)
            .attr('stroke', chartConfig.colors.accent)
            .attr('stroke-width', 1)
            .attr('stroke-dasharray', '3,3');
        
        // Dibujar línea horizontal al eje Y
        svg.append('line')
            .attr('class', 'current-bmi-line')
            .attr('x1', 0)
            .attr('y1', yScale(currentBMI))
            .attr('x2', xScale(approxPercentile))
            .attr('y2', yScale(currentBMI))
            .attr('stroke', chartConfig.colors.accent)
            .attr('stroke-width', 1)
            .attr('stroke-dasharray', '3,3');
        
        // Punto del BMI actual
        svg.append('circle')
            .attr('class', 'current-bmi')
            .attr('cx', xScale(approxPercentile))
            .attr('cy', yScale(currentBMI))
            .attr('r', 8)
            .attr('fill', chartConfig.colors.accent)
            .style('stroke', 'white')
            .style('stroke-width', 3)
            .style('cursor', 'pointer')
            .on('mouseover', function(event) {
                d3.select(this)
                    .transition()
                    .duration(200)
                    .attr('r', 10);
                
                showChartTooltip(event, `
                    <strong>BMI Actual</strong><br/>
                    Valor: ${currentBMI.toFixed(2)} kg/m²<br/>
                    Percentil aproximado: P${approxPercentile}
                `);
            })
            .on('mouseout', function() {
                d3.select(this)
                    .transition()
                    .duration(200)
                    .attr('r', 8);
                
                hideChartTooltip();
            });
        
        // Etiqueta del BMI actual
        svg.append('text')
            .attr('class', 'current-bmi-label')
            .attr('x', xScale(approxPercentile))
            .attr('y', yScale(currentBMI) - 15)
            .attr('text-anchor', 'middle')
            .style('font-size', '12px')
            .style('font-weight', 'bold')
            .style('fill', chartConfig.colors.accent)
            .text(`${currentBMI.toFixed(2)} kg/m²`);
    }
}

// Gráfico de distribución por categoría - VERSIÓN MEJORADA
function createCategoryChart(data) {
    const container = d3.select('#categoryChart');
    container.html('');
    
    const containerWidth = container.node().getBoundingClientRect().width;
    const width = containerWidth;
    const height = 300;
    
    const svg = container.append('svg')
        .attr('width', '100%')
        .attr('height', '100%')
        .attr('viewBox', `0 0 ${width} ${height}`)
        .attr('preserveAspectRatio', 'xMidYMid meet');
    
    // Filtrar categorías con datos
    const validData = data.filter(d => d.count > 0);
    
    if (validData.length === 0) {
        svg.append('text')
            .attr('x', width / 2)
            .attr('y', height / 2)
            .attr('text-anchor', 'middle')
            .style('font-size', '14px')
            .style('fill', '#95a5a6')
            .text('No hay datos de categorías');
        return;
    }
    
    // Calcular total
    const total = d3.sum(validData, d => d.count);
    
    // Radio del gráfico
    const radius = Math.min(width, height) / 2 - 50;
    
    // Posicionar en centro
    const g = svg.append('g')
        .attr('transform', `translate(${width / 2},${height / 2})`);
    
    // Escala de colores mejorada
    const color = d3.scaleOrdinal()
        .domain(validData.map(d => d.category))
        .range([
            '#3498db',  // Bajo peso
            '#2ecc71',  // Peso normal
            '#f39c12',  // Sobrepeso
            '#e74c3c',  // Obesidad
            '#95a5a6'   // Desconocido
        ]);
    
    // Generar arcos
    const pie = d3.pie()
        .value(d => d.count)
        .sort(null);
    
    const arc = d3.arc()
        .innerRadius(radius * 0.5)
        .outerRadius(radius);
    
    const arcs = g.selectAll('.arc')
        .data(pie(validData))
        .enter()
        .append('g')
        .attr('class', 'arc');
    
    // Dibujar sectores
    arcs.append('path')
        .attr('d', arc)
        .attr('fill', d => color(d.data.category))
        .attr('stroke', 'white')
        .attr('stroke-width', 2)
        .attr('opacity', 0.9)
        .on('mouseover', function(event, d) {
            d3.select(this)
                .transition()
                .duration(200)
                .attr('opacity', 1)
                .attr('transform', `scale(1.05)`);
            
            const percentage = ((d.data.count / total) * 100).toFixed(1);
            showChartTooltip(event, `
                <strong>${d.data.category}</strong><br/>
                Pacientes: ${d.data.count}<br/>
                Porcentaje: ${percentage}%
            `);
        })
        .on('mouseout', function() {
            d3.select(this)
                .transition()
                .duration(200)
                .attr('opacity', 0.9)
                .attr('transform', 'scale(1)');
            
            hideChartTooltip();
        });
    
    // Agregar etiquetas con porcentaje
    arcs.append('text')
        .attr('transform', d => `translate(${arc.centroid(d)})`)
        .attr('text-anchor', 'middle')
        .style('font-size', '12px')
        .style('font-weight', 'bold')
        .style('fill', 'white')
        .text(d => {
            const percentage = ((d.data.count / total) * 100).toFixed(0);
            return percentage >= 10 ? `${percentage}%` : '';
        });
    
    // Título
    svg.append('text')
        .attr('x', width / 2)
        .attr('y', 20)
        .attr('text-anchor', 'middle')
        .style('font-size', '14px')
        .style('font-weight', 'bold')
        .style('fill', '#2c3e50')
        .text('Distribución por Categoría de BMI');
    
    // Leyenda interactiva
    const legend = svg.append('g')
        .attr('transform', `translate(${width - 180}, 40)`);
    
    validData.forEach((d, i) => {
        const legendRow = legend.append('g')
            .attr('transform', `translate(0, ${i * 25})`)
            .style('cursor', 'pointer')
            .on('mouseover', function() {
                d3.select(this).select('rect')
                    .transition()
                    .duration(200)
                    .attr('width', 20)
                    .attr('height', 20);
                
                d3.select(this).select('text')
                    .transition()
                    .duration(200)
                    .style('font-weight', 'bold');
            })
            .on('mouseout', function() {
                d3.select(this).select('rect')
                    .transition()
                    .duration(200)
                    .attr('width', 15)
                    .attr('height', 15);
                
                d3.select(this).select('text')
                    .transition()
                    .duration(200)
                    .style('font-weight', 'normal');
            });
        
        legendRow.append('rect')
            .attr('width', 15)
            .attr('height', 15)
            .attr('fill', color(d.category))
            .attr('rx', 3);
        
        const percentage = ((d.count / total) * 100).toFixed(1);
        legendRow.append('text')
            .attr('x', 20)
            .attr('y', 12)
            .style('font-size', '11px')
            .style('fill', '#666')
            .text(`${d.category}: ${d.count} (${percentage}%)`);
    });
}

// Gráfico de distribución por sexo - VERSIÓN MEJORADA
function createSexDistributionChart(data) {
    const container = d3.select('#sexChart');
    container.html('');
    
    const containerWidth = container.node().getBoundingClientRect().width;
    const width = containerWidth;
    const height = 300;
    const margin = { top: 40, right: 30, bottom: 50, left: 60 };
    
    const svg = container.append('svg')
        .attr('width', '100%')
        .attr('height', '100%')
        .attr('viewBox', `0 0 ${width} ${height}`)
        .attr('preserveAspectRatio', 'xMidYMid meet');
    
    const innerWidth = width - margin.left - margin.right;
    const innerHeight = height - margin.top - margin.bottom;
    
    const g = svg.append('g')
        .attr('transform', `translate(${margin.left},${margin.top})`);
    
    // Escala X (sexos)
    const xScale = d3.scaleBand()
        .domain(data.map(d => d.sex))
        .range([0, innerWidth])
        .padding(0.3);
    
    // Escala Y (valores)
    const maxCount = d3.max(data, d => d.count) || 1;
    const yScale = d3.scaleLinear()
        .domain([0, maxCount * 1.2])
        .range([innerHeight, 0]);
    
    // Grid horizontal
    g.append('g')
        .attr('class', 'grid')
        .call(d3.axisLeft(yScale)
            .tickSize(-innerWidth)
            .tickFormat('')
            .ticks(5)
        )
        .selectAll('line')
        .style('stroke', '#e0e0e0')
        .style('stroke-width', 0.5);
    
    // Barras
    g.selectAll('.bar')
        .data(data)
        .enter()
        .append('rect')
        .attr('class', 'bar')
        .attr('x', d => xScale(d.sex))
        .attr('y', d => yScale(d.count))
        .attr('width', xScale.bandwidth())
        .attr('height', d => innerHeight - yScale(d.count))
        .attr('fill', d => d.sex === 'Masculino' ? '#3498db' : '#e84393')
        .attr('rx', 4)
        .attr('opacity', 0.8)
        .on('mouseover', function(event, d) {
            d3.select(this)
                .transition()
                .duration(200)
                .attr('opacity', 1)
                .attr('y', yScale(d.count) - 5)
                .attr('height', innerHeight - yScale(d.count) + 5);
            
            showChartTooltip(event, `
                <strong>${d.sex}</strong><br/>
                Pacientes: ${d.count}<br/>
                Porcentaje: ${((d.count / maxCount) * 100).toFixed(1)}%
            `);
        })
        .on('mouseout', function(event, d) {
            d3.select(this)
                .transition()
                .duration(200)
                .attr('opacity', 0.8)
                .attr('y', yScale(d.count))
                .attr('height', innerHeight - yScale(d.count));
            
            hideChartTooltip();
        });
    
    // Etiquetas en barras
    g.selectAll('.bar-label')
        .data(data)
        .enter()
        .append('text')
        .attr('class', 'bar-label')
        .attr('x', d => xScale(d.sex) + xScale.bandwidth() / 2)
        .attr('y', d => yScale(d.count) - 8)
        .attr('text-anchor', 'middle')
        .style('font-size', '12px')
        .style('font-weight', 'bold')
        .style('fill', '#2c3e50')
        .text(d => d.count);
    
    // Ejes
    const xAxis = d3.axisBottom(xScale)
        .tickFormat(d => d === 'Masculino' ? '♂ Masculino' : '♀ Femenino');
    
    const yAxis = d3.axisLeft(yScale)
        .ticks(5);
    
    g.append('g')
        .attr('class', 'x-axis')
        .attr('transform', `translate(0,${innerHeight})`)
        .call(xAxis)
        .selectAll('text')
        .style('font-size', '12px');
    
    g.append('g')
        .attr('class', 'y-axis')
        .call(yAxis)
        .selectAll('text')
        .style('font-size', '11px');
    
    // Título
    svg.append('text')
        .attr('x', width / 2)
        .attr('y', 20)
        .attr('text-anchor', 'middle')
        .style('font-size', '14px')
        .style('font-weight', 'bold')
        .style('fill', '#2c3e50')
        .text('Distribución de Pacientes por Sexo');
    
    // Etiqueta eje Y
    svg.append('text')
        .attr('transform', 'rotate(-90)')
        .attr('y', 15)
        .attr('x', -height / 2)
        .attr('text-anchor', 'middle')
        .style('font-size', '12px')
        .style('fill', '#666')
        .text('Número de Pacientes');
}

// Funciones para tooltip del gráfico
function showChartTooltip(event, content) {
    const tooltip = d3.select('#chart-tooltip');
    if (tooltip.empty()) {
        d3.select('body').append('div')
            .attr('id', 'chart-tooltip')
            .style('position', 'absolute')
            .style('display', 'none')
            .style('background', 'rgba(255, 255, 255, 0.95)')
            .style('padding', '10px')
            .style('border-radius', '6px')
            .style('box-shadow', '0 3px 15px rgba(0,0,0,0.2)')
            .style('font-size', '12px')
            .style('line-height', '1.4')
            .style('z-index', '1000')
            .style('pointer-events', 'none')
            .style('border', '1px solid #ddd')
            .style('max-width', '200px');
    }
    
    d3.select('#chart-tooltip')
        .style('display', 'block')
        .html(content)
        .style('left', (event.pageX + 10) + 'px')
        .style('top', (event.pageY - 28) + 'px');
}

function hideChartTooltip() {
    d3.select('#chart-tooltip').style('display', 'none');
}

// Inicializar gráficos cuando se carga la página
document.addEventListener('DOMContentLoaded', () => {
    initPercentileChart();
    
    // Inicializar con datos por defecto
    const defaultData = [
        { percentile: 3, value: 14.0, label: 'P3' },
        { percentile: 10, value: 15.0, label: 'P10' },
        { percentile: 25, value: 16.0, label: 'P25' },
        { percentile: 50, value: 17.0, label: 'P50' },
        { percentile: 75, value: 18.0, label: 'P75' },
        { percentile: 90, value: 19.0, label: 'P90' },
        { percentile: 97, value: 20.0, label: 'P97' }
    ];
    
    updatePercentileChart(defaultData);
    
    // Datos de ejemplo para otros gráficos
    const exampleCategoryData = [
        { category: 'Bajo peso', count: 2 },
        { category: 'Peso normal', count: 15 },
        { category: 'Sobrepeso', count: 5 },
        { category: 'Obesidad', count: 3 }
    ];
    
    const exampleSexData = [
        { sex: 'Masculino', count: 15 },
        { sex: 'Femenino', count: 10 }
    ];
    
    createCategoryChart(exampleCategoryData);
    createSexDistributionChart(exampleSexData);
});