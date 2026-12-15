"""
Educational RAG Engine for CS Fundamentals.

Provides:
- Markdown-aware hierarchical chunking (preserving code blocks & tables)
- Hybrid retrieval (BM25 + TF-IDF Cosine Similarity + Reciprocal Rank Fusion)
- Multi-turn query contextualization for follow-up questions
- Streaming & non-streaming OpenRouter LLM synthesis tailored for CS students
- Practice Q&A extraction for student self-testing
"""

from __future__ import annotations

import json
import math
import os
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import httpx
import numpy as np
from scipy import sparse

TOPIC_LABELS: dict[str, str] = {
    "c_programming": "C Programming",
    "python_programming": "Python Programming",
    "data_structures": "Data Structures",
    "dbms": "DBMS",
    "computer_networks": "Computer Networks",
    "operating_systems": "Operating Systems",
}

CS_SYNONYMS: dict[str, list[str]] = {
    "ll": ["linked", "list"],
    "bst": ["binary", "search", "tree"],
    "dsu": ["disjoint", "set", "union", "find"],
    "dp": ["dynamic", "programming"],
    "lru": ["least", "recently", "used"],
    "wal": ["write", "ahead", "logging"],
    "mvcc": ["multi-version", "concurrency"],
    "2pl": ["two-phase", "locking"],
    "bcnf": ["boyce-codd"],
    "cte": ["common", "table", "expression"],
    "nat": ["network", "address", "translation"],
    "pat": ["port", "address", "translation"],
    "cow": ["copy-on-write", "fork"],
    "tlb": ["translation", "lookaside", "buffer"],
    "gil": ["global", "interpreter", "lock"],
    "ub": ["undefined", "behavior"],
    "mro": ["method", "resolution", "order"],
    "gc": ["garbage", "collector"],
    "mst": ["minimum", "spanning", "tree"],
}

STOPWORDS = {
    "a", "about", "an", "and", "are", "as", "at", "be", "by", "can", "do",
    "does", "explain", "for", "from", "give", "had", "has", "have", "how",
    "i", "if", "in", "is", "it", "its", "me", "meaning", "my", "of", "on",
    "or", "should", "so", "tell", "that", "the", "their", "them", "then",
    "there", "these", "they", "this", "to", "us", "use", "used", "was",
    "we", "were", "what", "when", "where", "which", "who", "why", "will",
    "with", "work", "works", "you", "your", "describe",
}

STYLE_INSTRUCTIONS: dict[str, str] = {
    "tutor": (
        "Adopt a clear, encouraging CS tutor style: start with a crisp intuitive summary, "
        "then walk through the technical details, include relevant code/SQL/formulas/tables "
        "from the context, and end with a 1-sentence key takeaway."
    ),
    "simple": (
        "Explain like the student is learning this for the first time: use plain everyday analogies, "
        "avoid unnecessary jargon, break steps into numbered points, and keep examples super clear."
    ),
    "exam": (
        "Format for fast exam & interview revision: use punchy bullet points, highlight time/space "
        "complexities or exact rules, call out common pitfalls/traps, and include a quick comparison table if relevant."
    ),
    "code": (
        "Focus heavily on practical implementation: show clean, well-commented code or SQL examples "
        "from the context, trace how it works step by step, and mention edge cases."
    ),
}


@dataclass
class DocumentChunk:
    chunk_id: str
    topic: str
    topic_label: str
    doc_title: str
    section: str
    source_file: str
    content: str
    word_count: int = 0
    is_qa: bool = False


@dataclass
class QuizItem:
    topic: str
    topic_label: str
    question: str
    answer: str
    source_file: str


def tokenize(text: str, expand_synonyms: bool = False) -> list[str]:
    """Tokenize text preserving technical identifiers like c++, b+, 2pl, tcp/ip."""
    raw_tokens = re.findall(r"[a-zA-Z0-9_+#]+(?:-[a-zA-Z0-9]+)*", text.lower())
    tokens: list[str] = []
    for tok in raw_tokens:
        if len(tok) == 1 and tok not in {"c", "1", "2", "3", "4"}:
            continue
        if tok in STOPWORDS:
            continue
        tokens.append(tok)
        if expand_synonyms and tok in CS_SYNONYMS:
            tokens.extend(CS_SYNONYMS[tok])
    return tokens


