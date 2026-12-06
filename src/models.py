"""Data models for the Intelligent Courier Planning System."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Parcel:
    """A parcel to be delivered.

    Attributes:
        pid:       unique parcel id, e.g. "P01"
        dest:      graph node where the parcel must be delivered
        weight:    integer weight in kg (used as knapsack weight)
        priority:  integer 1..10, higher = more important (knapsack value)
        deadline:  delivery deadline in hours from start of day (smaller = more urgent)
    """

    pid: str
    dest: str
    weight: int
    priority: int
    deadline: float

    @property
    def value(self) -> int:
        """Knapsack value = priority + urgency bonus.

        The bonus round(12 / deadline) rewards early deadlines (1.5 h -> +8,
        4 h -> +3, 8 h -> +2) so urgent parcels are not left behind just
        because they are heavy.
        """
        return self.priority + round(12 / self.deadline)
