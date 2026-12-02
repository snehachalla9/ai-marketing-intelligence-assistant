
import html

import pandas as pd
import requests
import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Marketing Intelligence Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown(
    """
    <style>
    .main {
        background-color: #0b1120;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }

    .hero {
        padding: 25px;
        border-radius: 15px;
        background: linear-gradient(120deg, #172554, #111827);
        border: 1px solid #263b63;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: #ffffff;
        font-size: 32px;
        margin-bottom: 8px;
    }

    .hero p {
        color: #cbd5e1;
        font-size: 15px;
    }

    .metric-card {
        background-color: #172033;
        border: 1px solid #29364d;
        border-radius: 12px;
        padding: 18px;
        min-height: 125px;
    }

    .metric-name {
        color: #aab8cf;
        font-size: 14px;
    }

    .metric-value {
        color: #ffffff;
        font-size: 27px;
        font-weight: bold;
        margin-top: 10px;
    }

    .recommendation {
        background-color: #172033;
        border-left: 4px solid #38bdf8;
        border-radius: 8px;
        padding: 14px;
        margin-bottom: 12px;
        color: #e2e8f0;
    }

    .section-heading {
        color: #e2e8f0;
        font-size: 22px;
        font-weight: 600;
        margin-top: 20px;
        margin-bottom: 15px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    """
    <div class="hero">
        <h1>AI Marketing Intelligence Assistant</h1>
        <p>
            CODE INTELLIGENCE · TECHNICAL SEO AUDIT ·
            AI-POWERED RECOMMENDATIONS
        </p>
        <p>
            Analyze website SEO performance, identify technical
            issues, and discover actionable improvements.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

API_URL = "http://127.0.0.1:8000/api/audit"


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def get_status_icon(status):
    icons = {
        "pass": "✅",
        "fail": "❌",
        "warning": "⚠️",
        "needs_review": "🔍",
        "missing": "❌",
    }

    return icons.get(status, "ℹ️")


def display_metric_card(name, metric):
    earned = metric.get("earned_points", 0)
    possible = metric.get("possible_points", 0)
    percentage = metric.get("percentage", 0)
    status = metric.get("status", "unknown")

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-name">{name}</div>
            <div class="metric-value">
                {earned}/{possible}
            </div>
            <div style="color:#94a3b8; margin-top:5px;">
                {percentage}% · {get_status_icon(status)} {status.title()}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# WEBSITE INPUT
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">Website SEO Analysis</div>',
    unsafe_allow_html=True,
)

with st.form("audit_form"):
    website_url = st.text_input(
        "Enter website URL",
        placeholder="https://example.com",
    )

    submitted = st.form_submit_button(
        "🚀 Analyze Website",
        width="stretch",
        type="primary",
    )


# --------------------------------------------------
# RUN AUDIT
# --------------------------------------------------

if submitted:

    if not website_url.strip():
        st.error("Please enter a website URL.")

    else:
        try:
            with st.spinner(
                "Crawling website and analyzing SEO performance..."
            ):
                response = requests.post(
                    API_URL,
                    json={"url": website_url.strip()},
                    timeout=180,
                )

            if response.status_code == 200:
                st.session_state["audit_result"] = response.json()

            elif response.status_code == 422:
                st.error(
                    "Invalid URL. Enter a valid HTTP or HTTPS website URL."
                )

            else:
                try:
                    error_detail = response.json().get(
                        "detail",
                        "The audit request failed.",
                    )
                except ValueError:
                    error_detail = "The audit request failed."

                st.error(f"Audit failed: {error_detail}")

        except requests.exceptions.ConnectionError:
            st.error(
                "Cannot connect to the FastAPI backend. "
                "Start the backend using uvicorn src.main:app --reload."
            )

        except requests.exceptions.Timeout:
            st.error(
                "The audit took too long. Try a smaller or faster website."
            )

        except requests.exceptions.RequestException as exc:
            st.error(f"Request error: {exc}")


# --------------------------------------------------
# DISPLAY AUDIT RESULTS
# --------------------------------------------------