def load_and_chunk_documents(data_dir: str | Path) -> list[DocumentChunk]:
    """
    Parse Markdown files in data_dir into section-level chunks.
    Keeps code blocks and tables intact inside their parent section.
    """
    root = Path(data_dir)
    if not root.exists():
        raise FileNotFoundError(f"Data directory not found: {root}")

    chunks: list[DocumentChunk] = []
    md_files = sorted(root.rglob("*.md"))

    for md_path in md_files:
        rel_path = md_path.relative_to(root).as_posix()
        topic = md_path.parent.name
        topic_label = TOPIC_LABELS.get(topic, topic.replace("_", " ").title())
        raw_text = md_path.read_text(encoding="utf-8")

        lines = raw_text.splitlines()
        doc_title = md_path.stem.replace("_", " ").title()
        for line in lines:
            if line.startswith("# "):
                doc_title = line[2:].strip()
                break

        sections: list[tuple[str, str]] = []
        current_heading = "Overview"
        current_lines: list[str] = []
        in_code_block = False

        for line in lines:
            stripped = line.strip()
            if stripped.startswith("```"):
                in_code_block = not in_code_block

            if not in_code_block and line.startswith("# "):
                continue

            if not in_code_block and line.startswith("## "):
                body = "\n".join(current_lines).strip()
                if body and body != "---":
                    sections.append((current_heading, body))
                current_heading = line[3:].strip()
                current_lines = []
            else:
                current_lines.append(line)

        body = "\n".join(current_lines).strip()
        if body and body != "---":
            sections.append((current_heading, body))

        for idx, (sec_title, sec_body) in enumerate(sections):
            clean_body = re.sub(r"\n?---\s*$", "", sec_body).strip()
            if not clean_body:
                continue

            words = clean_body.split()
            is_qa = "study questions" in sec_title.lower()

            if len(words) > 380 and not is_qa:
                sub_parts = _split_by_h3(clean_body, sec_title)
                for sub_idx, (sub_title, sub_body) in enumerate(sub_parts):
                    chunks.append(
                        DocumentChunk(
                            chunk_id=f"{rel_path}::sec{idx}::{sub_idx}",
                            topic=topic,
                            topic_label=topic_label,
                            doc_title=doc_title,
                            section=sub_title,
                            source_file=rel_path,
                            content=sub_body,
                            word_count=len(sub_body.split()),
                            is_qa=is_qa,
                        )
                    )
            else:
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"{rel_path}::sec{idx}",
                        topic=topic,
                        topic_label=topic_label,
                        doc_title=doc_title,
                        section=sec_title,
                        source_file=rel_path,
                        content=clean_body,
                        word_count=len(words),
                        is_qa=is_qa,
                    )
                )

    return chunks


def _split_by_h3(body: str, parent_title: str) -> list[tuple[str, str]]:
    """Split a large ## section by ### headings while preserving code fences."""
    parts: list[tuple[str, str]] = []
    curr_title = parent_title
    curr_lines: list[str] = []
    in_code = False

    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith("### "):
            text = "\n".join(curr_lines).strip()
            if text:
                parts.append((curr_title, text))
            curr_title = f"{parent_title} > {line[4:].strip()}"
            curr_lines = []
        else:
            curr_lines.append(line)

    text = "\n".join(curr_lines).strip()
    if text:
        parts.append((curr_title, text))
    return parts


def extract_quiz_items(data_dir: str | Path) -> list[QuizItem]:
    """Extract numbered Study Questions Q&A from all markdown files."""
    root = Path(data_dir)
    items: list[QuizItem] = []

    for md_path in sorted(root.rglob("*.md")):
        topic = md_path.parent.name
        topic_label = TOPIC_LABELS.get(topic, topic.replace("_", " ").title())
        rel_path = md_path.relative_to(root).as_posix()
        text = md_path.read_text(encoding="utf-8")

        match = re.search(r"##\s+\d+\.\s+Study Questions\s*\n(.*)", text, re.DOTALL | re.IGNORECASE)
        if not match:
            continue

        qa_block = match.group(1).strip()
        pattern = re.compile(r"\d+\.\s+\*\*(.+?)\*\*\s*\n\s*(.+?)(?=\n\d+\.\s+\*\*|\Z)", re.DOTALL)
        for q_match in pattern.finditer(qa_block):
            question = q_match.group(1).strip()
            answer = " ".join(line.strip() for line in q_match.group(2).strip().splitlines())
            items.append(
                QuizItem(
                    topic=topic,
                    topic_label=topic_label,
                    question=question,
                    answer=answer,
                    source_file=rel_path,
                )
            )

    return items


