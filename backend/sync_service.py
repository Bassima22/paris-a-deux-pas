from db import get_connection

SOURCE_URL = (
    "https://opendata.paris.fr/explore/dataset/plaques_commemoratives/"
)


def sync_plaques(plaques):

    stats = {
        "inserted": 0,
        "updated": 0,
        "unchanged": 0,
        "rejected": 0
    }

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                INSERT INTO source (nom, url)
                VALUES (%s, %s)
                ON CONFLICT (url) DO NOTHING
            """, ("Paris Open Data", SOURCE_URL))

            cur.execute("""
                SELECT id_source FROM source WHERE url = %s
            """, (SOURCE_URL,))

            source_id = cur.fetchone()[0]

            # Serialize imports from this source
            cur.execute("""
                SELECT id_source FROM source
                WHERE id_source = %s FOR UPDATE
            """, (source_id,))

            for p in plaques:

                if (
                    not p.title.strip()
                    or p.historical_text.strip().lower()
                    in ("", "illisible")
                ):
                    stats["rejected"] += 1
                    continue

                cur.execute("""
                    SELECT d.id_document, d.id_lieu,
                           d.titre, d.contenu, d.siecle,
                           d.periode, d.categorie,
                           l.nom, l.adresse, l.arrondissement,
                           l.latitude, l.longitude
                    FROM document_historique d
                    JOIN lieu l ON d.id_lieu = l.id_lieu
                    WHERE d.id_source = %s
                    AND d.identifiant_externe = %s
                """, (source_id, str(p.external_id)))

                existing = cur.fetchone()

                document_values = (
                    p.title, p.historical_text,
                    p.century, p.period, p.category
                )

                location_values = (
                    p.title, p.address, p.district,
                    p.latitude, p.longitude
                )

                if existing:

                    document_id, lieu_id = existing[:2]

                    if existing[2:] == (
                        document_values + location_values
                    ):
                        stats["unchanged"] += 1
                        continue

                    cur.execute("""
                        UPDATE lieu
                        SET nom = %s, adresse = %s,
                            arrondissement = %s,
                            latitude = %s, longitude = %s
                        WHERE id_lieu = %s
                    """, (*location_values, lieu_id))

                    cur.execute("""
                        UPDATE document_historique
                        SET titre = %s, contenu = %s,
                            siecle = %s, periode = %s,
                            categorie = %s,
                            date_modification = CURRENT_TIMESTAMP
                        WHERE id_document = %s
                    """, (*document_values, document_id))

                    if existing[2:4] != document_values[:2]:
                        cur.execute("""
                            DELETE FROM fragment
                            WHERE id_document = %s
                        """, (document_id,))

                    stats["updated"] += 1

                else:

                    cur.execute("""
                        INSERT INTO lieu (
                            nom, adresse, arrondissement,
                            latitude, longitude
                        )
                        VALUES (%s, %s, %s, %s, %s)
                        RETURNING id_lieu
                    """, location_values)

                    lieu_id = cur.fetchone()[0]

                    cur.execute("""
                        INSERT INTO document_historique (
                            id_lieu, id_source,
                            identifiant_externe,
                            titre, contenu, siecle,
                            periode, categorie
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        lieu_id, source_id,
                        str(p.external_id),
                        *document_values
                    ))

                    stats["inserted"] += 1

    return stats