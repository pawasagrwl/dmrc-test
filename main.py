from fastapi import FastAPI, HTTPException, Query, Path
from fastapi.middleware.cors import CORSMiddleware
import requests
from datetime import datetime
from typing import Optional
from enum import Enum

# --- Constants ---
API_BASE = "https://backend.delhimetrorail.com"
API_ENDPOINT = f"{API_BASE}/api/v2"

HEADERS = {
    "Referer": "https://delhimetrorail.com/",
    "Origin": "https://delhimetrorail.com",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

# --- Enums ---
class Lang(str, Enum):
    en = "en"
    hi = "hi"

class RouteType(str, Enum):
    least_distance = "least-distance"
    minimum_interchange = "minimum-interchange"
    lowest_fare = "lowest-fare"

# --- App ---
app = FastAPI(
    title="DMRC API",
    description="Complete proxy wrapper for all Delhi Metro Rail Corporation backend API endpoints.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Helper ---
def proxy(path: str) -> dict:
    """Proxy a request to the DMRC backend API."""
    url = f"{API_ENDPOINT}/{path}"
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"Failed to reach DMRC backend: {e}")
    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=f"DMRC API returned {response.status_code} for {url}",
        )
    try:
        return response.json()
    except ValueError:
        raise HTTPException(status_code=502, detail="DMRC API returned non-JSON response")


# ============================================================
#  ROOT
# ============================================================

@app.get("/", tags=["Root"])
def root():
    return {
        "service": "DMRC API Wrapper",
        "version": "2.0.0",
        "docs": "/docs",
        "endpoints": {
            "search": "/search/{keyword}",
            "route": "/route/{from_code}/{to_code}",
            "lines": "/lines",
            "service_status": "/service-info",
            "station": "/station/{slug}",
            "menus": "/menus",
            "page": "/page/{slug}",
            "career": "/career",
            "archived_career": "/archived-career",
            "press_releases": "/press-releases",
            "press_release_detail": "/press-releases/{slug}",
            "news": "/news",
            "news_detail": "/news/{id}",
            "tender_categories": "/tender-categories",
            "tenders": "/tenders/{category_id}",
            "tour": "/tour",
        },
    }


# ============================================================
#  1. STATION SEARCH
# ============================================================

@app.get("/search/{keyword}", tags=["Journey"])
def search_station(
    keyword: str = Path(..., description="Station name or partial keyword"),
    lang: Lang = Query(Lang.en, description="Language: en or hi"),
):
    """Search for metro stations by keyword."""
    return proxy(f"{lang.value}/station_by_keyword/all/{keyword}")


# ============================================================
#  2. ROUTE PLANNING
# ============================================================

@app.get("/route/{from_code}/{to_code}", tags=["Journey"])
def get_route(
    from_code: str = Path(..., description="Source station code (e.g. KG)"),
    to_code: str = Path(..., description="Destination station code (e.g. RCK)"),
    route_type: RouteType = Query(RouteType.least_distance, description="Routing strategy"),
    time: Optional[str] = Query(None, description="ISO datetime; defaults to now"),
    lang: Lang = Query(Lang.en, description="Language: en or hi"),
):
    """Get route, fare, and timing between two stations."""
    dt = time or datetime.now().isoformat()
    return proxy(f"{lang.value}/station_route/{from_code}/{to_code}/{route_type.value}/{dt}")


# ============================================================
#  3. LINE LIST / SERVICE STATUS
# ============================================================

@app.get("/lines", tags=["Service Status"])
def get_lines(lang: Lang = Query(Lang.en)):
    """Get all metro lines with current service status."""
    return proxy(f"{lang.value}/line_list")


# ============================================================
#  4. SERVICE INFORMATION
# ============================================================

@app.get("/service-info", tags=["Service Status"])
def get_service_info(lang: Lang = Query(Lang.en)):
    """Get current service alerts and information."""
    return proxy(f"{lang.value}/service_information")


# ============================================================
#  5. STATION DETAILS
# ============================================================

@app.get("/station/{slug}", tags=["Station"])
def get_station(
    slug: str = Path(..., description="Station slug (from search results or menus)"),
    lang: Lang = Query(Lang.en),
):
    """Get full station details: facilities, gates, lifts, parking, timing, feeder bus."""
    return proxy(f"{lang.value}/{slug}")


