from sentence_transformers import SentenceTransformer
import numpy as np

_model = SentenceTransformer("all-MiniLM-L6-v2")  # 384-dim

def get_embedding(text: str):
    vec = _model.encode([text], show_progress_bar=False)[0]
    # normalize for better cosine search
    vec = vec / (np.linalg.norm(vec) + 1e-10)
    return vec.tolist()