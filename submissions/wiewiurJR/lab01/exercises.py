"""Lab 01 – Git, GitHub, środowisko i pierwszy kontakt z Copilot Chat."""
import re
from collections import Counter

# --- część A ---
def slugify(title):
    """Zamień tytuł na slug: małe litery, tylko [a-z0-9], słowa łączone '-'.

    Polskie znaki zamień na odpowiedniki ASCII (ł->l, ą->a ...).
    slugify("Cześć, Świat!  2024") == "czesc-swiat-2024"
    """
    polskie = str.maketrans("ąćęłńóśźż", "acelnoszz")
    text = title.lower().translate(polskie)
    # każdy ciąg niedozwolonych znaków zamieniamy na jeden myślnik
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")

# --- część B ---
def word_freq(text, n=3):
    """Zwróć listę n najczęstszych słów jako [(słowo, liczba), ...].

    Ignoruj wielkość liter i znaki interpunkcyjne. Remisy rozstrzygaj
    alfabetycznie (rosnąco po słowie).
    """
    # słowo = ciąg liter/cyfr (bez podkreślnika); interpunkcja rozdziela słowa
    words = re.findall(r"[^\W_]+", text.lower())
    counts = Counter(words)
    # malejąco po liczbie, przy remisie rosnąco alfabetycznie
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ranked[:max(n, 0)]
