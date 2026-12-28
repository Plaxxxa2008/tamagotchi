"""Тесты терминального интерфейса (cli)."""

from io import StringIO
import json
from pathlib import Path
import subprocess
import sys

from tamagotchi.cli import run
from tamagotchi.model import create_pet
from tamagotchi.storage import save_state


def test_quit_saves_state_to_file(tmp_path):
    """SPEC раздел 7: команда quit сохраняет текущее состояние питомца."""
    path = tmp_path / "state.json"
    stdin = StringIO("feed\nquit\n")
    stdout = StringIO()

    run(stdin=stdin, stdout=stdout, state_path=path)

    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["age"] == 1
    assert saved["hunger"] == 75
    assert "До свидания" in stdout.getvalue()


def test_loads_existing_state_fr_1_3(tmp_path):
    """FR-1.3: при запуске состояние загружается из state.json."""
    path = tmp_path / "state.json"
    pet = create_pet(name="Мурзик")
    save_state(pet, path)
    stdin = StringIO("status\nquit\n")
    stdout = StringIO()

    run(stdin=stdin, stdout=stdout, state_path=path)

    assert "Мурзик" in stdout.getvalue()


def test_eof_exits_and_saves(tmp_path):
    """Завершение ввода (EOF) завершает цикл и сохраняет состояние."""
    path = tmp_path / "state.json"
    stdin = StringIO("sleep\n")
    stdout = StringIO()

    run(stdin=stdin, stdout=stdout, state_path=path)

    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["age"] == 1


def test_python_m_tamagotchi_runs_fr_1_1(tmp_path):
    """FR-1.1: программа запускается командой `python -m tamagotchi`."""
    project_root = Path(__file__).resolve().parents[1]

    completed = subprocess.run(
        [sys.executable, "-m", "tamagotchi"],
        cwd=tmp_path,
        env={"PYTHONPATH": str(project_root), "PATH": "/usr/bin:/bin"},
        input="rename Барсик\nquit\n",
        text=True,
        capture_output=True,
        timeout=10,
    )

    assert completed.returncode == 0, completed.stderr
    saved = json.loads((tmp_path / "state.json").read_text(encoding="utf-8"))
    assert saved["name"] == "Барсик"


def test_executable_tamagotchi_py_runs_fr_1_1(tmp_path):
    """FR-1.1: программа запускается исполняемым скриптом ./tamagotchi.py."""
    project_root = Path(__file__).resolve().parents[1]
    script = project_root / "tamagotchi.py"

    assert script.is_file(), "Скрипт tamagotchi.py должен существовать в корне проекта"

    completed = subprocess.run(
        [str(script)],
        cwd=tmp_path,
        input="rename Барсик\nquit\n",
        text=True,
        capture_output=True,
        timeout=10,
    )

    assert completed.returncode == 0, completed.stderr
    saved = json.loads((tmp_path / "state.json").read_text(encoding="utf-8"))
    assert saved["name"] == "Барсик"


def test_corrupted_state_json_starts_new_pet_edge(tmp_path):
    """SPEC раздел 7: повреждённый state.json приводит к созданию нового питомца."""
    path = tmp_path / "state.json"
    path.write_text("не json", encoding="utf-8")
    stdin = StringIO("status\nquit\n")
    stdout = StringIO()

    run(stdin=stdin, stdout=stdout, state_path=path)

    assert "Имя: Питомец" in stdout.getvalue()


def test_cli_does_not_crash_on_save_error_fr_1_3(tmp_path):
    """FR-1.3 (AGENTS п. 3.4): при ошибке записи state.json игра не падает и корректно завершается."""
    path = tmp_path / "missing_dir" / "state.json"
    stdin = StringIO("feed\nquit\n")
    stdout = StringIO()

    run(stdin=stdin, stdout=stdout, state_path=path)

    assert "До свидания" in stdout.getvalue()
