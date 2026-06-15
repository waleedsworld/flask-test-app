// Front-end glue: debounce the textarea, ask the Flask API for stats,
// and paint the results without a full page reload.

const input = document.getElementById("userInput");
const statsEl = document.getElementById("stats");
const revText = document.getElementById("reversedText");
const statusEl = document.getElementById("status");
const analyzeBtn = document.getElementById("analyzeBtn");
const btnLabel = document.getElementById("analyzeBtnLabel");

// --- Theme toggle ----------------------------------------------------------
// Follows the system preference until the visitor picks a side, then that
// choice is remembered across visits via localStorage.
const themeToggle = document.getElementById("themeToggle");
const themeIcon = document.getElementById("themeIcon");
const themeLabel = document.getElementById("themeLabel");
const media = window.matchMedia("(prefers-color-scheme: dark)");

function currentIsDark() {
    const forced = document.documentElement.getAttribute("data-theme");
    if (forced === "dark") return true;
    if (forced === "light") return false;
    return media.matches;
}

function reflectTheme() {
    const dark = currentIsDark();
    themeIcon.textContent = dark ? "☀️" : "🌙";
    const next = dark ? "light" : "dark";
    themeLabel.textContent = `Switch to ${next} mode`;
    themeToggle.setAttribute("aria-pressed", String(dark));
    themeToggle.setAttribute("title", `Switch to ${next} mode`);
}

function initTheme() {
    let saved = null;
    try {
        saved = localStorage.getItem("theme");
    } catch (_) {
        /* storage may be blocked; fall back to system preference */
    }
    if (saved === "dark" || saved === "light") {
        document.documentElement.setAttribute("data-theme", saved);
    }
    reflectTheme();
}

themeToggle.addEventListener("click", () => {
    const next = currentIsDark() ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    try {
        localStorage.setItem("theme", next);
    } catch (_) {
        /* ignore persistence failures */
    }
    reflectTheme();
});

// Keep an unpinned UI in sync if the OS theme changes mid-session.
media.addEventListener("change", () => {
    if (!document.documentElement.getAttribute("data-theme")) reflectTheme();
});

initTheme();

// --- Stats rendering -------------------------------------------------------
function formatReadTime(seconds) {
    if (!seconds) return "0s";
    if (seconds < 60) return `${seconds}s`;
    const mins = Math.floor(seconds / 60);
    const rem = seconds % 60;
    return rem ? `${mins}m ${rem}s` : `${mins}m`;
}

// The readability card shows the Flesch score with its plain-English grade,
// falling back to a dash when there is not enough text to score.
function formatReadability(readability) {
    if (!readability || readability.score === null) return "—";
    return `${readability.score}`;
}

function renderEmpty() {
    statsEl.innerHTML =
        '<p class="empty-state">Nothing to count yet — start typing above and ' +
        "the numbers will appear here.</p>";
    revText.textContent = "—";
    statusEl.textContent = "Ready for your text.";
}

function render(data) {
    const readability = data.readability || {};
    const cells = [
        ["characters", data.characters, "Characters"],
        ["words", data.words, "Words"],
        ["unique", data.unique_words, "Unique words"],
        ["sentences", data.sentences, "Sentences"],
        ["paragraphs", data.paragraphs, "Paragraphs"],
        ["read", formatReadTime(data.reading_seconds), "Read time"],
        ["readability", formatReadability(readability), readability.grade || "Readability"],
    ];
    statsEl.innerHTML = cells
        .map(
            ([, value, label]) =>
                `<div class="stat"><span class="value">${value}</span>` +
                `<span class="label">${label}</span></div>`
        )
        .join("");
    revText.textContent = data.reversed || "—";
    const topWord = data.top_word
        ? ` Most used word: “${data.top_word}” (${data.top_word_count}×).`
        : "";
    statusEl.textContent =
        `${data.words} words, ${data.characters} characters analysed.` + topWord;
}

function setBusy(busy) {
    statsEl.setAttribute("aria-busy", String(busy));
    statsEl.setAttribute("data-busy", String(busy));
    analyzeBtn.setAttribute("aria-busy", String(busy));
    analyzeBtn.disabled = busy;
    btnLabel.textContent = busy ? "Analysing…" : "Analyse text";
}

async function analyze() {
    if (!input.value.trim()) {
        renderEmpty();
        return;
    }
    setBusy(true);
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
    } finally {
        setBusy(false);
    }
}

let timer;
function debouncedAnalyze() {
    clearTimeout(timer);
    timer = setTimeout(analyze, 180);
}

input.addEventListener("input", debouncedAnalyze);
analyzeBtn.addEventListener("click", analyze);

// First paint so the card shows a friendly empty state instead of a blank gap.
analyze();
