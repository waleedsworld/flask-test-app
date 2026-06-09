"""Flask Card App — a tiny, tidy text-analysis toy served with Flask.

Type some text into the card and it reports back live stats: characters,
words, sentences, reading time and a cheeky reversed version. Small on
purpose, but wired up like a real app (env-driven config, a JSON API and a
health check) so it is a comfy starting point for something bigger.
"""

import os
import re
from datetime import timedelta

from flask import Flask, Response, jsonify, render_template, request, url_for

app = Flask(__name__)

# Cache hashless static assets aggressively; they are tiny and rarely change.
# Browsers may hold onto CSS/JS/favicon for a month before revalidating.
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = timedelta(days=30)

# Average adult silent reading speed, words per minute.
WORDS_PER_MINUTE = 200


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
