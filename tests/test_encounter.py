import unittest
from unittest.mock import patch

from src.dnd_battle_master.bestiary_manager.compendium import Compendium
from src.dnd_battle_master.controllers.combat_controller import CombatController
from src.dnd_battle_master.encounter_dashboard_ui.dashboard import EncounterDashboard
from src.dnd_battle_master.models.battle import Battle
from src.dnd_battle_master.models.combatant import Combatant
from src.dnd_battle_master.models.player import Player


class CombatantTests(unittest.TestCase):
    def test_health_bar_gradient_colors_are_green_yellow_and_red(self) -> None:
        green = EncounterDashboard._interpolate_color(
            (255, 193, 7),
            (46, 125, 50),
            1.0,
        )
        yellow = EncounterDashboard._interpolate_color(
            (255, 193, 7),
            (46, 125, 50),
            0.0,
        )
        red = EncounterDashboard._interpolate_color(
            (198, 40, 40),
            (255, 193, 7),
            0.0,
        )

        self.assertEqual(green, "#2e7d32")
        self.assertEqual(yellow, "#ffc107")
        self.assertEqual(red, "#c62828")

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

    def test_temporary_hp_absorbs_damage_before_normal_hp(self) -> None:
        combatant = Combatant("Knight", max_hp=12)
        combatant.set_temp_hp(5)

        combatant.damage(3)

        self.assertEqual(combatant.temp_hp, 2)
        self.assertEqual(combatant.current_hp, 12)

        combatant.damage(4)

        self.assertEqual(combatant.temp_hp, 0)
        self.assertEqual(combatant.current_hp, 10)

    def test_healing_does_not_add_temporary_hp(self) -> None:
        combatant = Combatant("Cleric", max_hp=12)
        combatant.set_temp_hp(4)
        combatant.damage(8)

        combatant.heal(3)

        self.assertEqual(combatant.temp_hp, 0)
        self.assertEqual(combatant.current_hp, 11)

    def test_temporary_hp_can_be_set_replaced_or_cleared(self) -> None:
        combatant = Combatant("Mage", max_hp=12)

        combatant.set_temp_hp(8)
        self.assertEqual(combatant.temp_hp, 8)
        self.assertEqual(combatant.temp_hp_percent, 100)

        combatant.set_temp_hp(3)
        self.assertEqual(combatant.temp_hp, 3)

        combatant.set_temp_hp(0)
        self.assertEqual(combatant.temp_hp, 0)
        self.assertEqual(combatant.temp_hp_percent, 0)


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

    def test_controller_sets_temporary_hp_and_damage_absorbs_it(self) -> None:
        player = self.controller.add_player("Paladin", max_hp=20, initiative=10)
        self.controller.set_temp_hp(player, 6)

        self.controller.apply_damage(player, 10)

        self.assertEqual(player.temp_hp, 0)
        self.assertEqual(player.current_hp, 16)

    def test_controller_rejects_negative_temporary_hp(self) -> None:
        player = self.controller.add_player("Rogue", max_hp=20, initiative=10)

        with self.assertRaises(ValueError):
            self.controller.set_temp_hp(player, -1)

    def test_controller_adds_saved_player_with_stored_stats(self) -> None:
        saved = Player(
            "Arannis",
            max_hp=28,
            initiative=14,
            ability_modifiers={"dexterity": 4},
        )
        self.compendium.save_player(saved)

        player = self.controller.add_saved_player_from_compendium("Arannis")

        self.assertIsNotNone(player)
        self.assertEqual(player.max_hp, 28)
        self.assertEqual(player.initiative, 14)
        self.assertEqual(player.dexterity_modifier, 4)

    def test_defeated_combatant_is_removed_by_controller(self) -> None:
        player = self.controller.add_player("Ranger", max_hp=8, initiative=10)

        self.controller.apply_damage(player, 8)

        self.assertNotIn(player, self.battle.combatants)


if __name__ == "__main__":
    unittest.main()
