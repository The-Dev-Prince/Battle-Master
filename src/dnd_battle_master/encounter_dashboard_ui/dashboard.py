"""A simple Tkinter dashboard for showing the encounter state."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from ..controllers.combat_controller import CombatController
from ..models.combatant import Combatant


class EncounterDashboard:
    LOW_HEALTH_THRESHOLD = 25

    def __init__(self, root: tk.Tk, controller: CombatController) -> None:
        self.root = root
        self.controller = controller
        self.active_combatant: Combatant | None = None
        self.root.title("DND Battle Master")
        self.root.geometry("1200x800")

        self.main_frame = ttk.Frame(self.root, padding=10)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.title_label = ttk.Label(self.main_frame, text="Encounter Dashboard", font=("Segoe UI", 16, "bold"))
        self.title_label.pack(anchor="w")

        self.turn_label = ttk.Label(self.main_frame, text="Current turn: —", font=("Segoe UI", 11, "bold"))
        self.turn_label.pack(anchor="w", pady=(8, 4))

        self.controls = ttk.Frame(self.main_frame)
        self.controls.pack(fill=tk.X, pady=(4, 10))

        entry_controls = ttk.LabelFrame(self.controls, text="Add player or custom monster", padding=8)
        entry_controls.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))

        self.name_var = tk.StringVar()
        self.hp_var = tk.StringVar(value="10")
        self.initiative_var = tk.StringVar(value="0")
        self.kind_var = tk.StringVar(value="Player")

        ttk.Label(entry_controls, text="Name").grid(row=0, column=0, sticky="w")
        ttk.Entry(entry_controls, textvariable=self.name_var, width=18).grid(row=1, column=0, padx=(0, 8))
        ttk.Label(entry_controls, text="Max HP").grid(row=0, column=1, sticky="w")
        ttk.Entry(entry_controls, textvariable=self.hp_var, width=8).grid(row=1, column=1, padx=(0, 8))
        ttk.Label(entry_controls, text="Initiative").grid(row=0, column=2, sticky="w")
        ttk.Entry(entry_controls, textvariable=self.initiative_var, width=8).grid(row=1, column=2, padx=(0, 8))
        ttk.Label(entry_controls, text="Type").grid(row=0, column=3, sticky="w")
        ttk.Combobox(
            entry_controls,
            textvariable=self.kind_var,
            values=("Player", "Custom Monster"),
            state="readonly",
            width=16,
        ).grid(row=1, column=3, padx=(0, 8))
        ttk.Button(entry_controls, text="Add", command=self._add_combatant).grid(row=1, column=4)

        preset_controls = ttk.LabelFrame(self.controls, text="Preset monster", padding=8)
        preset_controls.pack(side=tk.LEFT, fill=tk.Y)
        preset_names = self.controller.compendium.list_preset_names()
        self.preset_var = tk.StringVar(value=preset_names[0] if preset_names else "")
        ttk.Combobox(
            preset_controls,
            textvariable=self.preset_var,
            values=preset_names,
            state="readonly",
            width=18,
        ).pack(pady=(0, 5))
        ttk.Button(preset_controls, text="Add preset", command=self._add_preset).pack(fill=tk.X)

        self.next_turn_button = ttk.Button(
            self.main_frame, text="Next Turn", command=self._next_turn
        )
        self.next_turn_button.pack(anchor="w", pady=(0, 8))

        self.cards_canvas = tk.Canvas(self.main_frame, highlightthickness=0)
        self.cards_scrollbar = ttk.Scrollbar(
            self.main_frame, orient=tk.VERTICAL, command=self.cards_canvas.yview
        )
        self.cards_canvas.configure(yscrollcommand=self.cards_scrollbar.set)
        self.cards_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.cards_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.cards_frame = ttk.Frame(self.cards_canvas)
        self.cards_window = self.cards_canvas.create_window(
            (0, 0), window=self.cards_frame, anchor="nw"
        )
        self.cards_frame.bind(
            "<Configure>",
            lambda _event: self.cards_canvas.configure(
                scrollregion=self.cards_canvas.bbox("all")
            ),
        )
        self.cards_canvas.bind(
            "<Configure>",
            lambda event: self.cards_canvas.itemconfigure(
                self.cards_window, width=event.width
            ),
        )

        style = ttk.Style(self.root)
        style.configure("LowHealth.Horizontal.TProgressbar", background="#c62828")
        style.configure("LowHealth.TLabel", foreground="#c62828")
        self.refresh()

    def _read_stats(self) -> tuple[str, int, int]:
        name = self.name_var.get().strip()
        if not name:
            raise ValueError("Enter a name.")
        try:
            max_hp = int(self.hp_var.get())
            initiative = int(self.initiative_var.get())
        except ValueError as error:
            raise ValueError("Max HP and initiative must be whole numbers.") from error
        if max_hp <= 0:
            raise ValueError("Max HP must be greater than zero.")
        return name, max_hp, initiative

    def _add_combatant(self) -> None:
        try:
            name, max_hp, initiative = self._read_stats()
            if self.kind_var.get() == "Player":
                self.controller.add_player(name, max_hp, initiative)
            else:
                self.controller.add_custom_monster(name, max_hp, initiative)
        except ValueError as error:
            messagebox.showerror("Cannot add combatant", str(error), parent=self.root)
            return
        self.name_var.set("")
        self.refresh()

    def _add_preset(self) -> None:
        try:
            initiative = int(self.initiative_var.get())
        except ValueError:
            messagebox.showerror(
                "Cannot add monster", "Initiative must be a whole number.", parent=self.root
            )
            return
        monster = self.controller.add_monster_from_compendium(
            self.preset_var.get(), initiative
        )
        if monster is None:
            messagebox.showerror(
                "Cannot add monster", "Select an available preset monster.", parent=self.root
            )
            return
        self.refresh()

    def _next_turn(self) -> None:
        self.active_combatant = self.controller.next_turn()
        self.refresh()

    def _damage(self, combatant: Combatant) -> None:
        self.controller.apply_damage(combatant, 5)
        self.refresh()

    def _heal(self, combatant: Combatant) -> None:
        self.controller.apply_healing(combatant, 5)
        self.refresh()

    def refresh(self) -> None:
        for child in self.cards_frame.winfo_children():
            child.destroy()

        if self.active_combatant not in self.controller.battle.combatants:
            self.active_combatant = None
        active_name = self.active_combatant.name if self.active_combatant else "—"
        self.turn_label.configure(text=f"Current turn: {active_name}")

        for combatant in self.controller.battle.combatants:
            self._create_combatant_card(combatant)

    def _create_combatant_card(self, combatant: Combatant) -> None:
        card = ttk.LabelFrame(self.cards_frame, text=f"{combatant.name}  ·  Initiative {combatant.initiative}", padding=8)
        card.pack(fill=tk.X, pady=4, padx=2)

        hp_percent = combatant.hp_percent
        low_health = hp_percent <= self.LOW_HEALTH_THRESHOLD
        hp_text = f"HP {combatant.current_hp} / {combatant.max_hp} ({hp_percent:.0f}%)"
        hp_label = ttk.Label(
            card,
            text=hp_text + ("  LOW HP" if low_health else ""),
            style="LowHealth.TLabel" if low_health else "TLabel",
        )
        hp_label.pack(anchor="w")
        ttk.Progressbar(
            card,
            maximum=100,
            value=hp_percent,
            style="LowHealth.Horizontal.TProgressbar" if low_health else "Horizontal.TProgressbar",
        ).pack(fill=tk.X, pady=(4, 6))

        actions = ttk.Frame(card)
        actions.pack(anchor="e")
        ttk.Button(
            actions, text="Damage 5", command=lambda target=combatant: self._damage(target)
        ).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(
            actions, text="Heal 5", command=lambda target=combatant: self._heal(target)
        ).pack(side=tk.LEFT)
