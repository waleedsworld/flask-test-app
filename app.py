"""Flask Card App — a tiny, tidy text-analysis toy served with Flask.

Type some text into the card and it reports back live stats: characters,
words, sentences, reading time and a cheeky reversed version. Small on
purpose, but wired up like a real app (env-driven config, a JSON API and a
health check) so it is a comfy starting point for something bigger.
"""

import os
import re
from collections import Counter

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# Average adult silent reading speed, words per minute.
WORDS_PER_MINUTE = 200


def count_syllables(word: str) -> int:
    """Estimate the syllables in a single word.

    A pragmatic heuristic: count runs of vowels, drop a silent trailing
    "e", and never return less than one. Good enough to drive a readability
    score without dragging in a dictionary.
    """
    word = word.lower()
    groups = re.findall(r"[aeiouy]+", word)
    count = len(groups)
    if word.endswith("e") and not word.endswith(("le", "ye")) and count > 1:
        count -= 1
    return max(count, 1)


def reading_ease(word_count: int, sentence_count: int, syllable_count: int) -> dict:
    """Flesch Reading Ease: higher is easier, paired with a plain-English label.

    Score = 206.835 − 1.015 (words/sentence) − 84.6 (syllables/word). The
    result is clamped to the conventional 0–100 band and bucketed into a
    grade so the UI can show something friendlier than a raw float.
    """
    if not word_count or not sentence_count:
        return {"score": None, "grade": "—"}

    score = (
        206.835
        - 1.015 * (word_count / sentence_count)
        - 84.6 * (syllable_count / word_count)
    )
    score = round(max(0.0, min(100.0, score)), 1)

    if score >= 80:
        grade = "Very easy"
    elif score >= 60:
        grade = "Easy"
    elif score >= 40:
        grade = "Moderate"
    elif score >= 20:
        grade = "Difficult"
    else:
        grade = "Very difficult"

    return {"score": score, "grade": grade}


def analyze(text: str) -> dict:
    """Turn a blob of text into a handful of friendly stats."""
    stripped = text.strip()
    words = re.findall(r"\b[\w'-]+\b", stripped)
    word_count = len(words)
    sentences = [s for s in re.split(r"[.!?]+", stripped) if s.strip()]
    sentence_count = len(sentences)
    paragraphs = [p for p in re.split(r"\n\s*\n", stripped) if p.strip()]
    reading_seconds = round(word_count / WORDS_PER_MINUTE * 60) if word_count else 0

    # Vocabulary richness: how many distinct words (case-insensitively) and
    # the single word that shows up the most.
    lowered = [w.lower() for w in words]
    unique_words = len(set(lowered))
    top_word, top_word_count = ("", 0)
    if lowered:
        top_word, top_word_count = Counter(lowered).most_common(1)[0]
    longest_word = max(words, key=len) if words else ""
    avg_word_length = round(sum(len(w) for w in words) / word_count, 1) if word_count else 0

    syllable_count = sum(count_syllables(w) for w in words)

    return {
        "characters": len(text),
        "characters_no_spaces": len(re.sub(r"\s", "", text)),
        "words": word_count,
        "sentences": sentence_count,
        "paragraphs": len(paragraphs) if stripped else 0,
        "unique_words": unique_words,
        "longest_word": longest_word,
        "avg_word_length": avg_word_length,
        "top_word": top_word,
        "top_word_count": top_word_count,
        "reading_seconds": reading_seconds,
        "readability": reading_ease(word_count, sentence_count, syllable_count),
        "reversed": text[::-1],
    }


@app.route("/")
def home():
    """Serve the single-page card UI."""
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """Return text statistics as JSON for the front-end to render."""
    payload = request.get_json(silent=True) or {}
    text = payload.get("text", "")
    if not isinstance(text, str):
        return jsonify(error="`text` must be a string"), 400
    return jsonify(analyze(text))


@app.route("/healthz")
def healthz():
    """Lightweight health check for uptime probes and deploys."""
    return jsonify(status="ok")


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    app.run(debug=debug, host=host, port=port)
