/* calculator.js — multi-step wizard: input, validation, submit */
document.addEventListener("DOMContentLoaded", () => {
  const steps = Array.from(document.querySelectorAll(".card"));
  const progressBars = document.querySelectorAll(".progress span");
  const stepName = document.getElementById("step-name");
  const stepCount = document.getElementById("step-count");
  const btnPrev = document.getElementById("btn-prev");
  const btnNext = document.getElementById("btn-next");
  let current = 0;

  const STEP_NAMES = ["Location", "Electricity", "Roof Details", "Solar Panel", "System Parameters", "Review & Calculate"];

  /* ---------- wizard navigation ---------- */
  function show(i) {
    current = i;
    steps.forEach((s, idx) => s.classList.toggle("active", idx === i));
    progressBars.forEach((b, idx) => b.classList.toggle("done", idx <= i));
    stepName.textContent = STEP_NAMES[i];
    stepCount.textContent = `Step ${i + 1} of ${steps.length}`;
    btnPrev.style.visibility = i === 0 ? "hidden" : "visible";
    btnNext.textContent = i === steps.length - 1 ? "Calculate Solar System" : "Continue";
    if (i === steps.length - 1) renderSummary();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  btnPrev.addEventListener("click", () => show(current - 1));
  btnNext.addEventListener("click", async () => {
    if (!validateStep(current)) return;
    if (current < steps.length - 1) return show(current + 1);
    await submit();
  });

  /* ---------- validation ---------- */
  function validateStep(i) {
    const card = steps[i];
    let ok = true;
    card.querySelectorAll("[required]").forEach((input) => {
      const err = input.closest(".field")?.querySelector(".field-error");
      let bad;
      if (input.type === "number") {
        const v = parseFloat(input.value);
        bad = input.value === "" || isNaN(v) || v < parseFloat(input.min || -Infinity) || v > parseFloat(input.max || Infinity);
      } else {
        bad = input.value === "" || input.value == null;
      }
      input.classList.toggle("invalid", bad);
      if (err) err.classList.toggle("show", bad);
      if (bad) ok = false;
    });
    if (!ok) showToast("Please fix the highlighted fields before continuing.", true);
    return ok;
  }

  /* ---------- location database ---------- */
  const locationSel = document.getElementById("location");
  const pshInput = document.getElementById("psh");
  const useDbChk = document.getElementById("use-db");
  let locations = [];

  API.getLocations().then((rows) => {
    locations = rows;
    rows.forEach((r) => {
      const opt = document.createElement("option");
      opt.value = r.district;
      opt.textContent = `${r.district} (${r.peak_sun_hours} PSH)`;
      locationSel.appendChild(opt);
    });
    locationSel.value = "Dhaka";
    applyLocation();
  }).catch(() => showToast("Could not load location database.", true));

  function applyLocation() {
    if (!useDbChk.checked) { pshInput.disabled = false; return; }
    const loc = locations.find((l) => l.district === locationSel.value);
    if (loc) pshInput.value = loc.peak_sun_hours;
    pshInput.disabled = true;
  }
  locationSel.addEventListener("change", applyLocation);
  useDbChk.addEventListener("change", applyLocation);

  /* ---------- tariff picker ---------- */
  const tariffSel = document.getElementById("tariff-preset");
  const tariffInput = document.getElementById("tariff");
  API.getTariffs().then((rows) => {
    rows.forEach((r) => {
      const opt = document.createElement("option");
      opt.value = r.rate_bdt;
      opt.textContent = `${r.category}${r.maximum_unit < 99999 ? ` (${r.minimum_unit}–${r.maximum_unit} units)` : ""} — ৳${r.rate_bdt}/kWh`;
      tariffSel.appendChild(opt);
    });
  }).catch(() => {});
  tariffSel.addEventListener("change", () => { if (tariffSel.value) tariffInput.value = tariffSel.value; });

  /* ---------- panel database ---------- */
  const panelSel = document.getElementById("panel-preset");
  const wattInput = document.getElementById("panel-wattage");
  const effInput = document.getElementById("panel-efficiency");
  const areaInput = document.getElementById("panel-area");
  API.getPanels().then((rows) => {
    rows.forEach((r) => {
      const opt = document.createElement("option");
      opt.value = JSON.stringify(r);
      opt.textContent = `${r.manufacturer} ${r.wattage}W (${r.efficiency}%)`;
    });
    rows.forEach((r) => {
      const opt = document.createElement("option");
      opt.value = JSON.stringify(r);
      opt.textContent = `${r.manufacturer} — ${r.model} (${r.wattage} W)`;
      panelSel.appendChild(opt);
    });
  }).catch(() => {});
  panelSel.addEventListener("change", () => {
    if (!panelSel.value) return;
    const p = JSON.parse(panelSel.value);
    wattInput.value = p.wattage;
    effInput.value = p.efficiency;
    areaInput.value = p.area_m2;
  });

  /* ---------- roof area preview ---------- */
  const lenInput = document.getElementById("roof-length");
  const widInput = document.getElementById("roof-width");
  const areaOut = document.getElementById("roof-area-out");
  const usableInput = document.getElementById("roof-usable");
  function updateRoof() {
    const L = parseFloat(lenInput.value) || 0;
    const W = parseFloat(widInput.value) || 0;
    const usablePct = parseFloat(usableInput.value) || 100;
    const area = L * W * usablePct / 100;
    areaOut.textContent = area.toFixed(1) + " m²";
    const diag = document.querySelector(".roof-diagram");
    if (diag && L && W) {
      diag.style.aspectRatio = `${L}/${W}`;
      diag.textContent = `${L} m × ${W} m × ${usablePct}% usable`;
    }
  }
  [lenInput, widInput, usableInput].forEach((el) => el.addEventListener("input", updateRoof));
  updateRoof();

  /* ---------- loss sliders -> live PR ---------- */
  const lossInputs = Array.from(document.querySelectorAll(".loss-item input"));
  const prOut = document.getElementById("pr-out");
  function updatePR() {
    let pr = 1;
    lossInputs.forEach((el) => { pr *= 1 - (parseFloat(el.value) || 0) / 100; });
    prOut.textContent = (pr * 100).toFixed(1) + "%";
  }
  lossInputs.forEach((el) => el.addEventListener("input", updatePR));
  updatePR();

  /* ---------- battery toggle ---------- */
  const battChk = document.getElementById("battery-enable");
  const battFields = document.getElementById("battery-fields");
  battChk.addEventListener("change", () => battFields.classList.toggle("open", battChk.checked));

  /* ---------- summary ---------- */
  function val(id) { return document.getElementById(id).value; }
  function renderSummary() {
    const items = [
      ["Location", val("location")],
      ["Peak sun hours", pshInput.value + " h/day"],
      ["Monthly consumption", val("consumption") + " kWh"],
      ["Tariff", "৳" + val("tariff") + "/kWh"],
      ["Roof", `${val("roof-length")} m × ${val("roof-width")} m (${areaOut.textContent} usable)`],
      ["Panel", `${val("panel-wattage")} W, ${val("panel-area")} m²`],
      ["Performance ratio", prOut.textContent],
      ["Battery backup", battChk.checked ? val("backup-hours") + " h" : "None"],
    ];
    document.getElementById("summary").innerHTML =
      items.map(([k, v]) => `<li><span>${k}</span><b>${v}</b></li>`).join("");
  }

  /* ---------- submit ---------- */
  async function submit() {
    btnNext.disabled = true;
    btnNext.innerHTML = '<span class="spinner"></span> Calculating…';
    try {
      const losses = {};
      lossInputs.forEach((el) => { losses[el.dataset.loss] = parseFloat(el.value) || 0; });
      const payload = {
        location: val("location"),
        monthly_consumption: parseFloat(val("consumption")),
        tariff: parseFloat(val("tariff")),
        roof_area: parseFloat(areaOut.textContent),
        panel_wattage: parseFloat(val("panel-wattage")),
        panel_area: parseFloat(val("panel-area")),
        peak_sun_hours: parseFloat(pshInput.value),
        losses,
      };
      if (battChk.checked) {
        payload.battery = {
          backup_hours: parseFloat(val("backup-hours")),
          voltage: parseFloat(val("battery-voltage")),
          dod: parseFloat(val("battery-dod")) / 100,
          efficiency: 0.95,
        };
      }
      const result = await API.sendCalculation(payload);
      Store.save(result);
      location.href = "/results";
    } catch (e) {
      showToast(e.message, true);
      btnNext.disabled = false;
      btnNext.textContent = "Calculate Solar System";
    }
  }

  show(0);
});
