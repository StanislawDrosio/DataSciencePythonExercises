"""Lab 02 – Python dla Data Science i weryfikacja kodu od AI."""

# --- część A ---
def moving_average(xs, k):
    """Średnia krocząca z oknem k. Zwraca listę długości len(xs)-k+1.

    Gdy k > len(xs) lub k < 1 -> ValueError.
    moving_average([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]
    """
    if k < 1 or k > len(xs):
        raise ValueError("Nieprawidłowa wielkość okna")

    wynik = []

    for i in range(len(xs) - k + 1):
        fragment = xs[i:i + k]
        srednia = sum(fragment) / k
        wynik.append(float(srednia))

    return wynik

def flatten(nested):
    """Spłaszcz dowolnie zagnieżdżone listy/krotki do płaskiej listy.

    Łańcuchy znaków traktuj jako wartości atomowe.
    flatten([1, [2, (3, "ab")], []]) == [1, 2, 3, "ab"]
    """
    wynik = []

    for element in nested:
        if isinstance(element, (list, tuple)):
            wynik.extend(flatten(element))
        else:
            wynik.append(element)

    return wynik

# --- część B ---
def parse_log_line(line):
    """Sparsuj linię logu 'YYYY-MM-DD HH:MM:SS LEVEL [modul] wiadomość'.

    Zwróć dict z kluczami: date, time, level, module, message.
    Gdy format niepoprawny -> zwróć None.
    """
    raise NotImplementedError('TODO: zaimplementuj tę funkcję')

def group_by_key(rows, key):
    """Zgrupuj listę słowników po wartości klucza `key`.

    Zwróć dict {wartość: [wiersze...]} z zachowaniem kolejności wejścia.
    Wiersze bez klucza pomiń.
    """
    raise NotImplementedError('TODO: zaimplementuj tę funkcję')
