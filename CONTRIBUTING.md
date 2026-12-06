# Jak oddawać ćwiczenia (workflow PR)

## Zasady
1. Pracujesz na **własnym forku**; PR otwierasz do `main` repozytorium prowadzącego.
2. Jeden PR = jedno laboratorium. Zalecana nazwa gałęzi: `labNN-<login>` (inna nazwa to tylko ostrzeżenie w CI).
3. Zmieniasz pliki **wyłącznie** w `submissions/<twój_login>/`. Autograder używa testów i `scripts/grade.py` z gałęzi `main` prowadzącego, a z PR bierze tylko Twój katalog `submissions/`. Zmiana `tests/`, `scripts/` albo czegokolwiek poza Twoim folderem odrzuca PR — podmiana testów nie da zielonego checka.
4. Folder `submissions/<login>/labNN/` zawiera `exercises.py` oraz `lab.ipynb` z uzupełnionymi odpowiedziami (sekcja „Pytania” albo „Refleksja”). Projekt końcowy to `submissions/<login>/project/`.
5. **Deklarujesz użycie AI** w opisie PR (jest checklista w szablonie). Asystent AI to Microsoft 365 Copilot Chat na koncie uczelnianym – patrz Lab 01.
6. Pojedynczy plik w `submissions/` może mieć najwyżej **5 MB**. CI odrzuca większe pliki oraz sekrety: typowe tokeny i klucze API oraz pliki `.env`.
7. PR musi zmieniać `labNN/` albo `project/`. Sam plik w rodzaju `notes.md` nie jest oddaniem i check będzie czerwony.

## Krok po kroku
```bash
git checkout -b lab03-<login>
mkdir -p submissions/<login> && cp -r labs/lab03 submissions/<login>/lab03
# ... pracujesz w submissions/<login>/lab03/ ...

# testy lokalnie (macOS/Linux):
SUBMISSION_DIR=submissions/<login> pytest tests/test_lab03.py -v
# Windows PowerShell:
$env:SUBMISSION_DIR="submissions/<login>"; pytest tests/test_lab03.py -v

git add submissions/<login>/lab03
git commit -m "Lab 03: NumPy"
git push -u origin lab03-<login>
# GitHub → "Compare & pull request" → wypełnij szablon
```

## Co się dzieje po otwarciu PR
1. GitHub Actions (`autograde`) uruchamia testy dla zmienionych labów i pokazuje tabelę wyników oraz punkty w zakładce *Checks*.
   Workflow jest brany z `main`, więc działa także przy pierwszym PR z forka. Dodatkowy check szablonów może przy pierwszym PR poczekać na zatwierdzenie — to normalne.
2. Prowadzący robi **review jakościowe** (czytelność kodu, odpowiedzi na pytania, użycie AI) – komentarze w PR.
3. Poprawki: dopisujesz kolejne commity do tej samej gałęzi – PR aktualizuje się sam.

## Punkty
Zgodnie z kartą przedmiotu autograder liczy:
- laboratoria 01–11, część A: **60 pkt** łącznie (po 60/11 pkt za laboratorium, proporcjonalnie do zaliczonych testów A),
- projekt (testy lab 12 i/lub struktura `project/`): **40 pkt** (gdy w jednym PR są oba, po 20 pkt),
- próg zaliczenia przedmiotu: **co najmniej 50%** z laboratoriów (30 pkt) i **50%** z projektu (20 pkt), liczone na koniec semestru, nie z jednego PR,
- część B oraz laby 13–14: punkty dodatkowe. Nie wchodzą do progu.

Struktura `project/` jest sprawdzana checklistą prowadzącego (te same kryteria co `check_project`), a nie funkcją z Twojego lab12.

## Autograding – co oznacza zielony ✅
Testy `test_a_*` (część A) muszą przejść, aby check był zielony. `test_b_*` (część B) to rozszerzenie – jego niepowodzenie pokaże się jako ostrzeżenie, nie jako błąd. Niezaliczona część A (także labów 13–14, jeśli je oddajesz) daje czerwony check.
Zielony ✅ znaczy, że funkcje zwracają poprawne wyniki na testowych przypadkach z gałęzi prowadzącego. **Nie oznacza** to pełnej oceny: oceniamy też zrozumienie
(odpowiedzi, review, możliwa krótka rozmowa o Twoim kodzie).

## Uczciwość akademicka
Testy są jawne, więc łatwo je "obejść". Nie rób tego: kod, którego nie rozumiesz, wyjdzie na review.
Wolno dyskutować podejścia ze współstudentami; kod piszesz sam/a. AI wolno używać według zasad z Lab 01–02.
