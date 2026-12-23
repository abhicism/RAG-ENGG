"""Evaluate retrieval quality at K=3 and K=5, with an optional faithfulness review."""

import argparse
import json
import os
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = Path(__file__).with_name("test_questions.json")
DB_PATH = BASE_DIR / "chapter_10_ingestion" / "vector_store"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
TOP_K_VALUES = (3, 5)


def precision_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    """Fraction of the first K retrieved chunks that are relevant."""
    if k <= 0:
        raise ValueError("k must be positive")
    top_k = retrieved[:k]
    return sum(chunk_id in relevant for chunk_id in top_k) / k


def recall_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    """Fraction of known relevant chunks found in the first K results."""
    if k <= 0:
        raise ValueError("k must be positive")
    if not relevant:
        return 0.0
    return sum(chunk_id in relevant for chunk_id in retrieved[:k]) / len(relevant)


def reciprocal_rank(retrieved: list[str], relevant: set[str]) -> float:
    """Return the reciprocal rank of the first relevant retrieved chunk."""
    for rank, chunk_id in enumerate(retrieved, start=1):
        if chunk_id in relevant:
            return 1 / rank
    return 0.0


def load_questions() -> list[dict]:
    questions = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    if not isinstance(questions, list) or not questions:
        raise ValueError(f"{DATASET_PATH} must contain at least one question")
    for index, item in enumerate(questions, start=1):
        if not item.get("question") or not item.get("relevant_chunk_ids"):
            raise ValueError(f"Question {index} needs question and relevant_chunk_ids")
    return questions


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--review-faithfulness",
        action="store_true",
        help="Generate answers with Ollama and display context for a human faithfulness review.",
    )
    args = parser.parse_args()

    questions = load_questions()
    collection = chromadb.PersistentClient(path=str(DB_PATH)).get_collection("rag_documents")
    model = SentenceTransformer(EMBEDDING_MODEL)
    retrieved_by_question = []

    for item in questions:
        embedding = model.encode(item["question"], normalize_embeddings=True).tolist()
        result = collection.query(
            query_embeddings=[embedding],
            n_results=max(TOP_K_VALUES),
            include=["documents"],
        )
        ids = result["ids"][0]
        documents = result["documents"][0]
        retrieved_by_question.append((item, ids, documents))

    print(f"Evaluating {len(questions)} questions against {collection.count()} stored chunks")
    for k in TOP_K_VALUES:
        precision_scores = []
        recall_scores = []
        reciprocal_ranks = []
        hits = []
        for item, ids, _ in retrieved_by_question:
            relevant = set(item["relevant_chunk_ids"])
            retrieved = ids[:k]
            precision_scores.append(precision_at_k(retrieved, relevant, k))
            recall_scores.append(recall_at_k(retrieved, relevant, k))
            reciprocal_ranks.append(reciprocal_rank(retrieved, relevant))
            hits.append(float(any(chunk_id in relevant for chunk_id in retrieved)))

        count = len(questions)
        print(
            f"\nK={k}: Hit Rate={sum(hits) / count:.3f}, "
            f"Precision@{k}={sum(precision_scores) / count:.3f}, "
            f"Recall@{k}={sum(recall_scores) / count:.3f}, "
            f"MRR={sum(reciprocal_ranks) / count:.3f}"
        )

    if args.review_faithfulness:
        import ollama

        ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2:1b")
        print("\nFaithfulness review (human judgment required)")
        print("Mark each answer: Faithful / Partly faithful / Unsupported.")
        print("Check that every factual claim is supported by the displayed context.\n")
        for item, ids, documents in retrieved_by_question:
            context = "\n\n".join(documents[:3])
            prompt = (
                "Answer the question using only the context. If unsupported, say you "
                "do not have enough information.\n\n"
                f"Context:\n{context}\n\nQuestion:\n{item['question']}"
            )
            response = ollama.chat(
                model=ollama_model,
                messages=[{"role": "user", "content": prompt}],
            )
            print(f"Question: {item['question']}")
            print(f"Retrieved IDs (top 3): {', '.join(ids[:3])}")
            print(f"Context:\n{context}")
            print(f"Generated answer:\n{response['message']['content']}")
            print("Review: ______ | Unsupported claims: ______\n")


if __name__ == "__main__":
    main()
