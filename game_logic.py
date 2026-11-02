"""Framework-free rules and movement state for Petal Perfect.

Keeping these classes separate makes the important game rules testable without
opening a graphics window.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from math import hypot


class CustomerState(str, Enum):
    ENTERING = "entering"
    WAITING = "waiting"
    LEAVING = "leaving"
    GONE = "gone"


@dataclass(frozen=True)
class Flower:
    name: str
    color: str
    price: int


FLOWERS = (
    Flower("Rose", "red", 8),
    Flower("Tulip", "pink", 5),
    Flower("Sunflower", "yellow", 6),
    Flower("Lily", "white", 9),
    Flower("Daisy", "white", 4),
)


@dataclass
class Bouquet:
    flowers: list[Flower] = field(default_factory=list)
    max_stems: int = 6

    def add(self, flower: Flower) -> bool:
        if len(self.flowers) >= self.max_stems:
            return False
        self.flowers.append(flower)
        return True

    @property
    def cost(self) -> int:
        return sum(flower.price for flower in self.flowers)

    def clear(self) -> None:
        self.flowers.clear()


@dataclass
class Customer:
    name: str
    requested_flower: str
    budget: int
    x: float
    y: float
    desk_target: tuple[float, float]
    door_target: tuple[float, float]
    state: CustomerState = CustomerState.ENTERING
    speed: float = 120.0

    def _move_toward(self, target: tuple[float, float], delta_time: float) -> bool:
        dx, dy = target[0] - self.x, target[1] - self.y
        distance = hypot(dx, dy)
        step = self.speed * delta_time
        if distance <= step or distance == 0:
            self.x, self.y = target
            return True
        self.x += dx / distance * step
        self.y += dy / distance * step
        return False

    def update(self, delta_time: float) -> None:
        if self.state is CustomerState.ENTERING:
            if self._move_toward(self.desk_target, delta_time):
                self.state = CustomerState.WAITING
        elif self.state is CustomerState.LEAVING:
            if self._move_toward(self.door_target, delta_time):
                self.state = CustomerState.GONE

    def complete_order(self) -> bool:
        if self.state is not CustomerState.WAITING:
            return False
        self.state = CustomerState.LEAVING
        return True


def can_interact(player_x: float, player_y: float, target_x: float, target_y: float,
                 maximum_distance: float = 70.0) -> bool:
    """Interactions are deliberately proximity-gated, not screen-wide clicks."""
    return hypot(player_x - target_x, player_y - target_y) <= maximum_distance


def bouquet_is_acceptable(customer: Customer, bouquet: Bouquet) -> tuple[bool, str]:
    if len(bouquet.flowers) < 2:
        return False, "Add at least 2 flowers."
    if bouquet.cost > customer.budget:
        return False, "That bouquet is over budget."
    if not any(flower.name == customer.requested_flower for flower in bouquet.flowers):
        return False, f"Include a {customer.requested_flower}."
    return True, "Order complete!"
