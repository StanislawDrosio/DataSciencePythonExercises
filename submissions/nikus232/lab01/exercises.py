import re
import unicodedata
from collections import Counter


def slugify(title):
    """
    Zamienia tekst na slug:
    - małe litery
    - polskie znaki na ASCII
    - niedozwolone znaki na myślniki
    - pojedyncze myślniki między słowami
    """

    title = title.lower()

    polish_chars = str.maketrans(
        "ąćęłńóśźż",
        "acelnoszz"
    )

    title = title.translate(polish_chars)

    title = unicodedata.normalize("NFKD", title)
    title = title.encode("ascii", "ignore").decode("ascii")

    title = re.sub(r"[^a-z0-9]+", "-", title)

    return title.strip("-")


def word_freq(text, n=3):
    """
    Zwraca n najczęściej występujących słów.

    - ignoruje wielkość liter
    - ignoruje interpunkcję
    - sortuje według liczby wystąpień malejąco
    - przy remisie sortuje alfabetycznie
    """

    if not text or n <= 0:
        return []

    text = text.lower()

    words = re.findall(r"\b\w+\b", text, flags=re.UNICODE)

    counts = Counter(words)

    sorted_words = sorted(
        counts.items(),
        key=lambda item: (-item[1], item[0])
    )

    return sorted_words[:n]