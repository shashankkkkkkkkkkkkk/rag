# CS Study RAG

A fast, strictly grounded **Retrieval-Augmented Generation (RAG)** study assistant for Computer Science students covering **76,000+ words** across 6 core subjects:

- **C Programming** (12 modules)
- **Python Programming** (12 modules)
- **Data Structures** (12 modules)
- **DBMS** (12 modules)
- **Computer Networks** (12 modules)
- **Operating Systems** (12 modules)

## Features
- **Hybrid Retrieval**: Combines BM25 (3x section-title weighting) + `scipy.sparse` TF-IDF cosine similarity (unigrams + bigrams) using Reciprocal Rank Fusion (RRF).
- **Strict Closed-Book Grounding**: Relevance threshold gate + closed-book system prompt prevents out-of-scope hallucinations.
- **OpenRouter Streaming**: Streams token-by-token responses via Server-Sent Events (`/api/ask/stream`).
- **4 Teaching Styles**: `Balanced Tutor`, `Simple (Beginner)`, `Exam Prep`, and `Code Focus`.
- **Flashcard Quiz Mode**: 262 extracted study Q&As across all 6 subjects.
- **Clean Web UI**: Minimal dark interface served at `http://127.0.0.1:8000` with clickable `[1]` source citations.

## Quick Start
```bash
pip install -r requirements.txt
cp .env.example .env
# Add your OPENROUTER_API_KEY in .env (optional: works in local-grounded mode without a key)
python app.py
```
Open `http://127.0.0.1:8000` in your browser.

## Run Tests
```bash
python test_rag.py
```
