const LABELS = {
    positive: "إيجابي 😊",
    negative: "سلبي 😞",
    neutral: "محايد 😐",
};

const $ = (id) => document.getElementById(id);
const form = $("form");
const textArea = $("text");
const button = $("submit");

textArea.addEventListener("input", () => {
    $("counter").textContent = `${textArea.value.length} / ${textArea.maxLength}`;
});

textArea.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) form.requestSubmit();
});

form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = textArea.value.trim();
    hide("error");
    if (!text) return showError("الرجاء كتابة نص أولًا.");

    button.disabled = true;
    button.classList.add("loading");
    try {
        const res = await fetch("/api/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
        render(data);
    } catch (err) {
        hide("result");
        showError(err.message);
    } finally {
        button.disabled = false;
        button.classList.remove("loading");
    }
});

function render({ sentiment, confidence, explanation }) {
    const pct = Math.round(confidence * 100);
    const badge = $("badge");
    badge.textContent = LABELS[sentiment] || sentiment;
    badge.className = `badge ${sentiment}`;
    $("confidence-text").textContent = `الثقة: ${pct}%`;
    const fill = $("meter-fill");
    fill.style.width = `${pct}%`;
    fill.className = sentiment;
    $("explanation").textContent = explanation;
    $("result").classList.remove("hidden");
}

function showError(message) {
    $("error").textContent = message;
    $("error").classList.remove("hidden");
}

function hide(id) {
    $(id).classList.add("hidden");
}
