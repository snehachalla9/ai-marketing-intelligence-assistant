# AI Usage Report

## 1. AI Tools Used

I used two AI tools during this project:

- **ChatGPT:** Assignment understanding, architecture planning, Python debugging, test-case suggestions, code review, and documentation improvement.
- **Groq API:** Generating short, prioritized SEO recommendations inside the application.

AI tools supported development, but I reviewed and verified the resulting implementation.

## 2. How AI Is Used in the Application

The application separates measurement from recommendation generation:

1. The crawler fetches website pages.
2. Python analyzers extract metadata, links, headings, image attributes, and structured data.
3. The Python scoring module calculates the five metric scores and overall SEO score.
4. Groq receives audit findings and generates prioritized recommendations.
5. Fallback recommendations are used if AI generation is unavailable or fails.

**Important:** The LLM does not calculate or modify SEO metric values or the overall score.

## 3. Two Cases Where AI Was Wrong or Less Useful

### Case 1: Recommendations About Unmeasured Factors

During testing, AI recommendations included viewport and canonical-tag suggestions even though these factors were not measured by the crawler.

**How I noticed:** I compared the recommendations with the actual metrics and findings returned by the application.

**Lesson:** AI recommendations must be grounded in measured application data. I learned not to accept generated suggestions without verification.

### Case 2: Recommendations Were Too Generic

When the recommendation process used aggregated audit results, the AI did not always identify the specific pages that needed attention.

**How I noticed:** I compared the generated recommendations with individual page-level audit results.

**Lesson:** Page-level findings provide more useful context. I would improve the recommendation prompt by supplying important affected URLs and their measured SEO issues.

## 4. Work I Verified Manually

I manually:

- Reviewed crawler output and extracted SEO findings.
- Checked scoring formulas and metric weights.
- Compared individual metric points with the final overall score.
- Examined test failures and verified fixes.
- Checked API responses and invalid-request behavior.
- Verified that Python performs measurement and scoring independently of the LLM.

I did this because correctness and reproducibility are more important than convincing AI-generated output.

## 5. What I Would Improve With One More Day

- Improve recommendations using relevant page-level findings.
- Add more tests for duplicate internal links and HTTP error responses.
- Improve handling of inaccessible websites and incomplete crawls.
- Evaluate the application against more product websites.
- Improve report clarity and recommendation prioritization.

**My approach:** Use AI to accelerate development and communicate findings, but rely on application logic, tests, and manual verification for correctness.