audit = st.session_state.get("audit_result")


if audit:

    st.divider()

    st.markdown(
        '<div class="section-heading">Overall SEO Performance</div>',
        unsafe_allow_html=True,
    )

    # Overall score
    score = audit.get("overall_score", 0)
    max_score = audit.get("max_score", 100)

    score_col, details_col = st.columns([1, 2])

    with score_col:
        st.metric(
            "Overall SEO Score",
            f"{score}/{max_score}",
        )

        st.progress(
            max(0.0, min(float(score) / max(max_score, 1), 1.0))
        )

    with details_col:
        st.write(f"**Website:** {audit.get('start_url', '')}")
        st.write(f"**Pages crawled:** {audit.get('pages_crawled', 0)}")
        st.write(f"**Maximum pages:** {audit.get('max_pages', 0)}")
        st.write(
            f"**Internal link occurrences:** "
            f"{audit.get('total_internal_links', 0)}"
        )
        st.write(
            f"**Confirmed broken links:** "
            f"{audit.get('total_broken_links', 0)}"
        )

    # --------------------------------------------------
    # SEO METRIC CARDS
    # --------------------------------------------------

    st.markdown(
        '<div class="section-heading">SEO Metrics</div>',
        unsafe_allow_html=True,
    )

    metrics = audit.get("metrics", {})

    metric_names = {
        "metadata": "Metadata",
        "broken_links": "Broken Links",
        "headings": "H1 Headings",
        "images": "Image Alt Text",
        "structured_data": "Structured Data",
    }

    metric_items = list(metric_names.items())

    columns = st.columns(5)

    for column, (key, display_name) in zip(columns, metric_items):
        with column:
            display_metric_card(
                display_name,
                metrics.get(key, {}),
            )

    # --------------------------------------------------
    # AI RECOMMENDATIONS
    # --------------------------------------------------

    st.markdown(
        '<div class="section-heading">AI-Powered Recommendations</div>',
        unsafe_allow_html=True,
    )

    ai_data = audit.get("ai_recommendations", {})

    ai_status = ai_data.get("status", "unknown")

    if ai_status == "generated":
        st.success("AI recommendations generated successfully.")

    elif ai_status == "fallback":
        st.warning(
            "AI recommendations are unavailable. "
            "Showing rule-based recommendations instead."
        )

    else:
        st.info(ai_data.get("message", "AI recommendations are unavailable."))

    recommendations = ai_data.get("recommendations", [])

    if recommendations:

        for index, recommendation in enumerate(recommendations, start=1):
            safe_recommendation = html.escape(str(recommendation))
            st.markdown(
                f"""
                <div class="recommendation">
                    <strong>Priority {index}</strong><br>
                    {safe_recommendation}
                </div>
                """,
                unsafe_allow_html=True,
            )

    else:
        st.info("No recommendations are available.")

    # --------------------------------------------------
    # PAGE-LEVEL RESULTS
    # --------------------------------------------------

    st.markdown(
        '<div class="section-heading">Page-Level SEO Analysis</div>',
        unsafe_allow_html=True,
    )

    pages = audit.get("pages", [])

    if pages:

        page_options = [
            page.get("url", f"Page {index + 1}")
            for index, page in enumerate(pages)
        ]

        selected_page_url = st.selectbox(
            "Select a page",
            page_options,
        )

        selected_page = next(
            (
                page
                for page in pages
                if page.get("url") == selected_page_url
            ),
            pages[0],
        )

        metadata = selected_page.get("metadata", {})
        headings = selected_page.get("headings", {})
        images = selected_page.get("images", {})
        structured_data = selected_page.get("structured_data", {})

        with st.expander("Title and Meta Description", expanded=True):

            title = metadata.get("title", {})
            description = metadata.get("meta_description", {})

            st.write(
                f"**Title:** {title.get('value', 'Missing')}"
            )
            st.write(
                f"**Title length:** {title.get('length', 0)} characters"
            )
            st.write(
                f"**Title status:** {title.get('status', 'unknown')}"
            )

            st.divider()

            st.write(
                f"**Meta description:** "
                f"{description.get('value') or 'Missing'}"
            )
            st.write(
                f"**Description length:** "
                f"{description.get('length', 0)} characters"
            )
            st.write(
                f"**Description status:** "
                f"{description.get('status', 'unknown')}"
            )

            for issue in metadata.get("issues", []):
                st.warning(issue)

        with st.expander("H1 Heading Analysis"):

            st.write(
                f"**H1 count:** {headings.get('h1_count', 0)}"
            )
            st.write(
                f"**Status:** {headings.get('status', 'unknown')}"
            )

            for heading in headings.get("headings", []):
                st.write(f"- {heading}")

            for issue in headings.get("issues", []):
                st.warning(issue)

        with st.expander("Image Alt Text Analysis"):

            st.write(
                f"**Total images:** {images.get('total_images', 0)}"
            )
            st.write(
                f"**Images with descriptive alt:** "
                f"{images.get('images_with_alt', 0)}"
            )
            st.write(
                f"**Images with alt attribute:** "
                f"{images.get('images_with_alt_attribute', 0)}"
            )
            st.write(
                f"**Images missing alt attribute:** "
                f"{images.get('images_without_alt', 0)}"
            )
            st.write(
                f"**Images with empty alt (`alt=''`):** "
                f"{images.get('images_with_empty_alt', 0)}"
            )
            st.write(
                f"**Alt attribute coverage:** "
                f"{images.get('coverage_percentage', 0)}%"
            )

            if images.get("images_with_empty_alt", 0) > 0:
                st.info(
                    "Empty alt attributes may be intentional for decorative "
                    "images. Review whether these images are decorative."
                )

            for issue in images.get("issues", []):
                st.warning(issue)


        with st.expander("Structured Data Analysis"):

            st.write(
                f"**Valid JSON-LD blocks:** "
                f"{structured_data.get('valid_blocks', 0)}"
            )
            st.write(
                f"**Invalid JSON-LD blocks:** "
                f"{structured_data.get('invalid_blocks', 0)}"
            )
            st.write(
                f"**Schema types:** "
                f"{', '.join(structured_data.get('schema_types', [])) or 'None'}"
            )

            for issue in structured_data.get("issues", []):
                st.warning(issue)

        # --------------------------------------------------
        # BROKEN LINKS
        # --------------------------------------------------

        with st.expander("Internal Link Analysis"):

            broken_links = selected_page.get("broken_links", [])

            if broken_links:

                broken_df = pd.DataFrame(broken_links)

                columns_to_show = [
                    column
                    for column in [
                        "source_url",
                        "target_url",
                        "status_code",
                        "error",
                    ]
                    if column in broken_df.columns
                ]

                st.dataframe(
                    broken_df[columns_to_show],
                    width="stretch",
                )

            else:
                st.success(
                    "No broken internal links were detected on this page."
                )

    else:
        st.info("No pages were successfully crawled.")

    # --------------------------------------------------
    # CRAWL ERRORS
    # --------------------------------------------------

    st.markdown(
        '<div class="section-heading">Crawl Errors</div>',
        unsafe_allow_html=True,
    )

    errors = audit.get("errors", [])

    if errors:
        st.dataframe(
            pd.DataFrame(errors),
            width="stretch",
        )
    else:
        st.success("No crawl errors reported.")

    # --------------------------------------------------
    # DOWNLOAD REPORT
    # --------------------------------------------------

    st.divider()

    st.download_button(
        label="📥 Download SEO Audit Report (JSON)",
        data=__import__("json").dumps(
            audit,
            indent=4,
            ensure_ascii=False,
        ),
        file_name="seo_audit_report.json",
        mime="application/json",
        width="stretch",
    )


else:
    st.info(
        "Enter a website URL above and click Analyze Website "
        "to generate your SEO audit report."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "AI Marketing Intelligence Assistant | "
    "Technical SEO Analysis and AI-Powered Recommendations"
)