"""Transparent educational heuristics; not a semantic assessment."""
import re
import unicodedata

MAX_ANSWER = 3000

def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())

def contains(text, alias):
    alias = normalize(alias)
    # Word boundaries avoid matching Java inside JavaScript, for example.
    # Non-ASCII aliases may include scripts with combining marks, so use substring
    # matching for them. A trailing * indicates a deliberate English stem.
    if alias.isascii():
        stem = alias.endswith("*")
        if stem:
            alias = alias[:-1]
        return re.search(r"(?<![\w])" + re.escape(alias) + ("" if stem else r"(?![\w])"), text) is not None
    return alias in text

def word_count(text):
    return sum(any(ch.isalnum() for ch in token) for token in text.split())

SIGNALS = {
    "technical": ("because", "for example", "such as", "therefore", "however", "when", "trade-off",
                  "ఎందుకంటే", "ఉదాహరణ", "అందుకే", "क्योंकि", "उदाहरण", "इसलिए"),
    "hr": ("for example", "i did", "i built", "i worked", "i helped", "i would", "i learned", "i was",
           "result", "after", "therefore", "నేను", "ఫలితం", "ఉదాహరణ", "मैंने", "नतीजा", "उदाहरण"),
}

def evaluate(question, answer):
    """Return rubric evidence plus points: concept coverage 60, length 25, explanation 15."""
    if not isinstance(answer, str) or len(answer) > MAX_ANSWER:
        raise ValueError("Answer must be text, at most 3,000 characters.")
    text = normalize(answer)
    words = word_count(text)
    target = {"beginner": 25, "intermediate": 40, "advanced": 55}[question.level]
    matched, missing = [], []
    for label, aliases in question.concepts:
        (matched if any(contains(text, a) for a in aliases) else missing).append(label)
    signal = next((s for s in SIGNALS["hr" if question.track == "hr" else "technical"] if contains(text, s)), None)
    coverage = round(60 * len(matched) / len(question.concepts)) if words else 0
    detail = round(25 * min(words / target, 1))
    explanation = 15 if words and signal else 0
    total = coverage + detail + explanation
    suggestions = []
    if missing:
        suggestions.append("Consider addressing: " + "; ".join(missing) + ".")
    if words < target:
        suggestions.append(f"Add meaningful detail. Aim for about {target} words; avoid filler.")
    if not signal:
        suggestions.append("Explain why or give a concrete example." if question.track != "hr" else
                           "Describe your own action and the outcome; use a specific example.")
    if not suggestions:
        suggestions.append("All heuristic checks matched. Verify accuracy and clarity yourself.")
    return {
        "score": total, "matched": matched, "missing": missing, "word_count": words,
        "target_words": target, "signal": signal, "tip": question.tip,
        "components": [
            {"label": "Rubric concepts", "points": coverage, "max": 60},
            {"label": "Answer detail (word count)", "points": detail, "max": 25},
            {"label": "Explanation / example marker", "points": explanation, "max": 15},
        ],
        "suggestions": suggestions,
    }
