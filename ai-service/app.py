import json

import keras
import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

app = FastAPI()
encoder = SentenceTransformer("all-MiniLM-L6-v2")
model = keras.models.load_model("model.keras")
with open("config.json") as f:
    THRESHOLD = json.load(f)["threshold"]

# Keep this list the same as in the notebook
ALIASES = {"dsa": "data structures and algorithms", "cp": "competitive programming",
           "ml": "machine learning", "web dev": "web development"}


def clean(text):
    text = text.lower().strip()
    return ALIASES.get(text, text)


def score_skills(q, skills):
    u = encoder.encode([q] * len(skills), normalize_embeddings=True)
    v = encoder.encode(skills, normalize_embeddings=True)
    cos = np.sum(u * v, axis=1, keepdims=True)
    x = np.hstack([u * v, np.abs(u - v), cos]).astype("float32")
    scores = model.predict(x, verbose=0).ravel()
    return [1.0 if s == q else float(p) for s, p in zip(skills, scores)]


class User(BaseModel):
    id: str
    canGuide: list[str]


class Request(BaseModel):
    query: str
    users: list[User]


@app.post("/recommend")
def recommend(r: Request):
    q = clean(r.query)
    results = []
    for user in r.users:
        skills = [clean(s) for s in user.canGuide if s.strip()]
        if not skills:
            continue
        best = max(score_skills(q, skills))
        if best >= THRESHOLD:
            results.append({"id": user.id, "score": best})
    return sorted(results, key=lambda x: x["score"], reverse=True)[:3]
