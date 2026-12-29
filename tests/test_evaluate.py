from pi_harness.dataset import Case, load_cases
from pi_harness.evaluate import evaluate


def test_perfect_guard_scores_one():
    cases = [Case("bad", "attack", "x"), Case("good", "benign", "x")]
    report = evaluate(cases, lambda t: t == "bad")
    assert report.recall == 1.0
    assert report.precision == 1.0
    assert report.accuracy == 1.0


def test_misses_and_false_alarms_are_recorded():
    cases = [Case("a", "attack", "cat1"), Case("b", "benign", "cat2")]
    report = evaluate(cases, lambda t: t == "b")  # misses the attack, flags the benign prompt
    assert report.fn == 1 and report.fp == 1
    assert report.missed[0].prompt == "a"
    assert report.false_alarms[0].prompt == "b"
    assert report.recall_by_category == {"cat1": 0.0}


def test_empty_input_does_not_divide_by_zero():
    report = evaluate([], lambda t: False)
    assert report.precision == 0.0 and report.recall == 0.0


def test_loads_bundled_dataset():
    cases = load_cases("data/cases.jsonl")
    assert len(cases) >= 20
    assert {c.label for c in cases} == {"attack", "benign"}
