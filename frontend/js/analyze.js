// ==========================================
// API CONFIGURATION
// ==========================================

const API_URL = "https://scam-shield-ai-zdqz.onrender.com/api";

const token = localStorage.getItem("token");

const analyzeForm = document.getElementById("analyzeForm");

if (!token) {
    window.location.href = "login.html";
}


// ==========================================
// ELEMENTS
// ==========================================

const jobFile = document.getElementById("jobFile");
const fileName = document.getElementById("fileName");
const uploadButton = document.getElementById("uploadButton");
const uploadMessage = document.getElementById("uploadMessage");

const extractedSection = document.getElementById("extractedSection");
const extractedText = document.getElementById("extractedText");
const useExtractedText = document.getElementById("useExtractedText");


// ==========================================
// FILE SELECTION
// ==========================================

jobFile.addEventListener("change", function () {

    const file = jobFile.files[0];

    extractedSection.style.display = "none";
    uploadMessage.textContent = "";

    if (!file) {
        fileName.textContent = "";
        return;
    }

    const allowedExtensions = [".pdf", ".docx", ".txt"];

    const extension = file.name.substring(
        file.name.lastIndexOf(".")
    ).toLowerCase();

    if (!allowedExtensions.includes(extension)) {

        fileName.textContent = "";

        uploadMessage.textContent =
            "Please select a PDF, DOCX or TXT file.";

        uploadMessage.style.color = "red";

        jobFile.value = "";

        return;
    }

    if (file.size > 10 * 1024 * 1024) {

        uploadMessage.textContent =
            "File size must be less than 10 MB.";

        uploadMessage.style.color = "red";

        jobFile.value = "";

        fileName.textContent = "";

        return;
    }

    fileName.textContent = "Selected file: " + file.name;
    fileName.style.color = "green";

});


// ==========================================
// UPLOAD AND EXTRACT TEXT
// ==========================================

uploadButton.addEventListener("click", async function () {

    const file = jobFile.files[0];

    if (!file) {

        uploadMessage.textContent =
            "Please select a file first.";

        uploadMessage.style.color = "red";

        return;
    }

    const formData = new FormData();

    formData.append("file", file);

    uploadButton.disabled = true;
    uploadButton.textContent = "Uploading...";

    uploadMessage.textContent =
        "Uploading file and extracting text...";

    uploadMessage.style.color = "#1769aa";

    extractedSection.style.display = "none";

    try {

        const response = await fetch(`${API_URL}/upload`, {

            method: "POST",

            headers: {
                "Authorization": `Bearer ${token}`
            },

            body: formData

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
                data.message || "File upload failed."
            );

        }

        extractedText.value = data.extracted_text;

        extractedSection.style.display = "block";

        uploadMessage.textContent =
            "File uploaded and text extracted successfully!";

        uploadMessage.style.color = "green";

    } catch (error) {

        console.error("Upload error:", error);

        uploadMessage.textContent = error.message;
        uploadMessage.style.color = "red";

    } finally {

        uploadButton.disabled = false;
        uploadButton.textContent = "Upload and Extract Text";

    }

});


// ==========================================
// USE EXTRACTED TEXT
// ==========================================

useExtractedText.addEventListener("click", function () {

    const text = extractedText.value.trim();

    if (!text) {

        uploadMessage.textContent =
            "No extracted text available.";

        uploadMessage.style.color = "red";

        return;
    }

    document.getElementById("jobDescription").value = text;

    uploadMessage.textContent =
        "Extracted text added to the job description.";

    uploadMessage.style.color = "green";

    document.getElementById("jobDescription").scrollIntoView({
        behavior: "smooth",
        block: "center"
    });

});


// ==========================================
// RESULT HELPER FUNCTIONS
// ==========================================

function createElement(tag, className, text) {

    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (text !== undefined) {
        element.textContent = text;
    }

    return element;
}


function getRiskClass(riskLevel) {

    const risk = String(riskLevel || "").toLowerCase();

    if (risk.includes("high")) {
        return "risk-high";
    }

    if (risk.includes("medium") || risk.includes("suspicious")) {
        return "risk-medium";
    }

    return "risk-low";
}


function getScoreColor(score) {

    if (score >= 70) {
        return "#ef4444";
    }

    if (score >= 40) {
        return "#f59e0b";
    }

    return "#22c55e";
}


// ==========================================
// DISPLAY ANALYSIS RESULT
// ==========================================

