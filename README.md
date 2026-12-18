<div align="center">

# 💬 Gemini Sentiment Analyzer

**Arabic & English sentiment analysis web app powered by Google Gemini structured output.**

[![CI](https://github.com/WhisperVoidXAI/gemini-sentiment-analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/WhisperVoidXAI/gemini-sentiment-analyzer/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/flask-3.x-black)
![License](https://img.shields.io/badge/license-MIT-green)

</div>

---

## Overview

Type any text and the app classifies it as **positive**, **negative** or **neutral**, with a
**confidence score** and a **one-sentence explanation** written in the same language as the input.

Instead of parsing free text from the model, the app uses Gemini's **JSON schema mode**: the response
is validated against a Pydantic model, so the UI never receives a malformed answer.

## Features

- 🌍 Arabic and English input, right-to-left UI
- 🧱 Structured output (`sentiment`, `confidence`, `explanation`) validated with Pydantic
- 🛡️ Input validation, length limits and clear JSON errors (`400`, `413`, `502`, `503`)
- ❤️ `/health` endpoint for uptime checks
- 🧪 Test suite with a fake analyzer — no API key or network needed to run tests
- 🐳 Dockerfile + Gunicorn for production, GitHub Actions CI (ruff + pytest)

## Architecture

```
Browser ──POST /api/analyze──► Flask blueprint (validation, errors)
                                      │
                                      ▼
                           Analyzer protocol ──► GeminiAnalyzer (google-genai, JSON schema)
                                      │
                                      ▼
                           SentimentResult (Pydantic) ──► JSON response
```

```
gemini-sentiment-analyzer/
├── sentiment_analyzer/
│   ├── __init__.py      # create_app() application factory
│   ├── analyzer.py      # Gemini client, prompt, result schema
│   ├── config.py        # Settings from environment / .env
│   ├── routes.py        # Web page, /health and /api/analyze
│   ├── templates/       # index.html (RTL)
│   └── static/          # style.css, app.js
├── tests/               # pytest suite
├── run.py               # development server
├── Dockerfile
└── requirements*.txt
```

## Quick start

```bash
git clone https://github.com/WhisperVoidXAI/gemini-sentiment-analyzer.git
cd gemini-sentiment-analyzer
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                 # then put your GEMINI_API_KEY in .env
python run.py
```

Open <http://127.0.0.1:5000>.

### Configuration

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` | — | Key from [Google AI Studio](https://aistudio.google.com/apikey) (required) |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Any Gemini model that supports JSON output |
| `MAX_TEXT_LENGTH` | `5000` | Maximum characters per request |

### Docker

```bash
docker build -t sentiment-analyzer .
docker run -p 8000:8000 --env-file .env sentiment-analyzer
```

## API

`POST /api/analyze`

```json
{ "text": "الخدمة كانت رائعة والتوصيل سريع جدًا" }
```

```json
{ "sentiment": "positive", "confidence": 0.95, "explanation": "النص يعبّر عن رضا واضح عن الخدمة والتوصيل." }
```

| Status | Meaning |
|---|---|
| `400` | Missing/empty `text` or body is not a JSON object |
| `413` | Text longer than `MAX_TEXT_LENGTH` |
| `502` | Gemini failed or returned an invalid response |
| `503` | `GEMINI_API_KEY` is not configured |

## Development

```bash
pip install -r requirements-dev.txt
ruff check .
pytest
```

## Roadmap

- Batch analysis from CSV upload
- Aspect-based sentiment (price, quality, delivery…)
- Response caching for repeated texts

## License

[MIT](LICENSE)

---

<div dir="rtl">

### نبذة بالعربية

تطبيق ويب لتحليل مشاعر النصوص العربية والإنجليزية باستخدام Gemini. يعرض التصنيف (إيجابي / سلبي / محايد)
مع نسبة الثقة وجملة تفسيرية، ويعتمد على مخرجات JSON منظّمة يتم التحقق منها، مع اختبارات آلية وDocker.

</div>