class HybridRetriever:
    """
    Combines BM25 (section-weighted) and Sublinear TF-IDF Cosine Similarity
    (word unigrams + bigrams) using Reciprocal Rank Fusion (RRF).
    """

    def __init__(self, chunks: list[DocumentChunk], k1: float = 1.5, b: float = 0.35):
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.n_docs = len(chunks)

        self.doc_tokens: list[list[str]] = []
        self.doc_tf: list[Counter[str]] = []
        self.df: Counter[str] = Counter()

        for ch in chunks:
            section_toks = tokenize(ch.section)
            meta_toks = tokenize(f"{ch.topic_label} {ch.doc_title}")
            body_toks = tokenize(ch.content)
            combined = section_toks * 3 + meta_toks + body_toks
            self.doc_tokens.append(combined)
            tf = Counter(combined)
            self.doc_tf.append(tf)
            for term in tf.keys():
                self.df[term] += 1

        self.avg_dl = sum(len(t) for t in self.doc_tokens) / max(1, self.n_docs)
        self.idf: dict[str, float] = {
            term: math.log((self.n_docs - freq + 0.5) / (freq + 0.5) + 1.0)
            for term, freq in self.df.items()
        }

        self.vocab: dict[str, int] = {}
        ngram_docs: list[Counter[str]] = []
        ngram_df: Counter[str] = Counter()

        for toks in self.doc_tokens:
            bigrams = [f"{toks[i]}_{toks[i+1]}" for i in range(len(toks) - 1)]
            all_terms = toks + bigrams
            counts = Counter(all_terms)
            ngram_docs.append(counts)
            for term in counts.keys():
                ngram_df[term] += 1
                if term not in self.vocab:
                    self.vocab[term] = len(self.vocab)

        rows: list[int] = []
        cols: list[int] = []
        vals: list[float] = []
        self.ngram_idf = np.zeros(len(self.vocab), dtype=np.float32)
        for term, idx in self.vocab.items():
            self.ngram_idf[idx] = math.log((1 + self.n_docs) / (1 + ngram_df[term])) + 1.0

        for doc_idx, counts in enumerate(ngram_docs):
            for term, cnt in counts.items():
                col_idx = self.vocab[term]
                tf_weight = 1.0 + math.log(cnt)
                rows.append(doc_idx)
                cols.append(col_idx)
                vals.append(tf_weight * float(self.ngram_idf[col_idx]))

        mat = sparse.csr_matrix((vals, (rows, cols)), shape=(self.n_docs, len(self.vocab)), dtype=np.float32)
        norms = sparse.linalg.norm(mat, axis=1)
        norms[norms == 0] = 1.0
        self.tfidf_matrix = mat.multiply(1.0 / norms[:, None]).tocsr()

    def _bm25_scores(self, query_tokens: list[str]) -> np.ndarray:
        scores = np.zeros(self.n_docs, dtype=np.float32)
        for term in query_tokens:
            if term not in self.idf:
                continue
            idf_val = self.idf[term]
            for i in range(self.n_docs):
                tf = self.doc_tf[i].get(term, 0)
                if tf == 0:
                    continue
                dl = len(self.doc_tokens[i])
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / self.avg_dl))
                scores[i] += idf_val * ((tf * (self.k1 + 1.0)) / denom)
        return scores

    def _tfidf_scores(self, query_tokens: list[str]) -> np.ndarray:
        bigrams = [f"{query_tokens[i]}_{query_tokens[i+1]}" for i in range(len(query_tokens) - 1)]
        q_counts = Counter(query_tokens + bigrams)
        cols: list[int] = []
        vals: list[float] = []
        for term, cnt in q_counts.items():
            idx = self.vocab.get(term)
            if idx is not None:
                cols.append(idx)
                vals.append((1.0 + math.log(cnt)) * float(self.ngram_idf[idx]))
        if not cols:
            return np.zeros(self.n_docs, dtype=np.float32)

        q_vec = sparse.csr_matrix((vals, ([0] * len(cols), cols)), shape=(1, len(self.vocab)), dtype=np.float32)
        q_norm = sparse.linalg.norm(q_vec)
        if q_norm > 0:
            q_vec = q_vec / q_norm
        return (self.tfidf_matrix @ q_vec.T).toarray().ravel()

    def search(self, query: str, topic: str | None = None, top_k: int = 5) -> list[tuple[DocumentChunk, float]]:
        """Retrieve top_k chunks using RRF over BM25 + TF-IDF cosine similarity."""
        q_tokens = tokenize(query, expand_synonyms=True)
        if not q_tokens:
            return []

        bm25 = self._bm25_scores(q_tokens)
        tfidf = self._tfidf_scores(q_tokens)

        candidate_indices = [
            i for i, ch in enumerate(self.chunks)
            if not topic or topic == "all" or ch.topic == topic
        ]
        if not candidate_indices:
            return []

        bm25_ranked = sorted(candidate_indices, key=lambda i: float(bm25[i]), reverse=True)
        tfidf_ranked = sorted(candidate_indices, key=lambda i: float(tfidf[i]), reverse=True)

        rrf_k = 60.0
        rrf_scores: dict[int, float] = {i: 0.0 for i in candidate_indices}
        for rank, idx in enumerate(bm25_ranked):
            if bm25[idx] > 0:
                rrf_scores[idx] += 1.0 / (rrf_k + rank + 1)
        for rank, idx in enumerate(tfidf_ranked):
            if tfidf[idx] > 0:
                rrf_scores[idx] += 1.0 / (rrf_k + rank + 1)

        q_lower = query.lower().strip()
        is_broad_query = (
            bool(re.match(r"^(what\s+is|what\s+are|define|explain|intro(duction)?|overview|basics)\b", q_lower))
            and len(tokenize(query)) <= 3
        ) or len(tokenize(query)) <= 2

        raw_q_toks = set(tokenize(query, expand_synonyms=False))
        for idx in candidate_indices:
            if rrf_scores[idx] <= 0:
                continue
            ch = self.chunks[idx]
            if ch.is_qa:
                rrf_scores[idx] *= 0.65
            topic_toks = set(tokenize(ch.topic_label))
            if raw_q_toks & topic_toks:
                rrf_scores[idx] *= 1.25
                if is_broad_query and len(raw_q_toks - topic_toks) == 0:
                    sec_lower = ch.section.lower()
                    if "overview" in sec_lower or "introduction" in sec_lower:
                        rrf_scores[idx] *= 1.35
                    elif ch.source_file.split("/")[-1].startswith("01_"):
                        rrf_scores[idx] *= 1.15

        max_possible = 2.0 / (rrf_k + 1)
        ranked = sorted(candidate_indices, key=lambda i: rrf_scores[i], reverse=True)
        results: list[tuple[DocumentChunk, float]] = []
        for idx in ranked[:top_k]:
            raw_rrf = rrf_scores[idx]
            if raw_rrf <= 0:
                continue
            score_pct = min(99.0, round((raw_rrf / max_possible) * 100.0, 1))
            if score_pct < 32.0:
                continue
            results.append((self.chunks[idx], score_pct))

        return results


