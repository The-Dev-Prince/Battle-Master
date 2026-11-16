"""Player model for party members in a combat encounter."""

from __future__ import annotations

from .combatant import Combatant


class Player(Combatant):
    def __init__(
        self,
        name: str,
        max_hp: int,
        initiative: int = 0,
        character_class: str = "",
        ability_modifiers: dict[str, int] | None = None,
    ) -> None:
        super().__init__(
            name=name,
            max_hp=max_hp,
            initiative=initiative,
            ability_modifiers=ability_modifiers,
        )
        self.character_class = character_class
