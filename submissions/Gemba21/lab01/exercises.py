"""Lab 01 – Git, GitHub, środowisko i pierwszy kontakt z Copilot Chat."""
import re
from collections import Counter


# --- część A ---
def slugify(title):
    """Zamień tytuł na slug: małe litery, tylko [a-z0-9], słowa łączone '-'."""
    polish_map = str.maketrans({
        "ą": "a", "ć": "c", "ę": "e", "ł": "l", "ń": "n",
        "ó": "o", "ś": "s", "ź": "z", "ż": "z",
        "Ą": "a", "Ć": "c", "Ę": "e", "Ł": "l", "Ń": "n",
        "Ó": "o", "Ś": "s", "Ź": "z", "Ż": "z",
    })
    text = title.translate(polish_map).lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


# --- część B ---
def word_freq(text, n=3):
    """Zwróć listę n najczęstszych słów jako [(słowo, liczba), ...]."""
    if n <= 0 or not text:
        return []
    words = re.findall(r"[a-z0-9ąćęłńóśźż]+", text.lower())
    counts = Counter(words)
    sorted_items = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return sorted_items[:n]