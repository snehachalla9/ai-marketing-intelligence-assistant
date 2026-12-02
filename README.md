# AI Marketing Intelligence Assistant

An AI-powered technical SEO auditing application that crawls websites, identifies SEO issues, calculates an overall SEO score, and generates actionable recommendations.

## 1. Features

- Website URL validation and normalization.
- Website crawling with a configurable page limit.
- Robots.txt compliance.
- Safe URL and redirect validation.
- Page title and meta description analysis.
- Broken internal link detection.
- H1 heading analysis.
- Image alt-text analysis.
- Structured data detection.
- Deterministic SEO scoring.
- AI-powered recommendations using Groq.
- Fallback recommendations when AI is unavailable.
- FastAPI backend and Streamlit dashboard.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Backend REST API |
| Streamlit | User interface |
| HTTPX | Asynchronous HTTP requests |
| BeautifulSoup | HTML parsing |
| Pydantic | Request and response validation |
| Groq API | AI-powered recommendations |
| Pytest | Automated testing |
| Ruff | Code quality and linting |

## 3. Project Structure

```text
ai-marketing-intelligence-assistant/
│
├── src/
│   ├── api/
│   │   └── routes.py
│   ├── crawler/
│   │   ├── url_policy.py
│   │   ├── fetcher.py
│   │   ├── robots.py
│   │   └── engine.py
│   ├── analyzers/
│   │   ├── metadata.py
│   │   ├── links.py
│   │   ├── broken_links.py
│   │   ├── headings.py
│   │   ├── images.py
│   │   └── structured_data.py
│   ├── scoring/
│   │   └── score.py
│   ├── ai/
│   │   └── recommendations.py
│   ├── models/
│   │   └── schemas.py
│   ├── config.py
│   └── main.py
│
├── frontend/
│   └── app.py
│
├── tests/
│   ├── unit/
│   └── integration/
│
├── README.md
├── RESULTS.md
├── DECISIONS.md
├── AI_USAGE.md
├── requirements.txt
├── pyproject.toml
├── .env.example
└── .gitignore
```

## 4. Installation

Clone the repository:

```bash
git clone <your-github-repository-url>
cd ai-marketing-intelligence-assistant
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 5. Environment Configuration

Create a `.env` file in the project root.

Configure your Groq API key and model using the variable names defined in `.env.example`.

Example:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Never commit your actual `.env` file or expose API keys publicly.

AI recommendations can use the application's fallback mechanism when AI is unavailable.

## 6. Running the Application

### Start the FastAPI backend

```bash
uvicorn src.main:app --reload
```

Backend:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

Health check:

```text
http://localhost:8000/health
```

### Start the Streamlit frontend

Open another terminal:

```bash
source venv/bin/activate
streamlit run frontend/app.py
```

Frontend:

```text
http://localhost:8501
```

Enter a website URL in the dashboard and start the SEO audit.

## 7. API Endpoint

### POST /api/audit

Accepts a website URL and returns a structured SEO audit report.

Example request:

```json
{
  "url": "https://www.postman.com/"
}
```

The response contains information such as:

- Website URL
- Number of pages crawled
- Internal link count
- Broken link count
- Overall SEO score
- Individual metric scores
- Page-level analysis
- Crawl errors
- AI recommendations

### Other endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check backend health |
| POST | `/api/audit` | Perform website SEO audit |

## 8. SEO Scoring

The application calculates the SEO score using Python-based deterministic logic.

| Metric | Maximum Points |
|---|---:|
| Metadata | 25 |
| Broken Links | 25 |
| H1 Headings | 15 |
| Image Alt Text | 15 |
| Structured Data | 20 |
| **Total** | **100** |

The LLM does not calculate or modify SEO scores. It generates recommendations based on the audit findings.

## 9. Automated Testing

Run the complete test suite:

```bash
pytest -v
```

Run tests with a concise summary:

```bash
pytest -q
```

Run lint checks:

```bash
ruff check src tests
```

The project currently has 83 passing automated tests.

## 10. Architecture

The application follows this workflow:

1. User submits a website URL through the Streamlit dashboard.
2. FastAPI validates the request.
3. The crawler checks URL safety and robots.txt rules.
4. The crawler fetches and extracts website information.
5. SEO analyzers evaluate metadata, links, headings, images, and structured data