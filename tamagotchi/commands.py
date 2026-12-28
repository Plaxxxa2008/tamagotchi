"""Разбор и выполнение текстовых команд пользователя."""

from __future__ import annotations

from dataclasses import dataclass

from tamagotchi.model import (
    STATUS_DEAD,
    Pet,
    feed,
    play,
    rename_pet,
    sleep,
    tick,
)

HELP_TEXT = """Команды:
  feed           — покормить питомца
  play           — поиграть с питомцем
  sleep          — усыпить питомца
  status         — показать состояние питомца
  rename <имя>   — переименовать питомца
  help           — показать эту справку
  quit           — выйти из игры с сохранением"""

BAR_WIDTH = 10


@dataclass(frozen=True)
class CommandResult:
    """Результат выполнения команды."""

    pet: Pet
    message: str
    quit: bool = False


def format_status(pet: Pet) -> str:
    """Сформировать человекочитаемую строку статуса (FR-4.1–FR-4.3)."""
    lines = [
        f"Имя: {pet.name}",
        f"Возраст: {pet.age} тиков",
        f"Сытость:    {pet.hunger:3d}/100 {progress_bar(pet.hunger)}",
        f"Радость:    {pet.happiness:3d}/100 {progress_bar(pet.happiness)}",
        f"Энергия:    {pet.energy:3d}/100 {progress_bar(pet.energy)}",
        f"Здоровье:   {pet.health:3d}/100 {progress_bar(pet.health)}",
        f"Статус:     {pet.status}",
    ]
    if pet.status == STATUS_DEAD:
        lines.append(f"Питомец {pet.name} умер.")
    return "\n".join(lines)


def progress_bar(value: int, width: int = BAR_WIDTH) -> str:
    """Построить текстовую полоску прогресса для значения 0..100."""
    filled = max(0, min(width, round(value / 100 * width)))
    return "[" + "#" * filled + "-" * (width - filled) + "]"


def execute_command(pet: Pet, raw_command: str) -> CommandResult:
    """Разобрать строку команды и применить её к питомцу.

    Неизвестная команда, пустой ввод и неполные аргументы возвращаются
    как сообщение об ошибке без изменения состояния (FR-2.1, FR-2.2).
    """
    stripped = raw_command.strip()
    if not stripped:
        return CommandResult(pet=pet, message="Пустой ввод. Введите help для справки.")

    parts = stripped.split(maxsplit=1)
    command = parts[0].lower()
    argument = parts[1].strip() if len(parts) > 1 else ""

    if command == "quit":
        return CommandResult(pet=pet, message="Сохранено. До свидания!", quit=True)

    if command == "help":
        return CommandResult(pet=pet, message=HELP_TEXT)

    if command == "status":
        return CommandResult(pet=pet, message=format_status(pet))

    care_commands = {"feed", "play", "sleep", "rename"}
    if command in care_commands and pet.status == STATUS_DEAD:
        return CommandResult(
            pet=pet,
            message=f"Питомец {pet.name} мёртв. Доступны только status и quit.",
        )

    updated = pet
    if command == "feed":
        updated = feed(pet)
        message = f"Питомец {pet.name} покормлен."
    elif command == "play":
        updated = play(pet)
        message = f"Питомец {pet.name} поиграл."
    elif command == "sleep":
        updated = sleep(pet)
        message = f"Питомец {pet.name} поспал."
    elif command == "rename":
        if not argument:
            return CommandResult(pet=pet, message="Ошибка: укажите имя питомца (rename <имя>).")
        updated = rename_pet(pet, argument)
        message = f"Питомца переименовали в {updated.name}."
    else:
        return CommandResult(
            pet=pet,
            message=f"Ошибка: неизвестная команда «{command}». Введите help.",
        )

    updated = tick(updated)
    if updated.status == STATUS_DEAD and pet.status != STATUS_DEAD:
        message = f"{message} Питомец {updated.name} умер."
    return CommandResult(pet=updated, message=message)
