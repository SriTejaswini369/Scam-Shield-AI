const API_URL = "https://scam-shield-ai-zdqz.onrender.com/api";

const token = localStorage.getItem("token");

// CHECK LOGIN
if (!token) {
    window.location.href = "login.html";
}

// LOAD PROFILE
async function loadProfile() {

    try {

        const response = await fetch(`${API_URL}/auth/profile`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Session expired");
        }

        document.getElementById("name").value = data.user.name;
        document.getElementById("email").value = data.user.email;

    } catch (error) {

        alert(error.message);

        localStorage.removeItem("token");
        localStorage.removeItem("user");

        window.location.href = "login.html";
    }
}


// UPDATE PROFILE
document.getElementById("profileForm").addEventListener("submit", async function(event) {

    event.preventDefault();

    const name = document.getElementById("name").value.trim();
    const message = document.getElementById("profileMessage");
    const button = document.getElementById("profileButton");

    if (!name) {
        message.textContent = "Please enter your name.";
        return;
    }

    button.disabled = true;
    button.textContent = "Updating...";

    try {

        const response = await fetch(`${API_URL}/auth/update-profile`, {

            method: "PUT",

            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },

            body: JSON.stringify({
                name: name
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Profile update failed");
        }

        message.style.color = "green";
        message.textContent = data.message;

    } catch (error) {

        message.style.color = "red";
        message.textContent = error.message;

    } finally {

        button.disabled = false;
        button.textContent = "Update Profile";

    }

});


// CHANGE PASSWORD
document.getElementById("passwordForm").addEventListener("submit", async function(event) {

    event.preventDefault();

    const currentPassword = document.getElementById("currentPassword").value;
    const newPassword = document.getElementById("newPassword").value;
    const confirmPassword = document.getElementById("confirmPassword").value;

    const message = document.getElementById("passwordMessage");
    const button = document.getElementById("passwordButton");

    if (newPassword.length < 8) {

        message.style.color = "red";
        message.textContent = "Password must contain at least 8 characters.";

        return;
    }

    if (newPassword !== confirmPassword) {

        message.style.color = "red";
        message.textContent = "New passwords do not match.";

        return;
    }

    button.disabled = true;
    button.textContent = "Changing...";

    try {

        const response = await fetch(`${API_URL}/auth/change-password`, {

            method: "PUT",

            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },

            body: JSON.stringify({
                currentPassword: currentPassword,
                newPassword: newPassword,
                confirmPassword: confirmPassword
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Password change failed");
        }

        message.style.color = "green";
        message.textContent = data.message;

        document.getElementById("passwordForm").reset();

        // Log out after successful password change
        setTimeout(() => {

            localStorage.removeItem("token");
            localStorage.removeItem("user");

            window.location.href = "login.html";

        }, 2000);

    } catch (error) {

        message.style.color = "red";
        message.textContent = error.message;

    } finally {

        button.disabled = false;
        button.textContent = "Change Password";

    }

});


// LOGOUT
document.getElementById("logoutButton").addEventListener("click", function(event) {

    event.preventDefault();

    localStorage.removeItem("token");
    localStorage.removeItem("user");

    window.location.href = "login.html";

});


// START
loadProfile();