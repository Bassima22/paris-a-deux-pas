from math import radians, sin, cos, sqrt, atan2
from db import get_connection
from psycopg.rows import dict_row

def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Earth's radius in km

    lat1, lon1, lat2, lon2 = map(
        radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2)**2
        + cos(lat1) * cos(lat2) * sin(dlon / 2)**2
    )

    a = min(1.0, max(0.0, a))

    return R * 2 * atan2(sqrt(a), sqrt(1 - a))

def find_nearby_places(latitude, longitude, limit=5):
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("""
                SELECT l.*, d.contenu, d.categorie,
                       s.nom AS source, s.url AS source_url
                FROM lieu l
                JOIN document_historique d
                    ON l.id_lieu = d.id_lieu
                JOIN source s
                    ON d.id_source = s.id_source
            """)

            places = cur.fetchall()

    for place in places:
        place["distance_km"] = calculate_distance(
            latitude,
            longitude,
            place["latitude"],
            place["longitude"]
        )

    places.sort(key=lambda p: p["distance_km"])

    return places[:limit]