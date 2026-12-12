"""Lab 01 – Git, GitHub, środowisko i pierwszy kontakt z Copilot Chat."""
import re
from collections import Counter

# --- część A ---
def slugify(title):
    """Zamień tytuł na slug: małe litery, tylko [a-z0-9], słowa łączone '-'.

    Polskie znaki zamień na odpowiedniki ASCII (ł->l, ą->a ...).
    slugify("Cześć, Świat!  2024") == "czesc-swiat-2024"
    """
    import unicodedata

    # ł/Ł nie rozkładają się w NFKD, więc zamieniamy je ręcznie
    text = title.replace("ł", "l").replace("Ł", "L")
    # rozkład znaków (ą -> a + ogonek) i usunięcie znaków diakrytycznych
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    # każdy ciąg niedozwolonych znaków -> jeden myślnik, potem obcięcie brzegów
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")

# --- część B ---
def word_freq(text, n=3):
    """Zwróć listę n najczęstszych słów jako [(słowo, liczba), ...].

    Ignoruj wielkość liter i znaki interpunkcyjne. Remisy rozstrzygaj
    alfabetycznie (rosnąco po słowie).
    """
    raise NotImplementedError('TODO: zaimplementuj tę funkcję')
