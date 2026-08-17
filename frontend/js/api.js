/* api.js — communicates with the Flask backend */
const API = {
  base: "/api",

  async _request(path, options = {}) {
    const res = await fetch(this.base + path, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
    return data;
  },

  getLocations() { return this._request("/locations"); },
  getPanels() { return this._request("/panels"); },
  getInverters() { return this._request("/inverters"); },
  getTariffs() { return this._request("/tariffs"); },

  sendCalculation(payload) {
    return this._request("/calculate", { method: "POST", body: JSON.stringify(payload) });
  },

  calculateBattery(payload) {
    return this._request("/calculate/battery", { method: "POST", body: JSON.stringify(payload) });
  },

  generateReport(result, projectName) {
    return this._request("/report", {
      method: "POST",
      body: JSON.stringify({ result, project_name: projectName }),
    });
  },
};

/* Shared toast */
function showToast(message, isError = false) {
  let el = document.querySelector(".toast");
  if (!el) {
    el = document.createElement("div");
    el.className = "toast";
    document.body.appendChild(el);
  }
  el.textContent = message;
  el.classList.toggle("error", isError);
  el.classList.add("show");
  clearTimeout(el._t);
  el._t = setTimeout(() => el.classList.remove("show"), 3600);
}

/* Shared store for the last calculation */
const Store = {
  save(result) { sessionStorage.setItem("solar_result", JSON.stringify(result)); },
  load() {
    try { return JSON.parse(sessionStorage.getItem("solar_result")); }
    catch { return null; }
  },
  clear() { sessionStorage.removeItem("solar_result"); },
};

const fmt = {
  n: (v, dp = 0) => Number(v).toLocaleString("en-US", { maximumFractionDigits: dp, minimumFractionDigits: dp }),
  bdt: (v) => "৳" + fmt.n(Math.round(v)),
};
