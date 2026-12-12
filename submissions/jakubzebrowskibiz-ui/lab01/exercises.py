"""Lab 01 – Git, GitHub, środowisko i pierwszy kontakt z Copilot Chat."""
import re
from collections import Counter

# --- część A ---
# Mapowanie polskich znaków na ASCII (małe litery; wielkie obsłużone przez lower()).
_PL = str.maketrans("ąćęłńóśźż", "acelnoszz")


def slugify(title):
    """Zamień tytuł na slug: małe litery, tylko [a-z0-9], słowa łączone '-'.

    Polskie znaki zamień na odpowiedniki ASCII (ł->l, ą->a ...).
    slugify("Cześć, Świat!  2024") == "czesc-swiat-2024"
    """
    # lower() najpierw, żeby wielkie litery (Ł, Ś, ...) też trafiły do mapowania
    s = title.lower().translate(_PL)
    # każdy ciąg znaków spoza [a-z0-9] -> jeden myślnik, potem obcięcie myślników z brzegów
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

# --- część B ---

def word_freq(text, n=3):
    """Zwróć listę n najczęstszych słów jako [(słowo, liczba), ...].

    Ignoruj wielkość liter i znaki interpunkcyjne. Remisy rozstrzygaj
    alfabetycznie (rosnąco po słowie).
    """
    words = re.findall(r"\w+", text.lower())
    counts = Counter(words)
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:n]