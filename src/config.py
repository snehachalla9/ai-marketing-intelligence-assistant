
import os

from dotenv import load_dotenv

# Load environment variables from the project's .env file.
load_dotenv()

# Groq configuration.
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b",
).strip()

# AI recommendations can be disabled without affecting SEO auditing.
AI_RECOMMENDATIONS_ENABLED = os.getenv(
    "AI_RECOMMENDATIONS_ENABLED",
    "true",
).strip().lower() == "true"
