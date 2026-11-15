"""Repository-like manager for preset and custom combatants."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Type

from ..models.monster import Monster
from ..models.monster_custom import MonsterCustom
from ..models.player import Player


class Compendium:
    DEFAULT_PRESETS = (
        ("Goblin", 7, 1),
        ("Skeleton", 13, 1),
        ("Wolf", 11, 1),
        ("Bandit", 11, 1),
        ("Guard", 11, 1),
        ("Kobold", 5, 0),
        ("Orc", 15, 2),
        ("Zombie", 22, 1),
        ("Giant Rat", 7, 0),
        ("Ogre", 59, 2),
    )

    def __init__(self, database_path: str | Path | None = None) -> None:
        self._presets: Dict[str, Monster] = {
            name: Monster(name=name, max_hp=max_hp, challenge_rating=challenge_rating)
            for name, max_hp, challenge_rating in self.DEFAULT_PRESETS
        }
        self._custom: Dict[str, MonsterCustom] = {}
        self._players: Dict[str, Player] = {}
        self._database_path = Path(database_path) if database_path is not None else None
        if self._database_path is not None:
            self._initialize_database()
            self._load_monsters()

    def add_preset_monster(self, monster: Monster) -> None:
        self._presets[monster.name] = monster
        self._store_monster(monster, is_custom=False)

    def add_custom_monster(self, monster: MonsterCustom) -> None:
        self._custom[monster.name] = monster
        self._store_monster(monster, is_custom=True)

    def lookup_monster(self, name: str) -> Monster | None:
        return self._presets.get(name) or self._custom.get(name)

    def list_preset_names(self) -> List[str]:
        return list(self._presets.keys())

    def save_player(self, player: Player) -> None:
        self._players[player.name] = player

    def lookup_player(self, name: str) -> Player | None:
        return self._players.get(name)

    def save_monster(self, monster: MonsterCustom) -> None:
        self.add_custom_monster(monster)

    def _initialize_database(self) -> None:
        self._database_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self._database_path) as connection:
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
                    PRIMARY KEY (name, is_custom)
                )
                """
            )
            connection.executemany(
                """
                INSERT OR IGNORE INTO monsters
                    (name, max_hp, initiative, challenge_rating, is_custom)
                VALUES (?, ?, 0, ?, 0)
                """,
                self.DEFAULT_PRESETS,
            )

    def _load_monsters(self) -> None:
        with sqlite3.connect(self._database_path) as connection:
            rows = connection.execute(
                """
                SELECT name, max_hp, initiative, challenge_rating,
                       is_custom, armor_class, custom_stats
                FROM monsters
                ORDER BY name
                """
            ).fetchall()
        for name, max_hp, initiative, challenge_rating, is_custom, armor_class, custom_stats in rows:
            if is_custom:
                monster = MonsterCustom(
                    name=name,
                    max_hp=max_hp,
                    initiative=initiative,
                    challenge_rating=challenge_rating,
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
                )

    def _store_monster(self, monster: Monster, is_custom: bool) -> None:
        if self._database_path is None:
            return

        armor_class = getattr(monster, "ac", None)
        custom_stats = json.dumps(
            getattr(monster, "custom_stats", {}),
            sort_keys=True,
        )
        with sqlite3.connect(self._database_path) as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO monsters
                    (name, max_hp, initiative, challenge_rating, is_custom,
                     armor_class, custom_stats)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    monster.name,
                    monster.max_hp,
                    monster.initiative,
                    monster.challenge_rating,
                    int(is_custom),
                    armor_class,
                    custom_stats,
                ),
            )