# ============================================================
#  6. MENUS / NAVIGATION
# ============================================================

@app.get("/menus", tags=["CMS"])
def get_menus(lang: Lang = Query(Lang.en)):
    """Get the full navigation menu tree."""
    return proxy(f"{lang.value}/menus")


# ============================================================
#  7. GENERIC CMS PAGE
# ============================================================

@app.get("/page/{slug:path}", tags=["CMS"])
def get_page(
    slug: str = Path(..., description="CMS page slug (supports nested paths)"),
    lang: Lang = Query(Lang.en),
):
    """Get a generic CMS page by its slug."""
    return proxy(f"{lang.value}/{slug}")


# ============================================================
#  8. CAREER / VACANCIES
# ============================================================

@app.get("/career", tags=["Corporate"])
def get_career(
    page: int = Query(1, ge=1, description="Page number (10 per page)"),
    lang: Lang = Query(Lang.en),
):
    """Get current job vacancies (paginated)."""
    return proxy(f"{lang.value}/career/?page={page}")


# ============================================================
#  9. ARCHIVED CAREER
# ============================================================

@app.get("/archived-career", tags=["Corporate"])
def get_archived_career(
    page: int = Query(1, ge=1, description="Page number"),
    lang: Lang = Query(Lang.en),
):
    """Get archived/past job vacancies (paginated)."""
    return proxy(f"{lang.value}/archived_career/?page={page}")


# ============================================================
#  10. PRESS RELEASES
# ============================================================

@app.get("/press-releases", tags=["Corporate"])
def get_press_releases(lang: Lang = Query(Lang.en)):
    """Get list of press releases."""
    return proxy(f"{lang.value}/pressrelease")


# ============================================================
#  11. PRESS RELEASE DETAILS
# ============================================================

@app.get("/press-releases/{slug}", tags=["Corporate"])
def get_press_release_detail(
    slug: str = Path(..., description="Press release page slug"),
    lang: Lang = Query(Lang.en),
):
    """Get a single press release by slug."""
    return proxy(f"{lang.value}/pressrelease_details/{slug}")


# ============================================================
#  12. NEWS
# ============================================================

@app.get("/news", tags=["Corporate"])
def get_news(
    month: Optional[int] = Query(None, ge=1, le=12, description="Filter by month (1-12)"),
    year: Optional[int] = Query(None, ge=2000, description="Filter by year"),
    lang: Lang = Query(Lang.en),
):
    """Get news articles, optionally filtered by month and year."""
    params = []
    if month is not None:
        params.append(f"month={month}")
    if year is not None:
        params.append(f"year={year}")
    qs = f"?{'&'.join(params)}" if params else ""
    return proxy(f"{lang.value}/news/{qs}")


# ============================================================
#  13. NEWS DETAILS
# ============================================================

@app.get("/news/{news_id}", tags=["Corporate"])
def get_news_detail(
    news_id: int = Path(..., description="News article ID"),
    lang: Lang = Query(Lang.en),
):
    """Get a single news article by ID."""
    return proxy(f"{lang.value}/news_details/{news_id}")


# ============================================================
#  14. TENDER CATEGORIES
# ============================================================

@app.get("/tender-categories", tags=["Tenders"])
def get_tender_categories(lang: Lang = Query(Lang.en)):
    """Get list of tender categories."""
    return proxy(f"{lang.value}/tenderscategory")


# ============================================================
#  15. TENDERS BY CATEGORY
# ============================================================

@app.get("/tenders/{category_id}", tags=["Tenders"])
def get_tenders(
    category_id: int = Path(..., description="Tender category ID"),
    page: int = Query(1, ge=1, description="Page number (10 per page)"),
    lang: Lang = Query(Lang.en),
):
    """Get tenders for a specific category (paginated)."""
    return proxy(f"{lang.value}/tenders_by_category/{category_id}/?page={page}")


# ============================================================
#  16. TOUR GUIDE
# ============================================================

@app.get("/tour", tags=["Tourism"])
def get_tour(lang: Lang = Query(Lang.en)):
    """Get tourist places and nearest metro stations."""
    return proxy(f"{lang.value}/tour")
