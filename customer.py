from dataclasses import dataclass


@dataclass
class Customer:
    name: str
    occasion: str
    request: str
    budget: int
    required_flowers: list[str]
    preferred_colors: list[str]
    style: str

    @classmethod
    def from_dict(cls, data):
        return cls(**data)
