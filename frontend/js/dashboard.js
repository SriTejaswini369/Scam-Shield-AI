const API_URL = "https://scam-shield-ai-zdqz.onrender.com/api";

const token = localStorage.getItem("token");

// ==========================================
// CHECK LOGIN
// ==========================================

if (!token) {
    window.location.href = "login.html";
}


// ==========================================
// LOAD USER PROFILE
// ==========================================

async function loadProfile() {

    try {

        const response = await fetch(`${API_URL}/auth/profile`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!response.ok) {
            throw new Error("Session expired");
        }

        const data = await response.json();

        document.getElementById("userName").textContent =
            data.user.name;

        document.getElementById("welcomeMessage").textContent =
            `Welcome, ${data.user.name}!`;

    } catch (error) {

        localStorage.removeItem("token");
        localStorage.removeItem("user");

        window.location.href = "login.html";
    }
}


// ==========================================
// LOAD DASHBOARD STATISTICS
// ==========================================

async function loadDashboardStats() {

    try {

        const response = await fetch(
            `${API_URL}/dashboard/stats`,
            {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        if (!response.ok) {
            throw new Error("Unable to load statistics");
        }

        const data = await response.json();

        document.getElementById("totalAnalyzed").textContent =
            data.total_analyzed;

        document.getElementById("lowRisk").textContent =
            data.low_risk;

        document.getElementById("mediumRisk").textContent =
            data.medium_risk;

        document.getElementById("highRisk").textContent =
            data.high_risk;

    } catch (error) {

        console.error("Dashboard statistics error:", error);

    }
}


// ==========================================
// LOGOUT
// ==========================================

function logout() {

    localStorage.removeItem("token");

    localStorage.removeItem("user");

    window.location.href = "login.html";
}


// ==========================================
// LOAD DASHBOARD
// ==========================================

loadProfile();

loadDashboardStats();