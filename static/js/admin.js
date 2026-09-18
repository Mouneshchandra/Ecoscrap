// Small helper: every admin API call goes through here so errors are handled
// the same way everywhere (e.g. redirect to login if the session expired).
async function apiFetch(url, options = {}) {
    const res = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });
    if (res.status === 401 || res.status === 403) {
        window.location.href = "/admin/login";
        return null;
    }
    return res;
}

// ---------------------------------------------------------------------------
// Pickup requests page
// ---------------------------------------------------------------------------
async function loadRequests(status = "") {
    const body = document.getElementById("requestsBody");
    if (!body) return;

    const [reqRes, vehRes] = await Promise.all([
        apiFetch(`/api/admin/bookings${status ? "?status=" + status : ""}`),
        apiFetch("/api/admin/vehicles"),
    ]);
    if (!reqRes || !vehRes) return;

    const bookings = await reqRes.json();
    const vehicles = await vehRes.json();

    if (bookings.length === 0) {
        body.innerHTML = `<tr><td colspan="9">No requests found.</td></tr>`;
        return;
    }

    body.innerHTML = bookings.map((b) => `
        <tr data-id="${b.id}">
            <td>${b.id}</td>
            <td>${b.name}<br><small>${b.phone}</small></td>
            <td>${b.waste_type}</td>
            <td>${b.preferred_date}<br><small>${b.preferred_time_slot}</small></td>
            <td>
                <select class="vehicle-select">
                    <option value="">Unassigned</option>
                    ${vehicles.map(v => `<option value="${v.id}" ${b.vehicle && b.vehicle.id === v.id ? "selected" : ""}>${v.name}</option>`).join("")}
                </select>
            </td>
            <td><input type="number" step="0.1" class="qty-input" value="${b.quantity_kg ?? ""}" style="width:70px"></td>
            <td>${b.amount_due ? "₹" + b.amount_due.toFixed(2) : "-"}</td>
            <td>
                <select class="status-select">
                    ${["pending", "assigned", "collected", "paid", "cancelled"].map(s =>
                        `<option value="${s}" ${b.status === s ? "selected" : ""}>${s}</option>`).join("")}
                </select>
            </td>
            <td><button class="save-request-btn">Save</button></td>
        </tr>
    `).join("");

    body.querySelectorAll(".save-request-btn").forEach((btn) => {
        btn.addEventListener("click", async (e) => {
            const row = e.target.closest("tr");
            const id = row.dataset.id;
            const vehicleId = row.querySelector(".vehicle-select").value;
            const qty = row.querySelector(".qty-input").value;
            const status = row.querySelector(".status-select").value;

            const res = await apiFetch(`/api/admin/bookings/${id}`, {
                method: "PATCH",
                body: JSON.stringify({
                    vehicle_id: vehicleId || null,
                    quantity_kg: qty || null,
                    status,
                }),
            });
            if (res && res.ok) {
                loadRequests(document.getElementById("statusFilter").value);
            }
        });
    });
}

const statusFilter = document.getElementById("statusFilter");
if (statusFilter) {
    statusFilter.addEventListener("change", (e) => loadRequests(e.target.value));
    loadRequests();
}

// ---------------------------------------------------------------------------
// Vehicles page
// ---------------------------------------------------------------------------
async function loadVehicles() {
    const body = document.getElementById("vehiclesBody");
    if (!body) return;

    const res = await apiFetch("/api/admin/vehicles");
    if (!res) return;
    const vehicles = await res.json();

    if (vehicles.length === 0) {
        body.innerHTML = `<tr><td colspan="6">No vehicles yet. Add one above.</td></tr>`;
        return;
    }

    body.innerHTML = vehicles.map((v) => `
        <tr data-id="${v.id}">
            <td>${v.name}</td>
            <td>${v.plate_number}</td>
            <td>${v.driver_name || "-"}</td>
            <td>${v.driver_phone || "-"}</td>
            <td>
                <select class="vehicle-status">
                    ${["available", "on_route", "maintenance"].map(s =>
                        `<option value="${s}" ${v.status === s ? "selected" : ""}>${s}</option>`).join("")}
                </select>
            </td>
            <td>
                <button class="save-vehicle-btn">Save</button>
                <button class="delete-vehicle-btn">Delete</button>
            </td>
        </tr>
    `).join("");

    body.querySelectorAll(".save-vehicle-btn").forEach((btn) => {
        btn.addEventListener("click", async (e) => {
            const row = e.target.closest("tr");
            const id = row.dataset.id;
            const status = row.querySelector(".vehicle-status").value;
            const res = await apiFetch(`/api/admin/vehicles/${id}`, {
                method: "PATCH",
                body: JSON.stringify({ status }),
            });
            if (res && res.ok) loadVehicles();
        });
    });

    body.querySelectorAll(".delete-vehicle-btn").forEach((btn) => {
        btn.addEventListener("click", async (e) => {
            const row = e.target.closest("tr");
            const id = row.dataset.id;
            if (!confirm("Delete this vehicle?")) return;
            const res = await apiFetch(`/api/admin/vehicles/${id}`, { method: "DELETE" });
            if (res && res.ok) loadVehicles();
        });
    });
}

const vehicleForm = document.getElementById("vehicleForm");
if (vehicleForm) {
    vehicleForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const res = await apiFetch("/api/admin/vehicles", {
            method: "POST",
            body: JSON.stringify({
                name: document.getElementById("v_name").value,
                plate_number: document.getElementById("v_plate").value,
                driver_name: document.getElementById("v_driver").value,
                driver_phone: document.getElementById("v_phone").value,
            }),
        });
        if (res && res.ok) {
            vehicleForm.reset();
            loadVehicles();
        }
    });
    loadVehicles();
}

// ---------------------------------------------------------------------------
// Rates page
// ---------------------------------------------------------------------------
document.querySelectorAll(".save-rate-btn").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
        const category = e.target.dataset.category;
        const label = document.querySelector(`.rate-label[data-category="${category}"]`).value;
        const rateValue = document.querySelector(`.rate-value[data-category="${category}"]`).value;
        const res = await apiFetch("/api/admin/rates", {
            method: "POST",
            body: JSON.stringify({ category, label, rate_per_kg: rateValue }),
        });
        if (res && res.ok) alert("Rate updated");
    });
});

const newRateForm = document.getElementById("newRateForm");
if (newRateForm) {
    newRateForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const res = await apiFetch("/api/admin/rates", {
            method: "POST",
            body: JSON.stringify({
                category: document.getElementById("r_category").value,
                label: document.getElementById("r_label").value,
                rate_per_kg: document.getElementById("r_rate").value,
                image_url: document.getElementById("r_image").value,
            }),
        });
        if (res && res.ok) window.location.reload();
    });
}
