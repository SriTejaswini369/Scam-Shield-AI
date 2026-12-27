const API_URL = "https://scam-shield-ai-zdqz.onrender.com/api";

const token = localStorage.getItem("token");

const historyContainer = document.getElementById("historyContainer");

const message = document.getElementById("message");


// ==========================================
// CHECK LOGIN
// ==========================================

if (!token) {

    window.location.href = "login.html";

}


// ==========================================
// LOAD HISTORY
// ==========================================

async function loadHistory() {

    historyContainer.innerHTML = `
        <div class="loading">
            Loading your analysis history...
        </div>
    `;

    message.innerHTML = "";

    try {

        const response = await fetch(`${API_URL}/history`, {

            method: "GET",

            headers: {
                "Authorization": `Bearer ${token}`
            }

        });

        const data = await response.json();

        if (response.status === 401) {

            localStorage.removeItem("token");

            localStorage.removeItem("user");

            window.location.href = "login.html";

            return;

        }

        if (!response.ok) {

            throw new Error(
                data.message || "Unable to load history"
            );

        }

        displayHistory(data.history || []);

    } catch (error) {

        historyContainer.innerHTML = "";

        message.innerHTML = `
            <div class="error-message">
                ${escapeHTML(error.message)}
            </div>
        `;

    }

}


// ==========================================
// DISPLAY HISTORY
// ==========================================

function displayHistory(history) {

    // UPDATE STATISTICS

    const total = history.length;

    const high = history.filter(
        item => item.risk_level === "High Risk"
    ).length;

    const medium = history.filter(
        item => item.risk_level === "Needs Verification"
    ).length;

    const low = history.filter(
        item => item.risk_level === "Low Risk"
    ).length;


    document.getElementById("totalAnalyses").textContent = total;

    document.getElementById("highRisk").textContent = high;

    document.getElementById("mediumRisk").textContent = medium;

    document.getElementById("lowRisk").textContent = low;

    document.getElementById("reportCount").textContent =
        `${total} Reports`;


    // EMPTY HISTORY

    if (total === 0) {

        historyContainer.innerHTML = `

            <div class="empty-state">

                <h3>No Analysis Reports Yet</h3>

                <p>
                    You haven't analyzed any job opportunities.
                    Start analyzing jobs to see your reports here.
                </p>

                <a href="analyze.html">
                    Analyze a Job
                </a>

            </div>

        `;

        return;

    }


    // DISPLAY REPORTS

    historyContainer.innerHTML = "";

    history.forEach(report => {

        let riskClass = "risk-low";

        if (report.risk_level === "High Risk") {

            riskClass = "risk-high";

        } else if (
            report.risk_level === "Needs Verification"
        ) {

            riskClass = "risk-medium";

        }

        const date = report.created_at
            ? new Date(report.created_at).toLocaleString()
            : "Date unavailable";


        const card = document.createElement("div");

        card.className = "history-card";


        const reportInfo = document.createElement("div");

        reportInfo.className = "report-info";

        const title = document.createElement("h3");

        title.textContent = report.job_title || "Untitled Job";

        const company = document.createElement("p");

        company.textContent =
            `Company: ${report.company_name || "Not provided"}`;

        const location = document.createElement("p");

        location.textContent =
            `Location: ${report.location || "Not provided"}`;

        const dateElement = document.createElement("p");

        dateElement.textContent = `Date: ${date}`;


        reportInfo.appendChild(title);

        reportInfo.appendChild(company);

        reportInfo.appendChild(location);

        reportInfo.appendChild(dateElement);


        const result = document.createElement("div");

        result.className = "report-result";


        const badge = document.createElement("span");

        badge.className = `risk-badge ${riskClass}`;

        badge.textContent = report.risk_level || "Unknown Risk";


        const score = document.createElement("p");

        score.className = "score";

        score.textContent =
            `Risk Score: ${report.risk_score ?? 0}/100`;


        const deleteButton = document.createElement("button");

        deleteButton.className = "delete-button";

        deleteButton.textContent = "Delete Report";

        deleteButton.addEventListener("click", function () {

            deleteReport(report.id);

        });


        result.appendChild(badge);

        result.appendChild(score);

        result.appendChild(deleteButton);


        card.appendChild(reportInfo);

        card.appendChild(result);


        historyContainer.appendChild(card);

    });

}


// ==========================================
// DELETE REPORT
// ==========================================

async function deleteReport(reportId) {

    const confirmation = confirm(
        "Are you sure you want to delete this analysis report?"
    );

    if (!confirmation) {

        return;

    }

    try {

        const response = await fetch(
            `${API_URL}/history/${encodeURIComponent(reportId)}`,
            {

                method: "DELETE",

                headers: {
                    "Authorization": `Bearer ${token}`
                }

            }
        );

        const data = await response.json();

        if (response.status === 401) {

            localStorage.removeItem("token");

            localStorage.removeItem("user");

            window.location.href = "login.html";

            return;

        }

        if (!response.ok) {

            throw new Error(
                data.message || "Unable to delete report"
            );

        }

        message.innerHTML = `

            <div class="success-message">
                Analysis report deleted successfully!
            </div>

        `;

        loadHistory();

    } catch (error) {

        message.innerHTML = `

            <div class="error-message">
                ${escapeHTML(error.message)}
            </div>

        `;

    }

}


// ==========================================
// HTML ESCAPING
// ==========================================

function escapeHTML(value) {

    return String(value).replace(
        /[&<>"']/g,
        character => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        })[character]
    );

}


// ==========================================
// REFRESH BUTTON
// ==========================================

document.getElementById("refreshButton").addEventListener(
    "click",
    loadHistory
);


// ==========================================
// LOGOUT
// ==========================================

document.getElementById("logoutButton").addEventListener(
    "click",
    function () {

        localStorage.removeItem("token");

        localStorage.removeItem("user");

        window.location.href = "login.html";

    }
);


// ==========================================
// INITIAL LOAD
// ==========================================

if (token) {

    loadHistory();

}