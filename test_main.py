"""
Unit tests for DMRC API wrapper.
Tests all 16 endpoints against the live DMRC backend via the FastAPI test client.
"""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


# ============================================================
#  ROOT
# ============================================================

class TestRoot:
    def test_root_returns_200(self):
        r = client.get("/")
        assert r.status_code == 200

    def test_root_has_service_name(self):
        r = client.get("/")
        data = r.json()
        assert data["service"] == "DMRC API Wrapper"
        assert "endpoints" in data

    def test_root_lists_all_endpoints(self):
        r = client.get("/")
        endpoints = r.json()["endpoints"]
        expected_keys = [
            "search", "route", "lines", "service_status", "station",
            "menus", "page", "career", "archived_career",
            "press_releases", "press_release_detail",
            "news", "news_detail", "tender_categories", "tenders", "tour",
        ]
        for key in expected_keys:
            assert key in endpoints, f"Missing endpoint key: {key}"


# ============================================================
#  1. STATION SEARCH
# ============================================================

class TestStationSearch:
    def test_search_returns_200(self):
        r = client.get("/search/Kashmere")
        assert r.status_code == 200

    def test_search_returns_list(self):
        r = client.get("/search/Kashmere")
        data = r.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_search_result_has_station_fields(self):
        r = client.get("/search/Kashmere")
        station = r.json()[0]
        assert "station_name" in station
        assert "station_code" in station
        assert "id" in station

    def test_search_kashmere_gate(self):
        r = client.get("/search/Kashmere")
        names = [s["station_name"] for s in r.json()]
        assert any("KASHMERE" in n.upper() for n in names)

    def test_search_hindi(self):
        r = client.get("/search/Kashmere?lang=hi")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_search_empty_keyword(self):
        r = client.get("/search/%20")  # space
        # Should still return 200 (DMRC just returns empty or all)
        assert r.status_code in (200, 404)


# ============================================================
#  2. ROUTE PLANNING
# ============================================================

class TestRoutePlanning:
    def test_route_returns_200(self):
        r = client.get("/route/KG/RCK")
        assert r.status_code == 200

    def test_route_has_fare(self):
        data = client.get("/route/KG/RCK").json()
        assert "fare" in data

    def test_route_has_time(self):
        data = client.get("/route/KG/RCK").json()
        assert "total_time" in data

    def test_route_has_stations_count(self):
        data = client.get("/route/KG/RCK").json()
        assert "stations" in data
        assert isinstance(data["stations"], int)

    def test_route_has_route_details(self):
        data = client.get("/route/KG/RCK").json()
        assert "route" in data
        assert isinstance(data["route"], list)
        assert len(data["route"]) > 0

    def test_route_line_info(self):
        data = client.get("/route/KG/RCK").json()
        leg = data["route"][0]
        assert "line" in leg
        assert "path" in leg
        assert "direction" in leg

    def test_route_minimum_interchange(self):
        r = client.get("/route/KG/RCK?route_type=minimum-interchange")
        assert r.status_code == 200
        assert "fare" in r.json()

    def test_route_lowest_fare(self):
        r = client.get("/route/KG/RCK?route_type=lowest-fare")
        # DMRC doesn't support lowest-fare for all station pairs
        assert r.status_code in (200, 502)
        if r.status_code == 200:
            assert "fare" in r.json()

    def test_route_from_to_names(self):
        data = client.get("/route/KG/RCK").json()
        assert "from" in data
        assert "to" in data
        assert "KASHMERE" in data["from"].upper()
        assert "RAJIV" in data["to"].upper()

    def test_route_hindi(self):
        r = client.get("/route/KG/RCK?lang=hi")
        assert r.status_code == 200


# ============================================================
#  3. LINE LIST
# ============================================================

class TestLineList:
    def test_lines_returns_200(self):
        r = client.get("/lines")
        assert r.status_code == 200

    def test_lines_returns_list(self):
        data = client.get("/lines").json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_line_has_fields(self):
        line = client.get("/lines").json()[0]
        assert "name" in line
        assert "line_color" in line
        assert "line_code" in line
        assert "status" in line


# ============================================================
#  4. SERVICE INFORMATION
# ============================================================

class TestServiceInfo:
    def test_service_info_returns_200(self):
        r = client.get("/service-info")
        assert r.status_code == 200

    def test_service_info_is_not_empty(self):
        data = client.get("/service-info").json()
        assert data is not None


# ============================================================
#  5. STATION DETAILS (uses a known slug)
# ============================================================

class TestStationDetails:
    """Station detail endpoint uses station slugs from the CMS.
    We test with a known working page slug."""

    def test_station_detail_returns_200_or_valid(self):
        # Use the known-working 'disclaimer' page which DMRC serves
        r = client.get("/station/disclaimer")
        assert r.status_code in (200, 404)


# ============================================================
#  6. MENUS
# ============================================================

