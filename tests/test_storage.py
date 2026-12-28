"""Тесты сохранения и загрузки состояния (storage)."""

from dataclasses import replace
import json

from tamagotchi.model import create_pet
from tamagotchi.storage import load_state, save_state


def test_load_missing_file_creates_new_pet_fr_1_4(tmp_path):
    """FR-1.4: если файл состояния отсутствует, создаётся новый питомец."""
    path = tmp_path / "state.json"

    pet = load_state(path)

    assert pet == create_pet()


def test_load_corrupted_json_creates_new_pet_fr_1_4(tmp_path):
    """FR-1.4: если файл состояния повреждён, создаётся новый питомец."""
    path = tmp_path / "state.json"
    path.write_text("{broken", encoding="utf-8")

    pet = load_state(path)

    assert pet == create_pet()


def test_save_and_load_roundtrip_fr_1_3(tmp_path):
    """FR-1.3: состояние сохраняется в файл и восстанавливается при загрузке."""
    path = tmp_path / "state.json"
    original = create_pet(name="Барсик")

    save_state(original, path)
    loaded = load_state(path)

    assert loaded == original


def test_load_invalid_schema_creates_new_pet_fr_1_4(tmp_path):
    """FR-1.4: JSON без обязательных полей питомца заменяется новым питомцем."""
    path = tmp_path / "state.json"
    path.write_text("[1, 2, 3]", encoding="utf-8")
    pet = load_state(path)
    assert pet == create_pet()

    path.write_text('{"name": "Кот"}', encoding="utf-8")
    pet = load_state(path)
    assert pet == create_pet()


def test_load_state_stats_in_bounds_fr_2_3(tmp_path):
    """FR-2.3: значения характеристик всегда ограничены диапазоном [0, 100]."""
    path = tmp_path / "state.json"
    path.write_text(
        json.dumps(
            {
                "name": "Питомец",
                "hunger": 150,
                "happiness": -25,
                "energy": 300,
                "health": 500,
                "age": 0,
                "status": "alive",
            }
        ),
        encoding="utf-8",
    )

    pet = load_state(path)

    assert 0 <= pet.hunger <= 100
    assert 0 <= pet.happiness <= 100
    assert 0 <= pet.energy <= 100
    assert 0 <= pet.health <= 100


def _write_state(path, **overrides):
    """Записать во временный файл корректное состояние с указанными правками."""
    data = {
        "name": "Питомец",
        "hunger": 50,
        "happiness": 50,
        "energy": 50,
        "health": 100,
        "age": 0,
        "status": "alive",
    }
    data.update(overrides)
    path.write_text(json.dumps(data), encoding="utf-8")


def test_save_state_write_error_does_not_raise(tmp_path):
    """FR-1.3 (AGENTS п. 3.4): ошибка файловой системы при сохранении перехватывается в storage."""
    path = tmp_path / "missing_dir" / "state.json"

    result = save_state(create_pet(), path)

    assert result is None


def test_load_unknown_status_creates_new_pet_fr_1_4(tmp_path):
    """FR-1.4 и FR-3.2: статус вне alive/dead делает файл некорректным — создаётся новый питомец."""
    path = tmp_path / "state.json"
    _write_state(path, status="flying")

    pet = load_state(path)

    assert pet == create_pet()


def test_load_negative_age_creates_new_pet_fr_1_4(tmp_path):
    """FR-1.4 и FR-1.2: отрицательный возраст в тиках некорректен — создаётся новый питомец."""
    path = tmp_path / "state.json"
    _write_state(path, age=-5)

    pet = load_state(path)

    assert pet == create_pet()


def test_load_health_zero_alive_status_creates_new_pet_fr_1_4(tmp_path):
    """FR-1.4 и FR-3.5: health=0 при status='alive' — противоречие в файле, новый питомец."""
    path = tmp_path / "state.json"
    _write_state(path, health=0, status="alive")

    pet = load_state(path)

    assert pet == create_pet()


def test_save_and_load_dead_pet_roundtrip_fr_3_5(tmp_path):
    """FR-1.3 и FR-3.5: мёртвый питомец (health=0, status='dead') корректно сохраняется и загружается."""
    path = tmp_path / "state.json"
    original = replace(create_pet(name="Мурзик"), health=0, status="dead")

    save_state(original, path)
    loaded = load_state(path)

    assert loaded == original
