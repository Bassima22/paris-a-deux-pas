from sentence_transformers import SentenceTransformer

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

model = SentenceTransformer(MODEL_NAME)


def generate_embedding(text):
    return model.encode(
        text,
        normalize_embeddings=True
    ).tolist()


if __name__ == "__main__":
    embedding = generate_embedding(
        "La libération de Paris en 1944"
    )

    print("Dimensions:", len(embedding))
    print("First 10 values:", embedding[:10])