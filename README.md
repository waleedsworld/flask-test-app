# Flask Card App 🚀

A tiny, tidy Flask app that turns a textarea into a live word lab. Type into
the card and it counts your **characters, words, unique words, sentences and
paragraphs**, estimates your **reading time**, scores how easy your writing is
to read, and hands you a cheeky **reversed** copy of whatever you wrote — all
without a single page reload.

It is small on purpose, but it is wired up like a grown-up app: environment-
driven config, a clean JSON API, a health check for uptime probes, and a real
test suite. Perfect as a first Flask project or a comfy skeleton to grow into
something bigger. Flask-y, not flaky.

![The Flask Card App on desktop](docs/media/desktop.png)

<p align="center">
  <img src="docs/media/mobile.png" alt="The Flask Card App on a phone" width="280">
</p>

## Why it's cool

- **Live stats** — a debounced call to the backend as you type, so numbers
  update the instant you pause.
- **Readability score** — a Flesch Reading Ease score (0–100) with a plain-
  English grade, from "Very easy" to "Very difficult".
- **Vocabulary insight** — unique-word and paragraph counts, plus the single
  most-used word surfaced for screen readers.
- **Real API** — `POST /api/analyze` returns clean JSON, so the front-end is
  just one polite `fetch` away from the data.
- **Health check** — `GET /healthz` returns `{"status": "ok"}` for load
  balancers, uptime pings and happy deploys.
- **Looks good in the dark** — respects your system light/dark preference out
  of the box.
- **Responsive & accessible** — fluid card, real `<label>`s, focus rings, and
  an `aria-live` status region for screen readers.
- **Search & social ready** — Open Graph and Twitter card tags, a canonical
  URL, an SVG favicon, plus `robots.txt` and `sitemap.xml` routes.
- **Fast & hardened** — long-lived immutable caching for static assets,
  preloaded CSS/JS, a deferred script, and sensible security headers on every
  response.
- **Tested** — a thorough pytest suite covers the analyser and every route,
  including edge cases, bad input and wrong HTTP methods.

## Prerequisites

You only need **Python 3.9+** (it is happy all the way up to 3.14). Check what
you have:

```bash
python3 --version
```

No Python yet? Grab it from [python.org/downloads](https://www.python.org/downloads/).

## Get it running (copy-paste friendly)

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

Now open **http://127.0.0.1:5000** and start typing. That's the whole show. 🎉

### Tweaking the settings (optional)

Everything has a sensible default, but you can override via environment
variables (see [`.env.example`](.env.example)):

| Variable      | Default     | What it does                                   |
| ------------- | ----------- | ---------------------------------------------- |
| `FLASK_DEBUG` | `0`         | Set to `1` for auto-reload + full tracebacks   |
| `HOST`        | `127.0.0.1` | Use `0.0.0.0` to expose it on your network     |
| `PORT`        | `5000`      | Change the port it listens on                  |

```bash
FLASK_DEBUG=1 PORT=8000 python app.py
```

## The API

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

## Running the tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

A thorough suite covering the analyser (word/sentence/character counts,
reading time, readability scoring, Unicode, edge cases) and every route
(success paths, SEO metadata, response headers, bad input, wrong HTTP methods
and 404s). Green is good.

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
└── tests/
    ├── conftest.py         # shared app/client fixtures
    ├── test_app.py         # core smoke tests
    ├── test_analyze.py     # analyser unit tests
    └── test_api.py         # route + JSON API tests
```

## Live demo

Deploying soon — a hosted version is on the way. In the meantime the two
minutes above get it running locally.

## License

MIT — do whatever makes you happy. Have fun and count some words. 🧮
