import json
from pathlib import Path
import numpy as np

def save_index(chunks: list[dict], embeddings: np.ndarray, storage_dir:str="storage"):
    directory = Path(storage_dir)
    directory.mkdir(parents=True, exist_ok=True)
    with (directory/ "chunks.json").open("w", encoding='utf-8') as file:
        json.dump(chunks, file, ensure_ascii=False, indent=2)
    np.save(directory/"embeddings.npy", embeddings)
    
def load_index(storage_dir: str = "storage"):
    directory = Path(storage_dir)
    chunks_path = directory / "chunks.json"
    embeddings_path = directory / "embeddings.npy"
    
    if not chunks_path.exists() or not embeddings_path.exists():
        raise FileNotFoundError(
            "No saved index found. Run `python main.py --reindex` first."
        )
    
    with chunks_path.open("r", encoding="utf-8") as file:
        chunks = json.load(file)
    
    embeddings = np.load(embeddings_path)
    return chunks, embeddings

def retrieve(question: str, model, chunks: list[dict], 
            document_embeddings: np.ndarray, top_k: int =4):
    if not question.strip():
        raise ValueError("Question cannot be empty.")
    if not chunks:
        return []
    
    query_embedding = model.encode(
        question,
        convert_to_numpy = True,
        normalize_embeddings = True
    )
    
    scores = document_embeddings @ query_embedding
    k = min(top_k, len(chunks))
    best_indices = np.argsort(scores)[::-1][:k]
    results = []
    for index in best_indices:
        result = dict(chunks[int(index)])
        result["score"] = float(scores[int(index)])
        results.append(result)
        
    return results
                                
