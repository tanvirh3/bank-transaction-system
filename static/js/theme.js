(function () {
    const savedTheme = localStorage.getItem("securebank-theme") || "light";
    document.documentElement.setAttribute("data-bs-theme", savedTheme);

    document.addEventListener("DOMContentLoaded", function () {
        const button = document.getElementById("theme-toggle");
        if (!button) return;

        function updateLabel() {
            const current = document.documentElement.getAttribute("data-bs-theme");
            button.textContent = current === "dark" ? "Light mode" : "Dark mode";
        }

        updateLabel();
        button.addEventListener("click", function () {
            const current = document.documentElement.getAttribute("data-bs-theme");
            const next = current === "dark" ? "light" : "dark";
            document.documentElement.setAttribute("data-bs-theme", next);
            localStorage.setItem("securebank-theme", next);
            updateLabel();
        });
    });
})();
