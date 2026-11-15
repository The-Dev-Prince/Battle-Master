import tempfile
import unittest
from pathlib import Path

from src.dnd_battle_master.bestiary_manager.compendium import Compendium
from src.dnd_battle_master.models.monster_custom import MonsterCustom


class CompendiumPersistenceTests(unittest.TestCase):
    def test_preset_and_custom_monsters_are_available_after_reopen(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "monsters.db"
            compendium = Compendium(database_path)
            custom = MonsterCustom(
                "Clockwork Hound",
                max_hp=24,
                initiative=3,
                challenge_rating=1,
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


if __name__ == "__main__":
    unittest.main()
