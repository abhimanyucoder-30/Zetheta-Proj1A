"""Tiny local vector store using token overlap similarity.

This is intentionally simple and inspectable for the project review. It mimics
the vector DB contract while avoiding heavyweight services in offline demos.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


class LocalVectorStore:
    def __init__(self, path: str | Path = "data/vector_memory.json") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._documents: list[dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if self.path.exists():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                self._documents = loaded if isinstance(loaded, list) else []
            except json.JSONDecodeError:
                self._documents = self._seed_documents()
                self._persist()
        else:
            self._documents = self._seed_documents()
            self._persist()

    def _persist(self) -> None:
        self.path.write_text(json.dumps(self._documents, indent=2), encoding="utf-8")

    def store(self, content: str, metadata: dict[str, Any]) -> dict[str, Any]:
        document_id = f"doc-{len(self._documents) + 1:04d}"
        self._documents.append({"document_id": document_id, "content": content, **metadata})
        self._persist()
        return {"stored": True, "document_id": document_id, "confidence": 0.9}

    def search(self, query: str, top_k: int = 5, metadata_filter: dict[str, Any] | None = None) -> dict[str, Any]:
        query_terms = self._terms(query)
        matches = []
        for doc in self._documents:
            if metadata_filter and any(doc.get(k) != v for k, v in metadata_filter.items()):
                continue
            score = self._score(query_terms, self._terms(doc.get("content", "")))
            if score > 0:
                matches.append({"document_id": doc.get("document_id"), "ticker": doc.get("ticker"), "content": doc.get("content"), "similarity": round(score, 3), "source_type": doc.get("source_type")})
        matches.sort(key=lambda row: row["similarity"], reverse=True)
        return {"matches": matches[:top_k], "summary": f"Retrieved {min(len(matches), top_k)} memory matches.", "confidence": 0.72 if matches else 0.35}

    def all_documents(self) -> list[dict[str, Any]]:
        return list(self._documents)

    @staticmethod
    def _seed_documents() -> list[dict[str, Any]]:
        seed = Path("data/research_notes.json")
        return json.loads(seed.read_text(encoding="utf-8")) if seed.exists() else []

    @staticmethod
    def _terms(text: str) -> set[str]:
        return {term for term in re.findall(r"[a-z0-9]+", text.lower()) if len(term) > 2}

    @staticmethod
    def _score(query_terms: set[str], doc_terms: set[str]) -> float:
        if not query_terms or not doc_terms:
            return 0.0
        return len(query_terms & doc_terms) / len(query_terms | doc_terms)
