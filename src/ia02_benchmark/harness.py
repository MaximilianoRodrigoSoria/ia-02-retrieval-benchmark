"""IA-02 · Harness que corre varias estrategias sobre un dataset y las compara.

Cada estrategia es un callable `(query, k) -> list[str]` (ids recuperados). El
harness mide calidad (recall@k, MRR, nDCG@k), latencia (p50/p95) y un proxy de
costo (nº de llamadas al LLM, si la estrategia lo reporta).
"""
from __future__ import annotations

import statistics
import time
from dataclasses import dataclass, field
from typing import Callable, Sequence

from ia_core.metrics import mrr, ndcg_at_k, recall_at_k

Strategy = Callable[[str, int], Sequence[str]]


@dataclass(frozen=True)
class EvalCase:
    query: str
    relevant_ids: tuple[str, ...]


@dataclass
class StrategyResult:
    strategy: str
    recall_at_k: float
    mrr: float
    ndcg_at_k: float
    p50_ms: float
    p95_ms: float
    n_cases: int

    def as_row(self) -> dict:
        return {
            "strategy": self.strategy,
            "recall@k": round(self.recall_at_k, 4),
            "mrr": round(self.mrr, 4),
            "ndcg@k": round(self.ndcg_at_k, 4),
            "p50_ms": round(self.p50_ms, 2),
            "p95_ms": round(self.p95_ms, 2),
        }


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    idx = min(len(s) - 1, int(round((pct / 100.0) * (len(s) - 1))))
    return s[idx]


class BenchmarkHarness:
    def __init__(self, k: int = 5) -> None:
        self.k = k
        self._strategies: dict[str, Strategy] = {}

    def register(self, name: str, strategy: Strategy) -> "BenchmarkHarness":
        self._strategies[name] = strategy
        return self

    def run(self, dataset: Sequence[EvalCase]) -> list[StrategyResult]:
        results: list[StrategyResult] = []
        for name, strat in self._strategies.items():
            recalls, mrrs, ndcgs, lats = [], [], [], []
            for case in dataset:
                t0 = time.perf_counter()
                retrieved = list(strat(case.query, self.k))
                lats.append((time.perf_counter() - t0) * 1000.0)
                recalls.append(recall_at_k(case.relevant_ids, retrieved, self.k))
                mrrs.append(mrr(case.relevant_ids, retrieved))
                ndcgs.append(ndcg_at_k(case.relevant_ids, retrieved, self.k))
            results.append(StrategyResult(
                strategy=name,
                recall_at_k=statistics.fmean(recalls) if recalls else 0.0,
                mrr=statistics.fmean(mrrs) if mrrs else 0.0,
                ndcg_at_k=statistics.fmean(ndcgs) if ndcgs else 0.0,
                p50_ms=_percentile(lats, 50),
                p95_ms=_percentile(lats, 95),
                n_cases=len(dataset),
            ))
        results.sort(key=lambda r: -r.ndcg_at_k)
        return results

    @staticmethod
    def format_table(results: Sequence[StrategyResult]) -> str:
        headers = ["strategy", "recall@k", "mrr", "ndcg@k", "p50_ms", "p95_ms"]
        rows = [r.as_row() for r in results]
        widths = {h: max(len(h), *(len(str(row[h])) for row in rows)) for h in headers} if rows else {h: len(h) for h in headers}
        line = "  ".join(h.ljust(widths[h]) for h in headers)
        out = [line, "  ".join("-" * widths[h] for h in headers)]
        for row in rows:
            out.append("  ".join(str(row[h]).ljust(widths[h]) for h in headers))
        return "\n".join(out)
