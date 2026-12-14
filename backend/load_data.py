import json
from pathlib import Path
from db import get_connection

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data" / "processed" / "plaques.json"
)

SOURCE_URL = (
    "https://opendata.paris.fr/explore/dataset/plaques_commemoratives/"
)


def load_plaques():
    with open(DATA_PATH, encoding="utf-8") as file:
        plaques = json.load(file)

    inserted = 0
    skipped = 0

    with get_connection() as conn:
        with conn.cursor() as cur:

            # 1. Register the source
            cur.execute("""
                INSERT INTO source (nom, url)
                VALUES (%s, %s)
                ON CONFLICT (url) DO NOTHING
            """, ("Paris Open Data", SOURCE_URL))

            cur.execute("""
                SELECT id_source FROM source WHERE url = %s
            """, (SOURCE_URL,))

            source_id = cur.fetchone()[0]

            for plaque in plaques:

                # 2. Check for an existing document
                cur.execute("""
                    SELECT id_document
                    FROM document_historique
                    WHERE id_source = %s
                    AND identifiant_externe = %s
                """, (source_id, str(plaque["external_id"])))

                if cur.fetchone():
                    skipped += 1
                    continue

                # 3. Insert the location
                cur.execute("""
                    INSERT INTO lieu (
                        nom, adresse, arrondissement,
                        latitude, longitude
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id_lieu
                """, (
                    plaque["title"],
                    plaque["address"],
                    plaque["district"],
                    plaque["latitude"],
                    plaque["longitude"]
                ))

                lieu_id = cur.fetchone()[0]

                # 4. Insert the historical document
                cur.execute("""
                    INSERT INTO document_historique (
                        id_lieu, id_source, identifiant_externe,
                        titre, contenu, siecle, periode, categorie
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    lieu_id,
                    source_id,
                    str(plaque["external_id"]),
                    plaque["title"],
                    plaque["historical_text"],
                    plaque["century"],
                    plaque["period"],
                    plaque["category"]
                ))

                inserted += 1

    print(f"Inserted: {inserted}")
    print(f"Skipped: {skipped}")


if __name__ == "__main__":
    load_plaques()