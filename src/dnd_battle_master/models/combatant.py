"""Base combatant model used by players and monsters."""

from __future__ import annotations


class Combatant:
    ABILITY_NAMES = (
        "strength",
        "dexterity",
        "constitution",
        "intelligence",
        "wisdom",
        "charisma",
    )

    def __init__(
        self,
        name: str,
        max_hp: int = 1,
        initiative: int = 0,
        ability_modifiers: dict[str, int] | None = None,
    ) -> None:
        if max_hp <= 0:
            raise ValueError("max_hp must be greater than zero")
        self.name = name
        self.max_hp = max_hp
        self.current_hp = max_hp
        self.initiative = initiative
        self.ability_modifiers = {name: 0 for name in self.ABILITY_NAMES}
        if ability_modifiers is not None:
            unknown_abilities = set(ability_modifiers) - set(self.ABILITY_NAMES)
            if unknown_abilities:
                names = ", ".join(sorted(unknown_abilities))
                raise ValueError(f"Unknown ability modifiers: {names}")
            self.ability_modifiers.update(ability_modifiers)
        self.alive = True

    def damage(self, amount: int) -> None:
        if amount < 0:
            raise ValueError("damage amount cannot be negative")
        self.current_hp = max(0, self.current_hp - amount)
        if self.current_hp <= 0:
            self.alive = False

    def heal(self, amount: int) -> None:
        if amount < 0:
            raise ValueError("healing amount cannot be negative")
        self.current_hp = min(self.max_hp, self.current_hp + amount)
        self.alive = self.current_hp > 0

    @property
    def hp_percent(self) -> float:
        if self.max_hp <= 0:
            return 0.0
        return (self.current_hp / self.max_hp) * 100

    @property
    def dexterity_modifier(self) -> int:
        return self.ability_modifiers["dexterity"]
