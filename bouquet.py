from dataclasses import dataclass
from flower import Flower


@dataclass(frozen=True)
class Stem:
    flower: Flower
    color: str


class Bouquet:
    MAX_STEMS = 6

    def __init__(self):
        self.stems: list[Stem] = []

    def add(self, flower: Flower, color: str) -> bool:
        if len(self.stems) >= self.MAX_STEMS or color not in flower.colors:
            return False
        self.stems.append(Stem(flower, color))
        return True

    def remove_last(self):
        if self.stems:
            return self.stems.pop()
        return None

    def clear(self):
        self.stems.clear()

    @property
    def total(self):
        return sum(stem.flower.price for stem in self.stems)
