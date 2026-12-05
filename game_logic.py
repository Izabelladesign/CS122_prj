"""Flowers, bouquets, and customer movement."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from math import hypot
import json
from pathlib import Path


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
    meaning: str = ""


with (Path(__file__).parent / "data" / "flowers.json").open(encoding="utf-8") as file:
    FLOWERS = tuple(Flower(**entry) for entry in json.load(file))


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

    requested_flower: str = ""
    budget: int = 0
    x: float = 0
    y: float = 0
    desk_target: tuple[float, float] = (0, 0)
    door_target: tuple[float, float] = (0, 0)

    occasion: str = ""
    request: str = ""
    required_flowers: list[str] = field(default_factory=list)
    preferred_colors: list[str] = field(default_factory=list)
    style: str = ""

    state: CustomerState = CustomerState.ENTERING
    speed: float = 120.0

    def _move_toward(
        self,
        target: tuple[float, float],
        delta_time: float,
    ) -> bool:
        dx = target[0] - self.x
        dy = target[1] - self.y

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


def can_interact(
    player_x: float,
    player_y: float,
    target_x: float,
    target_y: float,
    maximum_distance: float = 70.0,
) -> bool:
    """The player must be near an object to interact with it."""
    return hypot(player_x - target_x, player_y - target_y) <= maximum_distance


