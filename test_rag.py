"""
End-to-end verification of the CS Education RAG system:
1. Chunking & code-block integrity
2. Retrieval accuracy across realistic student questions for all 6 topics
3. FastAPI HTTP endpoints via TestClient
"""

from fastapi.testclient import TestClient

from app import CHUNKS, QUIZ_ITEMS, RETRIEVER, app


def test_corpus_loaded():
    assert len(CHUNKS) >= 90, f"Expected >=90 chunks, got {len(CHUNKS)}"
    assert len(QUIZ_ITEMS) >= 40, f"Expected >=40 quiz items, got {len(QUIZ_ITEMS)}"
    # Ensure no chunk has an unclosed code fence
    for ch in CHUNKS:
        fence_count = ch.content.count("```")
        assert fence_count % 2 == 0, f"Unclosed code fence in {ch.chunk_id}"


def test_student_retrieval_accuracy():
    cases = [
        ("what is c programming", "c_programming", "dennis ritchie"),
        ("what is python programming", "python_programming", "guido van rossum"),
        ("what is dbms", "dbms", "structured data"),
        ("what is operating systems", "operating_systems", "intermediary"),
        ("What is the difference between malloc and calloc?", "c_programming", "malloc"),
        ("How does struct padding work in C?", "c_programming", "padding"),
        ("Why is deque faster than list for FIFO queue in Python?", "python_programming", "deque"),
        ("Explain late binding in Python loop closures", "python_programming", "closure"),
        ("How does Union-Find achieve O(alpha(N))?", "data_structures", "path compression"),
        ("How do you design an O(1) LRU Cache?", "data_structures", "doubly linked list"),
        ("Explain BCNF vs 3NF", "dbms", "super key"),
        ("What are the 3 phases of ARIES recovery?", "dbms", "redo"),
        ("How does the TCP 3-way handshake work?", "computer_networks", "syn"),
        ("How does traceroute discover routers?", "computer_networks", "ttl"),
        ("Why can't kill -9 terminate a zombie process?", "operating_systems", "wait"),
        ("What is Belady's Anomaly?", "operating_systems", "fifo"),
    ]

    for query, expected_topic, expected_keyword in cases:
        results = RETRIEVER.search(query, top_k=3)
        assert results, f"No results for: {query}"
        top_chunk, score = results[0]
        assert top_chunk.topic == expected_topic, (
            f"Query '{query}' got top topic '{top_chunk.topic}' instead of '{expected_topic}'"
        )
        combined_top2 = " ".join(r[0].content.lower() for r in results[:2])
        assert expected_keyword in combined_top2, (
            f"Query '{query}' missing keyword '{expected_keyword}' in top-2 chunks"
        )


def test_api_endpoints():
    client = TestClient(app)

    r_root = client.get("/")
    assert r_root.status_code == 200
    assert "<title>CS Study</title>" in r_root.text

    r_health = client.get("/api/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"
    assert r_health.json()["llm_enabled"] is True

    r_topics = client.get("/api/topics")
    assert r_topics.status_code == 200
    assert len(r_topics.json()["topics"]) == 6

    r_ask = client.post("/api/ask", json={"query": "What is C programming?", "topic": "all"})
    assert r_ask.status_code == 200
    data = r_ask.json()
    assert data["sources"], "Expected non-empty sources"
    assert data["llm_error"] is None, f"LLM error: {data['llm_error']}"
    assert "Dennis Ritchie" in data["answer"] or "C" in data["answer"]

    r_stream = client.post("/api/ask/stream", json={"query": "Explain MVCC in DBMS briefly", "topic": "dbms"})
    assert r_stream.status_code == 200
    assert '"type": "meta"' in r_stream.text
    assert '"type": "token"' in r_stream.text
    assert '"type": "done"' in r_stream.text

    # Out-of-scope queries MUST NOT be answered from LLM pretraining memory
    r_oos = client.post("/api/ask", json={"query": "Explain Kubernetes pods", "topic": "all"})
    assert r_oos.status_code == 200
    oos_ans = r_oos.json()["answer"].lower()
    assert "not covered" in oos_ans, f"Expected out-of-scope refusal, got: {oos_ans[:200]}"
    assert "pod" not in oos_ans and "yaml" not in oos_ans

    r_quiz = client.get("/api/quiz?topic=operating_systems")
    assert r_quiz.status_code == 200
    assert r_quiz.json()["count"] >= 6


if __name__ == "__main__":
    test_corpus_loaded()
    test_student_retrieval_accuracy()
    test_api_endpoints()
    print(f"ALL TESTS PASSED! ({len(CHUNKS)} chunks, {len(QUIZ_ITEMS)} quiz items)")
