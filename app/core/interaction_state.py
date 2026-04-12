from dataclasses import dataclass


@dataclass(frozen=True)
class InteractionState:
    year_complete: bool
    month_complete: bool
    day_complete: bool

    @property
    def completed_steps(self) -> int:
        return sum([self.year_complete, self.month_complete, self.day_complete])
