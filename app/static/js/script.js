
document.addEventListener("DOMContentLoaded", function () {

    function showMessage(element, message, success) {
        if (!element) {
            console.error("Message element not found:", message);
            return;
        }

        element.textContent = message;
        element.style.display = "block";
        element.style.color = success ? "green" : "red";
        element.setAttribute("role", "status");
    }

    // Registration
    const registerForm = document.getElementById("register-form");

    if (registerForm) {
        registerForm.addEventListener("submit", async function (event) {
            event.preventDefault();

            const full_name = document.getElementById("full_name").value.trim();
            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value;

            let messageElement = registerForm.querySelector(".auth-message");

            if (!messageElement) {
                messageElement = document.createElement("p");
                messageElement.className = "auth-message";
                registerForm.appendChild(messageElement);
            }

            if (!full_name || !email || !password) {
                showMessage(messageElement, "Please fill in all fields.", false);
                return;
            }

            if (password.length < 8) {
                showMessage(messageElement, "Password must contain at least 8 characters.", false);
                return;
            }

            try {
                const response = await fetch("/register", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ full_name, email, password })
                });

                const result = await response.json();
                showMessage(messageElement, result.message, result.success);

                if (result.success) {
                    registerForm.reset();
                    setTimeout(() => {
                        window.location.href = "/login";
                    }, 1500);
                }

            } catch (error) {
                console.error("Registration error:", error);
                showMessage(messageElement, "Unable to connect to the server.", false);
            }
        });
    }

    // Login
    const loginForm = document.getElementById("login-form");

    if (loginForm) {
        loginForm.addEventListener("submit", async function (event) {
            event.preventDefault();

            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value;

            let messageElement = loginForm.querySelector(".auth-message");

            if (!messageElement) {
                messageElement = document.createElement("p");
                messageElement.className = "auth-message";
                loginForm.appendChild(messageElement);
            }

            try {
                const response = await fetch("/login", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ email, password })
                });

                const result = await response.json();
                showMessage(messageElement, result.message, result.success);

                if (result.success && result.access_token) {
                    sessionStorage.setItem("access_token", result.access_token);
                    sessionStorage.setItem("user", JSON.stringify(result.user));

                    setTimeout(() => {
                        window.location.href = "/dashboard";
                    }, 1000);
                }

            } catch (error) {
                console.error("Login error:", error);
                showMessage(messageElement, "Unable to connect to the server.", false);
            }
        });
    }

    // Python file upload and review generation
    const uploadForm = document.getElementById("upload-form");

    if (uploadForm) {
        let uploadedFilename = null;

        // Create Generate Review button
        const reviewButton = document.createElement("button");
        reviewButton.type = "button";
        reviewButton.textContent = "Generate Review";
        reviewButton.style.display = "none";
        reviewButton.style.marginTop = "15px";

        // Create review result message
        const reviewMessage = document.createElement("p");
        reviewMessage.style.display = "none";

        uploadForm.appendChild(reviewButton);
        uploadForm.appendChild(reviewMessage);

        // Upload file
        uploadForm.addEventListener("submit", async function (event) {
            event.preventDefault();

            const fileInput = document.getElementById("python-file");
            const messageElement = document.getElementById("upload-message");

            if (!fileInput || !messageElement) {
                console.error("Upload form elements are missing.");
                return;
            }

            const file = fileInput.files[0];

            if (!file) {
                showMessage(messageElement, "Please select a Python file.", false);
                return;
            }

            if (!file.name.toLowerCase().endsWith(".py")) {
                showMessage(messageElement, "Only .py files are allowed.", false);
                return;
            }

            const token = sessionStorage.getItem("access_token");

            if (!token) {
                showMessage(messageElement, "Please log in before uploading a file.", false);
                return;
            }

            const formData = new FormData();
            formData.append("file", file);

            try {
                const response = await fetch("/upload", {
                    method: "POST",
                    headers: {
                        "Authorization": `Bearer ${token}`
                    },
                    body: formData
                });

                const result = await response.json();

                showMessage(messageElement, result.message, result.success);

                if (response.ok && result.success && result.stored_filename) {
                    uploadedFilename = result.stored_filename;

                    reviewButton.style.display = "inline-block";
                    reviewButton.disabled = false;
                    reviewMessage.style.display = "none";

                    uploadForm.reset();
                } else {
                    uploadedFilename = null;
                    reviewButton.style.display = "none";
                }

            } catch (error) {
                console.error("Upload error:", error);
                showMessage(messageElement, "Unable to connect to the server.", false);
            }
        });

        // Generate code review
        reviewButton.addEventListener("click", async function () {

            if (!uploadedFilename) {
                showMessage(reviewMessage, "Please upload a Python file first.", false);
                return;
            }

            const token = sessionStorage.getItem("access_token");

            if (!token) {
                showMessage(reviewMessage, "Please log in again.", false);
                return;
            }

            reviewButton.disabled = true;
            reviewButton.textContent = "Generating Review...";

            showMessage(reviewMessage, "Running code analysis. Please wait...", true);

            try {
                const response = await fetch(
                    `/review/report/${encodeURIComponent(uploadedFilename)}`,
                    {
                        method: "POST",
                        headers: {
                            "Authorization": `Bearer ${token}`
                        }
                    }
                );

                const result = await response.json();

                if (!response.ok || !result.success) {
                    showMessage(
                        reviewMessage,
                        result.message || "Review generation failed.",
                        false
                    );

                    reviewButton.disabled = false;
                    reviewButton.textContent = "Generate Review";
                    return;
                }

                const score = result.quality_score;

                if (score) {
                    showMessage(
                        reviewMessage,
                        `Review completed successfully! Quality Score: ${score.score}/100 (${score.grade}). Report: ${result.report_filename}`,
                        true
                    );
                } else {
                    showMessage(
                        reviewMessage,
                        `Review completed successfully! Report: ${result.report_filename}`,
                        true
                    );
                }

                reviewButton.textContent = "Review Generated";

            } catch (error) {
                console.error("Review generation error:", error);

                showMessage(
                    reviewMessage,
                    "Unable to generate the review. Check the Flask terminal for errors.",
                    false
                );

                reviewButton.disabled = false;
                reviewButton.textContent = "Generate Review";
            }
        });
    }

    // Footer year
    const yearElement = document.getElementById("year");

    if (yearElement) {
        yearElement.textContent = new Date().getFullYear();
    }

});

