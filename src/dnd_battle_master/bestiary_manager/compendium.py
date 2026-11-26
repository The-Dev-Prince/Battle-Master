"""Repository-like manager for preset and custom combatants."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Dict, List

from ..models.combatant import Combatant
from ..models.monster import Monster
from ..models.monster_custom import MonsterCustom
from ..models.player import Player


class Compendium:
    DEFAULT_PRESETS = (
        (
            "Goblin",
            7,
            1,
            {"strength": -1, "dexterity": 2, "constitution": 0, "intelligence": 0, "wisdom": -1, "charisma": -1},
        ),
        (
            "Skeleton",
            13,
            1,
            {"strength": 0, "dexterity": 2, "constitution": 2, "intelligence": -2, "wisdom": 0, "charisma": -3},
        ),
        (
            "Wolf",
            11,
            1,
            {"strength": 1, "dexterity": 2, "constitution": 2, "intelligence": -4, "wisdom": 1, "charisma": -2},
        ),
        (
            "Bandit",
            11,
            1,
            {"strength": 0, "dexterity": 1, "constitution": 0, "intelligence": 0, "wisdom": 0, "charisma": 0},
        ),
        (
            "Guard",
            11,
            1,
            {"strength": 1, "dexterity": 0, "constitution": 1, "intelligence": 0, "wisdom": 0, "charisma": 0},
        ),
        (
            "Kobold",
            5,
            0,
            {"strength": -2, "dexterity": 2, "constitution": -1, "intelligence": -1, "wisdom": 0, "charisma": -1},
        ),
        (
            "Orc",
            15,
            2,
            {"strength": 3, "dexterity": 1, "constitution": 3, "intelligence": -2, "wisdom": 0, "charisma": 1},
        ),
        (
            "Zombie",
            22,
            1,
            {"strength": 1, "dexterity": -2, "constitution": 3, "intelligence": -4, "wisdom": -2, "charisma": -3},
        ),
        (
            "Giant Rat",
            7,
            0,
            {"strength": -2, "dexterity": 2, "constitution": 0, "intelligence": -4, "wisdom": 0, "charisma": -3},
        ),
        (
            "Ogre",
            59,
            2,
            {"strength": 4, "dexterity": -1, "constitution": 4, "intelligence": -4, "wisdom": -2, "charisma": -2},
        ),
    )

    def __init__(self, database_path: str | Path | None = None) -> None:
        self._presets: Dict[str, Monster] = {
            name: Monster(
                name=name,
                max_hp=max_hp,
                challenge_rating=challenge_rating,
                ability_modifiers=modifiers,
            )
            for name, max_hp, challenge_rating, modifiers in self.DEFAULT_PRESETS
        }
        self._custom: Dict[str, MonsterCustom] = {}
        self._players: Dict[str, Player] = {}
        self._database_path = Path(database_path) if database_path is not None else None
        if self._database_path is not None:
            self._initialize_database()
            self._load_monsters()
            self._load_players()

    def add_preset_monster(self, monster: Monster) -> None:
        self._presets[monster.name] = monster
        self._store_monster(monster, is_custom=False)

    def add_custom_monster(self, monster: MonsterCustom) -> None:
        self._custom[monster.name] = monster
        self._store_monster(monster, is_custom=True)

    def lookup_monster(self, name: str) -> Monster | None:
        return self._presets.get(name) or self._custom.get(name)

    def list_preset_names(self) -> List[str]:
        names = set(self._presets) | set(self._custom) | set(self._players)
        return sorted(names, key=str.lower)

    def save_player(self, player: Player) -> None:
        self._players[player.name] = player
        self._store_player(player)

    def lookup_player(self, name: str) -> Player | None:
        return self._players.get(name)

    def is_builtin_preset(self, name: str) -> bool:
        return name in self._presets and name not in self._custom and name not in self._players

    def delete_saved_combatant(self, name: str) -> bool:
        removed = False
        if name in self._custom:
            del self._custom[name]
            removed = True
            self._delete_custom_monster(name)
        if name in self._players:
            del self._players[name]
            removed = True
            self._delete_player(name)
        return removed

    def save_monster(self, monster: MonsterCustom) -> None:
        self.add_custom_monster(monster)

    def _initialize_database(self) -> None:
        self._database_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self._database_path)) as connection:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS monsters (
                        name TEXT NOT NULL,
                        max_hp INTEGER NOT NULL CHECK (max_hp > 0),
                        initiative INTEGER NOT NULL DEFAULT 0,
                        challenge_rating INTEGER NOT NULL DEFAULT 0,
                        is_custom INTEGER NOT NULL CHECK (is_custom IN (0, 1)),
                        armor_class INTEGER,
                        custom_stats TEXT NOT NULL DEFAULT '{}',
                        strength_modifier INTEGER NOT NULL DEFAULT 0,
                        dexterity_modifier INTEGER NOT NULL DEFAULT 0,
                        constitution_modifier INTEGER NOT NULL DEFAULT 0,
                        intelligence_modifier INTEGER NOT NULL DEFAULT 0,
                        wisdom_modifier INTEGER NOT NULL DEFAULT 0,
                        charisma_modifier INTEGER NOT NULL DEFAULT 0,
                        PRIMARY KEY (name, is_custom)
                    )
                    """
                )
                modifier_columns = tuple(
                    f"{ability}_modifier" for ability in Combatant.ABILITY_NAMES
                )
                existing_columns = {
                    row[1] for row in connection.execute("PRAGMA table_info(monsters)")
                }
                missing_columns = [
                    column for column in modifier_columns if column not in existing_columns
                ]
                for column in missing_columns:
                    connection.execute(
                        f"ALTER TABLE monsters ADD COLUMN {column} INTEGER NOT NULL DEFAULT 0"
                    )

                preset_rows = [
                    (
                        name,
                        max_hp,
                        challenge_rating,
                        *(modifiers[ability] for ability in Combatant.ABILITY_NAMES),
                    )
                    for name, max_hp, challenge_rating, modifiers in self.DEFAULT_PRESETS
                ]
                connection.executemany(
                    """
                    INSERT OR IGNORE INTO monsters
                        (name, max_hp, initiative, challenge_rating, is_custom,
                         strength_modifier, dexterity_modifier, constitution_modifier,
                         intelligence_modifier, wisdom_modifier, charisma_modifier)
                    VALUES (?, ?, 0, ?, 0, ?, ?, ?, ?, ?, ?)
                    """,
                    preset_rows,
                )
                if missing_columns:
                    assignments = ", ".join(f"{column} = ?" for column in modifier_columns)
                    connection.executemany(
                        f"UPDATE monsters SET {assignments} WHERE name = ? AND is_custom = 0",
                        [
                            tuple(modifiers[ability] for ability in Combatant.ABILITY_NAMES)
                            + (name,)
                            for name, _max_hp, _challenge_rating, modifiers in self.DEFAULT_PRESETS
                        ],
                    )
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS players (
                        name TEXT PRIMARY KEY,
                        max_hp INTEGER NOT NULL CHECK (max_hp > 0),
                        initiative INTEGER NOT NULL DEFAULT 0,
                        character_class TEXT NOT NULL DEFAULT '',
                        strength_modifier INTEGER NOT NULL DEFAULT 0,
                        dexterity_modifier INTEGER NOT NULL DEFAULT 0,
                        constitution_modifier INTEGER NOT NULL DEFAULT 0,
                        intelligence_modifier INTEGER NOT NULL DEFAULT 0,
                        wisdom_modifier INTEGER NOT NULL DEFAULT 0,
                        charisma_modifier INTEGER NOT NULL DEFAULT 0
                    )
                    """
                )

    def _load_monsters(self) -> None:
        with closing(sqlite3.connect(self._database_path)) as connection:
            rows = connection.execute(
                """
                SELECT name, max_hp, initiative, challenge_rating,
                       is_custom, armor_class, custom_stats,
                       strength_modifier, dexterity_modifier, constitution_modifier,
                       intelligence_modifier, wisdom_modifier, charisma_modifier
                FROM monsters
                ORDER BY name
                """
            ).fetchall()
        for (
            name,
            max_hp,
            initiative,
            challenge_rating,
            is_custom,
            armor_class,
            custom_stats,
            *modifier_values,
        ) in rows:
            modifiers = dict(zip(Combatant.ABILITY_NAMES, modifier_values))
            if is_custom:
                monster = MonsterCustom(
                    name=name,
                    max_hp=max_hp,
                    initiative=initiative,
                    challenge_rating=challenge_rating,
                    ability_modifiers=modifiers,
                )
                monster.set_stats(json.loads(custom_stats))
                if armor_class is not None:
                    monster.set_ac(armor_class)
                self._custom[name] = monster
            else:
                self._presets[name] = Monster(
                    name=name,
                    max_hp=max_hp,
                    initiative=initiative,
                    challenge_rating=challenge_rating,
                    ability_modifiers=modifiers,
                )

    def _store_monster(self, monster: Monster, is_custom: bool) -> None:
        if self._database_path is None:
            return

        armor_class = getattr(monster, "ac", None)
        modifiers = monster.ability_modifiers
        custom_stats = json.dumps(
            getattr(monster, "custom_stats", {}),
            sort_keys=True,
        )
        with closing(sqlite3.connect(self._database_path)) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT OR REPLACE INTO monsters
                        (name, max_hp, initiative, challenge_rating, is_custom,
                         armor_class, custom_stats, strength_modifier,
                         dexterity_modifier, constitution_modifier, intelligence_modifier,
                         wisdom_modifier, charisma_modifier)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        monster.name,
                        monster.max_hp,
                        monster.initiative,
                        monster.challenge_rating,
                        int(is_custom),
                        armor_class,
                        custom_stats,
                        *(modifiers[ability] for ability in Combatant.ABILITY_NAMES),
                    ),
                )

    def _load_players(self) -> None:
        if self._database_path is None:
            return
        with closing(sqlite3.connect(self._database_path)) as connection:
            rows = connection.execute(
                """
                SELECT name, max_hp, initiative, character_class,
                       strength_modifier, dexterity_modifier,
                       constitution_modifier, intelligence_modifier,
                       wisdom_modifier, charisma_modifier
                FROM players
                ORDER BY name
                """
            ).fetchall()
        for (
            name,
            max_hp,
            initiative,
            character_class,
            *modifier_values,
        ) in rows:
            modifiers = dict(zip(Combatant.ABILITY_NAMES, modifier_values))
            self._players[name] = Player(
                name=name,
                max_hp=max_hp,
                initiative=initiative,
                character_class=character_class,
                ability_modifiers=modifiers,
            )

    def _store_player(self, player: Player) -> None:
        if self._database_path is None:
            return
        with closing(sqlite3.connect(self._database_path)) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT OR REPLACE INTO players
                        (name, max_hp, initiative, character_class,
                         strength_modifier, dexterity_modifier,
                         constitution_modifier, intelligence_modifier,
                         wisdom_modifier, charisma_modifier)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        player.name,
                        player.max_hp,
                        player.initiative,
                        player.character_class,
                        *(player.ability_modifiers[ability]
                          for ability in Combatant.ABILITY_NAMES),
                    ),
                )

    def _delete_custom_monster(self, name: str) -> None:
        if self._database_path is None:
            return
        with closing(sqlite3.connect(self._database_path)) as connection:
            with connection:
                connection.execute(
                    "DELETE FROM monsters WHERE name = ? AND is_custom = 1",
                    (name,),
                )

    def _delete_player(self, name: str) -> None:
        if self._database_path is None:
            return
        with closing(sqlite3.connect(self._database_path)) as connection:
            with connection:
                connection.execute(
                    "DELETE FROM players WHERE name = ?",
                    (name,),
                )
