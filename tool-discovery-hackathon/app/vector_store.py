import json
from pathlib import Path
from typing import List, Dict, Optional

import numpy as np
from sentence_transformers import SentenceTransformer

import chromadb
from chromadb.config import Settings


BASE_DIR = Path(__file__).parents[1]
DATA_PATH = BASE_DIR / "data" / "tools.json"
CHROMA_DIR = BASE_DIR / "db" / "chroma"
COLLECTION_NAME = "tools"


def _load_tools() -> List[Dict]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class VectorStore:
    def __init__(self, persist_directory: Optional[str] = None, model_name: str = "all-MiniLM-L6-v2"):
        self.persist_directory = persist_directory or str(CHROMA_DIR)
        self.client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=self.persist_directory))
        self.collection = None
        self.model = SentenceTransformer(model_name)

    def _ensure_collection(self):
        try:
            self.collection = self.client.get_collection(name=COLLECTION_NAME)
        except Exception:
            self.collection = self.client.create_collection(name=COLLECTION_NAME)

    def build_index(self, reindex: bool = False):
        tools = _load_tools()
        self._ensure_collection()
        if reindex:
            try:
                self.client.delete_collection(name=COLLECTION_NAME)
            except Exception:
                pass
            self.collection = self.client.create_collection(name=COLLECTION_NAME)

        ids = [t.get("tool_id", str(i)) for i, t in enumerate(tools)]
        metadatas = [
            {
                "tool_name": t.get("tool_name"),
                "category": t.get("category"),
                "platform": t.get("platform"),
            }
            for t in tools
        ]

        docs = [
            " ".join(filter(None, [t.get("tool_name"), t.get("category"), t.get("tool_description"), " ".join(t.get("tags", []))]))
            for t in tools
        ]

        embeddings = self.model.encode(docs, convert_to_numpy=True)

        # Add in batches to avoid very large single add
        batch_size = 256
        for i in range(0, len(ids), batch_size):
            self.collection.add(
                ids=ids[i : i + batch_size],
                metadatas=metadatas[i : i + batch_size],
                documents=docs[i : i + batch_size],
                embeddings=embeddings[i : i + batch_size].tolist(),
            )

        # persist to disk
        try:
            self.client.persist()
        except Exception:
            pass

    def query(self, query_text: str, n_results: int = 5, where: Optional[dict] = None):
        self._ensure_collection()
        # Use Chroma's text query which will embed with the same model if requested,
        # but here we provide embeddings ourselves for offline determinism.
        q_emb = self.model.encode([query_text], convert_to_numpy=True)[0].tolist()
        results = self.collection.query(
            query_embeddings=[q_emb],
            n_results=n_results,
            where=where,
            include=["metadatas", "documents", "ids", "distances"],
        )
        return results


if __name__ == "__main__":
    vs = VectorStore()
    print("Building index (this may take a moment)...")
    vs.build_index(reindex=True)
    print("Done.")
