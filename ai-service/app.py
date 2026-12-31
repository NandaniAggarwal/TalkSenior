import json

import numpy as np
from fastapi import FastAPI
from fastembed import TextEmbedding
from pydantic import BaseModel

app = FastAPI()
encoder = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2", threads=1)
weights = np.load("weights.npz")
with open("config.json") as f:
    THRESHOLD = json.load(f)["threshold"]

# Keep this list the same as in the notebook
ALIASES = {"dsa": "data structures and algorithms", "cp": "competitive programming",
           "ml": "machine learning", "web dev": "web development"}

ACTIVATIONS = {
    "relu": lambda x: np.maximum(x, 0),
    "tanh": np.tanh,
    "leaky_relu": lambda x: np.where(x > 0, x, 0.2 * x),
    "gelu": lambda x: 0.5 * x * (1 + np.tanh(np.sqrt(2 / np.pi) * (x + 0.044715 * x ** 3))),
    "sigmoid": lambda x: 1 / (1 + np.exp(-x)),
}


def predict(x):
    for i, name in enumerate(weights["acts"]):
        x = ACTIVATIONS[str(name)](x @ weights[f"w{i}"] + weights[f"b{i}"])
    return x.ravel()


def embed(texts):
    v = np.array(list(encoder.embed(texts, batch_size=16)), dtype="float32")
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def clean(text):
    text = text.lower().strip()
    return ALIASES.get(text, text)


class User(BaseModel):
    id: str
    canGuide: list[str]


class Request(BaseModel):
    query: str
    users: list[User]


@app.get("/")
def health():
    return {"status": "ok"}


@app.post("/recommend")
def recommend(r: Request):
    q = clean(r.query)
    users = [(u.id, [clean(s) for s in u.canGuide if s.strip()]) for u in r.users]
    skills = sorted({s for _, items in users for s in items})
    if not q or not skills:
        return []
    # Score each different skill once
    u = embed([q])
    v = embed(skills)
    x = np.hstack([u * v, np.abs(u - v), np.sum(u * v, axis=1, keepdims=True)])
    scores = {s: 1.0 if s == q else float(p) for s, p in zip(skills, predict(x))}
    results = [{"id": i, "score": max(scores[s] for s in items)} for i, items in users if items]
    results = [x for x in results if x["score"] >= THRESHOLD]
    return sorted(results, key=lambda x: x["score"], reverse=True)[:3]