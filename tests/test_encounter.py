import unittest
from unittest.mock import patch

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
        self.assertEqual(
            [c.name for c in battle.get_turn_order(middle)],
            ["Middle", "Slow", "Fast"],
        )
        active = battle.next_turn()
        self.assertIs(active, fast)
        self.assertEqual(
            [c.name for c in battle.get_turn_order(active)],
            ["Fast", "Middle", "Slow"],
        )
        active = battle.next_turn()
        self.assertIs(active, middle)
        self.assertEqual(
            [c.name for c in battle.get_turn_order(active)],
            ["Middle", "Slow", "Fast"],
        )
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

    def test_initiative_can_be_updated_and_combatants_resorted(self) -> None:
        battle = Battle()
        first = Combatant("First", max_hp=10, initiative=15)
        second = Combatant("Second", max_hp=10, initiative=10)
        battle.add_combatant(first)
        battle.add_combatant(second)

        battle.update_initiative(second, 20)

        self.assertEqual([c.name for c in battle.combatants], ["Second", "First"])

    def test_editing_initiative_reorders_the_next_turn_when_started(self) -> None:
        battle = Battle()
        first = Combatant("First", max_hp=10, initiative=15)
        second = Combatant("Second", max_hp=10, initiative=10)
        battle.add_combatant(first)
        battle.add_combatant(second)

        self.assertIs(battle.next_turn(), first)
        battle.update_initiative(second, 20)

        self.assertIs(battle.next_turn(), second)


class ControllerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.battle = Battle()
        self.compendium = Compendium()
        self.controller = CombatController(self.battle, self.compendium)

    def test_compendium_has_at_least_ten_preset_monsters(self) -> None:
        self.assertGreaterEqual(len(self.compendium.list_preset_names()), 10)

    def test_controller_adds_preset_and_applies_healing_and_damage(self) -> None:
        with patch(
            "src.dnd_battle_master.controllers.combat_controller.randint",
            return_value=18,
        ):
            monster = self.controller.add_monster_from_compendium("Goblin")
        self.assertIsNotNone(monster)
        self.assertEqual(monster.dexterity_modifier, 2)
        self.assertEqual(monster.initiative, 20)

        self.controller.apply_damage(monster, 5)
        self.assertEqual(monster.current_hp, 2)
        self.controller.apply_healing(monster, 3)
        self.assertEqual(monster.current_hp, 5)

    def test_custom_monster_rolls_d20_plus_its_dexterity_modifier(self) -> None:
        modifiers = {
            "strength": 1,
            "dexterity": -1,
            "constitution": 0,
            "intelligence": 0,
            "wisdom": 0,
            "charisma": 0,
        }
        with patch(
            "src.dnd_battle_master.controllers.combat_controller.randint",
            return_value=4,
        ):
            monster = self.controller.add_custom_monster(
                "Clockwork Hound", 24, modifiers
            )

        self.assertEqual(monster.initiative, 3)
        self.assertEqual(monster.ability_modifiers, modifiers)

    def test_controller_applies_arbitrary_damage_and_healing_amounts(self) -> None:
        player = self.controller.add_player("Wizard", max_hp=20, initiative=10)

        self.controller.apply_damage(player, 7)
        self.assertEqual(player.current_hp, 13)
        self.controller.apply_healing(player, 1)
        self.assertEqual(player.current_hp, 14)

    def test_controller_rejects_non_positive_hp_amounts(self) -> None:
        player = self.controller.add_player("Fighter", max_hp=20, initiative=10)

        with self.assertRaises(ValueError):
            self.controller.apply_damage(player, 0)
        with self.assertRaises(ValueError):
            self.controller.apply_healing(player, -5)

    def test_defeated_combatant_is_removed_by_controller(self) -> None:
        player = self.controller.add_player("Ranger", max_hp=8, initiative=10)

        self.controller.apply_damage(player, 8)

        self.assertNotIn(player, self.battle.combatants)


if __name__ == "__main__":
    unittest.main()
