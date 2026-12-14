import json
from pathlib import Path
def transform_plaque(plaque):
    coordinates = plaque.get("geo_point_2d") or {}

    return {
        "external_id": plaque.get("index_plaque"),
        "title": plaque.get("titre"),
        "address": plaque.get("adresse"),
        "district": plaque.get("ardt"),
        "latitude": coordinates.get("lat"),
        "longitude": coordinates.get("lon"),
        "historical_text": plaque.get("retranscription"),
        "century": plaque.get("siecle"),
        "period": plaque.get("periode_1"),
        "category": plaque.get("objet_1"),
        "source": "Paris Open Data"
    }

def validate_plaque(plaque):
    required_fields = [
        "external_id",
        "title",
        "latitude",
        "longitude",
        "historical_text"
    ]

    for field in required_fields:
        if plaque.get(field) is None or plaque[field] == "":
            return False

    if plaque["historical_text"].strip().lower() == "illisible":
        return False

    if not -90 <= plaque["latitude"] <= 90:
        return False

    if not -180 <= plaque["longitude"] <= 180:
        return False

    return True

if __name__ == "__main__":
    data_dir = Path(__file__).resolve().parents[1] / "data"

    with open(data_dir / "raw" / "plaques.json", encoding="utf-8") as file:
        raw_plaques = json.load(file)

    valid_plaques = []
    rejected_plaques = []

    for plaque in raw_plaques:
        transformed = transform_plaque(plaque)

        if validate_plaque(transformed):
            valid_plaques.append(transformed)
        else:
            rejected_plaques.append(transformed)

    with open(data_dir / "processed" / "plaques.json", "w", encoding="utf-8") as file:
        json.dump(valid_plaques, file, ensure_ascii=False, indent=4)

    for plaque in rejected_plaques:
     print(json.dumps(plaque, indent=4, ensure_ascii=False))

    print(f"Total: {len(raw_plaques)}")
    print(f"Valid: {len(valid_plaques)}")
    print(f"Rejected: {len(rejected_plaques)}")
    