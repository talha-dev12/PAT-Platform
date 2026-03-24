document.addEventListener("DOMContentLoaded", function () {
    const canvas = document.getElementById("scoreChart");
    if (canvas) {
        const payload = JSON.parse(canvas.dataset.payload || "{}");
        if (payload.labels) {
            new Chart(canvas, {
                type: "bar",
                data: {
                    labels: payload.labels,
                    datasets: [
                        {
                            label: "Pre-Quiz Score",
                            data: payload.preScores,
                            backgroundColor: "#7da2d6",
                        },
                        {
                            label: "Post-Quiz Score",
                            data: payload.postScores,
                            backgroundColor: "#1a4f8a",
                        },
                    ],
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { position: "top" },
                    },
                    scales: {
                        y: { beginAtZero: true, max: 10 },
                    },
                },
            });
        }
    }

    const scenarioCanvas = document.getElementById("scenarioChart");
    if (scenarioCanvas) {
        const payload = JSON.parse(scenarioCanvas.dataset.payload || "{}");
        if (payload.labels) {
            new Chart(scenarioCanvas, {
                type: "line",
                data: {
                    labels: payload.labels,
                    datasets: [
                        {
                            label: "Pre-Training Risky Click %",
                            data: payload.preRates,
                            borderColor: "#d9534f",
                            backgroundColor: "rgba(217, 83, 79, 0.2)",
                            tension: 0.2,
                        },
                        {
                            label: "Post-Training Risky Click %",
                            data: payload.postRates,
                            borderColor: "#198754",
                            backgroundColor: "rgba(25, 135, 84, 0.2)",
                            tension: 0.2,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    plugins: { legend: { position: "top" } },
                    scales: {
                        y: { beginAtZero: true, max: 100 },
                    },
                },
            });
        }
    }
});
