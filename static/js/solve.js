// solve.js: sirf Python se baat karta hai (/api/solve, /api/chat)

(function () {
    let sortedArray = [];
    let targetValue = null;
    let completedSteps = 0;

    const form       = document.getElementById("form");
    const arrayInput = document.getElementById("arrayInput");
    const targetInput = document.getElementById("targetInput");
    const langInput  = document.getElementById("langInput");
    const charInput  = document.getElementById("charInput");
    const formError  = document.getElementById("formError");

    const chat       = document.getElementById("chat");
    const chatInput  = document.getElementById("chatInput");
    const bubbleText = document.querySelector("#bubble .typed");


    // ---------- 1. Start dabne par: array/target Python ko bhejo ----------
    form.addEventListener("submit", async () => {
        const array = arrayInput.value.split(",").map(x => x.trim()).filter(x => x !== "");
        const target = targetInput.value.trim();

        const res = await fetch("/api/solve", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ array: array, target: target })
        });
        const data = await res.json();

        if (!res.ok) {
            formError.textContent = data.error || "Kuch masla ho gaya.";
            return;
        }

        sortedArray = data.sorted;
        targetValue = data.target;
        completedSteps = 0;

    });
})