from ia02_benchmark import BenchmarkHarness, EvalCase


def test_harness_ranks_best_strategy_first():
    ds = [EvalCase("q1", ("a", "b")), EvalCase("q2", ("c",))]
    good = lambda q, k: {"q1": ["a", "b"], "q2": ["c"]}[q][:k]
    bad = lambda q, k: {"q1": ["z", "y"], "q2": ["x"]}[q][:k]
    res = BenchmarkHarness(k=3).register("good", good).register("bad", bad).run(ds)
    assert res[0].strategy == "good"
    assert res[0].recall_at_k == 1.0
    assert res[-1].strategy == "bad"
