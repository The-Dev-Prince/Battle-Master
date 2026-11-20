"""Battle state model that tracks initiative, turns, and combatants."""

from __future__ import annotations

from typing import List

from .combatant import Combatant


class Battle:
    def __init__(self) -> None:
        self.combatants: List[Combatant] = []
        self.current_turn_index = 0
        self._turn_started = False
        self._round_wrapped = False
        self._last_initiative: int | None = None

    def _get_next_combatant(self) -> Combatant | None:
        if not self._turn_started or not self.combatants:
            return None
        return self.combatants[self.current_turn_index % len(self.combatants)]

    def _restore_next_combatant(self, combatant: Combatant | None) -> None:
        if combatant is None or combatant not in self.combatants:
            self.current_turn_index = 0
        else:
            self.current_turn_index = self.combatants.index(combatant)

    def add_combatant(self, combatant: Combatant) -> None:
        next_combatant = self._get_next_combatant()
        self.combatants.append(combatant)
        self.combatants.sort(key=lambda c: c.initiative, reverse=True)
        self._restore_next_combatant(next_combatant)
        if (
            self._turn_started
            and not self._round_wrapped
            and self._last_initiative is not None
            and combatant.initiative > self._last_initiative
        ):
            return
        if self._turn_started:
            added_index = self.combatants.index(combatant)
            if added_index < self.current_turn_index:
                self.current_turn_index = added_index

    def remove_defeated_combatants(self) -> None:
        next_combatant = None
        wrapped = False
        if self._turn_started and self.combatants:
            count = len(self.combatants)
            for offset in range(count):
                candidate_index = (self.current_turn_index + offset) % count
                if self.current_turn_index + offset >= count:
                    wrapped = True
                candidate = self.combatants[candidate_index]
                if candidate.alive:
                    next_combatant = candidate
                    break
        self.combatants = [c for c in self.combatants if c.alive]
        self._restore_next_combatant(next_combatant)
        if wrapped:
            self._round_wrapped = True

    def next_turn(self) -> Combatant | None:
        if not self.combatants:
            return None
        combatant = self.combatants[self.current_turn_index]
        self.current_turn_index = (self.current_turn_index + 1) % len(self.combatants)
        self._turn_started = True
        self._last_initiative = combatant.initiative
        self._round_wrapped = self.current_turn_index == 0
        return combatant

    def get_turn_order(self, starting_combatant: Combatant | None = None) -> List[Combatant]:
        if starting_combatant not in self.combatants:
            return list(self.combatants)
        starting_index = self.combatants.index(starting_combatant)
        return self.combatants[starting_index:] + self.combatants[:starting_index]

    def sort_initiative(self) -> None:
        next_combatant = self._get_next_combatant()
        self.combatants.sort(key=lambda c: c.initiative, reverse=True)
        self._restore_next_combatant(next_combatant)

    def update_initiative(self, combatant: Combatant, initiative: int) -> None:
        if combatant not in self.combatants:
            raise ValueError("Combatant is not in the battle")
        combatant.initiative = initiative
        self.sort_initiative()
