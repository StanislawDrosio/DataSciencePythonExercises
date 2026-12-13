def average_age(records):
    # BŁĄD z oryginału: było len(record) (liczba kluczy ostatniego słownika),
    # a ma być len(records) (liczba rekordów). Pusta lista -> ValueError.
    if not records:
        raise ValueError("Lista rekordów jest pusta, nie można policzyć średniego wieku.")
    total = sum(record["age"] for record in records)
    return total / len(records)


if __name__ == '__main__':
    sample = [
        {'name': 'Anna', 'age': 21},
        {'name': 'Piotr', 'age': 23},
        {'name': 'Maria', 'age': 25},
    ]
    print(average_age(sample))  # 23.0
