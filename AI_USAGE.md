# AI Usage Report

## 1. AI Tools Used

I used ChatGPT as a development assistant and the Groq API for generating SEO recommendations in the application.

ChatGPT helped me:
- Understand the assignment requirements and plan the architecture.
- Debug Python, API, and integration issues.
- Review implementation logic and suggest test cases.
- Improve project documentation.

Groq AI generates short, prioritized recommendations from the SEO audit findings.

## 2. How AI Was Used in the Application

The crawler collects website information, and Python analyzers extract SEO metrics.

The scoring module calculates the five metric scores and the overall score using predefined weights. These calculations are deterministic and are not performed by the LLM.

Groq receives audit findings and generates recommendations. If the API key is missing or AI generation fails, the application uses fallback recommendations.

## 3. AI Mistakes and How I Caught Them

### Mistake 1: Recommendations About Unmeasured SEO Factors

During testing, AI recommendations included suggestions about viewport and canonical tags, although these factors were not measured by my crawler.

**How I caught it:** I compared the AI recommendations with the actual metrics and findings returned by the application.

**Correction and lesson:** I identified that recommendations should be based on information the crawler actually collects. I learned that AI-generated output must be checked against application data rather than accepted blindly.

### Mistake 2: AI Recommendations Were Too Generic

The recommendation approach used aggregated audit results, which limited the context available to the AI. As a result, recommendations could lack specific page-level details.

**How I identified the limitation:** I reviewed the generated recommendations alongside the individual page audit results and noticed that the output did not always identify which pages needed attention.

**Lesson:** AI recommendations become more useful when they receive relevant page-level findings, not just overall totals. I would improve the prompt by providing the most important affected URLs and their measured SEO issues.

## 4. Work I Completed and Verified Manually

I manually reviewed the crawler output, checked the scoring formulas and compared individual metric points with the final SEO score.

I also examined test failures, checked API responses and verified that the application uses Python for metric calculations while AI is restricted to recommendation generation.

I did this because correctness of the audit results is more important than simply producing convincing AI-generated text.

## 5. What I Would Improve With One More Day

With one additional day, I would:
- Improve recommendation quality using page-level findings.
- Add more tests for duplicate internal links and HTTP error responses.
- Improve handling of inaccessible websites and incomplete crawls.
- Test the application against more websites and compare the results.
- Improve the clarity of audit reports and recommendations.