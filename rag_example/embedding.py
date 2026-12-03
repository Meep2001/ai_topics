from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"

def load_embedding_model():
    return SentenceTransformer(MODEL_NAME)

def embed_texts(model, texts: list[str]):
    return model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings = True,
        show_progress_bar = True
    )

