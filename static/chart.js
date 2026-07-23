document.addEventListener("DOMContentLoaded", function () {

    if (typeof Chart === "undefined") return;

    const statusCtx = document.getElementById("statusChart");

    if (statusCtx) {
        new Chart(statusCtx, {
            type: "pie",
            data: {
                labels: ["Completed", "Pending"],
                datasets: [{
                    data: [completedTasks, pendingTasks]
                }]
            }
        });
    }

    const categoryCtx = document.getElementById("categoryChart");

    if (categoryCtx) {
        new Chart(categoryCtx, {
            type: "bar",
            data: {
                labels: categoryLabels,
                datasets: [{
                    label: "Tasks",
                    data: categoryCounts
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

});