"""
FastAPI Backend for the CS Education RAG Assistant.
Run with: python app.py
"""

from __future__ import annotations

import json
import os
import time
from collections import Counter
from pathlib import Path
from typing import Iterator, Optional

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from rag_engine import (
    TOPIC_LABELS,
    HybridRetriever,
    contextualize_query,
    extract_quiz_items,
    load_and_chunk_documents,
    stream_openrouter_answer,
    synthesize_local_answer,
    synthesize_openrouter_answer,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
STATIC_DIR = BASE_DIR / "static"

load_dotenv(BASE_DIR / ".env")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini").strip()

app = FastAPI(title="CS Study RAG", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

CHUNKS = load_and_chunk_documents(DATA_DIR)
RETRIEVER = HybridRetriever(CHUNKS)
QUIZ_ITEMS = extract_quiz_items(DATA_DIR)

SUGGESTED_QUESTIONS: dict[str, list[str]] = {
    "all": [
        "What is C programming and where is it used?",
        "How does Python's GIL affect threading vs multiprocessing?",
        "How does Union-Find achieve O(alpha(N)) time?",
        "Explain BCNF vs 3NF with an example",
        "How does the TCP 3-way handshake work?",
        "What is Copy-on-Write in fork() and why is it fast?",
    ],
    "c_programming": [
        "What is the difference between const int *p and int * const p?",
        "How does struct padding and memory alignment work in C?",
        "When should I use memmove instead of memcpy?",
        "What are common Undefined Behavior pitfalls in C?",
    ],
    "python_programming": [
        "Why is collections.deque faster than list for queues?",
        "What does @dataclass(frozen=True, slots=True) do?",
        "Explain the late binding closure gotcha in Python loops",
        "What happens if you call blocking code inside asyncio?",
    ],
    "data_structures": [
        "Compare Fenwick Tree vs Segment Tree",
        "How do you design an O(1) LRU Cache?",
        "Why is Merge Sort preferred for linked lists?",
        "Compare Dijkstra's vs Bellman-Ford algorithm",
    ],
    "dbms": [
        "What is the difference between RANK() and DENSE_RANK()?",
        "Why is NOT EXISTS safer than NOT IN in SQL?",
        "Explain the 3 phases of ARIES crash recovery",
        "How does MVCC prevent read-write lock contention?",
    ],
    "computer_networks": [
        "How do you subnet 192.168.10.0/24 into 4 equal subnets?",
        "How does traceroute discover intermediate routers?",
        "Compare Layer 4 vs Layer 7 load balancers",
        "What changed in the TLS 1.3 handshake?",
    ],
    "operating_systems": [
        "Why can't you kill -9 a zombie process?",
        "What is Belady's Anomaly in page replacement?",
        "Explain Priority Inversion and Priority Inheritance",
        "How do Linux containers isolate processes using namespaces and cgroups?",
    ],
}


class ChatTurn(BaseModel):
    role: str
    content: str


class AskRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1500)
    topic: str = Field(default="all")
    top_k: int = Field(default=5, ge=1, le=8)
    style: str = Field(default="tutor")
    history: list[ChatTurn] = Field(default_factory=list)
    model: Optional[str] = Field(default=None)


def _format_sources(results) -> list[dict]:
    return [
        {
            "index": idx,
            "chunk_id": ch.chunk_id,
            "topic": ch.topic,
            "topic_label": ch.topic_label,
            "doc_title": ch.doc_title,
            "section": ch.section,
            "source_file": ch.source_file,
            "score": score,
            "content": ch.content,
        }
        for idx, (ch, score) in enumerate(results, 1)
    ]


@app.get("/")
def serve_index() -> FileResponse:
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="UI not found at static/index.html")
    return FileResponse(index_path)


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "llm_enabled": bool(OPENROUTER_API_KEY),
        "model": OPENROUTER_MODEL if OPENROUTER_API_KEY else "local-grounded",
        "total_chunks": len(CHUNKS),
        "total_quiz_items": len(QUIZ_ITEMS),
        "topics": list(TOPIC_LABELS.keys()),
    }


