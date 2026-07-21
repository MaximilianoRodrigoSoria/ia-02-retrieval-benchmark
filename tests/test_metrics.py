from ia_core import recall_at_k, mrr, ndcg_at_k


def test_metrics():
    assert recall_at_k({"b", "d"}, ["a", "b", "c", "d"], 4) == 1.0
    assert mrr({"b"}, ["a", "b", "c"]) == 0.5
    assert ndcg_at_k({"a", "b"}, ["a", "b", "c"], 3) == 1.0
