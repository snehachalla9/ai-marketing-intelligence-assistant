# Engineering Decisions

## 1. Assumptions

- The application audits publicly accessible websites using HTTP or HTTPS.
- Each audit crawls a maximum of 10 pages by default to control execution time and resource usage.
- Only internal links are checked for broken-link status.
- A confirmed broken link is an internal link returning HTTP 4xx or 5xx. Link-check errors are reported separately.
- Title lengths of 30–60 characters and meta-description lengths of 70–160 characters are used as evaluation thresholds.
- The crawler respects robots.txt restrictions.
- Python calculates all SEO metrics and scores. The LLM generates recommendations only.

## 2. Important Design Choices

**1. Deterministic scoring**

I implemented SEO scoring in Python rather than asking an LLM to calculate metric values.

Reason: Deterministic calculations are reproducible, independently testable, and easier to verify.

**2. Limited and safe crawling**

I implemented URL validation, public-IP checks, redirect validation, timeouts, response-size limits, robots.txt handling, and a page limit.

Reason: These controls help prevent unsafe requests and keep crawling bounded.

**3. AI recommendations with fallback**

Groq generates prioritized recommendations from audit findings. If the API is unavailable or generation fails, the application uses fallback recommendations.

Reason: The core audit should remain useful even when an external AI service is unavailable.

## 3. Selection of Additional Metrics

The assignment required three metrics in addition to metadata and broken links.

| Metric | Business value | Measurement |
|---|---|---|
| H1 headings | Helps communicate the main page topic | A page passes when it contains exactly one non-empty H1 |
| Image alt attributes | Supports accessibility and image context | Measures the percentage of images containing an alt attribute; empty values are counted as present because they may be intentional for decorative images |
| Structured data | Helps search engines interpret page information | Checks for JSON-LD scripts containing valid JSON objects or arrays; this is not full Schema.org validation |

I selected these metrics to cover page structure, accessibility, and machine-readable content.

## 4. Ambiguities and Resolutions

- **Choice of additional metrics:** The brief did not prescribe the remaining three, so I selected H1 headings, image alt attributes, and JSON-LD structured data.
- **Crawl scope:** The brief did not specify a page limit, so I selected 10 pages by default.
- **Broken-link definition:** I interpreted broken links as internal HTTP 4xx/5xx responses. Network and link-check errors are kept separate from confirmed HTTP failures.
- **Crawl order:** I used breadth-first crawling to visit discovered internal pages until the page limit is reached.
- **JavaScript-rendered content:** I chose HTTP fetching and HTML parsing instead of browser automation. Dynamically rendered content may therefore be missed.
- **Decorative images:** Empty alt attributes can be valid for decorative images. The analyzer counts attribute presence, not whether every alt value is semantically appropriate.

## 5. Scoring Decision

The score is out of 100, using these weights:

| Metric | Weight |
|---|---:|
| Metadata | 25 |
| Broken internal links | 25 |
| H1 headings | 15 |
| Image alt attributes | 15 |
| Structured data | 20 |

The scoring module calculates each metric from analyzer results and adds the earned points.

Broken-link scoring is strict: confirmed broken links result in zero points for that metric. Unresolved link-check errors also prevent full credit and are reported separately. This reflects the assignment's zero-broken-links target, although proportional scoring could be considered in a future version.

## 6. Three Decisions I Would Revisit

1. **Crawl limit:** Support larger configurable crawl limits while controlling resource usage.
2. **Scoring model:** Revisit metric weights, strict broken-link scoring, and how non-applicable metrics should be handled.
3. **Crawl performance:** Explore concurrency, caching, and retry strategies without weakening URL safety or crawl limits.

