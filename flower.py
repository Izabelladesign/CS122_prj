from dataclasses import dataclass


@dataclass(frozen=True)
class Flower:
    name: str
    colors: tuple[str, ...]
    meaning: str
    price: int

    @classmethod
    def from_dict(cls, data):
        return cls(data['name'], tuple(data['colors']), data['meaning'], data['price'])
