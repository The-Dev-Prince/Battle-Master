"""A simple Tkinter dashboard for showing the encounter state."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from PIL import Image, ImageTk, ImageOps

from ..controllers.combat_controller import CombatController
from ..models.combatant import Combatant
from ..models.monster_custom import MonsterCustom
from ..models.player import Player


class EncounterDashboard:
    LOW_HEALTH_THRESHOLD = 25
    COMBATANT_CARD_HEIGHT = 210
    DARK_TEXT_COLOR = "#ffffff"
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

        self.FONT_FAMILY = "Algerian"

        style = ttk.Style(self.root)
        style.theme_use("clam")
        self.style = style

        self.light_theme = {
            "app": "#D39F83",
            "panel": "#F0F2F5",
            "card": "#FFFFFF",
            "text": "#1D1B20",
            "border": "#CAC4D0",
            "title": "#1D1B20",
            "low_health": "#B3261E",
            "field": "#FFFBFE",
            "field_text": "#1D1B20",
            "button": "#E7E0EC",
            "button_active": "#D8D1DF",
            "button_pressed": "#CCC4D4",
        }

        self.dark_theme = {
            "app": "#1f2937",
            "panel": "#374151",
            "card": "#4b5563",
            "text": self.DARK_TEXT_COLOR,
            "border": "#64748b",
            "title": self.DARK_TEXT_COLOR,
            "low_health": self.DARK_TEXT_COLOR,
            "field": "#374151",
            "field_text": self.DARK_TEXT_COLOR,
            "button": "#475569",
            "button_active": "#64748b",
            "button_pressed": "#334155",
        }

        self.dark_mode_var = tk.BooleanVar(value=False)
        self.background_image: ImageTk.PhotoImage | None = None
        self.background_image_path = Path(__file__).resolve().parents[3] / "Documents" / "d-d-dm-screen.jpg"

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
        self.card_widgets: list[tk.Widget] = []

        self.cards_canvas.bind("<Configure>", self._on_cards_canvas_configure)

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
            insertcolor=theme["field_text"],
        )
        self.style.configure(
            "TCombobox",
            fieldbackground=theme["field"],
            foreground=theme["field_text"],
            bordercolor=border_color,
            insertcolor=theme["field_text"],
            selectforeground=theme["field_text"],
            selectbackground=theme["field"],
        )

        self.style.configure(
            "CombatCard.TLabelframe",
            background=app_background,
            bordercolor=border_color,
        )
        self.style.configure(
            "CombatCard.TLabelframe.Label",
            background=app_background,
            foreground=theme["title"],
        )
        self.style.configure("Card.TFrame", background=app_background)
        self.style.configure("Card.TLabel", background=app_background, foreground=text_color)
        self.style.configure(
            "LowHealth.TLabel",
            background=app_background,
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
            self.root.after_idle(
                lambda: self._apply_canvas_background(
                    self.cards_canvas.winfo_width(),
                    self.cards_canvas.winfo_height(),
                )
            )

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

    def _on_cards_canvas_configure(self, event: tk.Event) -> None:
        if getattr(self, "background_resize_job", None) is not None:
            self.root.after_cancel(self.background_resize_job)
        self.background_resize_job = self.root.after(
            75,
            lambda: self._apply_canvas_background(event.width, event.height),
        )

    def _apply_canvas_background(self, width: int | None = None, height: int | None = None) -> None:
        if not hasattr(self, "cards_canvas"):
            return

        self.background_resize_job = None
        canvas_width = width or max(1, self.cards_canvas.winfo_width())
        viewport_height = max(1, height or self.cards_canvas.winfo_height())

        if self.dark_mode_var.get():
            self.cards_canvas.delete("dashboard_background")
            self.background_image = None
            self.cards_canvas.configure(bg=self.dark_theme["app"])
            return

        light_app = self.light_theme["app"]
        self.cards_canvas.configure(bg=light_app)

        try:
            with Image.open(self.background_image_path) as source:
                page = ImageOps.fit(
                    source.convert("RGB"),
                    (canvas_width, viewport_height),
                    method=Image.Resampling.LANCZOS,
                    centering=(0.5, 0.5),
                )
                base_page = page.convert("RGBA")
                tint = Image.new("RGBA", base_page.size, (248, 249, 252, 150))
                base_page = Image.alpha_composite(base_page, tint)

                scrollregion = self.cards_canvas.cget("scrollregion")
                region_height = viewport_height
                if scrollregion:
                    if isinstance(scrollregion, str):
                        region_values = scrollregion.split()
                    else:
                        region_values = scrollregion
                    if len(region_values) == 4:
                        region_height = max(
                            viewport_height,
                            int(float(region_values[3]) - float(region_values[1])),
                        )

                tiled = Image.new("RGBA", (canvas_width, region_height))
                for top in range(0, region_height, viewport_height):
                    remaining_height = min(viewport_height, region_height - top)
                    if remaining_height == viewport_height:
                        tiled.paste(base_page, (0, top))
                    else:
                        tiled.paste(base_page.crop((0, 0, canvas_width, remaining_height)), (0, top))

                self.background_image = ImageTk.PhotoImage(tiled)
        except (OSError, ValueError):
            self.cards_canvas.delete("dashboard_background")
            self.background_image = None
            return

        self.cards_canvas.delete("dashboard_background")
        self.cards_canvas.create_image(
            0,
            0,
            image=self.background_image,
            anchor="nw",
            tags=("dashboard_background",),
        )
        self.cards_canvas.lower("dashboard_background")

    def refresh(self) -> None:
        for widget in getattr(self, "card_widgets", []):
            widget.destroy()
        self.card_widgets = []
        self.cards_canvas.delete("combatant_card")

        if self.active_combatant not in self.controller.battle.combatants:
            self.active_combatant = None
        active_name = self.active_combatant.name if self.active_combatant else "—"
        self.turn_label.configure(text=f"Current turn: {active_name}")

        canvas_width = max(1, self.cards_canvas.winfo_width())
        y = 8
        for combatant in self.controller.battle.get_turn_order(self.active_combatant):
            y = self._create_combatant_card(combatant, y, canvas_width)

        self.cards_canvas.configure(scrollregion=(0, 0, canvas_width, y))
        if not self.dark_mode_var.get():
            self._apply_canvas_background(canvas_width)

    def _create_combatant_card(self, combatant: Combatant, y: int, canvas_width: int) -> int:
        left = 8
        right = canvas_width - 8
        border_color = (
            self.light_theme["border"]
            if not self.dark_mode_var.get()
            else self.dark_theme["border"]
        )
        title_color = (
            self.light_theme["title"]
            if not self.dark_mode_var.get()
            else self.dark_theme["title"]
        )
        text_color = (
            self.light_theme["text"]
            if not self.dark_mode_var.get()
            else self.dark_theme["text"]
        )

        card_height = 206
        if combatant.temp_hp > 0:
            card_height += 28
        bottom = y + card_height
        self.cards_canvas.create_rectangle(
            left, y, right, bottom,
            fill=(
                self.light_theme["card"]
                if not self.dark_mode_var.get()
                else self.dark_theme["card"]
            ),
            stipple="gray25",
            outline=border_color,
            width=1,
            tags=("combatant_card",),
        )

        self.cards_canvas.create_text(
            left + 12, y + 18,
            text=combatant.name,
            anchor="w",
            fill=title_color,
            font=(self.FONT_FAMILY, 11, "bold"),
            tags=("combatant_card",),
        )

        hp_percent = combatant.hp_percent
        low_health = hp_percent <= self.LOW_HEALTH_THRESHOLD
        hp_text = f"HP {combatant.current_hp} / {combatant.max_hp} ({hp_percent:.0f}%)"
        if low_health:
            hp_text += "  LOW HP"
        hp_color = (
            self.light_theme["low_health"]
            if not self.dark_mode_var.get()
            else self.dark_theme["low_health"]
        )
        self.cards_canvas.create_text(
            left + 12, y + 43,
            text=hp_text,
            anchor="w",
            fill=hp_color if low_health else text_color,
            font=(self.FONT_FAMILY, 9),
            tags=("combatant_card",),
        )

        bar_y = y + 54
        bar_height = 12
        self.cards_canvas.create_rectangle(
            left + 12, bar_y, right - 12, bar_y + bar_height,
            fill="#d9d9d9", outline="",
            tags=("combatant_card",),
        )
        fill_width = max(0.0, (right - left - 24) * hp_percent / 100)
        if fill_width > 0:
            if hp_percent >= 50:
                bar_color = "#2e7d32"
            elif hp_percent >= 25:
                bar_color = "#ffc107"
            else:
                bar_color = "#c62828"
            self.cards_canvas.create_rectangle(
                left + 12, bar_y, left + 12 + fill_width, bar_y + bar_height,
                fill=bar_color, outline="",
                tags=("combatant_card",),
            )

        ability_text = "   ".join(
            f"{label} {combatant.ability_modifiers[ability]:+d}"
            for ability, label in self.ABILITY_LABELS
        )
        self.cards_canvas.create_text(
            left + 12, y + 82,
            text=ability_text,
            anchor="w",
            fill=text_color,
            tags=("combatant_card",),
        )

        row_y = y + 104
        if combatant.temp_hp > 0:
            self.cards_canvas.create_text(
                left + 12, row_y,
                text=f"Temporary HP {combatant.temp_hp}",
                anchor="w",
                fill=text_color,
                tags=("combatant_card",),
            )
            temp_bar_y = row_y + 10
            temp_width = right - left - 24
            fill_width = temp_width * combatant.temp_hp_percent / 100
            self.cards_canvas.create_rectangle(
                left + 12, temp_bar_y, right - 12, temp_bar_y + 10,
                fill="#d9d9d9", outline="",
                tags=("combatant_card",),
            )
            if fill_width > 0:
                self.cards_canvas.create_rectangle(
                    left + 12, temp_bar_y, left + 12 + fill_width,
                    temp_bar_y + 10, fill="#1565c0", outline="",
                    tags=("combatant_card",),
                )
            row_y += 30

        temp_label = tk.Label(
            self.cards_canvas,
            text="Set Temporary HP",
            bg=self.cards_canvas["bg"],
            fg=text_color,
        )
        temp_label_id = self.cards_canvas.create_window(
            left + 12, row_y - 8, window=temp_label, anchor="nw", tags=("combatant_card",)
        )
        self.card_widgets.append(temp_label)
        temp_hp_var = tk.StringVar(value=str(combatant.temp_hp))
        temp_entry = ttk.Entry(self.cards_canvas, textvariable=temp_hp_var, width=8)
        temp_entry_id = self.cards_canvas.create_window(
            left + 138, row_y - 10, window=temp_entry, anchor="nw", tags=("combatant_card",)
        )
        self.card_widgets.append(temp_entry)
        temp_set = ttk.Button(
            self.cards_canvas,
            text="Set",
            command=lambda target=combatant, value=temp_hp_var: self._set_card_temp_hp(target, value),
        )
        self.cards_canvas.create_window(
            left + 210, row_y - 11, window=temp_set, anchor="nw", tags=("combatant_card",)
        )
        self.card_widgets.append(temp_set)

        initiative_row_y = row_y + 34
        initiative_label = tk.Label(
            self.cards_canvas,
            text="Initiative",
            bg=self.cards_canvas["bg"],
            fg=text_color,
        )
        self.cards_canvas.create_window(
            left + 12, initiative_row_y - 8, window=initiative_label, anchor="nw", tags=("combatant_card",)
        )
        self.card_widgets.append(initiative_label)
        initiative_var = tk.StringVar(value=str(combatant.initiative))
        initiative_entry = ttk.Entry(self.cards_canvas, textvariable=initiative_var, width=8)
        self.cards_canvas.create_window(
            left + 90, initiative_row_y - 10, window=initiative_entry, anchor="nw", tags=("combatant_card",)
        )
        self.card_widgets.append(initiative_entry)
        initiative_set = ttk.Button(
            self.cards_canvas,
            text="Update",
            command=lambda target=combatant, value=initiative_var: self._update_card_initiative(target, value),
        )
        self.cards_canvas.create_window(
            left + 162, initiative_row_y - 11, window=initiative_set, anchor="nw", tags=("combatant_card",)
        )
        self.card_widgets.append(initiative_set)

        actions_y = initiative_row_y + 52
        amount_label = tk.Label(
            self.cards_canvas,
            text="Amount",
            bg=self.cards_canvas["bg"],
            fg=text_color,
        )
        self.cards_canvas.create_window(
            right - 470, actions_y - 8, window=amount_label, anchor="nw", tags=("combatant_card",)
        )
        self.card_widgets.append(amount_label)
        amount_var = tk.StringVar(value="5")
        amount_entry = ttk.Entry(self.cards_canvas, textvariable=amount_var, width=8)
        self.cards_canvas.create_window(
            right - 405, actions_y - 10, window=amount_entry, anchor="nw", tags=("combatant_card",)
        )
        self.card_widgets.append(amount_entry)
        damage_button = ttk.Button(
            self.cards_canvas,
            text="Damage",
            command=lambda target=combatant, amount=amount_var: self._damage(target, amount),
        )
        self.cards_canvas.create_window(
            right - 290, actions_y - 11, window=damage_button, anchor="nw", tags=("combatant_card",)
        )
        self.card_widgets.append(damage_button)
        heal_button = ttk.Button(
            self.cards_canvas,
            text="Heal",
            command=lambda target=combatant, amount=amount_var: self._heal(target, amount),
        )
        self.cards_canvas.create_window(
            right - 160, actions_y - 11, window=heal_button, anchor="nw", tags=("combatant_card",)
        )
        self.card_widgets.append(heal_button)

        return bottom + 8
