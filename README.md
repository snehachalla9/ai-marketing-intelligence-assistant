# AI Marketing Intelligence Assistant

**An AI-powered technical SEO auditing platform that crawls product websites, identifies SEO issues, calculates a deterministic SEO score, and generates actionable recommendations.**

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B.svg)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/Tests-84%20Passed-success.svg)](#testing)

**Repository:** https://github.com/snehachalla9/ai-marketing-intelligence-assistant

---

## 1. Project Overview

Marketing teams need to understand whether their product websites are technically optimized for search engines. Manually checking every page for metadata, broken links, heading structure, image accessibility, and structured data can be time-consuming.

The AI Marketing Intelligence Assistant automates this process.

Users provide a website URL, and the application crawls a limited number of publicly accessible pages, extracts SEO signals, evaluates five technical SEO metrics, and produces an overall score with prioritized recommendations.

The central engineering principle is:

> **Python is responsible for crawling, measurement, and scoring. AI is used only to interpret findings and generate recommendations.**

This separation ensures that reported metric values and the overall score are based on measurable results rather than AI-generated estimates.

## 2. Key Features

- **Website crawling:** Breadth-first crawling of internal pages with configurable page limits.
- **SEO metadata analysis:** Extracts page titles and meta descriptions and evaluates their character lengths.
- **Broken internal link detection:** Identifies internal links returning HTTP 4xx and 5xx responses, as well as redirects explicitly identified as failed, and records their source pages.
- **Heading analysis:** Evaluates H1 presence and heading structure.
- **Image analysis:** Measures image alt-attribute coverage and identifies missing or empty attributes.
- **Structured data analysis:** Detects JSON-LD structured data.
- **Deterministic SEO scoring:** Calculates an overall score using Python-based metric results and configured weights.
- **AI-powered recommendations:** Uses Groq to generate prioritized, actionable suggestions from audit findings.
- **Fallback handling:** Preserves audit functionality when AI recommendations are unavailable.
- **REST API:** Exposes the audit functionality through FastAPI with structured JSON responses.
- **Interactive interface:** Provides a Streamlit frontend for submitting websites and reviewing audit results.
- **Automated testing:** Includes unit and integration tests for important application behavior.

## 3. Five SEO Metrics

The application reports two mandatory metrics from the assignment and three additional metrics selected for their relevance to marketing teams.

| Metric | What is measured | Business value |
|---|---|---|
| Title and Meta Description | Presence and character lengths of page titles and meta descriptions | Improves search-result presentation and relevance |
| Broken Internal Links | Internal links returning HTTP 4xx/5xx responses or explicitly failed redirects, with their source pages | Helps users and search crawlers navigate the website |
| H1 Headings | H1 presence and heading structure | Improves content organization and page clarity |
| Image Alt Attributes | Image alt-attribute coverage | Supports accessibility and provides image context |
| Structured Data | Presence of JSON-LD structured data | Helps search engines interpret page information |

### Measurement and thresholds

- **Metadata:** Titles should contain 30–60 characters; meta descriptions should contain 70–160 characters.
- **Broken links:** The target is zero confirmed broken internal links. Failed redirects explicitly marked as broken are also treated as confirmed failures. Network and DNS errors are reported separately for review.
- **H1 headings:** Evaluated using the application's heading-analysis rules.
- **Image alt attributes:** Measures alt-attribute coverage. Empty alt attributes are counted as present because they can be correct for decorative images. The presence of an attribute does not guarantee that its text is meaningful.
- **Structured data:** Evaluated by detecting JSON-LD structured data.

The additional metric thresholds and scoring rules are implemented in the analyzer and scoring modules.

## 4. SEO Scoring Methodology

The overall SEO score is calculated by Python using weighted metric scores.

| Metric | Weight |
|---|---:|
| Title and Meta Description | 25 |
| Broken Internal Links | 25 |
| H1 Headings | 15 |
| Image Alt Attributes | 15 |
| Structured Data | 20 |
| **Total** | **100** |

Each analyzer produces measurable findings. The scoring module converts these findings into metric scores and combines them into the overall score.

**Important design decision:** The LLM never calculates or modifies the metric values or overall score. This keeps the evaluation deterministic and makes the scoring logic independently testable.

## 5. Crawling and Security

Website crawling involves handling untrusted URLs and external HTTP responses. The crawler therefore incorporates safeguards to reduce unsafe or excessive requests.

Implemented protections include:

- Accepts HTTP and HTTPS URLs.
- Rejects localhost, private, loopback, and link-local destinations.
- Validates resolved public IP addresses.
- Checks destinations again when following redirects.
- Uses controlled manual redirects with a maximum redirect limit.
- Applies request timeouts and response-size limits.
- Restricts processing to HTML responses.
- Respects robots.txt crawling rules.
- Limits the default crawl to 10 pages.
- Avoids repeatedly crawling redirected destination URLs.

These controls help keep crawling bounded and reduce the risk of accessing unintended internal network resources.

## 6. AI Integration

Groq is used to generate short, prioritized recommendations based on the SEO findings.

The application separates responsibilities:

| Component | Responsibility |
|---|---|
| Python analyzers | Extract and measure SEO information |
| Scoring module | Calculate metric scores and overall score |
| Groq LLM | Generate prioritized recommendations |
| Fallback logic | Provide recommendations when AI is unavailable |

The application does not send raw HTML to the LLM for scoring. Recommendations are grounded in the findings supplied by the application.

AI output is treated as advisory rather than authoritative. Recommendations must be checked against the actual audit findings.

## 7. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core application logic |
| FastAPI | REST API |
| Streamlit | User interface |
| HTTPX | HTTP requests and website fetching |
| BeautifulSoup | HTML parsing |
| Groq | AI-powered recommendations |
| Pytest | Automated testing |
| Respx | HTTP mocking in tests |
| Ruff | Code quality and linting |

## 8. Project Architecture

```text
ai-marketing-intelligence-assistant/
│
├── src/
│   ├── api/
│   │   └── routes.py
│   │
│   ├── crawler/
│   │   ├── url_policy.py
│   │   ├── fetcher.py
│   │   ├── robots.py
│   │   └── engine.py
│   │
│   ├── analyzers/
│   │   ├── metadata.py
│   │   ├── links.py
│   │   ├── broken_links.py
│   │   ├── headings.py
│   │   ├── images.py
│   │   └── structured_data.py
│   │
│   ├── scoring/
│   │   └── score.py
│   │
│   ├── ai/
│   │   └── recommendations.py
│   │
│   ├── models/
│   │   └── schemas.py
│   │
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
└── .env.example
```

### Audit workflow

```text
User enters website URL
         |
         v
    FastAPI API
         |
         v
   URL validation
         |
         v
  Website crawler
         |
         v
   HTML extraction
         |
         v
    SEO analyzers
         |
         v
  Deterministic scoring
         |
         v
 AI recommendations
         |
         v
Structured audit response
         |
         v
   Streamlit results
```

## 9. Installation and Setup

### Prerequisites

- Python 3.10 or later
- pip
- Groq API key for AI-generated recommendations

### Clone the repository

```bash
git clone https://github.com/snehachalla9/ai-marketing-intelligence-assistant.git

cd ai-marketing-intelligence-assistant
```

### Create a virtual environment

```bash
python3 -m venv venv

source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure environment variables

Copy the example environment file:

```bash
cp .env.example .env
```

Add your Groq API key to `.env` using the variable documented in `.env.example`.

Do not commit `.env` or expose API keys in the repository.

## 10. Running the Application

The application uses a FastAPI backend and a Streamlit frontend.

### Start the FastAPI backend

```bash
uvicorn src.main:app --reload
```

The API runs at:

`http://localhost:8000`

API documentation:

`http://localhost:8000/docs`

Health check:

`http://localhost:8000/health`

### Start the Streamlit frontend

Open a second terminal:

```bash
source venv/bin/activate

streamlit run frontend/app.py
```

Open the local URL displayed by Streamlit, usually:

`http://localhost:8501`

## 11. API Usage

### Audit endpoint

**POST** `/api/audit`

The endpoint accepts a website URL and returns a structured SEO audit response.

Example request:

```json
{
  "url": "https://stripe.com/",
  "max_pages": 10
}
```

The response contains audit information, including the overall score, metric results, page-level findings, crawl information, and AI recommendations.

The API also provides clear error responses for invalid requests and unsuccessful audit operations.

Interactive API documentation is available at `/docs`.

## 12. Testing and Code Quality

Automated tests cover important application behavior, including:

- URL validation and crawling.
- HTML and SEO metadata extraction.
- Internal link analysis.
- Image alt-attribute analysis.
- Heading and structured data analysis.
- Scoring behavior.
- Redirect handling and edge cases.
- API behavior.

Run the complete test suite:

```bash
pytest -q
```

Latest verified test result:

```text
84 passed, 1 warning
```

Run Ruff:

```bash
ruff check src tests frontend
```

Compile the frontend:

```bash
python -m py_compile frontend/app.py
```

The test suite uses mocked HTTP responses where appropriate, helping validate behavior without depending entirely on external websites.

## 13. Sample Audit Results

The application was tested against Stripe's website:

**Website:** https://stripe.com/

**Crawl configuration:** Maximum 10 pages.

| Result | Value |
|---|---:|
| Pages crawled | 10 |
| Internal link occurrences | 1,282 |
| Confirmed broken links | 0 |
| Overall SEO score | **79/100** |

### Metric scores

| Metric | Score |
|---|---:|
| Metadata | 16.25/25 |
| Broken Links | 25/25 |
| H1 Headings | 9/15 |
| Image Alt Attributes | 14.85/15 |
| Structured Data | 14/20 |

The audit also identified metadata improvements, heading structure issues, image alt-attribute cases requiring review, and pages without detected JSON-LD.

The 79/100 score represents one audit run with a 10-page crawl limit. Results may vary depending on website content, crawl scope, and external responses.

More detailed findings and the audit interpretation are documented in [RESULTS.md](RESULTS.md).

## 14. Engineering Decisions and AI Usage

This project emphasizes engineering judgment and independent verification.

- **DECISIONS.md:** Documents assumptions, ambiguous requirements, design choices, scoring decisions, and three decisions that could be revisited.
- **AI_USAGE.md:** Documents the AI tools used, specific AI mistakes, how those mistakes were identified, manual verification, and possible improvements.

The main design decision is to keep SEO measurement and scoring independent of the LLM. AI recommendations are useful only when grounded in actual application findings.

## 15. Current Scope and Limitations

The application is designed as a bounded technical SEO audit tool, not a complete SEO ranking platform.

Current limitations include:

- Crawling is limited to a configurable number of pages, with a default of 10.
- Analysis is based on fetched HTML; JavaScript-rendered content may not be fully represented.
- External websites may restrict crawling or return inconsistent responses.
- Audit results represent the pages successfully crawled during a particular run.
- Empty image alt attributes require contextual interpretation.
- AI recommendations may need manual verification.

These limitations are documented to make the audit results easier to interpret and to avoid presenting incomplete findings as definitive conclusions.

## 16. Future Improvements

Potential improvements include:

- More advanced page-level recommendation prioritization.
- Improved handling of inaccessible websites and incomplete crawls.
- Additional tests for HTTP error responses and duplicate links.
- Broader evaluation across different product websites.
- More detailed reporting and historical audit comparisons.

---

**Built as an engineering assignment demonstrating web crawling, technical SEO analysis, deterministic scoring, API development, automated testing, and responsible AI integration.**

## Demo Video

Watch the complete project demonstration:

▶️ **[Watch AI Marketing Intelligence Assistant Demo](https://drive.google.com/file/d/1zFd7sMCiD4GpA5trSZducmmDRsew3tT1/view?usp=drive_link)**

The demo covers:

- Website URL submission and crawling.
- Analysis of five technical SEO metrics.
- Deterministic SEO score calculation.
- Page-level audit findings.
- AI-powered prioritized recommendations.
- FastAPI backend and application workflow.
