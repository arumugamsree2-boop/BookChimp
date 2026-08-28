function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
        const cookies = document.cookie.split(";");
        for (let cookie of cookies) {
            cookie = cookie.trim();
            if (cookie.substring(0, name.length + 1) === name + "=") {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

document.addEventListener("DOMContentLoaded", function () {
    const aiBtn = document.getElementById("aiSummaryBtn");
    if (aiBtn) {
        aiBtn.addEventListener("click", function () {
            const url = aiBtn.dataset.url;
            const box = document.getElementById("aiSummaryBox");
            const content = document.getElementById("aiSummaryContent");
            box.style.display = "block";
            content.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Generating AI summary...';
            aiBtn.disabled = true;

            fetch(url, {
                method: "POST",
                headers: {
                    "X-CSRFToken": getCookie("csrftoken"),
                    "Content-Type": "application/x-www-form-urlencoded",
                },
            })
                .then((res) => res.json())
                .then((data) => {
                    content.innerText = data.summary;
                    aiBtn.disabled = false;
                })
                .catch(() => {
                    content.innerText = "Something went wrong while fetching the AI summary.";
                    aiBtn.disabled = false;
                });
        });
    }
});
