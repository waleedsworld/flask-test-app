// Front-end glue: debounce the textarea, ask the Flask API for stats,
// and paint the results without a full page reload.

const input = document.getElementById("userInput");
const statsEl = document.getElementById("stats");
const revText = document.getElementById("reversedText");
const statusEl = document.getElementById("status");

function formatReadTime(seconds) {
    if (!seconds) return "0s";
    if (seconds < 60) return `${seconds}s`;
    const mins = Math.floor(seconds / 60);
    const rem = seconds % 60;
    return rem ? `${mins}m ${rem}s` : `${mins}m`;
}

function render(data) {
    const cells = [
        ["characters", data.characters, "Characters"],
        ["words", data.words, "Words"],
        ["sentences", data.sentences, "Sentences"],
        ["read", formatReadTime(data.reading_seconds), "Read time"],
    ];
    statsEl.innerHTML = cells
        .map(
            ([, value, label]) =>
                `<div class="stat"><span class="value">${value}</span>` +
                `<span class="label">${label}</span></div>`
        )
        .join("");
    revText.textContent = data.reversed || "—";
    statusEl.textContent = `${data.words} words, ${data.characters} characters analysed.`;
}

async function analyze() {
    try {
        const res = await fetch("/api/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: input.value }),
        });
        if (!res.ok) throw new Error(`API returned ${res.status}`);
        render(await res.json());
    } catch (err) {
        statusEl.textContent = "Could not reach the analyser — is the server running?";
        console.warn(err);
    }
}

let timer;
function debouncedAnalyze() {
    clearTimeout(timer);
    timer = setTimeout(analyze, 180);
}

input.addEventListener("input", debouncedAnalyze);
document.getElementById("analyzeBtn").addEventListener("click", analyze);

// First paint so the card is never empty.
analyze();
