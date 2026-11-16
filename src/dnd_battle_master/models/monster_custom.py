"""Custom monster model for user-defined creatures."""

from __future__ import annotations

from .monster import Monster


class MonsterCustom(Monster):
    def __init__(
        self,
        name: str,
        max_hp: int,
        initiative: int = 0,
        challenge_rating: int = 0,
        ability_modifiers: dict[str, int] | None = None,
    ) -> None:
        super().__init__(
            name=name,
            max_hp=max_hp,
            initiative=initiative,
            challenge_rating=challenge_rating,
            ability_modifiers=ability_modifiers,
        )
        self.custom_stats = {}

    def set_ac(self, value: int) -> None:
        self.ac = value

    def set_stats(self, stats: dict) -> None:
        self.custom_stats = stats
