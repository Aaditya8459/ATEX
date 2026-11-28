from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.prop_firm.routes import router as prop_firm_router

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="ATEX platform foundation API. External integrations are not enabled by this scaffold.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.web_origin],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Request-ID"],
)

@app.get("/health", tags=["operations"])
async def health():
    return {"status": "ok", "service": "atex-api", "version": settings.app_version}

@app.get("/ready", tags=["operations"])
async def ready():
    # Dependency probes are added with the database and broker adapters.
    return {"status": "ready", "checks": {"api": "ok"}, "dependency_probes": "not_yet_enabled"}

@app.get("/api/v1/platform/status", tags=["platform"])
async def platform_status():
    return {
        "name": "ATEX",
        "stage": "foundation",
        "market_coverage": ["forex", "gold", "silver", "indices", "crypto", "commodities"],
        "deployment": "responsive_web",
        "chart_architecture": "hybrid",
        "ai_architecture": "hybrid",
        "external_integrations": {
            "mt5": "not_configured",
            "gmail": "not_configured",
            "market_data": "not_configured",
            "payment_providers": "not_configured",
            "llm_provider": "not_configured"
        }
    }

app.include_router(prop_firm_router)
