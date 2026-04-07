import requests
from datetime import datetime

headers = {
    "Referer": "https://delhimetrorail.com/",
    "Origin": "https://delhimetrorail.com",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "Accept": "application/json"
}

print("Testing Delhi Metro API...\n")

search_url = "https://backend.delhimetrorail.com/api/v2/en/station_by_keyword/all/Kashmere"
print(f"GET {search_url}")
response = requests.get(search_url, headers=headers)
print(f"Status Code: {response.status_code}")
data1 = response.json()
print("Search Results:", str(data1)[:300])
print("\n")

current_time = datetime.now().isoformat()
route_url = f"https://backend.delhimetrorail.com/api/v2/en/station_route/KG/RCK/least-distance/{current_time}"

print(f"GET {route_url}")
response = requests.get(route_url, headers=headers)
print(f"Status Code: {response.status_code}")
data2 = response.json()
print("Route Keys:", data2.keys() if isinstance(data2, dict) else "Not a dict")
if isinstance(data2, dict) and "fare" in data2:
    print("Fare:", data2["fare"])
if isinstance(data2, dict) and "time" in data2:
    print("Time:", data2["time"])
