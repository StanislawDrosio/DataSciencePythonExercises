"""Lab 01 – Git, GitHub, środowisko i pierwszy kontakt z Copilot Chat."""
import re
from collections import Counter

# --- część A ---
import re
import unicodedata

def slugify(title: str) -> str:
    # Zamiana polskich znaków
    title = title.lower().replace("ł", "l")

    # Usunięcie znaków diakrytycznych
    title = unicodedata.normalize("NFKD", title)
    title = "".join(
        c for c in title
        if not unicodedata.combining(c)
    )

    # Zamiana znaków innych niż a-z i 0-9 na "-"
    title = re.sub(r"[^a-z0-9]+", "-", title)

    # Usunięcie myślników z początku i końca
    return title.strip("-")
# --- część B ---
"""tu jest poprawiony przez AI a ponizej jest moja wersja zakomentarzowana"""
from collections import Counter

def word_freq(text, n=3):
    if not isinstance(text, str):
        raise TypeError("text musi być napisem")

    if type(n) is not int:
        raise TypeError("n musi być liczbą całkowitą")

    if n < 0:
        raise ValueError("n nie może być ujemne")

    cleaned = "".join(
        char if char.isalpha() or char.isspace() else " "
        for char in text.lower()
    )

    words = cleaned.split()
    count = Counter(words)

    result = sorted(
        count.items(),
        key=lambda item: (-item[1], item[0])
    )

    return result[:n]
"""def word_freq(text, n=3):
    text = text.lower()
    cleaned = ""
    for char in text:
        if char.isalpha() or char.isspace():
            cleaned += char
        else:
            cleaned += " "

    words = cleaned.split()
    count = {}
    for w in words:
        if w in count:
            count[w] += 1
        else:
            count[w] = 1

    result = sorted(count.items(), key=lambda item: (-item[1], item[0]))
    return result[:n]"""