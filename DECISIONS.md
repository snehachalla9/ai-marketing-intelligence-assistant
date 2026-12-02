# Engineering Decisions

## 1. Assumptions

- The application audits publicly accessible websites.
- Only HTTP and HTTPS URLs are supported.
- The crawler visits a maximum of 10 pages per audit to control execution time and resource usage.
- Only internal links are checked for broken-link status.
- A broken link is defined as an internal link returning an HTTP 4xx or 5xx response.
- SEO thresholds are based on commonly used metadata length guidelines: titles of 30–60 characters and meta descriptions of 70–160 characters.
- Robots.txt restrictions must be respected.
- AI is used only to generate recommendations. SEO metrics and scores are calculated by application code.

## 2. Important Design Choices

### Choice 1: Deterministic SEO Scoring

I implemented scoring using Python rather than asking an LLM to calculate the score.

**Reason:** This makes scores consistent, reproducible, and easier to test.

### Choice 2: Limited and Safe Crawling

I used a maximum page limit, URL validation, private-IP checks, redirect validation, response-size limits, timeouts, and robots.txt handling.

**Reason:** These controls help reduce unnecessary resource usage and protect the application from unsafe URL requests.

### Choice 3: AI Recommendations with Fallback

Groq generates prioritized recommendations based on the calculated audit findings. If AI generation fails or is unavailable, the application provides basic fallback recommendations.

**Reason:** The core SEO audit should continue working even when the external AI service is unavailable.

## 3. Three Decisions to Revisit

1. **Crawl limit:** Increase the maximum page count or make it configurable for larger websites.
2. **Scoring model:** Revisit metric weights and how unavailable metrics, such as websites without images, should be scored.
3. **Crawl performance:** Improve concurrency, caching, and retry handling for large websites while preserving safe crawling rules.