from fastapi import FastAPI, HTTPException
import requests
from datetime import datetime

app = FastAPI(title="Delhi Metro API Wrapper", description="A simple wrapper to bypass DMRC API restrictions")

HEADERS = {
    "Referer": "https://delhimetrorail.com/",
    "Origin": "https://delhimetrorail.com",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "Accept": "application/json"
}

@app.get("/")
def read_root():
    return {"message": "Welcome to the DMRC API Wrapper. Use /search/{keyword} or /route/{from_code}/{to_code}"}

@app.get("/search/{keyword}")
def search_station(keyword: str):
    search_url = f"https://backend.delhimetrorail.com/api/v2/en/station_by_keyword/all/{keyword}"
    response = requests.get(search_url, headers=HEADERS)
    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail="Failed to fetch data from DMRC")
    return response.json()

@app.get("/route/{from_code}/{to_code}")
def get_route(from_code: str, to_code: str, route_type: str = "least-distance"):
    current_time = datetime.now().isoformat()
    route_url = f"https://backend.delhimetrorail.com/api/v2/en/station_route/{from_code}/{to_code}/{route_type}/{current_time}"
    response = requests.get(route_url, headers=HEADERS)
    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail="Failed to fetch route from DMRC")
    return response.json()
