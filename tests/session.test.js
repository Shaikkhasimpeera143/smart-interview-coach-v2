"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");

class Element {
    constructor() {
        this.textContent = ""; this.value = ""; this.children = [];
        this.style = {}; this.dataset = {}; this.listeners = {};
        this.hidden = false; this.disabled = false; this.checked = false; this.classList={toggle(){}};
    }
    addEventListener(name, fn) { this.listeners[name] = fn; }
    setAttribute(name,value) { this[name] = value; }
    querySelector() { return {value:"test-csrf"}; }
    append(...elements) { this.children.push(...elements); }
    replaceChildren(...elements) { this.children = elements; }
    focus() {}
    trigger(name) { this.listeners[name]({preventDefault(){}}); }
}

async function settle() { await new Promise(resolve => setImmediate(resolve)); }

test("session submits, skips, averages, and stores only review metadata", async () => {
    const elements = new Map();
    const el = id => {
        if (!elements.has(id)) elements.set(id, new Element());
        return elements.get(id);
    };
    el("session-config").textContent = JSON.stringify({
        track:"Technical", program:"Python", level:"Beginner", language:"English", locale:"en-IN", language_code:"en",
        question_source:"Gemini · resume-grounded",resume_session:true,gemini_available:true,
        questions:[{id:"tb1",token:"test-token-1",topic:"Programming",prompt:"First question"},
                   {id:"tb2",token:"test-token-2",topic:"Data structures",prompt:"Second question"}]
    });
    el("session-root").dataset.feedbackUrl = "/api/feedback/";
    const saved = [], requests = [];
    const doc = {getElementById:el, createElement:() => new Element()};
    const win = {addEventListener(){}, CoachHistory:{save(entry){saved.push(entry);return true;}}};
    const context = {document:doc, window:win, fetch:async (url,opts) => {
        requests.push({url, ...opts});
        const body=JSON.parse(opts.body), score=body.answer ? 80 : 0;
        return {ok:true,json:async()=>({score, components:[], matched:[], missing:["Concept"], 
            source:body.mode==="gemini" ? "Gemini" : "Local rubric", message:"Practice feedback",word_count:body.answer ? 6:0, target_words:25, signal:null, suggestions:[],tip:"Example"})};
    }};
    vm.runInNewContext(fs.readFileSync(path.join(__dirname,"../coach/static/coach/session.js"),"utf8"),context);
    await settle();
    assert.equal(el("question").textContent,"First question");
    assert.equal(el("speech").disabled,true);
    el("answer").value = "Private answer content must not persist";
    el("gemini-answer").trigger("click");
    await settle();
    assert.equal(requests.length,0);
    el("answer-consent").checked=true;
    el("answer-consent").trigger("change");
    el("gemini-answer").trigger("click");
    await settle();
    assert.equal(requests[0].url,"/api/feedback/");
    assert.equal(JSON.parse(requests[0].body).consent,true);
    assert.equal(JSON.parse(requests[0].body).question_token,"test-token-1");
    assert.equal(el("answer-consent").checked,false);
    assert.equal(requests[0].headers["X-CSRFToken"],"test-csrf");
    assert.equal(el("score").textContent,80);
    el("next").trigger("click");
    assert.equal(el("question").textContent,"Second question");
    el("skip").trigger("click");
    await settle();
    assert.equal(JSON.parse(requests[1].body).answer,"");
    assert.equal(JSON.parse(requests[1].body).consent,false);
    el("next").trigger("click");
    assert.equal(el("average").textContent,40);
    assert.equal(saved.length,1);
    assert.equal(saved[0].answered,1);
    assert.equal(saved[0].review[1].skipped,true);
    assert.equal(JSON.stringify(saved).includes("Private answer content"),false);
    assert.equal(JSON.stringify(saved).includes("First question"),false);
    assert.equal(saved[0].review[0].source,"Gemini");
});
