"""Lab 02 – Python dla Data Science i weryfikacja kodu od AI."""

# --- część A ---
def moving_average(xs, k):
    if not xs or k < 1 or k > len(xs):
        raise ValueError("k musi być z zakresu 1..len(xs)")

    return [
        sum(xs[i:i + k]) / k
        for i in range(len(xs) - k + 1)
    ]


def flatten(x):
    result = []
    for item in x:
        if isinstance(item, (list, tuple)):
            result.extend(flatten(item))
        else:
            result.append(item)
    return result


# --- część B ---
def parse_log_line(line):
    if not isinstance(line, str):
        return None
    parts = line.strip().split(" ", 4)
    if len(parts) < 5:
        return None
    date, time, level, module, message = parts
    if len(date) != 10 or len(time) != 8:
        return None
    if not (module.startswith("[") and module.endswith("]")):
        return None
    return {
        "date": date,
        "time": time,
        "level": level,
        "module": module[1:-1],
        "message": message,
    }


def group_by_key(rows, key):
    result = {}
    for row in rows:
        if key not in row:
            continue
        value = row[key]
        if value not in result:
            result[value] = []
        result[value].append(row)
    return result