@app.get("/api/topics")
def get_topics() -> dict:
    chunk_counts = Counter(c.topic for c in CHUNKS)
    word_counts = Counter()
    doc_sets: dict[str, set[str]] = {k: set() for k in TOPIC_LABELS}
    for c in CHUNKS:
        word_counts[c.topic] += c.word_count
        doc_sets.setdefault(c.topic, set()).add(c.source_file)

    topics = [
        {
            "id": key,
            "label": label,
            "chunks": chunk_counts.get(key, 0),
            "docs": len(doc_sets.get(key, set())),
            "words": word_counts.get(key, 0),
            "suggestions": SUGGESTED_QUESTIONS.get(key, []),
        }
        for key, label in TOPIC_LABELS.items()
    ]

    return {
        "topics": topics,
        "all_suggestions": SUGGESTED_QUESTIONS["all"],
        "total_chunks": len(CHUNKS),
        "total_words": sum(word_counts.values()),
        "llm_enabled": bool(OPENROUTER_API_KEY),
        "model": OPENROUTER_MODEL if OPENROUTER_API_KEY else "local-grounded",
    }


@app.post("/api/ask")
def ask_question(req: AskRequest) -> dict:
    t0 = time.perf_counter()
    query = req.query.strip()
    history_dicts = [{"role": t.role, "content": t.content} for t in req.history]
    search_query = contextualize_query(query, history_dicts)
    results = RETRIEVER.search(query=search_query, topic=req.topic, top_k=req.top_k)

    model = (req.model or OPENROUTER_MODEL).strip()
    mode = f"OpenRouter · {model}"
    llm_error = None

    if OPENROUTER_API_KEY:
        try:
            answer = synthesize_openrouter_answer(
                query=query,
                results=results,
                api_key=OPENROUTER_API_KEY,
                model=model,
                history=history_dicts,
                style=req.style,
            )
        except Exception as exc:
            llm_error = str(exc)
            answer = synthesize_local_answer(query, results)
            mode = "local-grounded (fallback)"
    else:
        answer = synthesize_local_answer(query, results)
        mode = "local-grounded"

    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    return {
        "query": query,
        "topic": req.topic,
        "answer": answer,
        "sources": _format_sources(results),
        "mode": mode,
        "llm_error": llm_error,
        "latency_ms": latency_ms,
    }


@app.post("/api/ask/stream")
def ask_question_stream(req: AskRequest) -> StreamingResponse:
    t0 = time.perf_counter()
    query = req.query.strip()
    history_dicts = [{"role": t.role, "content": t.content} for t in req.history]
    search_query = contextualize_query(query, history_dicts)
    results = RETRIEVER.search(query=search_query, topic=req.topic, top_k=req.top_k)
    sources = _format_sources(results)
    model = (req.model or OPENROUTER_MODEL).strip()

    def event_stream() -> Iterator[str]:
        retrieval_ms = round((time.perf_counter() - t0) * 1000, 1)
        meta = {
            "type": "meta",
            "sources": sources,
            "mode": f"OpenRouter · {model}" if OPENROUTER_API_KEY else "local-grounded",
            "retrieval_ms": retrieval_ms,
        }
        yield f"data: {json.dumps(meta)}\n\n"

        if OPENROUTER_API_KEY:
            try:
                for delta in stream_openrouter_answer(
                    query=query,
                    results=results,
                    api_key=OPENROUTER_API_KEY,
                    model=model,
                    history=history_dicts,
                    style=req.style,
                ):
                    yield f"data: {json.dumps({'type': 'token', 'content': delta})}\n\n"
            except Exception as exc:
                fallback = synthesize_local_answer(query, results)
                yield f"data: {json.dumps({'type': 'error', 'message': str(exc)})}\n\n"
                yield f"data: {json.dumps({'type': 'token', 'content': fallback})}\n\n"
        else:
            fallback = synthesize_local_answer(query, results)
            yield f"data: {json.dumps({'type': 'token', 'content': fallback})}\n\n"

        total_ms = round((time.perf_counter() - t0) * 1000, 1)
        yield f"data: {json.dumps({'type': 'done', 'latency_ms': total_ms})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.get("/api/quiz")
def get_quiz(topic: str = "all") -> dict:
    items = [
        {
            "topic": item.topic,
            "topic_label": item.topic_label,
            "question": item.question,
            "answer": item.answer,
            "source_file": item.source_file,
        }
        for item in QUIZ_ITEMS
        if topic == "all" or item.topic == topic
    ]
    return {"items": items, "count": len(items)}


if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)
