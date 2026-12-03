# Engineering Decisions

## 1. Assumptions

- The application audits publicly accessible HTTP/HTTPS websites.
- Each audit crawls a maximum of 10 pages by default to control execution time and resource usage.
- Only internal links are checked for broken-link status.
- The crawler uses breadth-first search and respects `robots.txt`.
- Title lengths of 30–60 characters and meta-description lengths of 70–160 characters are evaluation thresholds, not universal SEO rules.
- The application uses HTTP fetching and HTML parsing; JavaScript-rendered content may not be detected.
- Python performs SEO analysis and scoring. The LLM generates recommendations only.

## 2. Key Design Decisions

**Deterministic scoring:** Python calculates metric values and the overall score instead of asking an LLM. This makes results reproducible, independently testable, and easier to verify.

**Safe, bounded crawling:** URL validation, public-IP checks, redirect validation, timeouts, response-size limits, `robots.txt` handling, and a page limit help reduce unsafe requests and excessive crawling.

**AI recommendations with fallback:** Groq generates prioritized recommendations from audit findings. If the API is unavailable or generation fails, fallback recommendations keep the audit usable.

**HTTP fetching instead of browser automation:** HTTP requests and HTML parsing keep the application lightweight. The trade-off is that dynamically rendered content may be missed.

## 3. Additional SEO Metrics

The assignment required three additional metrics beyond metadata and broken links.

| Metric | Reason | Measurement |
|---|---|---|
| H1 headings | Represents the main page topic | Passes when exactly one non-empty H1 is present |
| Image alt attributes | Supports accessibility and image context | Measures images containing an alt attribute; empty values can be appropriate for decorative images |
| JSON-LD structured data | Provides machine-readable page information | Checks JSON-LD scripts for valid JSON objects or arrays, not full Schema.org validity |

## 4. Scoring Decisions

The total score is out of 100.

| Metric | Weight | Reason |
|---|---:|---|
| Metadata | 25 | Search-result descriptions |
| Broken internal links | 25 | Navigation and crawl accessibility |
| H1 headings | 15 | Content structure |
| Image alt attributes | 15 | Accessibility and image context |
| Structured data | 20 | Machine-readable information |
| **Total** | **100** | |

- Metadata points are proportional to passed title and description checks.
- H1 and structured-data points are proportional to the number of pages passing their checks.
- Image points are based on alt-attribute coverage. Attribute presence does not guarantee descriptive quality.
- Confirmed HTTP 4xx/5xx failures and redirects explicitly marked as failed result in zero broken-link points.
- Network and DNS errors are reported separately and prevent full credit until they can be checked successfully.

## 5. Ambiguities and Resolutions

- **Additional metrics:** I selected H1, image alt attributes, and JSON-LD because the brief did not prescribe the remaining metrics.
- **Crawl size:** I selected 10 pages as the default to balance coverage and execution time.
- **Broken-link scope:** I limited checking to internal links to focus on the audited website.
- **Decorative images:** Empty alt attributes can be appropriate for decorative images, so attribute presence and descriptive quality are treated separately.
- **Structured data:** I check JSON validity rather than claiming complete Schema.org validation.

## 6. Decisions to Revisit

1. **Crawl coverage:** Support configurable page limits and evaluate larger websites.
2. **Scoring:** Revisit metric weights, strict broken-link scoring, and handling of metrics that do not apply.
3. **Performance:** Add shared link-result caching and optimize repeated checks without weakening URL safety.
