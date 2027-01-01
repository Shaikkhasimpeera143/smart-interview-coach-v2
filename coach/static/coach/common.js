"use strict";
(() => {
    const menu = document.getElementById("menu-toggle");
    const nav = document.getElementById("navigation");
    if (menu && nav) menu.addEventListener("click", () => {
        const open = nav.classList.toggle("open");
        menu.setAttribute("aria-expanded", String(open));
    });
})();

// All history remains in this browser. Fail gracefully when storage is disabled.
window.CoachHistory = (() => {
    const KEY = "smart-interview-coach-history-v2";
    function validEntry(e) {
        return e && typeof e.date === "string" && Number.isFinite(Date.parse(e.date)) &&
            typeof e.track === "string" && typeof e.level === "string" && typeof e.language === "string" && typeof e.program === "string" && typeof e.question_source === "string" &&
            Number.isFinite(e.average) && e.average >= 0 && e.average <= 100 &&
            Number.isInteger(e.answered) && e.answered >= 0 &&
            Number.isInteger(e.count) && e.count >= e.answered && e.count > 0 && e.count <= 10 &&
            Array.isArray(e.review) && e.review.length === e.count && e.review.every(r =>
                r && typeof r.question === "string" && typeof r.topic === "string" &&
                Number.isFinite(r.score) && r.score >= 0 && r.score <= 100 &&
                typeof r.source === "string" && typeof r.skipped === "boolean" && Array.isArray(r.missed) &&
                r.missed.every(m => typeof m === "string"));
    }
    function read() {
        try {
            const raw = localStorage.getItem(KEY);
            const items = raw ? JSON.parse(raw) : [];
            if (!Array.isArray(items)) return {items: [], ok: false};
            return {items: items.filter(validEntry).slice(0, 50), ok: true};
        } catch (_) { return {items: [], ok: false}; }
    }
    function save(entry) {
        if (!validEntry(entry)) return false;
        const existing = read();
        if (!existing.ok) return false;
        try {
            localStorage.setItem(KEY, JSON.stringify([entry, ...existing.items].slice(0, 50)));
            return true;
        } catch (_) { return false; }
    }
    function clear() {
        try { localStorage.removeItem(KEY); return true; } catch (_) { return false; }
    }
    return {read, save, clear};
})();
