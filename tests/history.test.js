"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");

function getHistory(blocked = false, initial = null) {
    const values = new Map();
    if (initial !== null) values.set("smart-interview-coach-history-v2", initial);
    const storage = {
        getItem(key) { if (blocked) throw Error(); return values.get(key) ?? null; },
        setItem(key, value) { if (blocked) throw Error(); values.set(key, value); },
        removeItem(key) { if (blocked) throw Error(); values.delete(key); }
    };
    const ctx = { window: {}, document: {getElementById: () => null}, localStorage: storage };
    vm.runInNewContext(fs.readFileSync(path.join(__dirname, "../coach/static/coach/common.js"), "utf8"), ctx);
    return ctx.window.CoachHistory;
}
const entry = () => ({
    date: "2026-01-01T10:00:00.000Z", track: "Technical", level: "Beginner", language: "English", program:"Python", question_source:"Curated local",
    average: 65, count: 1, answered: 1,
    review: [{question:"What is Java?",topic:"Programming",score:65,skipped:false,source:"Local rubric",missed:["example"]}]
});

test("save, read, and clear completed session", () => {
    const h = getHistory();
    assert.equal(h.read().items.length, 0);
    assert.equal(h.save(entry()), true);
    assert.equal(h.read().items[0].average, 65);
    assert.equal(h.clear(), true);
    assert.equal(h.read().items.length, 0);
});

test("history capped at 50", () => {
    const h = getHistory();
    for (let i=0; i<60; i++) assert.equal(h.save(entry()), true);
    assert.equal(h.read().items.length, 50);
});

test("invalid and blocked storage handled", () => {
    const h = getHistory(true);
    assert.equal(h.read().ok, false);
    assert.equal(h.save(entry()), false);
    assert.equal(h.clear(), false);
    const invalid = getHistory(false, "not JSON");
    assert.equal(invalid.read().ok, false);
    assert.equal(invalid.clear(), true);
    assert.equal(invalid.read().ok, true);
    assert.equal(getHistory().save({date:"wrong"}), false);
});
