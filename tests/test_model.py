"""Тесты логики питомца (model)."""

from dataclasses import replace

from tamagotchi.model import create_pet, feed, play, rename_pet, sleep, tick


def test_create_pet_defaults_fr_1_2():
    """FR-1.2: при создании питомец получает значения по умолчанию."""
    pet = create_pet()

    assert pet.name == "Питомец"
    assert pet.hunger == 50
    assert pet.happiness == 50
    assert pet.energy == 50
    assert pet.health == 100
    assert pet.age == 0
    assert pet.status == "alive"


def test_feed_changes_stats_fr_2():
    """FR-2: feed увеличивает сытость и радость, уменьшает энергию."""
    pet = create_pet()

    updated = feed(pet)

    assert updated.hunger == 80
    assert updated.happiness == 55
    assert updated.energy == 45
    assert updated.health == 100
    assert updated.age == 0
    assert updated.status == "alive"


def test_play_changes_stats_fr_2():
    """FR-2: play увеличивает радость, уменьшает энергию и сытость."""
    pet = create_pet()

    updated = play(pet)

    assert updated.hunger == 40
    assert updated.happiness == 75
    assert updated.energy == 35
    assert updated.health == 100


def test_sleep_changes_stats_fr_2():
    """FR-2: sleep увеличивает энергию и уменьшает сытость."""
    pet = create_pet()

    updated = sleep(pet)

    assert updated.hunger == 45
    assert updated.happiness == 50
    assert updated.energy == 90
    assert updated.health == 100


def test_values_clamped_to_100_fr_2_3():
    """FR-2.3: значения характеристик не выходят выше 100."""
    pet = replace(create_pet(), hunger=90, happiness=98, energy=99)

    updated = feed(pet)

    assert updated.hunger == 100
    assert updated.happiness == 100
    assert updated.energy == 94


def test_values_clamped_to_0_fr_2_3():
    """FR-2.3: значения характеристик не выходят ниже 0."""
    pet = replace(create_pet(), hunger=5, happiness=10, energy=10)

    updated = play(pet)

    assert updated.hunger == 0
    assert updated.happiness == 35
    assert updated.energy == 0


def test_tick_decreases_stats_and_increases_age_fr_3_2():
    """FR-3.2: за тик уменьшаются hunger/happiness/energy и растёт возраст."""
    pet = create_pet()

    updated = tick(pet)

    assert updated.hunger == 45
    assert updated.happiness == 47
    assert updated.energy == 48
    assert updated.age == 1


def test_tick_hunger_zero_damages_health_fr_3_3():
    """FR-3.3: если hunger == 0, за тик здоровье уменьшается на 10."""
    pet = replace(create_pet(), hunger=0)

    updated = tick(pet)

    assert updated.health == 90


def test_tick_energy_zero_damages_health_fr_3_4():
    """FR-3.4: если energy == 0, за тик здоровье уменьшается на 5."""
    pet = replace(create_pet(), energy=0)

    updated = tick(pet)

    assert updated.health == 95


def test_tick_can_kill_pet_fr_3_5():
    """FR-3.5: если health достигает 0, статус становится dead."""
    pet = replace(create_pet(), hunger=0, energy=0, health=10)

    updated = tick(pet)

    assert updated.health == 0
    assert updated.status == "dead"


def test_dead_pet_actions_do_not_change_state_fr_3_5():
    """FR-3.5: команды ухода не меняют состояние мёртвого питомца."""
    pet = replace(create_pet(), health=0, status="dead")

    assert feed(pet) == pet
    assert play(pet) == pet
    assert sleep(pet) == pet
    assert tick(pet) == pet
    assert rename_pet(pet, "Новый") == pet


def test_rename_pet_fr_2():
    """FR-2: rename_pet меняет имя питомца, не меняя остальные поля."""
    pet = create_pet()

    updated = rename_pet(pet, "Рекс")

    assert updated.name == "Рекс"
    assert updated.hunger == pet.hunger
    assert updated.age == pet.age
