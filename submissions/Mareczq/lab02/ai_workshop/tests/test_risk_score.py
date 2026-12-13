import pytest
from risk_score import calculate_risk_score


def test_zwraca_float():
    assert isinstance(calculate_risk_score(50, 200, 150), float)


def test_wartosc_oczekiwana():
    # 52*0.2 + 240*0.05 - 150*0.03 = 10.4 + 12 - 4.5 = 17.9
    # (oryginalny test oczekiwał 18.9 - błędny był test, nie funkcja)
    assert calculate_risk_score(52, 240, 150) == 17.9


def test_ujemny_wiek():
    with pytest.raises(ValueError):
        calculate_risk_score(-1, 240, 150)


@pytest.mark.parametrize(
    "age, chol, hr",
    [
        (0, 240, 150), (-5, 240, 150),
        (52, 0, 150), (52, -10, 150),
        (52, 240, 0), (52, 240, -3),
    ],
)
def test_zero_i_ujemne_w_kazdym_parametrze(age, chol, hr):
    with pytest.raises(ValueError):
        calculate_risk_score(age, chol, hr)


def test_wynik_moze_byc_ujemny():
    # 0.2 + 0.05 - 6.0 = -5.75
    assert calculate_risk_score(1, 1, 200) == -5.75
