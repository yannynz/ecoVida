from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TableDefinition:
    name: str
    columns: tuple[str, ...]
    unique_columns: tuple[str, ...] = ()
    foreign_keys: tuple[tuple[str, str], ...] = ()

