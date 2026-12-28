"""Тесты разбора и выполнения команд (commands)."""

from dataclasses import replace

from tamagotchi.commands import execute_command
from tamagotchi.model import create_pet


def test_unknown_command_does_not_change_state_fr_2_1():
    """FR-2.1: неизвестная команда выводит ошибку и не меняет состояние."""
    pet = create_pet()

    result = execute_command(pet, "fly")

    assert result.pet == pet
    assert not result.quit
    assert result.message


def test_empty_input_is_ignored_with_message_edge():
    """SPEC раздел 7: пустой ввод игнорируется с сообщением."""
    pet = create_pet()

    result = execute_command(pet, "   ")

    assert result.pet == pet
    assert not result.quit
    assert result.message.strip()


def test_rename_without_name_returns_error_fr_2_2():
    """FR-2.2: rename без имени — ошибка, состояние не меняется."""
    pet = create_pet()

    result = execute_command(pet, "rename   ")

    assert result.pet == pet
    assert result.message


def test_rename_changes_name_fr_2():
    """FR-2: rename <имя> переименовывает питомца."""
    pet = create_pet()

    result = execute_command(pet, "rename Барсик")

    assert result.pet.name == "Барсик"
    assert result.pet.age == 1
    assert not result.quit


def test_status_does_not_advance_time_fr_3_1():
    """FR-3.1: status не продвигает время и возвращает состояние."""
    pet = create_pet()

    result = execute_command(pet, "status")

    assert result.pet == pet
    assert not result.quit
    assert pet.name in result.message


def test_help_does_not_advance_time_fr_3_1():
    """FR-3.1: help не продвигает время и показывает список команд."""
    pet = create_pet()

    result = execute_command(pet, "help")

    assert result.pet == pet
    assert not result.quit
    assert "feed" in result.message
    assert "quit" in result.message


def test_quit_marks_exit_without_tick_fr_3_1():
    """FR-3.1: quit не продвигает время и запрашивает выход."""
    pet = create_pet()

    result = execute_command(pet, "quit")

    assert result.pet == pet
    assert result.quit


def test_feed_advances_time_fr_3_1():
    """FR-3.1: feed применяет эффект команды и продвигает время на 1 тик."""
    pet = create_pet()

    result = execute_command(pet, "feed")

    # feed: hunger +30, happiness +5, energy -5; затем тик: -5, -3, -2.
    assert result.pet.hunger == 75
    assert result.pet.happiness == 52
    assert result.pet.energy == 43
    assert result.pet.age == 1


def test_dead_pet_care_commands_do_not_change_state_fr_3_5():
    """FR-3.5: у мёртвого питомца команды ухода не меняют состояние."""
    pet = replace(create_pet(), health=0, status="dead")

    for command in ("feed", "play", "sleep", "rename Кот"):
        result = execute_command(pet, command)
        assert result.pet == pet

    status_result = execute_command(pet, "status")
    assert status_result.pet == pet

    quit_result = execute_command(pet, "quit")
    assert quit_result.quit


def test_play_with_zero_energy_edge_case():
    """SPEC раздел 7: play при energy=0 снижает health, happiness <= 100."""
    pet = replace(create_pet(), energy=0, happiness=100)

    result = execute_command(pet, "play")

    assert result.pet.health < pet.health
    assert result.pet.happiness <= 100


def test_feed_at_full_hunger_command_then_tick_fr_3_1_clarification():
    """SPEC FR-3.1 (уточнение) и раздел 7: feed при hunger=100 — сначала 100, затем тик даёт 95."""
    pet = replace(create_pet(), hunger=100)

    result = execute_command(pet, "feed")

    assert result.pet.hunger == 95
    assert result.pet.age == 1


def test_dead_pet_status_shows_death_message_fr_4_3():
    """FR-4.3: при статусе dead выводится сообщение о смерти питомца."""
    pet = replace(create_pet(), health=0, status="dead")

    result = execute_command(pet, "status")

    assert "умер" in result.message


def test_pet_dies_from_starvation_commands_fr_3_5():
    """FR-3.5: питомец может умереть от истощения после серии команд."""
    pet = replace(create_pet(), hunger=5, energy=100)

    for _ in range(30):
        pet = execute_command(pet, "sleep").pet
        if pet.status == "dead":
            break

    assert pet.status == "dead"
    assert pet.health == 0

