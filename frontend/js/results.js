/* results.js — renders the results dashboard from the stored calculation */
document.addEventListener("DOMContentLoaded", () => {
  const r = Store.load();
  if (!r) {
    document.getElementById("dash").innerHTML = `
      <div class="empty-state">
        <h2>No calculation yet</h2>
        <p class="muted">Run the calculator first to see your system design.</p>
        <br><a class="btn btn-primary" href="/calculator">Start Calculation</a>
      </div>`;
    document.querySelector(".results-hero").style.display = "none";
    return;
  }

  const inp = r.inputs;
  const p = r.panels;
  const fin = r.financial;
  const env = r.environment;

  /* ---- hero ---- */
  document.getElementById("hero-sub").textContent =
    `${inp.location} · ${fmt.n(inp.monthly_consumption)} kWh/month · ৳${inp.tariff}/kWh · PSH ${inp.peak_sun_hours} h`;
  document.getElementById("hc-kw").innerHTML = `${p.actual_capacity_kw}<small> kW</small>`;
  document.getElementById("hc-kw-sub").textContent =
    `Required ${r.recommended_pv_kw} kW · ${p.panel_count} × ${p.panel_wattage_w} W panels`;
  document.getElementById("hc-roof").innerHTML = `${p.required_roof_area_m2}<small> m²</small>`;
  document.getElementById("hc-roof-sub").textContent =
    `${p.roof_utilization_pct}% of ${p.available_roof_area_m2} m² available`;
  document.getElementById("hc-pr").innerHTML = `${(r.performance_ratio * 100).toFixed(1)}<small>%</small>`;
  document.getElementById("hc-pr-sub").textContent =
    `Total system losses ${r.losses.total_loss_pct}%`;

  /* ---- headline generation ---- */
  document.getElementById("annual-kwh").innerHTML =
    `${fmt.n(r.annual_generation_kwh)}<small> kWh</small>`;

  /* ---- savings & payback ---- */
  if (fin) {
    document.getElementById("m-savings").textContent = fmt.bdt(fin.annual_savings_bdt);
    document.getElementById("m-payback").textContent = fin.simple_payback_years + " yrs";
    document.getElementById("m-npv").textContent = fmt.bdt(fin.npv_bdt);
    document.getElementById("m-irr").textContent = fin.irr_pct + "%";
    document.getElementById("m-lcoe").textContent = "৳" + fin.lcoe_bdt_per_kwh + "/kWh";
    document.getElementById("m-maint").textContent = fmt.bdt(fin.annual_maintenance_bdt);
    document.getElementById("m-capex").textContent = fmt.bdt(fin.initial_investment_bdt);
    document.getElementById("m-net").textContent = fmt.bdt(fin.net_annual_benefit_bdt);
    document.getElementById("m-dpayback").textContent =
      fin.discounted_payback_years ? fin.discounted_payback_years + " yrs" : "—";
  }

  /* ---- environment ---- */
  document.getElementById("m-co2").textContent = env.annual_co2_tonnes + " t/yr";
  document.getElementById("m-co2-life").textContent = env.lifetime_co2_tonnes + " t";

  /* ---- roof fit badge ---- */
  const badge = document.getElementById("roof-badge");
  if (p.roof_fits) {
    badge.className = "badge good";
    badge.textContent = `Fits on roof (${p.roof_utilization_pct}% used)`;
  } else {
    badge.className = "badge warn";
    badge.textContent = `Exceeds roof — max ${p.max_capacity_for_roof_kw} kW fits`;
  }

  /* ---- system table ---- */
  document.getElementById("system-table").innerHTML = `
    <table class="data">
      <tr><th>Component</th><th class="num">Specification</th></tr>
      <tr><td>Required PV size (energy balance)</td><td class="num">${r.recommended_pv_kw} kW</td></tr>
      <tr><td>Actual installed capacity</td><td class="num">${p.actual_capacity_kw} kW</td></tr>
      <tr><td>Panels</td><td class="num">${p.panel_count} × ${p.panel_wattage_w} W</td></tr>
      <tr><td>Inverter (recommended)</td><td class="num">${r.inverter.recommended_inverter_kw} kW</td></tr>
      <tr><td>Inverter (selected)</td><td class="num">${r.inverter.selected_inverter_kw} kW · DC/AC ${r.inverter.dc_ac_ratio}</td></tr>
      ${r.inverter.suggested_model ? `<tr><td>Suggested inverter model</td><td class="num">${r.inverter.suggested_model}</td></tr>` : ""}
      ${r.battery ? `<tr><td>Battery bank</td><td class="num">${r.battery.recommended_bank} (${r.battery.required_capacity_kwh} kWh req.)</td></tr>` : ""}
      <tr><td>Max capacity roof supports</td><td class="num">${p.max_capacity_for_roof_kw} kW</td></tr>
    </table>`;

  /* ---- loss breakdown bars ---- */
  const comp = r.losses.components;
  const maxLoss = Math.max(...Object.values(comp), 1);
  document.getElementById("loss-bars").innerHTML = Object.entries(comp)
    .map(([k, v]) => `
      <div class="loss-bar">
        <span>${k.replace(/_/g, " ")}</span>
        <div class="track"><div class="fill" style="width:${(v / maxLoss) * 100}%"></div></div>
        <span class="pct">${v}%</span>
      </div>`).join("");

  /* ---- recommendations ---- */
  document.getElementById("recommendations").innerHTML =
    r.recommendations.map((t) => `<li>${t}</li>`).join("");

  /* ---- cash-flow table (compact) ---- */
  if (fin) {
    const rows = fin.cash_flow.filter((c) => c.year <= 10 || c.year % 5 === 0);
    document.getElementById("cashflow-table").innerHTML = `
      <table class="data">
        <tr><th>Year</th><th class="num">Generation</th><th class="num">Tariff</th><th class="num">Savings</th><th class="num">Cumulative</th></tr>
        ${rows.map((c) => `<tr>
          <td>${c.year}</td>
          <td class="num">${fmt.n(c.generation_kwh)} kWh</td>
          <td class="num">৳${c.tariff_bdt}</td>
          <td class="num">${fmt.bdt(c.savings_bdt)}</td>
          <td class="num">${fmt.bdt(c.cumulative_bdt)}</td>
        </tr>`).join("")}
      </table>`;
  }

  /* ---- charts ---- */
  if (window.Chart) {
    renderMonthlyGeneration(document.getElementById("chart-gen"), r.monthly_generation);
    renderMonthlySavings(document.getElementById("chart-save"), r.monthly_generation, inp.tariff);
    if (fin) renderCashFlow(document.getElementById("chart-cash"), fin.cash_flow, fin.initial_investment_bdt);
    renderCo2(document.getElementById("chart-co2"), r.monthly_generation, env.emission_factor_kg_per_kwh);
  }

  /* ---- PDF report ---- */
  document.getElementById("btn-report").addEventListener("click", async (e) => {
    const btn = e.currentTarget;
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Generating…';
    try {
      const out = await API.generateReport(r, `Rooftop Solar — ${inp.location}`);
      window.open(out.report_url, "_blank");
      showToast("Engineering report generated.");
    } catch (err) {
      showToast(err.message, true);
    } finally {
      btn.disabled = false;
      btn.textContent = "Generate Engineering Report (PDF)";
    }
  });
});
