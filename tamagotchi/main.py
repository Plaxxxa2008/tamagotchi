"""Точка входа CLI-приложения Tamagotchi."""

from __future__ import annotations

import sys

from tamagotchi.cli import run


def main() -> None:
    """Запустить игру с стандартными потоками ввода и вывода."""
    run(stdin=sys.stdin, stdout=sys.stdout)


if __name__ == "__main__":
    main()
