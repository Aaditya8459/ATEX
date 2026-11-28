import logging
from hmac import compare_digest

from fastapi import APIRouter, Depends, Header, HTTPException

from app.config import settings
from app.prop_firm.providers import PROVIDERS
from app.prop_firm.repository import ingest_source
from app.prop_firm.schemas import (
    IngestResponse,
    ProviderResponse,
    SourceIngestRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/prop-firms",
    tags=["prop-firm-intelligence"],
)


def require_internal_token(
    authorization: str | None = Header(default=None),
) -> None:
    expected = settings.prop_firm_ingestion_token

    if not expected or not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Internal ingestion authorization required",
        )

    if not compare_digest(
        authorization.removeprefix("Bearer ").strip(),
        expected,
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid internal ingestion token",
        )


@router.get("/providers", response_model=list[ProviderResponse])
async def list_providers():
    return [
        ProviderResponse(
            slug=p.slug,
            name=p.name,
            website_url=p.website_url,
            ingestion_mode=p.ingestion_mode,
            automated_crawling_enabled=p.automated_crawling_enabled,
        )
        for p in PROVIDERS.values()
    ]


@router.post(
    "/sources/ingest",
    response_model=IngestResponse,
    dependencies=[Depends(require_internal_token)],
)
async def ingest_provider_source(payload: SourceIngestRequest):
    try:
        return ingest_source(payload, settings.database_url)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Prop firm source ingestion failed")
        raise HTTPException(
            status_code=503,
            detail="Source ingestion unavailable",
        ) from exc
