"""A simple Tkinter dashboard for showing the encounter state."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from ..controllers.combat_controller import CombatController
from ..models.combatant import Combatant
from ..models.monster_custom import MonsterCustom
from ..models.player import Player


class EncounterDashboard:
    LOW_HEALTH_THRESHOLD = 25
    ABILITY_LABELS = (
        ("strength", "STR"),
        ("dexterity", "DEX"),
        ("constitution", "CON"),
        ("intelligence", "INT"),
        ("wisdom", "WIS"),
        ("charisma", "CHA"),
    )

    def __init__(self, root: tk.Tk, controller: CombatController) -> None:
        self.root = root
        self.controller = controller
        self.active_combatant: Combatant | None = None
        self.root.title("DND Battle Master")
        self.root.geometry("1280x820")
        self.root.minsize(960, 640)

        self.FONT_FAMILY = "Segoe UI"

        style = ttk.Style(self.root)
        style.theme_use("clam")
        self.style = style

        self.light_theme = {
            "app": "#f5f7fa",
            "panel": "#ffffff",
            "card": "#ffffff",
            "text": "#1f2937",
            "border": "#d0d7de",
            "title": "#111827",
            "low_health": "#b91c1c",
            "field": "#ffffff",
            "field_text": "#1f2937",
            "button": "#e8edf3",
            "button_active": "#dce4ec",
            "button_pressed": "#cbd5e1",
        }

        self.dark_theme = {
            "app": "#1f2937",
            "panel": "#374151",
            "card": "#4b5563",
            "text": "#f9fafb",
            "border": "#64748b",
            "title": "#fde68a",
            "low_health": "#fecaca",
            "field": "#f8fafc",
            "field_text": "#111827",
            "button": "#475569",
            "button_active": "#64748b",
            "button_pressed": "#334155",
        }

        self.dark_mode_var = tk.BooleanVar(value=False)

        self.main_frame = ttk.Frame(self.root, padding=16)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 12))

        self.title_label = ttk.Label(
            header_frame,
            text="Encounter Dashboard",
            font=(self.FONT_FAMILY, 20, "bold"),
        )
        self.title_label.pack(side=tk.LEFT)

        self.dark_mode_switch = ttk.Checkbutton(
            header_frame,
            text="Dark mode",
            variable=self.dark_mode_var,
            command=self._toggle_theme,
        )
        self.dark_mode_switch.pack(side=tk.RIGHT, padx=(8, 0))

        self.turn_label = ttk.Label(
            self.main_frame,
            text="Current turn: —",
            font=(self.FONT_FAMILY, 12, "bold"),
        )
        self.turn_label.pack(anchor="w", pady=(0, 12))

        self.controls = ttk.Frame(self.main_frame)
        self.controls.pack(fill=tk.X, pady=(0, 12))

        entry_controls = ttk.LabelFrame(
            self.controls,
            text="Add player or custom monster",
            padding=12,
            style="Panel.TLabelframe",
        )
        entry_controls.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 12))

        self.name_var = tk.StringVar()
        self.hp_var = tk.StringVar(value="10")
        self.initiative_var = tk.StringVar(value="0")
        self.kind_var = tk.StringVar(value="Player")
        self.ability_modifier_vars = {
            ability: tk.StringVar() for ability, _label in self.ABILITY_LABELS
        }

        for column in range(6):
            entry_controls.grid_columnconfigure(column, weight=1, uniform="ability")

        ttk.Label(entry_controls, text="Name").grid(row=0, column=0, sticky="w", padx=(0, 8))
        ttk.Entry(entry_controls, textvariable=self.name_var, width=18).grid(
            row=1, column=0, sticky="ew", padx=(0, 12)
        )
        ttk.Label(entry_controls, text="Max HP").grid(row=0, column=1, sticky="w", padx=(0, 8))
        ttk.Entry(entry_controls, textvariable=self.hp_var, width=8).grid(
            row=1, column=1, sticky="ew", padx=(0, 12)
        )
        self.initiative_label = ttk.Label(entry_controls, text="Initiative (player)")
        self.initiative_label.grid(row=0, column=2, sticky="w", padx=(0, 8))
        self.initiative_entry = ttk.Entry(
            entry_controls, textvariable=self.initiative_var, width=8
        )
        self.initiative_entry.grid(row=1, column=2, sticky="ew", padx=(0, 12))
        ttk.Label(entry_controls, text="Type").grid(row=0, column=3, sticky="w", padx=(0, 8))
        self.kind_combobox = ttk.Combobox(
            entry_controls,
            textvariable=self.kind_var,
            values=("Player", "Custom Monster"),
            state="readonly",
            width=16,
        )
        self.kind_combobox.grid(row=1, column=3, sticky="ew", padx=(0, 12))
        self.kind_combobox.bind("<<ComboboxSelected>>", self._update_initiative_input)
        ttk.Button(entry_controls, text="Add", command=self._add_combatant).grid(
            row=1, column=4, sticky="ew", padx=(0, 8)
        )
        ttk.Button(entry_controls, text="Save", command=self._save_combatant).grid(
            row=1, column=5, sticky="ew"
        )
        for column, (ability, label) in enumerate(self.ABILITY_LABELS):
            ttk.Label(entry_controls, text=f"{label} modifier").grid(
                row=2, column=column, sticky="w", padx=(0, 8), pady=(12, 4)
            )
            ttk.Entry(
                entry_controls,
                textvariable=self.ability_modifier_vars[ability],
                width=7,
            ).grid(row=3, column=column, sticky="ew", padx=(0, 8))

        preset_controls = ttk.LabelFrame(
            self.controls,
            text="Preset monster",
            padding=12,
            style="Panel.TLabelframe",
        )
        preset_controls.pack(side=tk.LEFT, fill=tk.Y)
        preset_names = self.controller.compendium.list_preset_names()
        self.preset_var = tk.StringVar(value=preset_names[0] if preset_names else "")
        self.preset_combobox = ttk.Combobox(
            preset_controls,
            textvariable=self.preset_var,
            values=preset_names,
            state="readonly",
            width=18,
        )
        self.preset_combobox.pack(pady=(0, 5))
        ttk.Button(preset_controls, text="Add preset", command=self._add_preset).pack(
            fill=tk.X
        )
        ttk.Button(preset_controls, text="Delete", command=self._delete_preset).pack(
            fill=tk.X, pady=(5, 0)
        )

        self.next_turn_button = ttk.Button(
            self.main_frame, text="Next Turn", command=self._next_turn
        )
        self.next_turn_button.pack(anchor="w", pady=(0, 8))

        self.cards_canvas = tk.Canvas(
            self.main_frame,
            highlightthickness=0,
        )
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

        self._apply_theme()
        self._update_initiative_input()
        self.refresh()

    @staticmethod
    def _interpolate_color(
        start: tuple[int, int, int],
        end: tuple[int, int, int],
        amount: float,
    ) -> str:
        amount = max(0.0, min(1.0, amount))
        red = round(start[0] + (end[0] - start[0]) * amount)
        green = round(start[1] + (end[1] - start[1]) * amount)
        blue = round(start[2] + (end[2] - start[2]) * amount)
        return f"#{red:02x}{green:02x}{blue:02x}"

    def _create_gradient_bar(
        self,
        parent: ttk.Frame | tk.LabelFrame,
        percent: float,
        height: int = 12,
        color_end: tuple[int, int, int] | None = None,
    ) -> tk.Canvas:
        bar = tk.Canvas(parent, height=height, highlightthickness=0)
        bar.pack(fill=tk.X, pady=(4, 6))

        def draw(_event: tk.Event | None = None) -> None:
            bar.delete("all")
            width = max(1, bar.winfo_width())
            bar.create_rectangle(0, 0, width, height, fill="#d9d9d9", outline="")
            fill_width = width * max(0.0, min(100.0, percent)) / 100
            if fill_width <= 0:
                return
            segment_count = max(1, int(fill_width))
            if color_end is not None:
                start = (66, 165, 245)
                for segment in range(segment_count):
                    left = segment * fill_width / segment_count
                    right = (segment + 1) * fill_width / segment_count
                    amount = segment / max(1, segment_count - 1)
                    color = self._interpolate_color(start, color_end, amount)
                    bar.create_rectangle(left, 0, right, height, fill=color, outline="")
                return

            green = (46, 125, 50)
            yellow = (255, 193, 7)
            red = (198, 40, 40)
            for segment in range(segment_count):
                left = segment * fill_width / segment_count
                right = (segment + 1) * fill_width / segment_count
                filled_percent = 100 * ((left + right) / 2) / width
                if filled_percent >= 50:
                    color = self._interpolate_color(
                        yellow,
                        green,
                        (filled_percent - 50) / 50,
                    )
                else:
                    color = self._interpolate_color(
                        red,
                        yellow,
                        filled_percent / 50,
                    )
                bar.create_rectangle(left, 0, right, height, fill=color, outline="")

        bar.bind("<Configure>", draw)
        bar.after_idle(draw)
        return bar

    def _apply_theme(self) -> None:
        is_dark_mode = self.dark_mode_var.get()
        theme = self.dark_theme if is_dark_mode else self.light_theme

        app_background = theme["app"]
        panel_background = theme["panel"]
        card_background = theme["card"]
        text_color = theme["text"]
        border_color = theme["border"]

        self.root.configure(bg=app_background)
        self.style.configure("TFrame", background=app_background)
        self.style.configure("TLabel", background=app_background, foreground=text_color)
        self.style.configure(
            "TCheckbutton",
            background=app_background,
            foreground=text_color,
        )
        self.style.configure(
            "TLabelframe",
            background=panel_background,
            foreground=text_color,
            bordercolor=border_color,
        )
        self.style.configure(
            "TLabelframe.Label",
            background=panel_background,
            foreground=theme["title"],
        )
        self.style.configure(
            "TButton",
            background=theme["button"],
            foreground=text_color,
            bordercolor=border_color,
            focusthickness=1,
            padding=(12, 6),
        )
        self.style.map(
            "TButton",
            background=(
                ("active", theme["button_active"]),
                ("pressed", theme["button_pressed"]),
            ),
        )
        self.style.configure(
            "TEntry",
            fieldbackground=theme["field"],
            foreground=theme["field_text"],
            bordercolor=border_color,
        )
        self.style.configure(
            "TCombobox",
            fieldbackground=theme["field"],
            foreground=theme["field_text"],
            bordercolor=border_color,
        )

        self.style.configure(
            "CombatCard.TLabelframe",
            background=card_background,
            bordercolor=border_color,
        )
        self.style.configure(
            "CombatCard.TLabelframe.Label",
            background=card_background,
            foreground=theme["title"],
        )
        self.style.configure("Card.TFrame", background=card_background)
        self.style.configure("Card.TLabel", background=card_background, foreground=text_color)
        self.style.configure(
            "LowHealth.TLabel",
            background=card_background,
            foreground=theme["low_health"],
        )
        self.style.configure(
            "Card.TButton",
            background=theme["button_active"],
            foreground=text_color,
            padding=(8, 4),
        )
        self.style.map(
            "Card.TButton",
            background=(
                ("active", theme["button"]),
                ("pressed", theme["button_pressed"]),
            ),
        )
        self.style.configure(
            "Panel.TLabelframe",
            background=panel_background,
            bordercolor=border_color,
        )
        self.style.configure(
            "Panel.TLabelframe.Label",
            background=panel_background,
            foreground=theme["title"],
        )
        self.style.configure(
            "Panel.TLabel",
            background=panel_background,
            foreground=text_color,
        )

        if hasattr(self, "cards_canvas"):
            self.cards_canvas.configure(bg=app_background)

    def _toggle_theme(self) -> None:
        self._apply_theme()
        self.refresh()

    def _update_initiative_input(self, _event: tk.Event | None = None) -> None:
        if self.kind_var.get() == "Player":
            self.initiative_label.configure(text="Initiative (player)")
            self.initiative_entry.configure(state=tk.NORMAL)
        else:
            self.initiative_label.configure(text="Initiative (rolled)")
            self.initiative_entry.configure(state=tk.DISABLED)

    def _read_stats(self) -> tuple[str, int, int, dict[str, int]]:
        name = self.name_var.get().strip()
        if not name:
            raise ValueError("Enter a name.")
        try:
            max_hp = int(self.hp_var.get())
        except ValueError as error:
            raise ValueError("Max HP must be a whole number.") from error
        if max_hp <= 0:
            raise ValueError("Max HP must be greater than zero.")

        initiative = 0
        if self.kind_var.get() == "Player":
            try:
                initiative = int(self.initiative_var.get())
            except ValueError as error:
                raise ValueError("Player initiative must be a whole number.") from error

        ability_modifiers = {}
        for ability, _label in self.ABILITY_LABELS:
            try:
                ability_modifiers[ability] = int(
                    self.ability_modifier_vars[ability].get()
                )
            except ValueError as error:
                raise ValueError(
                    f"Enter a whole-number {ability.title()} modifier."
                ) from error
        return name, max_hp, initiative, ability_modifiers

    def _add_combatant(self) -> None:
        try:
            name, max_hp, initiative, ability_modifiers = self._read_stats()
            if self.kind_var.get() == "Player":
                self.controller.add_player(
                    name, max_hp, initiative, ability_modifiers
                )
            else:
                self.controller.add_custom_monster(
                    name, max_hp, ability_modifiers
                )
        except ValueError as error:
            messagebox.showerror("Cannot add combatant", str(error), parent=self.root)
            return
        self.name_var.set("")
        for modifier_var in self.ability_modifier_vars.values():
            modifier_var.set("")
        self.refresh()

    def _add_preset(self) -> None:
        name = self.preset_var.get()
        player = self.controller.add_saved_player_from_compendium(name)
        if player is None:
            monster = self.controller.add_monster_from_compendium(name)
        else:
            monster = None
        if player is None and monster is None:
            messagebox.showerror(
                "Cannot add monster", "Select an available preset monster.", parent=self.root
            )
            return
        self.refresh()

    def _save_combatant(self) -> None:
        try:
            name, max_hp, initiative, ability_modifiers = self._read_stats()
            if self.kind_var.get() == "Player":
                player = Player(
                    name=name,
                    max_hp=max_hp,
                    initiative=initiative,
                    ability_modifiers=ability_modifiers,
                )
                self.controller.compendium.save_player(player)
            else:
                monster = MonsterCustom(
                    name=name,
                    max_hp=max_hp,
                    ability_modifiers=ability_modifiers,
                )
                self.controller.compendium.save_monster(monster)
        except ValueError as error:
            messagebox.showerror("Cannot save combatant", str(error), parent=self.root)
            return
        self._refresh_preset_names()

    def _delete_preset(self) -> None:
        name = self.preset_var.get()
        if not name:
            messagebox.showerror(
                "Cannot delete combatant",
                "Select a saved combatant.",
                parent=self.root,
            )
            return
        if self.controller.compendium.is_builtin_preset(name):
            messagebox.showerror(
                "Cannot delete preset",
                "Built-in preset monsters cannot be deleted.",
                parent=self.root,
            )
            return
        if not messagebox.askyesno(
            "Delete saved combatant",
            f"Delete '{name}'?",
            parent=self.root,
        ):
            return
        if not self.controller.delete_saved_combatant(name):
            messagebox.showerror(
                "Cannot delete combatant",
                "This combatant is not saved.",
                parent=self.root,
            )
            return
        self._refresh_preset_names()

    def _refresh_preset_names(self) -> None:
        names = self.controller.compendium.list_preset_names()
        self.preset_combobox.configure(values=names)
        if names:
            self.preset_var.set(names[0])

    def _next_turn(self) -> None:
        self.active_combatant = self.controller.next_turn()
        self.refresh()

    def _read_card_amount(self, amount_var: tk.StringVar) -> int:
        try:
            amount = int(amount_var.get())
        except ValueError as error:
            raise ValueError("Amount must be a whole number.") from error
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        return amount

    def _damage(self, combatant: Combatant, amount_var: tk.StringVar) -> None:
        try:
            amount = self._read_card_amount(amount_var)
            self.controller.apply_damage(combatant, amount)
        except ValueError as error:
            messagebox.showerror("Cannot apply damage", str(error), parent=self.root)
            return
        self.refresh()

    def _heal(self, combatant: Combatant, amount_var: tk.StringVar) -> None:
        try:
            amount = self._read_card_amount(amount_var)
            self.controller.apply_healing(combatant, amount)
        except ValueError as error:
            messagebox.showerror("Cannot apply healing", str(error), parent=self.root)
            return
        self.refresh()

    def _update_card_initiative(
        self,
        combatant: Combatant,
        initiative_var: tk.StringVar,
    ) -> None:
        try:
            initiative = int(initiative_var.get())
        except ValueError as error:
            messagebox.showerror(
                "Cannot update initiative",
                "Initiative must be a whole number.",
                parent=self.root,
            )
            return
        self.controller.update_initiative(combatant, initiative)
        self.refresh()

    def _set_card_temp_hp(
        self,
        combatant: Combatant,
        temp_hp_var: tk.StringVar,
    ) -> None:
        try:
            temp_hp = int(temp_hp_var.get())
        except ValueError as error:
            messagebox.showerror(
                "Cannot set Temporary HP",
                "Temporary HP must be a whole number.",
                parent=self.root,
            )
            return
        try:
            self.controller.set_temp_hp(combatant, temp_hp)
        except ValueError as error:
            messagebox.showerror(
                "Cannot set Temporary HP",
                str(error),
                parent=self.root,
            )
            return
        self.refresh()

    def refresh(self) -> None:
        for child in self.cards_frame.winfo_children():
            child.destroy()

        if self.active_combatant not in self.controller.battle.combatants:
            self.active_combatant = None
        active_name = self.active_combatant.name if self.active_combatant else "—"
        self.turn_label.configure(text=f"Current turn: {active_name}")

        for combatant in self.controller.battle.get_turn_order(self.active_combatant):
            self._create_combatant_card(combatant)

    def _create_combatant_card(self, combatant: Combatant) -> None:
        card = ttk.LabelFrame(self.cards_frame, text=combatant.name, padding=8, style="CombatCard.TLabelframe")
        card.pack(fill=tk.X, pady=4, padx=2)

        hp_percent = combatant.hp_percent
        low_health = hp_percent <= self.LOW_HEALTH_THRESHOLD
        hp_text = f"HP {combatant.current_hp} / {combatant.max_hp} ({hp_percent:.0f}%)"
        hp_label = ttk.Label(
            card,
            text=hp_text + ("  LOW HP" if low_health else ""),
            style="LowHealth.TLabel" if low_health else "Card.TLabel",
        )
        hp_label.pack(anchor="w")
        self._create_gradient_bar(card, hp_percent, height=12)
        ability_text = "   ".join(
            f"{label} {combatant.ability_modifiers[ability]:+d}"
            for ability, label in self.ABILITY_LABELS
        )
        ttk.Label(card, text=ability_text, style="Card.TLabel").pack(anchor="w", pady=(2, 0))

        if combatant.temp_hp > 0:
            ttk.Label(card, text=f"Temporary HP {combatant.temp_hp}", style="Card.TLabel").pack(anchor="w")
            self._create_gradient_bar(
                card,
                combatant.temp_hp_percent,
                height=10,
                color_end=(21, 101, 192),
            )
        temp_hp_row = ttk.Frame(card, style="Card.TFrame")
        temp_hp_row.pack(anchor="w", pady=(0, 6))
        ttk.Label(temp_hp_row, text="Set Temporary HP", style="Card.TLabel").pack(
            side=tk.LEFT, padx=(0, 5)
        )
        temp_hp_var = tk.StringVar(value=str(combatant.temp_hp))
        ttk.Entry(temp_hp_row, textvariable=temp_hp_var, width=8).pack(
            side=tk.LEFT, padx=(0, 5)
        )
        ttk.Button(
            temp_hp_row,
            text="Set",
            command=lambda target=combatant, value=temp_hp_var: self._set_card_temp_hp(
                target, value
            ),
        ).pack(side=tk.LEFT)

        initiative_row = ttk.Frame(card, style="Card.TFrame")
        initiative_row.pack(anchor="w", pady=(0, 6))
        ttk.Label(initiative_row, text="Initiative", style="Card.TLabel").pack(side=tk.LEFT, padx=(0, 5))
        initiative_var = tk.StringVar(value=str(combatant.initiative))
        ttk.Entry(
            initiative_row,
            textvariable=initiative_var,
            width=8,
        ).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(
            initiative_row,
            text="Update",
            command=lambda target=combatant, value=initiative_var: self._update_card_initiative(
                target, value
            ),
        ).pack(side=tk.LEFT)

        actions = ttk.Frame(card, style="Card.TFrame")
        actions.pack(anchor="e")
        ttk.Label(actions, text="Amount", style="Card.TLabel").pack(side=tk.LEFT, padx=(0, 5))
        amount_var = tk.StringVar(value="5")
        ttk.Entry(actions, textvariable=amount_var, width=8).pack(
            side=tk.LEFT, padx=(0, 5)
        )
        ttk.Button(
            actions,
            text="Damage",
            command=lambda target=combatant, amount=amount_var: self._damage(
                target, amount
            ),
        ).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(
            actions,
            text="Heal",
            command=lambda target=combatant, amount=amount_var: self._heal(
                target, amount
            ),
        ).pack(side=tk.LEFT)
