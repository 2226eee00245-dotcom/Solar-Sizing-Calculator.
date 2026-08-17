/* charts.js — Chart.js renderers for the results dashboard */
const ChartTheme = {
  navy: "#0d3b66",
  amber: "#f4a71d",
  amberSoft: "rgba(244,167,29,.55)",
  green: "#1f9d62",
  grid: "rgba(13,59,102,.08)",
  font: { family: "'Inter', sans-serif", size: 11 },
};

function baseScales(yLabel) {
  return {
    x: { grid: { display: false }, ticks: { font: ChartTheme.font, color: "#5c6f82" } },
    y: {
      grid: { color: ChartTheme.grid },
      ticks: { font: ChartTheme.font, color: "#5c6f82" },
      title: { display: !!yLabel, text: yLabel, font: ChartTheme.font, color: "#5c6f82" },
    },
  };
}

function renderMonthlyGeneration(ctx, monthly) {
  return new Chart(ctx, {
    type: "bar",
    data: {
      labels: monthly.map((m) => m.month),
      datasets: [{
        label: "Generation (kWh)",
        data: monthly.map((m) => m.generation_kwh),
        backgroundColor: ChartTheme.amberSoft,
        borderColor: ChartTheme.amber,
        borderWidth: 1.5,
        borderRadius: 6,
      }],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: baseScales("kWh"),
    },
  });
}

function renderMonthlySavings(ctx, monthly, tariff) {
  return new Chart(ctx, {
    type: "bar",
    data: {
      labels: monthly.map((m) => m.month),
      datasets: [{
        label: "Savings (BDT)",
        data: monthly.map((m) => Math.round(m.generation_kwh * tariff)),
        backgroundColor: "rgba(31,157,98,.45)",
        borderColor: ChartTheme.green,
        borderWidth: 1.5,
        borderRadius: 6,
      }],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: baseScales("BDT"),
    },
  });
}

function renderCashFlow(ctx, cashFlow, capex) {
  const years = cashFlow.map((r) => "Y" + r.year);
  const cumulative = cashFlow.map((r) => r.cumulative_bdt);
  return new Chart(ctx, {
    type: "line",
    data: {
      labels: years,
      datasets: [
        {
          label: "Cumulative cash flow (BDT)",
          data: cumulative,
          borderColor: ChartTheme.navy,
          backgroundColor: (c) => {
            const { chart } = c;
            const { ctx: g, chartArea } = chart;
            if (!chartArea) return "rgba(13,59,102,.12)";
            const grad = g.createLinearGradient(0, chartArea.top, 0, chartArea.bottom);
            grad.addColorStop(0, "rgba(31,157,98,.25)");
            grad.addColorStop(1, "rgba(13,59,102,.05)");
            return grad;
          },
          fill: true,
          tension: 0.35,
          pointRadius: 3,
          pointBackgroundColor: ChartTheme.amber,
        },
        {
          label: "Break-even",
          data: years.map(() => 0),
          borderColor: "rgba(201,75,75,.7)",
          borderDash: [6, 5],
          pointRadius: 0,
          fill: false,
        },
      ],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: { labels: { font: ChartTheme.font, boxWidth: 14 } },
        tooltip: {
          callbacks: {
            label: (c) => c.datasetIndex === 0 ? ` ৳${Number(c.raw).toLocaleString()}` : " Break-even",
          },
        },
      },
      scales: baseScales("BDT"),
    },
  });
}

function renderCo2(ctx, monthly, factor) {
  return new Chart(ctx, {
    type: "line",
    data: {
      labels: monthly.map((m) => m.month),
      datasets: [{
        label: "CO₂ avoided (kg)",
        data: monthly.map((m) => Math.round(m.generation_kwh * factor)),
        borderColor: ChartTheme.green,
        backgroundColor: "rgba(31,157,98,.15)",
        fill: true, tension: 0.4, pointRadius: 3,
        pointBackgroundColor: ChartTheme.green,
      }],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: baseScales("kg CO₂"),
    },
  });
}
