document.addEventListener("DOMContentLoaded", function () {
    const btn = document.getElementById("themeBtn");

    btn.addEventListener("click", function () {
        document.body.classList.toggle("dark-mode");

        console.log(document.body.className);
    });
});