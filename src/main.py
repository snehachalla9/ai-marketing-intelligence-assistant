
from fastapi import FastAPI

from src.api.routes import router

app = FastAPI(
    title="AI Marketing Intelligence Assistant",
    description=(
        "An AI-powered technical SEO auditing tool "
        "that crawls websites and evaluates SEO performance."
    ),
    version="1.0.0",
)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "AI Marketing Intelligence Assistant",
    }


app.include_router(router)
