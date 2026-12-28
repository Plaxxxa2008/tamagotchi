"""Логика питомца: состояние и правила изменения характеристик."""

from __future__ import annotations

from dataclasses import dataclass, replace

MIN_STAT = 0
MAX_STAT = 100

FEED_HUNGER = 30
FEED_HAPPINESS = 5
FEED_ENERGY = -5

PLAY_HAPPINESS = 25
PLAY_ENERGY = -15
PLAY_HUNGER = -10

SLEEP_ENERGY = 40
SLEEP_HUNGER = -5

TICK_HUNGER = -5
TICK_HAPPINESS = -3
TICK_ENERGY = -2
HUNGER_ZERO_HEALTH_DAMAGE = 10
ENERGY_ZERO_HEALTH_DAMAGE = 5

DEFAULT_NAME = "Питомец"
DEFAULT_HUNGER = 50
DEFAULT_HAPPINESS = 50
DEFAULT_ENERGY = 50
DEFAULT_HEALTH = 100
DEFAULT_AGE = 0
STATUS_ALIVE = "alive"
STATUS_DEAD = "dead"


def clamp(value: int, min_value: int = MIN_STAT, max_value: int = MAX_STAT) -> int:
    """Ограничить значение диапазоном [min_value, max_value]."""
    return max(min_value, min(max_value, value))


@dataclass(frozen=True)
class Pet:
    """Состояние питомца."""

    name: str
    hunger: int
    happiness: int
    energy: int
    health: int
    age: int
    status: str


def create_pet(name: str = DEFAULT_NAME) -> Pet:
    """Создать питомца со значениями по умолчанию (FR-1.2)."""
    return Pet(
        name=name,
        hunger=DEFAULT_HUNGER,
        happiness=DEFAULT_HAPPINESS,
        energy=DEFAULT_ENERGY,
        health=DEFAULT_HEALTH,
        age=DEFAULT_AGE,
        status=STATUS_ALIVE,
    )


def feed(pet: Pet) -> Pet:
    """Покормить питомца: +30 сытости, +5 радости, -5 энергии (FR-2)."""
    if pet.status != STATUS_ALIVE:
        return pet
    return replace(
        pet,
        hunger=clamp(pet.hunger + FEED_HUNGER),
        happiness=clamp(pet.happiness + FEED_HAPPINESS),
        energy=clamp(pet.energy + FEED_ENERGY),
    )


def play(pet: Pet) -> Pet:
    """Поиграть с питомцем: +25 радости, -15 энергии, -10 сытости (FR-2)."""
    if pet.status != STATUS_ALIVE:
        return pet
    return replace(
        pet,
        happiness=clamp(pet.happiness + PLAY_HAPPINESS),
        energy=clamp(pet.energy + PLAY_ENERGY),
        hunger=clamp(pet.hunger + PLAY_HUNGER),
    )


def sleep(pet: Pet) -> Pet:
    """Усыпить питомца: +40 энергии, -5 сытости (FR-2)."""
    if pet.status != STATUS_ALIVE:
        return pet
    return replace(
        pet,
        energy=clamp(pet.energy + SLEEP_ENERGY),
        hunger=clamp(pet.hunger + SLEEP_HUNGER),
    )


def rename_pet(pet: Pet, new_name: str) -> Pet:
    """Переименовать живого питомца (FR-2)."""
    if pet.status != STATUS_ALIVE:
        return pet
    return replace(pet, name=new_name.strip())


def tick(pet: Pet) -> Pet:
    """Продвинуть время на один тик (FR-3.1–FR-3.5)."""
    if pet.status != STATUS_ALIVE:
        return pet

    hunger = clamp(pet.hunger + TICK_HUNGER)
    happiness = clamp(pet.happiness + TICK_HAPPINESS)
    energy = clamp(pet.energy + TICK_ENERGY)

    health = pet.health
    if hunger == 0:
        health -= HUNGER_ZERO_HEALTH_DAMAGE
    if energy == 0:
        health -= ENERGY_ZERO_HEALTH_DAMAGE
    health = clamp(health)

    status = STATUS_DEAD if health == 0 else STATUS_ALIVE
    return replace(
        pet,
        hunger=hunger,
        happiness=happiness,
        energy=energy,
        health=health,
        age=pet.age + 1,
        status=status,
    )
