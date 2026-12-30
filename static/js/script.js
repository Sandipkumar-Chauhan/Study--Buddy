console.log("StudyBuddy is ready!");

const themeButton = document.querySelector(".theme-button");

if (themeButton) {
    const themeIcon = themeButton.querySelector("i");

    function updateThemeButton(theme) {
        themeButton.setAttribute(
            "aria-label",
            theme === "dark" ? "Switch to light mode" : "Switch to dark mode"
        );
        themeButton.title = theme === "dark" ? "Switch to light mode" : "Switch to dark mode";
        themeIcon.className = theme === "dark" ? "bi bi-sun" : "bi bi-moon-stars";
    }

    updateThemeButton(document.documentElement.getAttribute("data-bs-theme") || "light");

    themeButton.addEventListener("click", function () {
        const currentTheme = document.documentElement.getAttribute("data-bs-theme");
        const nextTheme = currentTheme === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-bs-theme", nextTheme);
        updateThemeButton(nextTheme);

        themeIcon.classList.remove("rotate-once");
        void themeIcon.offsetWidth;
        themeIcon.classList.add("rotate-once");
        window.setTimeout(function () {
            themeIcon.classList.remove("rotate-once");
        }, 360);

        try {
            localStorage.setItem("theme", nextTheme);
        } catch (error) {
            console.warn("StudyBuddy could not save the selected theme.", error);
        }
    });
}

const deleteTaskModal = document.getElementById("deleteTaskModal");

if (deleteTaskModal) {
    deleteTaskModal.addEventListener("show.bs.modal", function (event) {
        const trigger = event.relatedTarget;
        if (!trigger) {
            return;
        }

        const title = trigger.getAttribute("data-task-title") || "";
        const deleteUrl = trigger.getAttribute("data-delete-url");
        const titleElement = document.getElementById("deleteTaskTitle");
        const deleteForm = document.getElementById("deleteTaskForm");

        titleElement.textContent = title;
        deleteForm.action = deleteUrl;
    });
}

const celebrateMessage = document.querySelector(".alert-celebrate");
const reducedMotion = window.matchMedia
    && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

if (celebrateMessage && typeof window.confetti === "function" && !reducedMotion) {
    window.confetti({
        particleCount: 110,
        spread: 75,
        origin: { y: 0.65 }
    });
}

document.querySelectorAll(".flash-messages .alert").forEach(function (alert) {
    window.setTimeout(function () {
        if (window.bootstrap && window.bootstrap.Alert) {
            window.bootstrap.Alert.getOrCreateInstance(alert).close();
        }
    }, 4000);
});
