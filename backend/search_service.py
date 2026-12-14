from db import get_connection
from embedding_service import generate_embedding
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row
import numpy as np


def semantic_search(question, limit=5):

    query_embedding = np.array(
        generate_embedding(question),
        dtype=np.float32
    )

    with get_connection() as conn:
        register_vector(conn)

        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("""
                SELECT
                    d.titre,
                    f.contenu,
                    l.adresse,
                    l.latitude,
                    l.longitude,
                    s.url AS source_url,
                    1 - (f.embedding <=> %s) AS similarity
                FROM fragment f
                JOIN document_historique d
                    ON f.id_document = d.id_document
                JOIN lieu l
                    ON d.id_lieu = l.id_lieu
                JOIN source s
                    ON d.id_source = s.id_source
                WHERE f.embedding IS NOT NULL
                ORDER BY similarity DESC
                LIMIT %s
            """, (query_embedding, limit))

            return cur.fetchall()


if __name__ == "__main__":
    results = semantic_search(
        "La résistance"
    )

    for result in results:
        print(result["titre"])
        print("Similarity:", result["similarity"])
        print()