OUT_OF_SCOPE_MSG = (
    "This topic is **not covered** in your study dataset.\n\n"
    "I am strictly grounded in your 6 CS subjects and will not answer from outside knowledge:\n"
    "- **C Programming**\n"
    "- **Python Programming**\n"
    "- **Data Structures**\n"
    "- **DBMS**\n"
    "- **Computer Networks**\n"
    "- **Operating Systems**\n\n"
    "Try asking a question from one of these subjects!"
)


def contextualize_query(query: str, history: list[dict[str, str]] | None) -> str:
    """
    If the student asks a short follow-up (e.g. 'give me a code example', 'simplify that'),
    combine it with the last user question so retrieval stays on-topic.
    """
    if not history:
        return query
    q_toks = tokenize(query)
    follow_up_cues = {"that", "this", "it", "simplify", "example", "code", "more", "compare", "quiz", "test"}
    if len(q_toks) <= 4 or (set(query.lower().split()) & follow_up_cues and len(q_toks) <= 6):
        last_user_msgs = [m["content"] for m in history if m.get("role") == "user"]
        if last_user_msgs:
            return f"{last_user_msgs[-1]} {query}"
    return query


def build_rag_messages(
    query: str,
    results: list[tuple[DocumentChunk, float]],
    history: list[dict[str, str]] | None = None,
    style: str = "tutor",
) -> list[dict[str, str]]:
    """Build grounded system + history + user prompt messages for OpenRouter."""
    style_guide = STYLE_INSTRUCTIONS.get(style, STYLE_INSTRUCTIONS["tutor"])

    if results:
        context_blocks = [
            f"[{i}] Topic: {ch.topic_label} | File: {ch.source_file} | Section: {ch.section}\n{ch.content}"
            for i, (ch, _) in enumerate(results, 1)
        ]
        context_text = "\n\n---\n\n".join(context_blocks)
    else:
        context_text = "No matching sections were found in the CS study corpus."

    system_prompt = (
        "You are a strictly grounded Computer Science tutor for a closed-book RAG system.\n\n"
        f"Teaching Style: {style_guide}\n\n"
        "CRITICAL GROUNDING RULES (NEVER VIOLATE):\n"
        "1. Answer ONLY using facts, code, and concepts explicitly present in the Retrieved Study Material below.\n"
        "2. NEVER use outside knowledge or pretraining memory to fill gaps or answer topics not in the Retrieved Study Material.\n"
        "3. If the Retrieved Study Material does not answer the student's question, reply ONLY: "
        "'This specific topic is not covered in the current study material.' and briefly name what related topics ARE in the retrieved sources.\n"
        "4. Cite supporting sources inline using [1], [2], etc. matching the source numbers.\n"
        "5. Format cleanly in Markdown (fenced code blocks with language tags, tables, bold key terms)."
    )

    messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]

    if history:
        for msg in history[-6:]:
            role = msg.get("role")
            content = msg.get("content", "")
            if role in {"user", "assistant"} and content:
                messages.append({"role": role, "content": content[:1500]})

    messages.append(
        {
            "role": "user",
            "content": f"Retrieved Study Material:\n{context_text}\n\nStudent Question: {query}",
        }
    )
    return messages


