"""Flask Card App — a tiny, tidy text-analysis toy served with Flask.

Type some text into the card and it reports back live stats: characters,
words, sentences, reading time and a cheeky reversed version. Small on
purpose, but wired up like a real app (env-driven config, a JSON API and a
health check) so it is a comfy starting point for something bigger.
"""

import os
import re

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# Average adult silent reading speed, words per minute.
WORDS_PER_MINUTE = 200


def analyze(text: str) -> dict:
    """Turn a blob of text into a handful of friendly stats."""
    stripped = text.strip()
    words = re.findall(r"\b[\w'-]+\b", stripped)
    word_count = len(words)
    sentences = [s for s in re.split(r"[.!?]+", stripped) if s.strip()]
    reading_seconds = round(word_count / WORDS_PER_MINUTE * 60) if word_count else 0

    return {
        "characters": len(text),
        "characters_no_spaces": len(re.sub(r"\s", "", text)),
        "words": word_count,
        "sentences": len(sentences),
        "reading_seconds": reading_seconds,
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
