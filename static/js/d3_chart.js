// --- SETUP ---
const width = 900, height = 600, margin = 50;

const svg = d3.select("#chart")
    .append("svg")
    .attr("width", width)
    .attr("height", height);

const x = d3.scaleLinear().range([margin, width - margin]);
const y = d3.scaleLinear().range([height - margin, margin]);

let percentiles = [];
let patients = [];

// --- DIBUJAR TODO ---
function draw() {

    svg.selectAll("*").remove();

    x.domain([0, d3.max(percentiles, d => d.age_months)]);
    y.domain([0, d3.max(percentiles, d => d.p95)]);

    // Ejes
    svg.append("g")
        .attr("transform", `translate(0,${height - margin})`)
        .call(d3.axisBottom(x));

    svg.append("g")
        .attr("transform", `translate(${margin},0)`)
        .call(d3.axisLeft(y));

    // Función para dibujar líneas
    const line = perc =>
        d3.line()
            .x(d => x(d.age_months))
            .y(d => y(d[perc]));

    const colors = {
        p3: "lightgray",
        p5: "gray",
        p10: "silver",
        p25: "blue",
        p50: "black",
        p75: "green",
        p90: "orange",
        p95: "red"
    };

    Object.keys(colors).forEach(p => {
        svg.append("path")
            .datum(percentiles)
            .attr("fill", "none")
            .attr("stroke", colors[p])
            .attr("stroke-width", 2)
            .attr("d", line(p));
    });

    // Puntos pacientes
    svg.selectAll("circle")
        .data(patients)
        .enter()
        .append("circle")
        .attr("cx", d => x(d.age_years * 12))
        .attr("cy", d => y(d.weight))
        .attr("r", 6)
        .attr("fill", "purple")
        .attr("opacity", 0.85);
}

// --- CARGAR DATOS INICIALES ---
Promise.all([
    fetch("/percentiles").then(r => r.json()),
    fetch("/patients").then(r => r.json())
]).then(([pcts, pats]) => {
    percentiles = pcts;
    patients = pats;
    draw();
});

// --- WEBSOCKET TIEMPO REAL ---
const ws = new WebSocket(`ws://${location.host}/ws`);

ws.onmessage = e => {
    const msg = JSON.parse(e.data);

    if (msg.event === "new_patient") {
        patients.push(msg.data);
        draw();  // actualizar gráfica
    }
};
