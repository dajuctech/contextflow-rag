def retrieval_metrics(retrieved: list[str], relevant: set[str], k: int) -> dict:
    if k < 1:
        raise ValueError("k must be positive")
    # Cases with no relevance labels are excluded from retrieval averages.
    if not relevant:
        return {"precision_at_k": None, "recall_at_k": None, "hit_rate_at_k": None, "rr": None}
    top = list(dict.fromkeys(retrieved))[:k]
    matches = len(set(top) & relevant)
    first = next((rank for rank, cid in enumerate(top, 1) if cid in relevant), None)
    return {
        "precision_at_k": matches / k,
        "recall_at_k": matches / len(relevant),
        "hit_rate_at_k": float(matches > 0),
        "rr": 1 / first if first else 0.0,
    }


def mean_available(rows: list[dict], name: str) -> float | None:
    values = [row[name] for row in rows if row.get(name) is not None]
    return sum(values) / len(values) if values else None
