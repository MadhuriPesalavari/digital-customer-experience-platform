const API = "/api";

async function loadOverview() {
    try {
        const res = await fetch(`${API}/analytics/overview`);

        if (!res.ok) {
            throw new Error(`HTTP ${res.status}`);
        }

        const data = await res.json();

        document.getElementById("customers").textContent =
            data.customers ?? 0;

        document.getElementById("interactions").textContent =
            data.interactions ?? 0;

        document.getElementById("revenue").textContent =
            "₹" + Number(data.revenue || 0).toLocaleString("en-IN");

        document.getElementById("sentiment").textContent =
            Number(data.positive_sentiment_rate || 0).toFixed(2) + "%";

    } catch (error) {
        console.error("Failed to load overview:", error);
    }
}


async function loadCustomers() {
    try {
        const searchInput = document.getElementById("search");
        const search = searchInput ? searchInput.value : "";

        const res = await fetch(
            `${API}/customers?search=${encodeURIComponent(search)}`
        );

        if (!res.ok) {
            throw new Error(`HTTP ${res.status}`);
        }

        const customers = await res.json();

        const table = `
            <table>
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Email</th>
                        <th>City</th>
                        <th>Segment</th>
                        <th>Channel</th>
                    </tr>
                </thead>

                <tbody>
                    ${
                        customers.length
                            ? customers.map(c => `
                                <tr>
                                    <td>${escapeHtml(c.name)}</td>
                                    <td>${escapeHtml(c.email)}</td>
                                    <td>${escapeHtml(c.city || "")}</td>
                                    <td>${escapeHtml(c.segment || "")}</td>
                                    <td>${escapeHtml(c.preferred_channel || "")}</td>
                                </tr>
                            `).join("")
                            : `
                                <tr>
                                    <td colspan="5">No customers found</td>
                                </tr>
                            `
                    }
                </tbody>
            </table>
        `;

        document.getElementById("customersTable").innerHTML = table;

        const select = document.getElementById("customerSelect");

        select.innerHTML = customers.map(c =>
            `<option value="${c.id}">
                ${escapeHtml(c.name)}
            </option>`
        ).join("");

    } catch (error) {
        console.error("Failed to load customers:", error);
    }
}


async function addCustomer(event) {
    event.preventDefault();

    const payload = {
        name: document.getElementById("name").value,
        email: document.getElementById("email").value,
        age: Number(document.getElementById("age").value) || null,
        city: document.getElementById("city").value,
        preferred_channel: document.getElementById("channel").value
    };

    try {
        const res = await fetch(`${API}/customers`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (!res.ok) {
            alert(data.error || "Unable to create customer");
            return;
        }

        document.getElementById("customerForm").reset();

        await loadOverview();
        await loadCustomers();

        alert("Customer added successfully!");

    } catch (error) {
        console.error("Failed to add customer:", error);
        alert("Unable to connect to the server.");
    }
}


async function getRecommendations() {
    const select = document.getElementById("customerSelect");
    const id = select.value;

    if (!id) {
        alert("Please select a customer.");
        return;
    }

    try {
        const res = await fetch(
            `${API}/customers/${id}/recommendations`
        );

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.error || "Unable to generate recommendations");
        }

        const recommendations = data.recommendations || [];

        document.getElementById("recommendations").innerHTML =
            recommendations.length
                ? recommendations.map(r => `
                    <div class="rec">
                        <strong>${escapeHtml(r.title)}</strong>
                        <p>
                            <b>Why:</b>
                            ${escapeHtml(r.reason)}
                        </p>
                        <p>
                            <b>Action:</b>
                            ${escapeHtml(r.action)}
                        </p>
                    </div>
                `).join("")
                : "<p>No recommendations available.</p>";

    } catch (error) {
        console.error("Recommendation error:", error);

        document.getElementById("recommendations").innerHTML =
            `<p>${escapeHtml(error.message)}</p>`;
    }
}


function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}


const customerForm = document.getElementById("customerForm");

if (customerForm) {
    customerForm.addEventListener("submit", addCustomer);
}


document.addEventListener("DOMContentLoaded", () => {
    loadOverview();
    loadCustomers();
});