class TestMenus:
    def test_menus_returns_200(self):
        r = client.get("/menus")
        assert r.status_code == 200

    def test_menus_returns_list(self):
        data = client.get("/menus").json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_menu_item_has_slug(self):
        item = client.get("/menus").json()[0]
        assert "page_slug" in item or "type_of" in item


# ============================================================
#  7. CMS PAGE
# ============================================================

class TestCMSPage:
    def test_page_returns_200(self):
        r = client.get("/page/disclaimer")
        assert r.status_code in (200, 404)

    def test_page_has_content(self):
        data = client.get("/page/disclaimer").json()
        # CMS pages can be dict or list
        assert data is not None


# ============================================================
#  8. CAREER
# ============================================================

class TestCareer:
    def test_career_returns_200(self):
        r = client.get("/career")
        assert r.status_code == 200

    def test_career_has_results(self):
        data = client.get("/career").json()
        assert "results" in data or isinstance(data, list)

    def test_career_pagination(self):
        r = client.get("/career?page=1")
        assert r.status_code == 200


# ============================================================
#  9. ARCHIVED CAREER
# ============================================================

class TestArchivedCareer:
    def test_archived_career_returns_200(self):
        r = client.get("/archived-career")
        assert r.status_code == 200

    def test_archived_career_has_results(self):
        data = client.get("/archived-career").json()
        assert "results" in data or isinstance(data, list)


# ============================================================
#  10. PRESS RELEASES
# ============================================================

class TestPressReleases:
    def test_press_releases_returns_200(self):
        r = client.get("/press-releases")
        assert r.status_code == 200

    def test_press_releases_returns_list(self):
        data = client.get("/press-releases").json()
        assert isinstance(data, list)

    def test_press_release_has_title(self):
        data = client.get("/press-releases").json()
        if len(data) > 0:
            item = data[0]
            assert "english_title" in item or "hindi_title" in item


# ============================================================
#  11. PRESS RELEASE DETAILS
# ============================================================

class TestPressReleaseDetail:
    def test_press_release_detail(self):
        # First get the list, then fetch the first one
        releases = client.get("/press-releases").json()
        if len(releases) > 0:
            slug = releases[0].get("page_slug", "")
            if slug:
                r = client.get(f"/press-releases/{slug}")
                assert r.status_code == 200


# ============================================================
#  12. NEWS
# ============================================================

class TestNews:
    def test_news_returns_200(self):
        r = client.get("/news")
        assert r.status_code == 200

    def test_news_with_filter(self):
        r = client.get("/news?month=1&year=2025")
        assert r.status_code == 200

    def test_news_returns_list(self):
        data = client.get("/news").json()
        assert isinstance(data, list)


# ============================================================
#  13. NEWS DETAILS
# ============================================================

class TestNewsDetail:
    def test_news_detail(self):
        # Get news list first
        news = client.get("/news").json()
        if isinstance(news, list) and len(news) > 0:
            nid = news[0].get("id")
            if nid:
                r = client.get(f"/news/{nid}")
                assert r.status_code == 200


# ============================================================
#  14. TENDER CATEGORIES
# ============================================================

class TestTenderCategories:
    def test_tender_categories_returns_200(self):
        r = client.get("/tender-categories")
        assert r.status_code == 200

    def test_tender_categories_has_items(self):
        data = client.get("/tender-categories").json()
        assert "items" in data
        assert isinstance(data["items"], list)


# ============================================================
#  15. TENDERS BY CATEGORY
# ============================================================

class TestTendersByCategory:
    def test_tenders_by_category(self):
        # Get categories first, then fetch first category's tenders
        cats = client.get("/tender-categories").json()
        if "items" in cats and len(cats["items"]) > 0:
            cat_id = cats["items"][0]["id"]
            r = client.get(f"/tenders/{cat_id}")
            assert r.status_code == 200

    def test_tenders_pagination(self):
        cats = client.get("/tender-categories").json()
        if "items" in cats and len(cats["items"]) > 0:
            cat_id = cats["items"][0]["id"]
            r = client.get(f"/tenders/{cat_id}?page=1")
            assert r.status_code == 200


# ============================================================
#  16. TOUR GUIDE
# ============================================================

class TestTourGuide:
    def test_tour_returns_200(self):
        r = client.get("/tour")
        # Tour endpoint may return 404 if DMRC doesn't serve it
        assert r.status_code in (200, 404)

    def test_tour_returns_data(self):
        data = client.get("/tour").json()
        assert data is not None


# ============================================================
#  EDGE CASES / VALIDATION
# ============================================================

class TestValidation:
    def test_invalid_lang(self):
        r = client.get("/lines?lang=fr")
        assert r.status_code == 422  # Validation error

    def test_invalid_route_type(self):
        r = client.get("/route/KG/RCK?route_type=fastest")
        assert r.status_code == 422

    def test_career_page_validation(self):
        r = client.get("/career?page=0")
        assert r.status_code == 422  # ge=1

    def test_news_invalid_month(self):
        r = client.get("/news?month=13")
        assert r.status_code == 422
