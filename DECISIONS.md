# Engineering Decisions

## 1. Assumptions

- The application audits publicly accessible websites.
- Only HTTP and HTTPS URLs are supported.
- A maximum of 10 pages are crawled per audit to control execution time and resource usage.
- Only internal links are checked for broken-link status.
- A broken link is defined as an internal link returning an HTTP 4xx or 5xx response.
- Title length of 30–60 characters and meta description length of 70–160 characters are used as evaluation thresholds.
- Robots.txt restrictions must be respected.
- AI generates recommendations only. All SEO metrics and scores are calculated using Python.

## 2. Important Design Choices

### Choice 1: Deterministic SEO Scoring

I implemented scoring using Python rather than asking an LLM to calculate the score.

**Reason:** This makes scores consistent, reproducible and easier to test.

### Choice 2: Limited and Safe Crawling

I implemented URL validation, private-IP checks, redirect validation, response-size limits, timeouts, robots.txt handling and a maximum page limit.

**Reason:** These controls reduce unnecessary resource usage and help protect the application from unsafe URL requests.

### Choice 3: AI Recommendations with Fallback

Groq generates prioritized recommendations based on calculated audit findings. If AI generation fails or is unavailable, the application provides fallback recommendations.

**Reason:** The core SEO audit should continue working even when the external AI service is unavailable.

## 3. Selection of the Three Additional Metrics

The assignment required two mandatory metrics and three additional metrics. I selected:

| Metric | Business value | Measurement and good/bad condition |
|---|---|---|
| H1 heading structure | Helps search engines and visitors understand the main topic of a page. | Checks whether each page has exactly one non-empty H1. One valid H1 is good; missing or multiple H1 headings need improvement. |
| Image alt-text coverage | Improves image accessibility and helps search engines understand images. | Calculates the percentage of images with non-empty alt text. Complete coverage is good; missing alt text needs improvement. |
| Structured data | Helps search engines interpret page content and may support rich search results. | Checks whether a page contains valid JSON-LD syntax. Valid JSON-LD is good; missing or invalid JSON-LD needs improvement. |

These metrics were selected because they cover page structure, accessibility and search-engine understanding.

## 4. Ambiguities in the Assignment

Some requirements needed interpretation:

- **Top five metrics:** The brief specified two mandatory metrics but did not prescribe the other three. I selected H1 structure, image alt-text coverage and structured data.
- **Crawl scope:** The brief did not specify how many pages to crawl. I selected a limit of 10 pages.
- **Broken links:** I interpreted broken links as internal links returning HTTP 4xx or 5xx responses. Network errors are not confirmed HTTP broken links.
- **Page selection:** I used a breadth-first crawling approach, visiting discovered internal pages until the page limit is reached.
- **Metadata thresholds:** I used the specified title and description length ranges as evaluation thresholds.
- **JavaScript-rendered content:** The crawler uses HTTP responses and HTML parsing rather than a browser engine, so dynamically rendered content may not be detected.

## 5. Scoring Decision

The five metrics have weights of 25, 25, 15, 15 and 20 points, respectively.

Broken-link scoring is strict: the application awards all 25 points only when there are no confirmed broken links or unresolved link-check errors. Any confirmed broken link results in zero points for this metric.

I chose this approach because the assignment explicitly defines zero broken links as the passing condition. However, proportional scoring could represent the severity of different numbers of broken links more gradually.

## 6. Three Decisions to Revisit

1. **Crawl limit:** Make the maximum page count configurable for larger websites.
2. **Scoring model:** Revisit metric weights, strict broken-link scoring and how metrics that do not apply to a website should be handled.
3. **Crawl performance:** Improve concurrency, caching and retry handling while preserving safe crawling rules.

## 7. Development History

The initial project implementation was committed in one go. Subsequent improvements will be recorded as separate commits with meaningful messages so the development history accurately reflects the changes made.