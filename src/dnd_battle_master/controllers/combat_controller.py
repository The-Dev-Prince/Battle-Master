"""Controller that coordinates UI actions with battle state and monster lookup."""

from __future__ import annotations

from ..bestiary_manager.compendium import Compendium
from ..models.battle import Battle
from ..models.combatant import Combatant
from ..models.monster_custom import MonsterCustom
from ..models.player import Player


class CombatController:
    def __init__(self, battle: Battle, compendium: Compendium) -> None:
        self.battle = battle
        self.compendium = compendium

    def add_combatant_by_name(self, name: str, max_hp: int, initiative: int = 0) -> Combatant:
        combatant = Combatant(name=name, max_hp=max_hp, initiative=initiative)
        self.battle.add_combatant(combatant)
        return combatant

    def add_player(self, name: str, max_hp: int, initiative: int = 0) -> Player:
        player = Player(name=name, max_hp=max_hp, initiative=initiative)
        self.battle.add_combatant(player)
        return player

    def add_custom_monster(self, name: str, max_hp: int, initiative: int = 0) -> MonsterCustom:
        monster = MonsterCustom(name=name, max_hp=max_hp, initiative=initiative)
        self.compendium.save_monster(monster)
        self.battle.add_combatant(monster)
        return monster

    def add_monster_from_compendium(
        self, monster_name: str, initiative: int | None = None
    ) -> Combatant | None:
        monster = self.compendium.lookup_monster(monster_name)
        if monster is None:
            return None
        new_instance = Combatant(
            monster.name,
            monster.max_hp,
            monster.initiative if initiative is None else initiative,
        )
        self.battle.add_combatant(new_instance)
        return new_instance

    def apply_damage(self, combatant: Combatant, amount: int) -> None:
        combatant.damage(amount)
        self.battle.remove_defeated_combatants()

    def apply_healing(self, combatant: Combatant, amount: int) -> None:
        combatant.heal(amount)

    def next_turn(self) -> Combatant | None:
        return self.battle.next_turn()
