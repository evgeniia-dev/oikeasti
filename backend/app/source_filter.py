from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse


ARCHIVE_PATHS = (
    "/tag/",
    "/tags/",
    "/tagit/",
    "/category/",
    "/categories/",
    "/archive/",
    "/archives/",
    "/search/",
    "/haku/",
)


def parse_publication_date(value: str | None):
    if not value:
        return None

    try:
        date = parsedate_to_datetime(value)
    except (ValueError, TypeError, OverflowError):
        try:
            date = datetime.fromisoformat(
                value.replace("Z", "+00:00")
            )
        except (ValueError, TypeError):
            return None

    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)

    return date.astimezone(timezone.utc)


def is_archive_page(url: str) -> bool:
    path = urlparse(url).path.lower()

    return any(pattern in path for pattern in ARCHIVE_PATHS)


def check_freshness(
    published_date: str | None,
    temporal_category: str,
) -> str:

    date = parse_publication_date(published_date)
    now = datetime.now(timezone.utc)

    if date and date > now:
        return "future"

    if temporal_category in {"historical", "timeless"}:
        return "not_required"

    if date is None:
        return "unknown"

    age = now - date

    if temporal_category == "breaking":
        return "recent" if age <= timedelta(days=7) else "outdated"

    if temporal_category == "current":
        return "recent" if age <= timedelta(days=90) else "outdated"

    return "unknown"


def filter_sources(
    sources: list[dict],
    temporal_category: str,
) -> tuple[list[dict], list[dict]]:

    accepted = []
    rejected = []
    seen_urls = set()

    for source in sources:
        url = source.get("url", "")
        content = source.get("content", "")
        published_date = source.get("published_date")

        freshness = check_freshness(
            published_date,
            temporal_category,
        )

        reason = None

        if not url or not content.strip():
            reason = "Missing URL or source content"

        elif url in seen_urls:
            reason = "Duplicate URL"

        elif is_archive_page(url):
            reason = "Archive or tag page"

        elif freshness == "future":
            reason = "Invalid future publication date"

        elif freshness == "outdated":
            reason = "Outdated evidence"

        elif freshness == "unknown":
            reason = "Publication date unavailable"

        if reason:
            rejected.append({
                "title": source.get("title", ""),
                "url": url,
                "reason": reason,
            })
            continue

        seen_urls.add(url)

        accepted.append({
            **source,
            "freshness": freshness,
        })

    return accepted, rejected