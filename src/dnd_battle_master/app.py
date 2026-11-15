"""Application entry point for the DND Battle Master desktop app."""

import tkinter as tk
from pathlib import Path

from .bestiary_manager.compendium import Compendium
from .controllers.combat_controller import CombatController
from .encounter_dashboard_ui.dashboard import EncounterDashboard
from .models.battle import Battle


def main() -> None:
    root = tk.Tk()
    battle = Battle()
    database_path = Path(__file__).parent / "data" / "monsters.db"
    compendium = Compendium(database_path)
    controller = CombatController(battle, compendium)
    EncounterDashboard(root, controller)
    root.mainloop()
