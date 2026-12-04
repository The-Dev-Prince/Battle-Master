# DND Battle Master

A local Python desktop app for managing D&D encounter combat. The DM can add
players, custom monsters, and preset monsters; cycle initiative; and apply damage
or healing. Combatants display current HP, an HP bar, and a low-health warning.
Preset and custom monsters are stored locally in SQLite. Players enter initiative
manually; monsters roll `d20 + Dexterity modifier` when added. The dashboard moves
the active combatant to the top of the display while preserving the initiative
order for the remaining combatants. Combatant cards include an editable initiative
value, separate Damage/Heal amount fields, and an editable Temporary HP pool with
its own progress bar. Damage is absorbed by Temporary HP before normal HP; healing
never restores Temporary HP.
Use the Save button to persist a player or custom monster in SQLite. Saved
combatants appear in the preset dropdown and can be re-added in later sessions.
Delete removes only saved combatants; built-in presets remain available.
Dark mode uses white text throughout the dashboard for improved readability.

When adding a player or custom monster, enter modifiers for Strength, Dexterity,
Constitution, Intelligence, Wisdom, and Charisma. Preset monsters include default
modifiers.

## Project structure

- `src/dnd_battle_master/` - application package
- `src/dnd_battle_master/models/` - battle and combatant domain classes
- `src/dnd_battle_master/controllers/` - DM input and orchestration logic
- `src/dnd_battle_master/encounter_dashboard_ui/` - Tkinter UI widgets and windows
- `src/dnd_battle_master/bestiary_manager/` - monster lookup and management
- `src/dnd_battle_master/data/` - SQLite database file and schema

## Run

```bash
python app.py
```

The app creates `src/dnd_battle_master/data/monsters.db` and seeds the preset
monster list on first launch. Player and encounter state is currently kept in
memory for the duration of the app session.

## Test

```bash
python -m unittest discover -s tests -v
```
