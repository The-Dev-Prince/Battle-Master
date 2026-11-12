"""Repository-like manager for preset and custom combatants."""

from __future__ import annotations

from typing import Dict, List, Type

from ..models.monster import Monster
from ..models.monster_custom import MonsterCustom
from ..models.player import Player


class Compendium:
    def __init__(self) -> None:
        self._presets: Dict[str, Monster] = {}
        self._custom: Dict[str, MonsterCustom] = {}

    def add_preset_monster(self, monster: Monster) -> None:
        self._presets[monster.name] = monster

    def add_custom_monster(self, monster: MonsterCustom) -> None:
        self._custom[monster.name] = monster

    def lookup_monster(self, name: str) -> Monster | None:
        return self._presets.get(name) or self._custom.get(name)

    def list_preset_names(self) -> List[str]:
        return list(self._presets.keys())

    def save_player(self, player: Player) -> None:
        pass

    def save_monster(self, monster: MonsterCustom) -> None:
        self.add_custom_monster(monster)
