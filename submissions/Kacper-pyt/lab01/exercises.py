import re
import unicodedata
from collections import Counter


def slugify(title: str) -> str:
    # Zamiana 'ł' i 'Ł' (unicodedata NFKD nie rozkłada ich automatycznie na 'l')
    title = title.replace("ł", "l").replace("Ł", "L")
    
    # Normalizacja znaków diakrytycznych (np. ą -> a, ś -> s, ó -> o) do ASCII
    normalized = unicodedata.normalize("NFKD", title)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    
    # Małe litery i zamiana wszystkiego poza [a-z0-9] na myślnik
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower())
    
    # Usunięcie zbędnych myślników z początku i końca ciągu
    return slug.strip("-")


def word_freq(text: str, n: int = 3) -> list[tuple[str, int]]:
    # Wyciągnięcie samych słów (ignorując interpunkcję i wielkość liter)
    words = re.findall(r"\b\w+\b", text.lower())
    
    # Zliczenie wystąpień
    counts = Counter(words)
    
    # Sortowanie: -x[1] (liczba wystąpień malejąco), x[0] (słowo alfabetycznie rosnąco)
    sorted_words = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    
    return sorted_words[:n]