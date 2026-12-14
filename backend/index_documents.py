from db import get_connection
from embedding_service import generate_embedding
from pgvector.psycopg import register_vector


def index_documents():
    with get_connection() as conn:
        register_vector(conn)

        with conn.cursor() as cur:
            cur.execute("""
                SELECT d.id_document, d.titre, d.contenu
                FROM document_historique d
                WHERE NOT EXISTS (
                    SELECT 1 FROM fragment f
                    WHERE f.id_document = d.id_document
                )
            """)

            documents = cur.fetchall()

            for document_id, title, content in documents:

                text = f"{title}\n{content}"
                embedding = generate_embedding(text)

                cur.execute("""
                    INSERT INTO fragment (
                        id_document, contenu, position, embedding
                    )
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (id_document, position)
                    DO NOTHING
                """, (document_id, text, 0, embedding))

            print(f"Documents processed: {len(documents)}")


if __name__ == "__main__":
    index_documents()