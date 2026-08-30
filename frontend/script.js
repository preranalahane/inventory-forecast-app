const API_BASE = "http://127.0.0.1:5000";

const categorySelect = document.getElementById("category-select");
const locationSelect = document.getElementById("location-select");
const forecastBtn = document.getElementById("forecast-btn");
const ticketArea = document.getElementById("ticket-area");

async function loadOptions(endpoint, selectEl, dataKey) {
  try {
    const res = await fetch(`${API_BASE}/${endpoint}`);
    const data = await res.json();

    selectEl.innerHTML = "";
    data[dataKey].forEach(item => {
      const option = document.createElement("option");
      option.value = item;
      option.textContent = item;
      selectEl.appendChild(option);
    });
  } catch (err) {
    selectEl.innerHTML = `<option value="">Could not load</option>`;
  }
}

function showResult(data) {
  ticketArea.innerHTML = `
    <div class="tear-divider"></div>
    <div class="result">
      <div class="result-row"><span>Category</span><span>${data.category}</span></div>
      <div class="result-row"><span>Location</span><span>${data.location}</span></div>
      <div class="result-row"><span>Based on week</span><span>${data.based_on_week}</span></div>
      <div class="result-row"><span>Forecast week</span><span>${data.forecast_week}</span></div>
      <div class="result-headline">
        <span class="label">Predicted demand</span>
        <span><span class="value">${data.predicted_quantity}</span><span class="unit">units</span></span>
      </div>
    </div>
  `;
}

function showError(message) {
  ticketArea.innerHTML = `
    <div class="tear-divider"></div>
    <div class="error">${message}</div>
  `;
}

async function getForecast() {
  const category = categorySelect.value;
  const location = locationSelect.value;

  if (!category || !location) {
    showError("Select both a category and a location first.");
    return;
  }

  forecastBtn.disabled = true;
  forecastBtn.textContent = "Running...";

  try {
    const res = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ category, location })
    });

    const data = await res.json();

    if (!res.ok) {
      showError(data.error || "Something went wrong.");
    } else {
      showResult(data);
    }
  } catch (err) {
    showError("Could not reach the forecast server. Is it running?");
  } finally {
    forecastBtn.disabled = false;
    forecastBtn.textContent = "Run Forecast";
  }
}

forecastBtn.addEventListener("click", getForecast);
loadOptions("categories", categorySelect, "categories");
loadOptions("locations", locationSelect, "locations");