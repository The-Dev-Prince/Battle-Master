import unittest

from src.dnd_battle_master.bestiary_manager.compendium import Compendium
from src.dnd_battle_master.controllers.combat_controller import CombatController
from src.dnd_battle_master.models.battle import Battle
from src.dnd_battle_master.models.combatant import Combatant


class CombatantTests(unittest.TestCase):
    def test_damage_and_healing_stay_within_hit_point_limits(self) -> None:
        combatant = Combatant("Scout", max_hp=12)

        combatant.damage(9)
        self.assertEqual(combatant.current_hp, 3)
        self.assertAlmostEqual(combatant.hp_percent, 25)

        combatant.damage(20)
        self.assertEqual(combatant.current_hp, 0)
        self.assertFalse(combatant.alive)

        combatant.heal(5)
        self.assertEqual(combatant.current_hp, 5)
        self.assertTrue(combatant.alive)
        combatant.heal(20)
        self.assertEqual(combatant.current_hp, 12)


class BattleTests(unittest.TestCase):
    def test_initiative_is_sorted_and_turns_cycle(self) -> None:
        battle = Battle()
        slow = Combatant("Slow", max_hp=10, initiative=4)
        fast = Combatant("Fast", max_hp=10, initiative=15)
        middle = Combatant("Middle", max_hp=10, initiative=9)

        battle.add_combatant(slow)
        battle.add_combatant(fast)
        battle.add_combatant(middle)

        self.assertEqual([c.name for c in battle.combatants], ["Fast", "Middle", "Slow"])
        self.assertIs(battle.next_turn(), fast)
        self.assertIs(battle.next_turn(), middle)
        self.assertIs(battle.next_turn(), slow)
        self.assertIs(battle.next_turn(), fast)

    def test_defeated_combatant_is_removed_and_next_turn_is_preserved(self) -> None:
        battle = Battle()
        first = Combatant("First", max_hp=10, initiative=15)
        second = Combatant("Second", max_hp=10, initiative=10)
        third = Combatant("Third", max_hp=10, initiative=5)
        for combatant in (first, second, third):
            battle.add_combatant(combatant)

        battle.next_turn()
        second.damage(10)
        battle.remove_defeated_combatants()

        self.assertEqual([c.name for c in battle.combatants], ["First", "Third"])
        self.assertIs(battle.next_turn(), third)


class ControllerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.battle = Battle()
        self.compendium = Compendium()
        self.controller = CombatController(self.battle, self.compendium)

    def test_compendium_has_at_least_ten_preset_monsters(self) -> None:
        self.assertGreaterEqual(len(self.compendium.list_preset_names()), 10)

    def test_controller_adds_preset_and_applies_healing_and_damage(self) -> None:
        monster = self.controller.add_monster_from_compendium("Goblin", initiative=12)
        self.assertIsNotNone(monster)
        self.assertEqual(monster.initiative, 12)

        self.controller.apply_damage(monster, 5)
        self.assertEqual(monster.current_hp, 2)
        self.controller.apply_healing(monster, 3)
        self.assertEqual(monster.current_hp, 5)

    def test_defeated_combatant_is_removed_by_controller(self) -> None:
        player = self.controller.add_player("Ranger", max_hp=8, initiative=10)

        self.controller.apply_damage(player, 8)

        self.assertNotIn(player, self.battle.combatants)


if __name__ == "__main__":
    unittest.main()
