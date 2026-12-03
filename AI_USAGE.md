# AI Usage Report

## 1. AI Tools Used

I used two AI tools during this project:

- **ChatGPT:** Helped me understand the assignment, plan the architecture, debug Python code, identify edge cases, suggest test cases, review implementation, and improve documentation.
- **Groq API:** Used within the application to generate short, prioritized SEO recommendations from audit findings.

AI supported my development process, but I reviewed and tested the implementation rather than blindly accepting generated output.

## 2. How AI Is Used in the Application

The application separates objective SEO measurement from AI-generated recommendations.

1. The crawler fetches website pages.
2. Python analyzers extract metadata, internal links, headings, image alt attributes, and structured data.
3. Python calculates individual metric scores and the overall SEO score using predefined weights.
4. Groq receives audit findings and generates prioritized recommendations.
5. If AI generation fails, the application uses fallback recommendations.

**Important design decision:** The LLM does not calculate, modify, or determine the SEO scores. Scoring remains deterministic and independent of AI availability.

## 3. Two Cases Where AI Was Wrong or Less Useful

### Case 1: Suggestions Not Supported by Measured Findings

During testing, AI generated suggestions about viewport and canonical tags, although these were not among the metrics measured by my crawler.

**How I identified it:** I compared the generated recommendations against the actual audit metrics and findings.

**What I learned:** AI-generated suggestions should not automatically be treated as verified audit results. Recommendations need to be checked against the application's measured data.

### Case 2: Recommendations Were Too Generic

When recommendations were generated from aggregated audit results, they did not always identify the specific pages requiring attention.

**How I identified it:** I compared the generated recommendations with the individual page-level findings.

**What I would improve:** Include relevant affected URLs and their corresponding findings in the recommendation input so that the output becomes more specific and actionable.

## 4. What I Implemented and Verified Manually

I was responsible for implementing and verifying the core application logic, including:

- Website crawling and SEO analysis.
- Metric calculations and weighted scoring.
- Handling of HTTP errors and incomplete audit results.
- API integration and application workflow.
- Reviewing test failures and verifying fixes.

I also manually checked scoring calculations, API responses, and whether the final score remained independent of Groq's output.

These checks helped me ensure that the application's results were based on measurable findings rather than generated explanations.

## 5. What I Would Improve With One More Day

- Provide page-level context to improve recommendation quality.
- Add more tests for duplicate internal links and redirect/error handling.
- Improve reporting for inaccessible websites and incomplete crawls.
- Evaluate the application against additional product websites.
- Improve recommendation prioritization and report readability.

**My approach:** I used AI as a development assistant and recommendation generator, while keeping core analysis, scoring, testing, and verification under my control.
