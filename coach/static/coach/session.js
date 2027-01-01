"use strict";
(() => {
    const $ = id => document.getElementById(id);
    const config = JSON.parse($("session-config").textContent);
    const questions = config.questions;
    const form = $("answer-form"), answer = $("answer"), speech = $("speech");
    const consent = $("answer-consent");
    const geminiButton = $("gemini-answer");
    const token = form.querySelector("[name=csrfmiddlewaretoken]").value;
    const endpoint = $("session-root").dataset.feedbackUrl;
    const reviews = [];
    let index = 0, pending = false, reviewed = false, recognition = null, dictating = false;
    let speechAvailable = false, finished = false;
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    function text(id, value) { $(id).textContent = value; }
    function list(id, values, fallback) {
        const el = $(id); el.replaceChildren();
        for (const value of values.length ? values : [fallback]) {
            const li = document.createElement("li");
            li.textContent = value; el.append(li);
        }
    }
    function updateLength() { text("length", answer.value.length + " / 3000"); }
    function stopSpeech() {
        if (recognition) {
            const previous = recognition;
            recognition = null;
            previous.abort();
        }
        dictating = false; speech.textContent = "Dictate";
    }
    function syncButtons() {
        $("submit-answer").disabled = pending || reviewed || dictating;
        $("skip").disabled = pending || reviewed || dictating;
        geminiButton.disabled = !config.gemini_available || !consent.checked || pending || reviewed || dictating;
        consent.disabled = pending || reviewed || dictating;
        speech.disabled = !speechAvailable || pending || reviewed || finished;
        answer.readOnly = reviewed || pending;
    }
    async function initSpeech() {
        speech.disabled = true;
        try {
            if (!Recognition || !("processLocally" in Recognition.prototype) ||
                typeof Recognition.available !== "function") throw new Error("unsupported");
            // Never request installation or fall back to a remote speech service.
            const availability = await Recognition.available({langs:[config.locale], processLocally:true});
            if (availability !== "available") throw new Error("pack unavailable");
            speechAvailable = true;
            text("speech-status", "On-device dictation available. Microphone permission is required.");
        } catch (_) {
            text("speech-status", "On-device speech is unavailable for this browser/language. Please type your answer.");
        }
        syncButtons();
    }
    speech.addEventListener("click", () => {
        if (dictating && recognition) {
            recognition.stop();
            speech.disabled = true;
            text("speech-status", "Finishing dictation…");
            return;
        }
        if (!speechAvailable || pending || reviewed || finished) return;
        try {
            const rec = new Recognition();
            if (!("processLocally" in rec)) throw new Error("unsupported");
            rec.processLocally = true;
            if (rec.processLocally !== true) throw new Error("local mode unavailable");
            rec.lang = config.locale;
            rec.continuous = false; rec.interimResults = false;
            recognition = rec;
            rec.onresult = event => {
                if (recognition !== rec || reviewed || finished) return;
                const parts = [];
                for (let i = event.resultIndex; i < event.results.length; i++) {
                    if (event.results[i].isFinal) parts.push(event.results[i][0].transcript);
                }
                const prefix = answer.value.trimEnd();
                answer.value = (prefix + (prefix ? " " : "") + parts.join(" ")).slice(0, 3000);
                updateLength(); consent.checked = false; syncButtons();
            };
            rec.onerror = () => {
                if (recognition !== rec) return;
                text("speech-status", "Dictation could not run locally. Check microphone permission or type instead.");
            };
            rec.onend = () => {
                if (recognition !== rec) return;
                recognition = null; dictating = false; speech.textContent = "Dictate";
                if ($("speech-status").textContent === "Listening on this device…" ||
                    $("speech-status").textContent === "Finishing dictation…")
                    text("speech-status", "Dictation stopped. You can edit the transcript.");
                syncButtons();
            };
            rec.start(); dictating = true; speech.textContent = "Stop dictation";
            text("speech-status", "Listening on this device…"); syncButtons();
        } catch (_) {
            stopSpeech();
            text("speech-status", "Could not start on-device speech. Please type instead.");
            syncButtons();
        }
    });
    function showQuestion() {
        stopSpeech();
        reviewed = false; pending = false;
        const q = questions[index];
        text("position", "Question " + (index + 1) + " of " + questions.length);
        text("topic", q.topic); text("question", q.prompt);
        $("progress-fill").style.width = (index / questions.length * 100) + "%";
        $("progress").setAttribute("aria-valuenow", index);
        answer.value = ""; consent.checked = false; updateLength(); text("answer-error", "");
        answer.classList.toggle("code-answer", q.category === "coding");
        form.hidden = false;
        $("feedback-empty").hidden = false; $("feedback-details").hidden = true;
        $("next-area").hidden = true; syncButtons();
    }
    function renderFeedback(data) {
        text("score", data.score);
        text("feedback-source", data.source); text("feedback-message", data.message);
        const ai = data.source === "Gemini";
        text("matched-heading", ai ? "Strengths" : "Matched concepts");
        text("missing-heading", ai ? "Improvements" : "Missing concepts");
        $("evidence").hidden = ai;
        $("components").replaceChildren();
        data.components.forEach(c => {
            const row = document.createElement("div"); row.className = "component";
            const label = document.createElement("span"); label.textContent = c.label;
            const points = document.createElement("strong"); points.textContent = c.points + " / " + c.max;
            row.append(label, points); $("components").append(row);
        });
        list("matched", data.matched, "No rubric concepts matched.");
        list("missing", data.missing, "All rubric concepts matched.");
        list("suggestions", data.suggestions, "Review your answer for accuracy.");
        text("evidence", data.word_count + " words (target: " + data.target_words + "). " +
            (data.signal ? "Marker found: “" + data.signal + "”." : "No configured explanation marker found."));
        text("tip", data.tip);
        $("feedback-empty").hidden = true; $("feedback-details").hidden = false;
    }
    async function submit(skipped, mode="local") {
        if (pending || reviewed || dictating) return;
        if (mode === "gemini" && (!config.gemini_available || !consent.checked)) { text("answer-error", "Consent is required for this answer."); return; }
        const value = skipped ? "" : answer.value.trim();
        if (!skipped && !value) { text("answer-error", "Enter an answer or skip this question."); return; }
        pending = true; syncButtons(); text("answer-error", "");
        const q = questions[index];
        try {
            const response = await fetch(endpoint, {
                method:"POST", credentials:"same-origin",
                headers:{"Content-Type":"application/json", "X-CSRFToken":token},
                body:JSON.stringify({question_token:q.token, answer:value, mode, consent:mode==="gemini" && consent.checked})
            });
            const data = await response.json();
            if (!response.ok) { text("answer-error", data.error || "Feedback request failed."); return; }
            renderFeedback(data);
            reviews.push({question:q.prompt, topic:q.topic, score:data.score, skipped, missed:data.missing, source:data.source});
            reviewed = true;
            $("next-area").hidden = false;
            text("next", index === questions.length - 1 ? "See results →" : "Next question →");
            $("next").focus();
        } catch (_) {
            text("answer-error", "Could not get feedback from the local server. Check that Django is running and try again.");
        } finally { pending = false; consent.checked = false; syncButtons(); }
    }
    form.addEventListener("submit", event => { event.preventDefault(); submit(false); });
    geminiButton.addEventListener("click", () => submit(false,"gemini"));
    $("skip").addEventListener("click", () => submit(true));
    consent.addEventListener("change", syncButtons);
    answer.addEventListener("input", () => {updateLength(); consent.checked=false; syncButtons();});
    $("next").addEventListener("click", () => {
        if (!reviewed || finished) return;
        index++;
        if (index < questions.length) {
            showQuestion(); answer.focus();
        } else showResults();
    });
    function showResults() {
        finished = true; stopSpeech(); syncButtons();
        const average = Math.round(reviews.reduce((sum, r) => sum + r.score, 0) / reviews.length);
        const answered = reviews.filter(r => !r.skipped).length;
        const entry = {date:new Date().toISOString(), track:config.track, level:config.level,
            language:config.language, program:config.program, average, answered, count:questions.length, question_source:config.question_source,
            review:reviews.map(r => ({...r, question:config.resume_session ? "Resume question (not stored)" : r.question,
                missed:config.resume_session || r.source==="Gemini" ? [] : r.missed}))};
        const saved = window.CoachHistory.save(entry);
        text("save-status", saved ? "Saved locally" : "History unavailable");
        text("average", average);
        text("result-summary", answered + " of " + questions.length + " answered. Skipped questions count as zero. Local and Gemini scores use different rubrics and are not directly comparable.");
        $("review-list").replaceChildren();
        reviews.forEach((r, i) => {
            const details = document.createElement("details"); details.className = "review-item";
            const summary = document.createElement("summary");
            summary.textContent = "Question " + (i + 1) + " · " + r.topic + " · " + (r.skipped ? "Skipped" : r.score + "/100") + " · " + r.source;
            const prompt = document.createElement("p"); prompt.textContent = r.question;
            const missed = document.createElement("p"); missed.textContent = "Review: " + (r.missed.join("; ") || "No unmatched concepts.");
            details.append(summary, prompt, missed); $("review-list").append(details);
        });
        $("session-screen").hidden = true; $("results").hidden = false; $("results").focus();
    }
    window.addEventListener("pagehide", stopSpeech);
    window.addEventListener("pageshow", () => {consent.checked=false; syncButtons();});
    showQuestion(); initSpeech();
})();
