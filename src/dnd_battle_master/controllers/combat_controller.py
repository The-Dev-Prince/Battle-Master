"""Controller that coordinates UI actions with battle state and monster lookup."""

from __future__ import annotations

from random import randint

from ..bestiary_manager.compendium import Compendium
from ..models.battle import Battle
from ..models.combatant import Combatant
from ..models.monster import Monster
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

    def add_player(
        self,
        name: str,
        max_hp: int,
        initiative: int = 0,
        ability_modifiers: dict[str, int] | None = None,
    ) -> Player:
        player = Player(
            name=name,
            max_hp=max_hp,
            initiative=initiative,
            ability_modifiers=ability_modifiers,
        )
        self.battle.add_combatant(player)
        return player

    def add_custom_monster(
        self,
        name: str,
        max_hp: int,
        ability_modifiers: dict[str, int] | None = None,
    ) -> MonsterCustom:
        monster = MonsterCustom(
            name=name,
            max_hp=max_hp,
            ability_modifiers=ability_modifiers,
        )
        self.compendium.save_monster(monster)
        return self._add_monster_instance(monster)

    def add_monster_from_compendium(self, monster_name: str) -> Monster | None:
        monster = self.compendium.lookup_monster(monster_name)
        if monster is None:
            return None
        return self._add_monster_instance(monster)

    def add_saved_player_from_compendium(self, player_name: str) -> Player | None:
        saved_player = self.compendium.lookup_player(player_name)
        if saved_player is None:
            return None
        player = Player(
            name=saved_player.name,
            max_hp=saved_player.max_hp,
            initiative=saved_player.initiative,
            character_class=saved_player.character_class,
            ability_modifiers=dict(saved_player.ability_modifiers),
        )
        self.battle.add_combatant(player)
        return player

    def delete_saved_combatant(self, name: str) -> bool:
        if self.compendium.is_builtin_preset(name):
            return False
        return self.compendium.delete_saved_combatant(name)

    def _add_monster_instance(self, monster: Monster) -> Monster:
        initiative = randint(1, 20) + monster.dexterity_modifier
        ability_modifiers = dict(monster.ability_modifiers)
        if isinstance(monster, MonsterCustom):
            instance = MonsterCustom(
                name=monster.name,
                max_hp=monster.max_hp,
                initiative=initiative,
                challenge_rating=monster.challenge_rating,
                ability_modifiers=ability_modifiers,
            )
            instance.set_stats(dict(monster.custom_stats))
            if hasattr(monster, "ac"):
                instance.set_ac(monster.ac)
        else:
            instance = Monster(
                name=monster.name,
                max_hp=monster.max_hp,
                initiative=initiative,
                challenge_rating=monster.challenge_rating,
                ability_modifiers=ability_modifiers,
            )
        self.battle.add_combatant(instance)
        return instance

    def apply_damage(self, combatant: Combatant, amount: int) -> None:
        if amount <= 0:
            raise ValueError("Damage amount must be a whole number greater than zero.")
        combatant.damage(amount)
        self.battle.remove_defeated_combatants()

    def apply_healing(self, combatant: Combatant, amount: int) -> None:
        if amount <= 0:
            raise ValueError("Healing amount must be a whole number greater than zero.")
        combatant.heal(amount)

    def set_temp_hp(self, combatant: Combatant, amount: int) -> None:
        if amount < 0:
            raise ValueError("Temporary HP must be a whole number of zero or greater.")
        combatant.set_temp_hp(amount)

    def update_initiative(self, combatant: Combatant, initiative: int) -> None:
        self.battle.update_initiative(combatant, initiative)

    def next_turn(self) -> Combatant | None:
        return self.battle.next_turn()
