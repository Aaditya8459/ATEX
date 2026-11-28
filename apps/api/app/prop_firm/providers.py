from dataclasses import dataclass

@dataclass(frozen=True)
class Provider:
    slug: str
    name: str
    website_url: str
    allowed_hosts: tuple[str, ...]
    ingestion_mode: str = "authorized_document_or_manual"
    automated_crawling_enabled: bool = False

PROVIDERS = {
    "fundingpips": Provider(
        slug="fundingpips",
        name="FundingPips",
        website_url="https://fundingpips.com",
        allowed_hosts=("fundingpips.com", "www.fundingpips.com"),
    ),
}

def get_provider(slug: str) -> Provider:
    try:
        return PROVIDERS[slug]
    except KeyError as exc:
        raise ValueError(f"Unsupported prop firm provider: {slug}") from exc
