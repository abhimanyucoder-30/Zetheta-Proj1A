from memory.vector_store import LocalVectorStore


def test_memory_store_and_search(tmp_path):
    store = LocalVectorStore(tmp_path / "memory.json")
    stored = store.store("NVIDIA demand is tied to AI data center spending.", {"ticker": "NVDA", "source_type": "test"})
    assert stored["stored"] is True
    result = store.search("AI data center NVIDIA", top_k=3)
    assert result["matches"]
    assert result["matches"][0]["ticker"] == "NVDA"
