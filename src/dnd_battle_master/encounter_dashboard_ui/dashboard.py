"""A simple Tkinter dashboard for showing the encounter state."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class EncounterDashboard:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("DND Battle Master")
        self.root.geometry("1200x800")

        self.main_frame = ttk.Frame(self.root, padding=10)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.title_label = ttk.Label(self.main_frame, text="Encounter Dashboard", font=("Segoe UI", 16, "bold"))
        self.title_label.pack(anchor="w")

        self.initiative_list = tk.Listbox(self.main_frame, height=15, width=50)
        self.initiative_list.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        self.controls = ttk.Frame(self.main_frame)
        self.controls.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Button(self.controls, text="Add Combatant").pack(fill=tk.X, pady=5)
        ttk.Button(self.controls, text="Next Turn").pack(fill=tk.X, pady=5)
        ttk.Button(self.controls, text="Damage 5").pack(fill=tk.X, pady=5)
        ttk.Button(self.controls, text="Heal 5").pack(fill=tk.X, pady=5)
