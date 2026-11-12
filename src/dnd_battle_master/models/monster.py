"""Preset monster model."""

from __future__ import annotations

from .combatant import Combatant


class Monster(Combatant):
    def __init__(self, name: str, max_hp: int, initiative: int = 0, challenge_rating: int = 0) -> None:
        super().__init__(name=name, max_hp=max_hp, initiative=initiative)
        self.challenge_rating = challenge_rating