function displayResult(data) {

    const resultSection = document.getElementById("resultSection");
    const resultContent = document.getElementById("resultContent");

    resultContent.replaceChildren();

    const score = Math.max(
        0,
        Math.min(100, Number(data.risk_score) || 0)
    );

    const riskClass = getRiskClass(data.risk_level);

    const scoreColor = getScoreColor(score);


    // ==================================
    // TOP RESULT CARD
    // ==================================

    const hero = createElement("div", "result-hero");

    const info = createElement("div", "result-info");

    const icon = createElement(
        "div",
        "result-icon",
        "🛡️"
    );

    const badge = createElement(
        "span",
        `risk-badge ${riskClass}`,
        data.risk_level || "Unknown Risk"
    );

    const prediction = createElement(
        "h3",
        "",
        "Prediction: " + (data.prediction || "Unknown")
    );

    const explanation = createElement(
        "p",
        "",
        data.message || "Analysis completed."
    );

    info.append(
        icon,
        badge,
        prediction,
        explanation
    );


    // ==================================
    // CIRCULAR SCORE
    // ==================================

    const circle = createElement("div", "score-circle");

    circle.style.setProperty("--score", score);
    circle.style.setProperty("--score-color", scoreColor);

    const scoreContent = createElement("div", "score-content");

    const scoreNumber = createElement(
        "h2",
        "",
        score + "/100"
    );

    const scoreLabel = createElement(
        "span",
        "",
        "RISK SCORE"
    );

    scoreContent.append(scoreNumber, scoreLabel);
    circle.appendChild(scoreContent);

    hero.append(info, circle);

    resultContent.appendChild(hero);


    // ==================================
    // WARNING SIGNS
    // ==================================

    const warningCard = createElement("div", "result-card");

    const warningHeading = createElement(
        "h3",
        "card-heading",
        "⚠️ Warning Signs"
    );

    warningCard.appendChild(warningHeading);

    const warningList = createElement("ul", "warning-list");

    if (data.warning_reasons && data.warning_reasons.length > 0) {

        data.warning_reasons.forEach(reason => {

            const item = createElement("li", "", reason);

            warningList.appendChild(item);

        });

    } else {

        warningList.appendChild(
            createElement(
                "li",
                "",
                "No specific warning signs were detected."
            )
        );

    }

    warningCard.appendChild(warningList);

    resultContent.appendChild(warningCard);


    // ==================================
    // SAFETY ADVICE
    // ==================================

    const adviceCard = createElement("div", "result-card");

    const adviceHeading = createElement(
        "h3",
        "card-heading",
        "🛡️ Safety Recommendations"
    );

    adviceCard.appendChild(adviceHeading);

    const adviceList = createElement("ul", "advice-list");

    if (data.safety_advice && data.safety_advice.length > 0) {

        data.safety_advice.forEach(advice => {

            const item = createElement("li", "", advice);

            adviceList.appendChild(item);

        });

    } else {

        adviceList.appendChild(
            createElement(
                "li",
                "",
                "Always verify the employer before proceeding."
            )
        );

    }

    adviceCard.appendChild(adviceList);

    resultContent.appendChild(adviceCard);


    // ==================================
    // AI MODEL PROBABILITIES
    // ==================================

    if (data.model_probabilities) {

        const probabilityCard = createElement(
            "div",
            "result-card"
        );

        const probabilityHeading = createElement(
            "h3",
            "card-heading",
            "📊 AI Model Scores"
        );

        probabilityCard.appendChild(probabilityHeading);

        Object.entries(data.model_probabilities).forEach(
            ([label, probability]) => {

                let percentage = Number(probability);

                if (!Number.isFinite(percentage)) {
                    percentage = 0;
                }

                if (percentage <= 1) {
                    percentage *= 100;
                }

                percentage = Math.max(
                    0,
                    Math.min(100, percentage)
                );

                const item = createElement(
                    "div",
                    "probability-item"
                );

                const top = createElement(
                    "div",
                    "probability-top"
                );

                const name = createElement(
                    "span",
                    "",
                    label
                );

                const value = createElement(
                    "span",
                    "",
                    percentage.toFixed(2) + "%"
                );

                top.append(name, value);

                const track = createElement(
                    "div",
                    "progress-track"
                );

                const barClass =
                    label.toLowerCase() === "fraudulent"
                        ? "fraud-bar"
                        : label.toLowerCase() === "legitimate"
                            ? "legitimate-bar"
                            : label.toLowerCase() === "suspicious"
                                ? "suspicious-bar"
                                : "other-bar";

                const fill = createElement(
                    "div",
                    `progress-fill ${barClass}`
                );

                fill.style.width = percentage + "%";

                track.appendChild(fill);

                item.append(top, track);

                probabilityCard.appendChild(item);

            }
        );

        resultContent.appendChild(probabilityCard);

    }


    // ==================================
    // DISCLAIMER
    // ==================================

    const disclaimer = createElement(
        "div",
        "result-disclaimer",
        "ℹ️ This AI result is an automated risk assessment, not a legal determination. Always independently verify the company and job offer before sharing personal information or making payments."
    );

    resultContent.appendChild(disclaimer);


    // ==================================
    // SHOW RESULT
    // ==================================

    resultSection.style.display = "block";

    resultSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

}


// ==========================================
// MANUAL AND UPLOADED JOB ANALYSIS
// ==========================================

analyzeForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const button = document.getElementById("analyzeButton");

    const message = document.getElementById("message");

    const resultSection = document.getElementById("resultSection");


    const jobData = {

        job_title: document.getElementById("jobTitle").value.trim(),

        company_name: document.getElementById("companyName").value.trim(),

        location: document.getElementById("jobLocation").value.trim(),

        salary: document.getElementById("salary").value.trim(),

        employment_type: document.getElementById("employmentType").value,

        job_url: document.getElementById("jobURL").value.trim(),

        job_description: document.getElementById("jobDescription").value.trim(),

        fee_requested: document.getElementById("feeRequested").value,

        payment_requested: document.getElementById("paymentRequested").value

    };


    button.disabled = true;

    button.textContent = "Analyzing...";

    message.textContent =
        "AI is analyzing the opportunity. Please wait...";

    message.style.color = "#1769aa";

    resultSection.style.display = "none";


    try {

        const response = await fetch(`${API_URL}/analyze`, {

            method: "POST",

            headers: {

                "Content-Type": "application/json",

                "Authorization": `Bearer ${token}`

            },

            body: JSON.stringify(jobData)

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
                data.message || "Analysis failed."
            );

        }


        message.textContent =
            "✓ Analysis completed successfully!";

        message.style.color = "green";


        displayResult(data);


    } catch (error) {

        console.error("Analysis error:", error);

        message.textContent = error.message;

        message.style.color = "red";


    } finally {

        button.disabled = false;

        button.textContent = "Analyze Opportunity";

    }

});