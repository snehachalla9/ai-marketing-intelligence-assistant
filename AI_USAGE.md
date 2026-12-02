# AI Usage Report

## 1. AI Tools Used

I used ChatGPT as a development assistant during the project and Groq API for generating SEO recommendations inside the application.

ChatGPT helped with:
- Understanding the assignment requirements.
- Planning the project architecture.
- Debugging Python and API errors.
- Writing and reviewing parts of the implementation.
- Designing automated tests and documentation.

Groq AI is used to generate short, prioritized recommendations based on the SEO audit results.

## 2. How AI Was Used in the Application

The crawler collects website information and the Python analyzers calculate SEO metrics.

The scoring module calculates the overall SEO score using predefined weights.

Groq receives the calculated findings and generates actionable recommendations. It does not calculate or modify the SEO metrics or overall score.

A fallback recommendation mechanism is provided when AI is unavailable or generation fails.

## 3. AI Mistakes and How I Caught Them

### Mistake 1: Recommendations About Unmeasured SEO Factors

During testing, AI recommendations included suggestions about viewport and canonical tags, even though these factors were not among the metrics measured by the crawler.

**How I caught it:** I compared the recommendations with the actual metrics and findings produced by the application.

**Lesson:** AI recommendations must