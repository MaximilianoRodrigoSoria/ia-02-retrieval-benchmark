"""Métricas de retrieval: recall@k, MRR, nDCG@k. Puras y testeables."""
from __future__ import annotations

import math
from typing import Iterable, Sequence


def recall_at_k(relevant: Iterable[str], retrieved: Sequence[str], k: int) -> float:
    rel = set(relevant)
    if not rel:
        return 0.0
    topk = retrieved[:k]
    hits = sum(1 for r in topk if r in rel)
    return hits / len(rel)


def mrr(relevant: Iterable[str], retrieved: Sequence[str]) -> float:
    rel = set(relevant)
    for rank, doc in enumerate(retrieved, start=1):
        if doc in rel:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(relevant: Iterable[str], retrieved: Sequence[str], k: int) -> float:
    rel = set(relevant)
    if not rel:
        return 0.0
    dcg = 0.0
    for i, doc in enumerate(retrieved[:k]):
        if doc in rel:
            dcg += 1.0 / math.log2(i + 2)  # rel binaria
    ideal_hits = min(len(rel), k)
    idcg = sum(1.0 / math.log2(i + 2) for i in range(ideal_hits))
    return dcg / idcg if idcg > 0 else 0.0
