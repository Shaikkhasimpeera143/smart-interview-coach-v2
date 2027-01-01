"use strict";
(() => {
    const $ = id => document.getElementById(id);
    const render = () => {
        const {items, ok} = window.CoachHistory.read();
        $("total-sessions").textContent = items.length;
        $("avg-score").textContent = items.length ? Math.round(items.reduce((s,e) => s+e.average,0)/items.length) + "%" : "—";
        $("best-score").textContent = items.length ? Math.max(...items.map(e => e.average)) + "%" : "—";
        $("total-answers").textContent = items.reduce((s,e) => s+e.answered,0);
        $("empty-history").hidden = items.length > 0;
        $("clear-history").disabled = ok && items.length === 0;
        $("dashboard-status").textContent = ok ? "Local and Gemini scores use different rubrics; up to 50 recent sessions are retained." : "Browser history cannot be read. You can try clearing the stored data.";
        $("history").replaceChildren();
        for (const e of items) {
            const card = document.createElement("details"); card.className = "history-item";
            const summary = document.createElement("summary");
            summary.textContent = e.track + " · " + e.program + " · " + e.level + " · " + e.average + "/100";
            const meta = document.createElement("span"); meta.className = "history-meta";
            meta.textContent = new Date(e.date).toLocaleString() + " · " + e.language + " · " + e.question_source + " · " + e.answered + "/" + e.count + " answered";
            summary.append(meta); card.append(summary);
            for (const [i,r] of e.review.entries()) {
                const p = document.createElement("p");
                const strong = document.createElement("strong");
                strong.textContent = (i+1) + ". " + r.question + " — " + (r.skipped ? "Skipped" : r.score+"/100") + " · " + r.source;
                p.append(strong, document.createElement("br"), document.createTextNode("Review: " + (r.missed.join("; ") || "No review text stored.")));
                card.append(p);
            }
            $("history").append(card);
        }
    };
    $("clear-history").addEventListener("click", () => {
        if (!window.confirm("Remove all interview history stored in this browser?")) return;
        const ok = window.CoachHistory.clear(); render();
        $("dashboard-status").textContent = ok ? "History cleared." : "Could not clear history. Check your browser storage settings.";
    });
    render();
})();
