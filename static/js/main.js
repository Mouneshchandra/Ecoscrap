document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("bookingForm");
    const result = document.getElementById("bookingResult");

    const navToggle = document.querySelector(".nav-toggle");
    const header = document.querySelector(".site-header");
    if (navToggle && header) {
        navToggle.addEventListener("click", () => {
            const isOpen = header.classList.toggle("menu-open");
            navToggle.setAttribute("aria-expanded", String(isOpen));
        });
    }

    // Don't let the user pick a date in the past.
    const dateInput = document.getElementById("preferred_date");
    if (dateInput) {
        dateInput.min = new Date().toISOString().split("T")[0];
    }

    if (!form) return;

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        result.textContent = "Submitting...";

        const payload = {
            name: document.getElementById("name").value,
            email: document.getElementById("email").value,
            phone: document.getElementById("phone").value,
            address: document.getElementById("address").value,
            waste_type: document.getElementById("waste_type").value,
            preferred_date: document.getElementById("preferred_date").value,
            preferred_time_slot: document.getElementById("preferred_time_slot").value,
            notes: document.getElementById("notes").value,
        };

        try {
            const res = await fetch("/api/bookings", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });
            const data = await res.json();

            if (!res.ok) {
                result.textContent = data.error || "Something went wrong. Please try again.";
                result.style.color = "#8a1f1f";
                return;
            }

            result.innerHTML = `Booking confirmed! Your reference is #${data.booking.id}. ` +
                `<a href="/track/${data.booking.id}">Track your pickup</a>.`;
            result.style.color = "#1f6b3d";
            form.reset();
        } catch (err) {
            result.textContent = "Network error. Please check your connection and try again.";
            result.style.color = "#8a1f1f";
        }
    });
});
