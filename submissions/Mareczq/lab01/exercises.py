"""Lab 01 – Git, GitHub, środowisko i pierwszy kontakt z Copilot Chat."""
import re
import unicodedata

# Polskie litery, których NFKD nie rozkłada na literę bazową + znak
# diakrytyczny (ł/Ł). Pozostałe (ą, ć, ę, ń, ó, ś, ź, ż) obsługuje NFKD.
_LIGATURES = str.maketrans({"ł": "l", "Ł": "L"})
_WORD = re.compile(r"[a-z0-9]+")


# --- część A ---
def slugify(title: str) -> str:
    """Zamień tytuł na slug: małe litery, tylko [a-z0-9], słowa łączone '-'."""
    ascii_text = (
        unicodedata.normalize("NFKD", title.translate(_LIGATURES))
        .encode("ascii", "ignore")
        .decode("ascii")
    )
    return "-".join(_WORD.findall(ascii_text.lower()))


# --- część B ---
def word_freq(text, n=3):
    """Zwróć listę n najczęstszych słów jako [(słowo, liczba), ...].

    Ignoruj wielkość liter i znaki interpunkcyjne. Remisy rozstrzygaj
    alfabetycznie (rosnąco po słowie).
    """
    if n <= 0:
        return []
    cleaned = ""
    for ch in text.lower():
        if ch.isalnum():
            cleaned += ch
        else:
            cleaned += " "
    counts = {}
    for word in cleaned.split():
        counts[word] = counts.get(word, 0) + 1
    items = sorted(counts.items(), key=lambda p: (-p[1], p[0]))
    return items[:n]
