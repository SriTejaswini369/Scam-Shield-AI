const API_URL = "https://scam-shield-ai-zdqz.onrender.com/api";

const token = localStorage.getItem("token");

const verifyForm = document.getElementById("verifyForm");

const resultSection = document.getElementById("resultSection");

const resultContent = document.getElementById("resultContent");

const verifyButton = document.getElementById("verifyButton");


// ==========================================
// CHECK LOGIN
// ==========================================

if (!token) {
    window.location.href = "login.html";
}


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
// COMPANY VERIFICATION
// ==========================================

verifyForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const companyName = document.getElementById("companyName").value.trim();

    const website = document.getElementById("website").value.trim();

    const email = document.getElementById("email").value.trim();

    const jobOffer = document.getElementById("jobOffer").value.trim();

    if (!companyName) {
        alert("Please enter the company name.");
        return;
    }

    verifyButton.disabled = true;
    verifyButton.textContent = "Checking...";

    resultSection.hidden = false;

    resultContent.textContent = "Analyzing company information...";

    try {

        const response = await fetch(`${API_URL}/verify-company`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },

            body: JSON.stringify({

                company_name: companyName,
                website: website,
                email: email,
                job_offer: jobOffer

            })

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
                data.message || "Company verification failed."
            );

        }

        displayResult(data);

    } catch (error) {

        resultContent.textContent = error.message;

    } finally {

        verifyButton.disabled = false;
        verifyButton.textContent = "Verify Company";

    }

});


// ==========================================
// DISPLAY RESULT
// ==========================================

function displayResult(data) {

    resultContent.innerHTML = "";

    const box = document.createElement("div");

    box.className = "result-box";

    const heading = document.createElement("h3");

    heading.textContent = data.company_name || "Company Verification";

    const status = document.createElement("span");

    const risk = String(data.risk_level || "").toLowerCase();

    status.className = "result-status";

    if (risk.includes("high")) {

        status.classList.add("status-high");

    } else if (risk.includes("verification") || risk.includes("medium")) {

        status.classList.add("status-medium");

    } else {

        status.classList.add("status-low");

    }

    status.textContent = data.risk_level || "Unknown";

    const score = document.createElement("p");

    score.textContent = `Risk Score: ${data.risk_score ?? "Not available"}/100`;

    const prediction = document.createElement("p");

    prediction.textContent = `AI Prediction: ${data.prediction || "Not available"}`;

    const summary = document.createElement("p");

    summary.textContent = data.message || "Verification analysis completed.";

    box.appendChild(heading);

    box.appendChild(status);

    box.appendChild(score);

    box.appendChild(prediction);

    box.appendChild(summary);


    // WARNINGS

    const warningHeading = document.createElement("h3");

    warningHeading.textContent = "Warning Signs";

    box.appendChild(warningHeading);

    const warningList = document.createElement("ul");

    warningList.className = "warning-list";

    const warnings = data.warning_reasons || [];

    if (warnings.length > 0) {

        warnings.forEach(warning => {

            const item = document.createElement("li");

            item.textContent = warning;

            warningList.appendChild(item);

        });

    } else {

        const item = document.createElement("li");

        item.textContent = "No specific warning signs were detected.";

        warningList.appendChild(item);

    }

    box.appendChild(warningList);


    // DISCLAIMER

    const disclaimer = document.createElement("div");

    disclaimer.className = "disclaimer";

    disclaimer.textContent =
        "Important: This is an automated risk assessment, not official company verification. A low-risk result does not guarantee that a company or job offer is genuine. Independently check official company records and contact details.";

    box.appendChild(disclaimer);

    resultContent.appendChild(box);

}