import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from src.dnd_battle_master.bestiary_manager.compendium import Compendium
from src.dnd_battle_master.models.monster_custom import MonsterCustom
from src.dnd_battle_master.models.player import Player


class CompendiumPersistenceTests(unittest.TestCase):
    def test_saved_player_is_available_after_reopen_and_can_be_deleted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "monsters.db"
            compendium = Compendium(database_path)
            player = Player(
                "Arannis",
                max_hp=28,
                initiative=14,
                character_class="Ranger",
                ability_modifiers={
                    "strength": 1,
                    "dexterity": 4,
                    "constitution": 2,
                    "intelligence": 0,
                    "wisdom": 3,
                    "charisma": 1,
                },
            )
            compendium.save_player(player)

            reopened = Compendium(database_path)
            loaded_player = reopened.lookup_player("Arannis")
            self.assertIsNotNone(loaded_player)
            self.assertEqual(loaded_player.max_hp, 28)
            self.assertEqual(loaded_player.initiative, 14)
            self.assertEqual(loaded_player.character_class, "Ranger")
            self.assertEqual(loaded_player.dexterity_modifier, 4)

            self.assertTrue(reopened.delete_saved_combatant("Arannis"))
            reopened_again = Compendium(database_path)
            self.assertIsNone(reopened_again.lookup_player("Arannis"))
            self.assertNotIn("Arannis", reopened_again.list_preset_names())

    def test_saved_custom_monster_can_be_deleted_without_removing_presets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "monsters.db"
            compendium = Compendium(database_path)
            custom = MonsterCustom(
                "Clockwork Hound",
                max_hp=24,
                initiative=3,
                ability_modifiers={"dexterity": 2},
            )
            compendium.save_monster(custom)

            self.assertTrue(compendium.delete_saved_combatant("Clockwork Hound"))
            reopened = Compendium(database_path)
            self.assertIsNone(reopened.lookup_monster("Clockwork Hound"))
            self.assertIn("Goblin", reopened.list_preset_names())

    def test_preset_and_custom_monsters_are_available_after_reopen(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "monsters.db"
            compendium = Compendium(database_path)
            custom = MonsterCustom(
                "Clockwork Hound",
                max_hp=24,
                initiative=3,
                challenge_rating=1,
                ability_modifiers={
                    "strength": 1,
                    "dexterity": 2,
                    "constitution": 0,
                    "intelligence": 0,
                    "wisdom": -1,
                    "charisma": 0,
                },
            )
            custom.set_ac(14)
            custom.set_stats({"speed": 30, "senses": "darkvision"})
            compendium.save_monster(custom)

            reopened = Compendium(database_path)

            self.assertGreaterEqual(len(reopened.list_preset_names()), 10)
            self.assertEqual(reopened.lookup_monster("Goblin").max_hp, 7)
            loaded_custom = reopened.lookup_monster("Clockwork Hound")
            self.assertEqual(loaded_custom.max_hp, 24)
            self.assertEqual(loaded_custom.initiative, 3)
            self.assertEqual(loaded_custom.ac, 14)
            self.assertEqual(loaded_custom.custom_stats["speed"], 30)
            self.assertEqual(loaded_custom.dexterity_modifier, 2)

    def test_old_schema_is_upgraded_with_default_preset_modifiers(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "monsters.db"
            with closing(sqlite3.connect(database_path)) as connection:
                with connection:
                    connection.execute(
                        """
                        CREATE TABLE monsters (
                            name TEXT NOT NULL,
                            max_hp INTEGER NOT NULL,
                            initiative INTEGER NOT NULL DEFAULT 0,
                            challenge_rating INTEGER NOT NULL DEFAULT 0,
                            is_custom INTEGER NOT NULL,
                            armor_class INTEGER,
                            custom_stats TEXT NOT NULL DEFAULT '{}',
                            PRIMARY KEY (name, is_custom)
                        )
                        """
                    )
                    connection.execute(
                        """
                        INSERT INTO monsters
                            (name, max_hp, initiative, challenge_rating, is_custom)
                        VALUES ('Goblin', 7, 0, 1, 0)
                        """
                    )

            compendium = Compendium(database_path)

            self.assertEqual(compendium.lookup_monster("Goblin").dexterity_modifier, 2)


if __name__ == "__main__":
    unittest.main()
