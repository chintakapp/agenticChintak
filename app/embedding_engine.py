from sentence_transformers import SentenceTransformer

# Load model once
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embedding(text: str):

    if not text or not text.strip():
        return []

    vector = embedding_model.encode(
        text,
        normalize_embeddings=True
    )

    return vector.tolist()