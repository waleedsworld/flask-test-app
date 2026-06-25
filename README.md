<div align="center">

# Flask Card App

**Type into a card, watch the words come alive.** A tiny Flask app that turns a plain textarea into a live word lab — counting, timing, scoring and reversing your text without a single page reload.

[![Python](https://img.shields.io/badge/python-3.9%20%E2%86%92%203.14-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/flask-3.x-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

![The Flask Card App on desktop](docs/media/desktop.png)

</div>

---

Small on purpose, but wired up like a grown-up app: environment-driven config, a
clean JSON API, a health check for uptime probes, and a real test suite. Perfect
as a first Flask project or a comfy skeleton to grow into something bigger.
Flask-y, not flaky.

## Demo

Type in the card and every stat updates the instant you pause — no reloads, no
buttons, just a debounced round-trip to the backend.

<p align="center">
  <img src="docs/media/desktop.png" alt="Live word stats on desktop" width="620"><br>
  <em>Live stats on desktop — characters, words, sentences, reading time and a reversed copy.</em>
</p>

<p align="center">
  <img src="docs/media/mobile.png" alt="The Flask Card App on a phone" width="260"><br>
  <em>The same card, fluid and legible on a phone.</em>
</p>

The card counting a paragraph live — characters, words, sentences, reading
time and a reversed copy, all in one glance:

![The card with live stats after analysing a paragraph](assets/demo.png)

## Features

- **Live stats** — a debounced call to the backend as you type, so numbers
  update the instant you pause.
- **Readability score** — a Flesch Reading Ease score (0–100) with a plain-
  English grade, from "Very easy" to "Very difficult".
- **Vocabulary insight** — unique-word and paragraph counts, plus the single
  most-used word surfaced for screen readers.
- **Real JSON API** — `POST /api/analyze` returns clean JSON, so the front-end
  is one polite `fetch` away from the data.
- **Health check** — `GET /healthz` returns `{"status": "ok"}` for load
  balancers, uptime pings and happy deploys.
- **Looks good in the dark** — respects your system light/dark preference out of
  the box, with a theme toggle that remembers your choice.
- **Responsive & accessible** — fluid card, real `<label>`s, focus rings, and an
  `aria-live` status region for screen readers.
- **Env-driven config** — host, port and debug all come from the environment, so
  the same code runs on your laptop and in production.
- **Search & social ready** — Open Graph and Twitter card tags, a canonical
  URL, an SVG favicon, plus `robots.txt` and `sitemap.xml` routes.
- **Fast & hardened** — long-lived immutable caching for static assets,
  preloaded CSS/JS, a deferred script, and sensible security headers on every
  response.
- **Tested** — a thorough pytest suite covers the analyser and every route,
  including edge cases, bad input and wrong HTTP methods.

## Quickstart

```bash
# 1. Clone the repo and hop in
git clone https://github.com/waleedsworld/flask-test-app.git
cd flask-test-app

# 2. Make a virtual environment (keeps your system Python tidy)
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install the one dependency
pip install -r requirements.txt

# 4. Fire it up
python app.py
```

Now open **http://127.0.0.1:5000** and start typing. That's the whole show.

> Only need **Python 3.9+** (happy all the way up to 3.14). No Python yet? Grab
> it from [python.org/downloads](https://www.python.org/downloads/).

### Configuration

Everything has a sensible default, but you can override via environment variables
(see [`.env.example`](.env.example)):

| Variable      | Default     | What it does                                 |
| ------------- | ----------- | -------------------------------------------- |
| `FLASK_DEBUG` | `0`         | Set to `1` for auto-reload + full tracebacks |
| `HOST`        | `127.0.0.1` | Use `0.0.0.0` to expose it on your network   |
| `PORT`        | `5000`      | Change the port it listens on                |

```bash
FLASK_DEBUG=1 PORT=8000 python app.py
```

## Usage

### The web card

Open the app, type into the textarea, and the stats update live as you pause.
Nothing to click.

### The API

```bash
curl -X POST http://127.0.0.1:5000/api/analyze \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello world. Flask rocks!"}'
```

```json
{
  "characters": 25,
  "characters_no_spaces": 22,
  "words": 4,
  "sentences": 2,
  "paragraphs": 1,
  "unique_words": 4,
  "longest_word": "Hello",
  "avg_word_length": 5.0,
  "top_word": "hello",
  "top_word_count": 1,
  "reading_seconds": 1,
  "readability": { "score": 99.1, "grade": "Very easy" },
  "reversed": "!skcor ksalF .dlrow olleH"
}
```

| Endpoint       | Method | Returns                                                  |
| -------------- | ------ | -------------------------------------------------------- |
| `/`            | GET    | The single-page card UI                                  |
| `/api/analyze` | POST   | Text statistics as JSON (`400` if `text` isn't a string) |
| `/healthz`     | GET    | `{"status": "ok"}` for uptime probes                     |
| `/robots.txt`  | GET    | Crawl rules pointing at the sitemap                      |
| `/sitemap.xml` | GET    | Minimal sitemap for the single page                      |

## Architecture

A single Flask process serves the page, the API and the health check. The browser
never reloads — `app.js` debounces your keystrokes and POSTs the text to
`/api/analyze`, then paints the JSON back into the card.

```mermaid
flowchart LR
    subgraph Browser
        UI["index.html<br/>textarea + card"]
        JS["app.js<br/>debounce + fetch"]
        CSS["style.css<br/>light / dark"]
        UI --- CSS
        UI --> JS
    end
    subgraph "Flask (app.py)"
        R1["GET /"]
        R2["POST /api/analyze"]
        R3["GET /healthz"]
        AN["analyze(text)"]
        R2 --> AN
    end
    JS -->|"POST JSON"| R2
    R2 -->|"stats JSON"| JS
    R1 -->|"render_template"| UI
```

The `analyze()` function is pure and dependency-free — it takes a string and
returns a dict of stats — which is why it's trivially unit-testable on its own.

## Project layout

```
flask-test-app/
├── app.py                  # Flask routes + the text analyser
├── requirements.txt        # just Flask
├── requirements-dev.txt    # test dependencies (pytest)
├── pytest.ini              # test configuration
├── .env.example            # optional config knobs
├── templates/
│   └── index.html          # the card UI
├── static/
│   ├── style.css           # styles (light + dark)
│   ├── app.js              # fetch-and-render glue
│   └── favicon.svg         # scalable app icon
├── docs/media/             # screenshots for this README
└── tests/
    ├── conftest.py         # shared app/client fixtures
    ├── test_app.py         # core smoke tests
    ├── test_analyze.py     # analyser unit tests
    └── test_api.py         # route + JSON API tests
```

## Running the tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

A thorough suite covering the analyser (word/sentence/character counts, reading
time, readability scoring, Unicode, edge cases) and every route (success paths,
SEO metadata, response headers, bad input, wrong HTTP methods and 404s). Green
is good.

## Live demo

Deploying soon — a hosted version is on the way. In the meantime the two minutes
above get it running locally.

## License

Released under the [MIT License](LICENSE) — do whatever makes you happy. Have fun
and count some words.
