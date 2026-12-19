"""Offline MiniLM inference in a short-lived, deadline-limited worker."""

import os
import sys
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"


def encoder():
    import numpy as np
    from safetensors.numpy import load_file
    from scipy.special import softmax, ndtr
    from tokenizers import Tokenizer

    root = Path.home() / ".cache/huggingface/hub"
    snapshots = root / "models--sentence-transformers--all-MiniLM-L6-v2/snapshots"
    model = next(
        (
            p
            for p in sorted(snapshots.glob("*"))
            if (p / "model.safetensors").is_file() and (p / "tokenizer.json").is_file()
        ),
        None,
    )
    if model is None:
        raise FileNotFoundError("MiniLM snapshot")
    import json

    config = json.loads((model / "tokenizer.json").read_bytes())
    config["padding"] = None
    config["truncation"]["max_length"] = 256
    tokenizer = Tokenizer.from_str(json.dumps(config)).compile()
    weights = load_file(str(model / "model.safetensors"))

    def normalize(x, key):
        centered = x - x.mean(axis=1, keepdims=True)
        scale = np.sqrt(np.mean(centered**2, axis=1, keepdims=True) + 1e-12)
        return centered / scale * weights[key + ".weight"] + weights[key + ".bias"]

    def linear(x, key):
        return np.matmul(x, weights[key + ".weight"].T) + weights[key + ".bias"]

    def encode(text):
        ids = tokenizer.encode(text).ids
        length = len(ids)
        hidden = normalize(
            weights["embeddings.word_embeddings.weight"][ids]
            + weights["embeddings.position_embeddings.weight"][:length]
            + weights["embeddings.token_type_embeddings.weight"][0],
            "embeddings.LayerNorm",
        )
        for i in range(6):
            base = f"encoder.layer.{i}."

            def heads(name):
                data = linear(hidden, base + "attention.self." + name)
                return data.reshape(length, 12, 32).swapaxes(0, 1)

            logits = heads("query") @ heads("key").swapaxes(1, 2)
            mixed = softmax(logits * (32**-0.5), axis=-1) @ heads("value")
            context = mixed.swapaxes(0, 1).reshape(length, 384)
            residual = linear(context, base + "attention.output.dense")
            attended = normalize(hidden + residual, base + "attention.output.LayerNorm")
            intermediate = linear(attended, base + "intermediate.dense")
            output = linear(intermediate * ndtr(intermediate), base + "output.dense")
            hidden = normalize(attended + output, base + "output.LayerNorm")
        pooled = hidden.mean(axis=0)
        return pooled / np.linalg.norm(pooled)

    return model.name, encode


def main():
    import json
    import sqlite3

    job = json.load(sys.stdin)
    revision, encode = encoder()
    import numpy as np

    db = sqlite3.connect(job["path"], timeout=0.25)
    db.execute("CREATE TABLE IF NOT EXISTS vectors (id TEXT PRIMARY KEY, data BLOB)")
    vectors = {}
    missing = 0
    added = 0
    for key, digest in job["keys"].items():
        cache_id = revision + ":" + digest
        row = db.execute("SELECT data FROM vectors WHERE id=?", (cache_id,)).fetchone()
        if row:
            vectors[key] = np.frombuffer(row[0], dtype=np.float32)
        elif "texts" in job and added < job["limit"]:
            vector = encode(job["texts"][key])
            db.execute("INSERT OR IGNORE INTO vectors VALUES (?,?)", (cache_id, vector.tobytes()))
            db.commit()
            added += 1
        else:
            missing += 1
    if "texts" in job:
        return dict(added=added, missing=missing, size=len(job["keys"]))
    query = encode(job["prompt"])
    seed = vectors.get(job.get("seed"))
    scores = {}
    for key, vector in vectors.items():
        similarity = float(query @ vector)
        if similarity >= 0.47:
            neighbor = float(seed @ vector) if seed is not None else 0
            scores[key] = similarity + 0.08 * max(0, neighbor - 0.3)
    return dict(scores=scores, missing=missing)


if __name__ == "__main__":
    import json

    try:
        print(json.dumps(main(), allow_nan=False))
    except (ImportError, FileNotFoundError) as exc:
        print(json.dumps({"failure": "UNAVAILABLE " + type(exc).__name__}))
    except Exception as exc:
        print(json.dumps({"failure": "ERROR " + type(exc).__name__}))
