import requests
import json
from pathlib import Path

URL = "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/plaques_commemoratives/records"

all_plaques = []
offset = 0
limit = 100

while True:
    params = {
        "where": "ardt = 4",
        "limit": limit,
        "offset": offset,
        "order_by": "index_plaque ASC"
    }

    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()
    records = data["results"]

    all_plaques.extend(records)

    print(f"Retrieved {len(records)} records")

    if len(all_plaques) >= data["total_count"] or not records:
        break

    offset += limit

print(f"Total retrieved: {len(all_plaques)}")

output_path = Path(__file__).resolve().parents[1] / "data" / "raw" / "plaques.json"

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(all_plaques, file, ensure_ascii=False, indent=4)

print("Data saved successfully")