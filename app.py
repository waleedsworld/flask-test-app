"""Flask Card App — a tiny, tidy text-analysis toy served with Flask.

Type some text into the card and it reports back live stats: characters,
words, sentences, reading time and a cheeky reversed version. Small on
purpose, but wired up like a real app (env-driven config, a JSON API and a
health check) so it is a comfy starting point for something bigger.
"""

import os
import re
from collections import Counter
from datetime import timedelta

from flask import Flask, Response, jsonify, render_template, request, url_for

app = Flask(__name__)

# Cache hashless static assets aggressively; they are tiny and rarely change.
# Browsers may hold onto CSS/JS/favicon for a month before revalidating.
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = timedelta(days=30)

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


@app.after_request
def add_perf_and_security_headers(response: Response) -> Response:
    """Attach caching and hardening headers to every response.

    Static assets get a long, immutable cache window; HTML and API responses
    stay fresh so live stats and markup are never served stale.
    """
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")

    if request.path.startswith("/static/"):
        response.headers.setdefault(
            "Cache-Control", "public, max-age=2592000, immutable"
        )
    else:
        response.headers.setdefault("Cache-Control", "no-cache")
    return response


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
    """Serve the single-page card UI with SEO/social metadata."""
    return render_template(
        "index.html",
        canonical_url=request.url_root,
        og_image=url_for("static", filename="favicon.svg", _external=True),
    )


@app.route("/robots.txt")
def robots():
    """Allow crawlers everywhere and point them at the sitemap."""
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /api/\n"
        f"Sitemap: {request.url_root}sitemap.xml\n"
    )
    return Response(body, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    """Minimal sitemap listing the single crawlable page."""
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{request.url_root}</loc><changefreq>weekly</changefreq></url>\n"
        "</urlset>\n"
    )
    return Response(body, mimetype="application/xml")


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
