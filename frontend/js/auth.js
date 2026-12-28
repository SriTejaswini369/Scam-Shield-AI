const API_URL = "https://scam-shield-ai-zdqz.onrender.com/api/auth";

// Display messages
function showMessage(message, color) {
    const messageElement = document.getElementById("message");

    if (messageElement) {
        messageElement.textContent = message;
        messageElement.style.color = color;
    }
}


// REGISTRATION
const registerForm = document.getElementById("registerForm");

if (registerForm) {

    registerForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const name = document.getElementById("name").value.trim();
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;
        const confirmPassword = document.getElementById("confirmPassword").value;

        if (password !== confirmPassword) {
            showMessage("Passwords do not match!", "red");
            return;
        }

        if (password.length < 8) {
            showMessage("Password must contain at least 8 characters.", "red");
            return;
        }

        const button = registerForm.querySelector("button");

        button.disabled = true;
        button.textContent = "Creating Account...";

        try {

            const response = await fetch(`${API_URL}/register`, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    name: name,
                    email: email,
                    password: password,
                    confirmPassword: confirmPassword
                })

            });

            const data = await response.json();

            if (response.ok) {

                showMessage(
                    "Registration successful! Redirecting to login...",
                    "green"
                );

                registerForm.reset();

                setTimeout(() => {
                    window.location.href = "login.html";
                }, 1500);

            } else {

                showMessage(data.message || "Registration failed.", "red");

            }

        } catch (error) {

            console.error("Registration error:", error);

            showMessage(
                "Cannot connect to server. Please try again.",
                "red"
            );

        } finally {

            button.disabled = false;
            button.textContent = "Create Account";

        }

    });

}


// LOGIN
const loginForm = document.getElementById("loginForm");

if (loginForm) {

    loginForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        const button = loginForm.querySelector("button");

        button.disabled = true;
        button.textContent = "Logging in...";

        try {

            const response = await fetch(`${API_URL}/login`, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    email: email,
                    password: password
                })

            });

            const data = await response.json();

            if (response.ok) {

                localStorage.setItem("token", data.token);

                localStorage.setItem(
                    "user",
                    JSON.stringify(data.user)
                );

                showMessage("Login successful!", "green");

                setTimeout(() => {
                    window.location.href = "dashboard.html";
                }, 1000);

            } else {

                showMessage(data.message || "Invalid login details.", "red");

            }

        } catch (error) {

            console.error("Login error:", error);

            showMessage(
                "Cannot connect to server. Please try again.",
                "red"
            );

        } finally {

            button.disabled = false;
            button.textContent = "Login";

        }

    });

}