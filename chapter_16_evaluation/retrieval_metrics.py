"""Evaluate ChromaDB retrieval quality using Hit Rate@K, Precision@K, Recall@K, and MRR."""

from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# 1. Resolve paths relative to project root so the script works from any directory
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "chapter_10_ingestion" / "vector_store"
COLLECTION_NAME = "rag_documents"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
TOP_K = 3


# 2. Evaluation dataset: question paired with ground-truth relevant chunk IDs
EVAL_DATASET = [
    {
        "question": "What is FastAPI?",
        "relevant_ids": {"fastapi_tutorial-page-1-chunk-0"},
    },
    {
        "question": "How does Pydantic validate request data in FastAPI?",
        "relevant_ids": {"fastapi_tutorial-page-2-chunk-0"},
    },
    {
        "question": "What is dependency injection in FastAPI?",
        "relevant_ids": {"fastapi_tutorial-page-3-chunk-0"},
    },
    {
        "question": "How do you configure CORS middleware in FastAPI?",
        "relevant_ids": {"fastapi_tutorial-page-3-chunk-1"},
    },
    {
        "question": "How do you run FastAPI with Uvicorn?",
        "relevant_ids": {"fastapi_tutorial-page-4-chunk-0"},
    },
]


def hit_at_k(retrieved_ids: list[str], relevant_ids: set[str]) -> float:
    """Return 1.0 if at least one relevant ID appears in retrieved_ids, else 0.0."""
    return 1.0 if any(doc_id in relevant_ids for doc_id in retrieved_ids) else 0.0


def precision_at_k(retrieved_ids: list[str], relevant_ids: set[str]) -> float:
    """Return the fraction of retrieved_ids that are relevant."""
    if not retrieved_ids:
        return 0.0
    hits = sum(1 for doc_id in retrieved_ids if doc_id in relevant_ids)
    return hits / len(retrieved_ids)


def recall_at_k(retrieved_ids: list[str], relevant_ids: set[str]) -> float:
    """Return the fraction of relevant_ids found in retrieved_ids."""
    if not relevant_ids:
        return 0.0
    hits = sum(1 for doc_id in retrieved_ids if doc_id in relevant_ids)
    return hits / len(relevant_ids)


def reciprocal_rank(retrieved_ids: list[str], relevant_ids: set[str]) -> float:
    """Return 1 / rank of the first relevant result (1-indexed), or 0.0 if none."""
    for rank, doc_id in enumerate(retrieved_ids, start=1):
        if doc_id in relevant_ids:
            return 1.0 / rank
    return 0.0


def evaluate_retrieval(
    collection: chromadb.Collection,
    model: SentenceTransformer,
    dataset: list[dict],
    top_k: int = TOP_K,
) -> dict[str, float]:
    """Run retrieval over dataset and print per-query and aggregate metrics."""
    if not dataset:
        raise ValueError("Evaluation dataset cannot be empty.")

    totals = {"hit": 0.0, "precision": 0.0, "recall": 0.0, "rr": 0.0}

    print(f"Evaluating {len(dataset)} queries against '{collection.name}' (top_k={top_k})...\n")

    for index, sample in enumerate(dataset, start=1):
        question = sample["question"]
        relevant_ids = sample["relevant_ids"]

        query_embedding = model.encode(question, normalize_embeddings=True).tolist()
        results = collection.query(query_embeddings=[query_embedding], n_results=top_k)

        ids_nested = results.get("ids") or []
        retrieved_ids = ids_nested[0] if ids_nested else []

        hit = hit_at_k(retrieved_ids, relevant_ids)
        prec = precision_at_k(retrieved_ids, relevant_ids)
        rec = recall_at_k(retrieved_ids, relevant_ids)
        rr = reciprocal_rank(retrieved_ids, relevant_ids)

        totals["hit"] += hit
        totals["precision"] += prec
        totals["recall"] += rec
        totals["rr"] += rr

        print(f"Query {index}: {question}")
        print(f"  Expected : {sorted(relevant_ids)}")
        print(f"  Retrieved: {retrieved_ids}")
        print(f"  Hit@{top_k}={hit:.2f} | Precision@{top_k}={prec:.2f} | Recall@{top_k}={rec:.2f} | RR={rr:.2f}\n")

    count = len(dataset)
    summary = {
        f"hit_rate@{top_k}": totals["hit"] / count,
        f"mean_precision@{top_k}": totals["precision"] / count,
        f"mean_recall@{top_k}": totals["recall"] / count,
        "mrr": totals["rr"] / count,
    }

    print("=== Aggregate Retrieval Metrics ===")
    for metric_name, value in summary.items():
        print(f"  {metric_name}: {value:.4f}")

    return summary


def main() -> None:
    """Connect to ChromaDB, load the embedding model, and run retrieval evaluation."""
    client = chromadb.PersistentClient(path=str(DB_PATH))
    collection = client.get_collection(name=COLLECTION_NAME)
    model = SentenceTransformer(EMBEDDING_MODEL)
    evaluate_retrieval(collection=collection, model=model, dataset=EVAL_DATASET, top_k=TOP_K)


if __name__ == "__main__":
    main()
