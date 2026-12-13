import pytest
from bad_example import average_age


def test_average_age_basic_case():
    records = [
        {'name': 'Anna', 'age': 20},
        {'name': 'Jan', 'age': 30},
    ]
    assert average_age(records) == 25


def test_average_age_empty_list():
    with pytest.raises(Exception):
        average_age([])


def test_average_age_more_records_than_keys():
    # Regresja: oryginał dzielił przez len(record) = liczba kluczy ostatniego
    # słownika (2), więc test z dwoma rekordami przechodził przypadkiem.
    records = [
        {'name': 'Anna', 'age': 21},
        {'name': 'Piotr', 'age': 23},
        {'name': 'Maria', 'age': 25},
    ]
    assert average_age(records) == 23


def test_average_age_single_record_and_value_error():
    assert average_age([{'name': 'Jan', 'age': 40}]) == 40
    with pytest.raises(ValueError):
        average_age([])
