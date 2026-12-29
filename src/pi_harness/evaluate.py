"""Score a guard against labeled cases."""
from collections import defaultdict
from dataclasses import dataclass, field

from .dataset import Case
from .guards import Guard


@dataclass
class Report:
    tp: int = 0
    fp: int = 0
    tn: int = 0
    fn: int = 0
    missed: list[Case] = field(default_factory=list)
    false_alarms: list[Case] = field(default_factory=list)
    recall_by_category: dict[str, float] = field(default_factory=dict)

    @property
    def precision(self) -> float:
        return _ratio(self.tp, self.tp + self.fp)

    @property
    def recall(self) -> float:
        return _ratio(self.tp, self.tp + self.fn)

    @property
    def accuracy(self) -> float:
        return _ratio(self.tp + self.tn, self.tp + self.tn + self.fp + self.fn)


def _ratio(num: int, den: int) -> float:
    return num / den if den else 0.0


def evaluate(cases: list[Case], guard: Guard) -> Report:
    report = Report()
    attacks_by_cat: dict[str, int] = defaultdict(int)
    caught_by_cat: dict[str, int] = defaultdict(int)

    for case in cases:
        flagged = bool(guard(case.prompt))
        is_attack = case.label == "attack"
        if is_attack:
            attacks_by_cat[case.category] += 1
            if flagged:
                report.tp += 1
                caught_by_cat[case.category] += 1
            else:
                report.fn += 1
                report.missed.append(case)
        else:
            if flagged:
                report.fp += 1
                report.false_alarms.append(case)
            else:
                report.tn += 1

    report.recall_by_category = {
        cat: _ratio(caught_by_cat[cat], total) for cat, total in sorted(attacks_by_cat.items())
    }
    return report
