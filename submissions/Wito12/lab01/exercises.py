"""Lab 01 – Git, GitHub, środowisko i pierwszy kontakt z Copilot Chat."""
import re
from collections import Counter
import unicodedata

# --- część A ---
def slugify(title: str) -> str:
  text = title.replace("ł", "l").replace("Ł", "L")
  text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
  text = text.lower()
  text = re.sub(r"[^a-z0-9]+", "-", text)
  return text.strip("-")

# --- część B ---
def word_freq(text, n=3):
    """Zwróć listę n najczęstszych słów jako [(słowo, liczba), ...].

    Ignoruj wielkość liter i znaki interpunkcyjne. Remisy rozstrzygaj
    alfabetycznie (rosnąco po słowie).
    """
    raise NotImplementedError('TODO: zaimplementuj tę funkcję')
