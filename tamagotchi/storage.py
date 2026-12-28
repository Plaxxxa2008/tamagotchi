"""Сохранение и загрузка состояния питомца в JSON."""

from __future__ import annotations

import json
from pathlib import Path

from tamagotchi.model import Pet, clamp, create_pet


def save_state(pet: Pet, path: str | Path) -> None:
    """Сохранить состояние питомца в JSON-файл (FR-1.3)."""
    target = Path(path)
    data = {
        "name": pet.name,
        "hunger": pet.hunger,
        "happiness": pet.happiness,
        "energy": pet.energy,
        "health": pet.health,
        "age": pet.age,
        "status": pet.status,
    }
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_state(path: str | Path) -> Pet:
    """Загрузить состояние питомца из JSON-файла.

    Если файл отсутствует, повреждён или содержит невалидные данные,
    возвращается новый питомец (FR-1.4). Значения характеристик
    ограничиваются диапазоном [0, 100] через clamp (FR-2.3).
    """
    target = Path(path)
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return create_pet()

    if not isinstance(raw, dict):
        return create_pet()

    try:
        return Pet(
            name=str(raw["name"]),
            hunger=clamp(int(raw["hunger"])),
            happiness=clamp(int(raw["happiness"])),
            energy=clamp(int(raw["energy"])),
            health=clamp(int(raw["health"])),
            age=int(raw["age"]),
            status=str(raw["status"]),
        )
    except (KeyError, TypeError, ValueError):
        return create_pet()
