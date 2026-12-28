"""Тонкий слой ввода-вывода для терминала (stdin/stdout)."""

from __future__ import annotations

from pathlib import Path
from typing import TextIO

from tamagotchi.commands import execute_command, format_status
from tamagotchi.storage import load_state, save_state

DEFAULT_STATE_PATH = Path("state.json")
PROMPT = "Введите команду (help — справка): "


def run(
    stdin: TextIO,
    stdout: TextIO,
    state_path: str | Path = DEFAULT_STATE_PATH,
) -> None:
    """Запустить игровой цикл: чтение команды, выполнение, вывод, сохранение."""
    pet = load_state(state_path)
    print(format_status(pet), file=stdout)
    print("Введите help для списка команд.", file=stdout)

    while True:
        print(PROMPT, end="", file=stdout)
        line = stdin.readline()
        if not line:
            save_state(pet, state_path)
            print("Ввод завершён. Состояние сохранено.", file=stdout)
            break

        result = execute_command(pet, line)
        pet = result.pet
        save_state(pet, state_path)
        print(result.message, file=stdout)

        if result.quit:
            break
