"""Lab 02 - Python dla Data Science i weryfikacja kodu od AI."""

import re


# --- część A ---
def moving_average(xs, k):
    """Średnia krocząca z oknem k. Zwraca listę długości len(xs)-k+1.

    Gdy k > len(xs) lub k < 1 -> ValueError.
    moving_average([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]
    """
    if k < 1 or k > len(xs):
        raise ValueError("k must be between 1 and len(xs)")
    return [sum(xs[i : i + k]) / k for i in range(len(xs) - k + 1)]


def flatten(nested):
    """Spłaszcz dowolnie zagnieżdżone listy/krotki do płaskiej listy.

    Łańcuchy znaków traktuj jako wartości atomowe.
    flatten([1, [2, (3, "ab"), []]]) == [1, 2, 3, "ab"]
    """
    result = []

    def _walk(item):
        if isinstance(item, (list, tuple)):
            for sub in item:
                _walk(sub)
        else:
            result.append(item)

    _walk(nested)
    return result


# --- część B ---
def parse_log_line(line):
    """Sparsuj linię logu 'YYYY-MM-DD HH:MM:SS LEVEL [modul] wiadomość'.

    Zwróć dict z kluczami: date, time, level, module, message.
    Gdy format niepoprawny -> zwróć None.
    """
    pattern = re.compile(
        r"^(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2}:\d{2})\s+([A-Z]+)\s+\[([^\]]+)\]\s+(.*)$"
    )
    match = pattern.match(line.strip())
    if not match:
        return None
    date_str, time_str, level, module, message = match.groups()
    return {
        "date": date_str,
        "time": time_str,
        "level": level,
        "module": module,
        "message": message,
    }


def group_by_key(rows, key):
    """Zgrupuj listę słowników po wartości klucza `key`.

    Zwróć dict {wartość: [wiersze...]} z zachowaniem kolejności wejścia.
    Wiersze bez klucza pomiń.
    """
    grouped = {}
    for row in rows:
        if key not in row:
            continue
        k = row[key]
        grouped.setdefault(k, []).append(row)
    return grouped
