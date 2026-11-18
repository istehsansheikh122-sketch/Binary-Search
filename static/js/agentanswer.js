const sendButton = document.getElementById("sendButton");
const inputBox = document.getElementById("inputBox");


// Student ka sawal Python ko bhejo, reply wapas lo
async function askAgent(question, lang) {
    const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            message: question,
            array: sortedArray,
            target: targetValue,
            lang: lang            // "ur" ya "en"
        })
    });

    const data = await res.json();

    return data.reply;
}