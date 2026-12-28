"""Тесты сохранения и загрузки состояния (storage)."""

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
