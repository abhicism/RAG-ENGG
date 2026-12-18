
# Measure what fraction of the top-k retrieved items are actually relevant
def precision_at_k(retrieved, relevant, k):
    # Keep only the first k retrieved results
    top_k = retrieved[:k]

    # Guard against empty results to avoid division by zero
    if not top_k:
        return 0.0

    # Count how many of the top-k items appear in the relevant set
    correct = sum(item in relevant for item in top_k)

    # Divide relevant hits by the number of retrieved items examined
    return correct / len(top_k)


# Measure what fraction of all relevant items were found in the top-k results
def recall_at_k(retrieved, relevant, k):
    # Guard against an empty ground-truth set to avoid division by zero
    if not relevant:
        return 0.0

    # Keep only the first k retrieved results
    top_k = retrieved[:k]

    # Count how many ground-truth items were successfully retrieved in top-k
    correct = sum(item in relevant for item in top_k)

    # Divide relevant hits by the total number of relevant items
    return correct / len(relevant)


# Measure how early the first relevant item appears (1 / rank, or 0 if not found)
def reciprocal_rank(retrieved, relevant):
    # Loop through results with 1-based rank positions (rank 1 = best)
    for rank, item in enumerate(retrieved, start=1):
        # Stop at the very first relevant match and return its reciprocal rank
        if item in relevant:
            return 1 / rank

    # No relevant item appeared anywhere in the retrieved list
    return 0.0


# Example evaluation
# Ordered list of chunk IDs returned by the retriever (most relevant first)
retrieved = ["chunk_1", "chunk_2", "chunk_3"]
# Ground-truth set of chunk IDs that actually answer the query
relevant = {"chunk_1", "chunk_3", "chunk_4"}

# Print Precision@3 (2/3 ≈ 0.667), Recall@3 (2/3 ≈ 0.667), and MRR (1/1 = 1.0)
print("Precision:", precision_at_k(retrieved, relevant, 3))
print("Recall:", recall_at_k(retrieved, relevant, 3))
print("MRR:", reciprocal_rank(retrieved, relevant))
