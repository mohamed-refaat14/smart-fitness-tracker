from dataclasses import dataclass
from typing import Protocol


class ProgressStrategy(Protocol):
    def percent(self, current: float, target: float) -> float: ...


class DailyGoal:
    def percent(self, current, target):
        return round(current / target * 100, 1)


@dataclass
class WeightGoal:
    starting_weight: float

    def percent(self, current, target):
        if self.starting_weight == target:
            return 100 if current == target else 0
        return (current - self.starting_weight) / (target - self.starting_weight) * 100


def progress_percent(current, target, strategy: ProgressStrategy):
    if current is None or target is None or target <= 0:
        return None
    return max(0, min(100, strategy.percent(current, target)))
