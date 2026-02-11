from typing import List, Optional, Dict
from .vector_store import VectorStore


class SearchEngine:
    def __init__(self, persist_dir: Optional[str] = None):
        self.vs = VectorStore(persist_directory=persist_dir)

    def reindex(self):
        self.vs.build_index(reindex=True)

    def search(self, query: str, mode: str = "natural", top_n: int = 5, category_filters: Optional[List[str]] = None, platform_filters: Optional[List[str]] = None):
        # Modes are all semantic; mode may slightly alter query phrasing
        if mode == "scenario":
            q = f"Scenario: {query}"
        elif mode == "error":
            q = f"Error: {query}"
        else:
            q = query

        where = None
        if category_filters or platform_filters:
            where = {}
            if category_filters:
                where["category"] = category_filters
            if platform_filters:
                # platform is stored as list in metadata; match where platform contains any of provided
                where["platform"] = platform_filters

        raw = self.vs.query(q, n_results=top_n, where=where)

        # raw has structure with list fields per query; we have just one query
        ids = raw.get("ids", [[]])[0]
        docs = raw.get("documents", [[]])[0]
        metadatas = raw.get("metadatas", [[]])[0]
        distances = raw.get("distances", [[]])[0]

        results = []
        for i, _id in enumerate(ids):
            dist = distances[i]
            # Convert distance to a normalized similarity score (approx)
            similarity = 1.0 / (1.0 + dist) if dist is not None else None
            results.append({
                "tool_id": _id,
                "tool_name": metadatas[i].get("tool_name"),
                "vendor": metadatas[i].get("vendor"),
                "category": metadatas[i].get("category"),
                "description": docs[i],
                "distance": dist,
                "score": similarity,
                "metadata": metadatas[i],
            })

        return results


if __name__ == "__main__":
    se = SearchEngine()
    se.reindex()
    r = se.search("reduce latency in API responses", mode="natural", top_n=5)
    for item in r:
        print(item["tool_name"], item["score"])