def synthesize_openrouter_answer(
    query: str,
    results: list[tuple[DocumentChunk, float]],
    api_key: str,
    model: str = "openai/gpt-4o-mini",
    history: list[dict[str, str]] | None = None,
    style: str = "tutor",
) -> str:
    """Call OpenRouter Chat Completions API (non-streaming)."""
    if not results:
        return OUT_OF_SCOPE_MSG
    messages = build_rag_messages(query, results, history=history, style=style)
    resp = httpx.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://127.0.0.1:8000",
            "X-Title": "CS Study RAG",
        },
        json={
            "model": model,
            "messages": messages,
            "temperature": 0.25,
            "max_tokens": 1200,
        },
        timeout=45.0,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def stream_openrouter_answer(
    query: str,
    results: list[tuple[DocumentChunk, float]],
    api_key: str,
    model: str = "openai/gpt-4o-mini",
    history: list[dict[str, str]] | None = None,
    style: str = "tutor",
) -> Iterator[str]:
    """Stream token deltas from OpenRouter Chat Completions API."""
    if not results:
        yield OUT_OF_SCOPE_MSG
        return
    messages = build_rag_messages(query, results, history=history, style=style)
    with httpx.stream(
        "POST",
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://127.0.0.1:8000",
            "X-Title": "CS Study RAG",
        },
        json={
            "model": model,
            "messages": messages,
            "temperature": 0.25,
            "max_tokens": 1200,
            "stream": True,
        },
        timeout=60.0,
    ) as resp:
        resp.raise_for_status()
        for line in resp.iter_lines():
            if not line or not line.startswith("data: "):
                continue
            payload = line[6:].strip()
            if payload == "[DONE]":
                break
            try:
                chunk = json.loads(payload)
                delta = chunk["choices"][0].get("delta", {}).get("content")
                if delta:
                    yield delta
            except (json.JSONDecodeError, KeyError, IndexError):
                continue


def synthesize_local_answer(query: str, results: list[tuple[DocumentChunk, float]]) -> str:
    """Fallback local extractive answer if no LLM API key is available."""
    if not results:
        return (
            "I couldn't find a strong match for that in the current CS study corpus. "
            "Try rephrasing your question or selecting one of the 6 topics."
        )
    primary_chunk, _ = results[0]
    return f"### {primary_chunk.section}\n\n{primary_chunk.content}"
