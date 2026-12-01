# 🏡 Eksploracyjna Analiza Rynku Nieruchomości (Melbourne Housing) · Projekt Zespołowy

Projekt realizowany w ramach zajęć **Analiza danych w Pythonie (2026)**. Celem badania jest wielowymiarowa analiza przekrojowa (*cross-sectional*) rynku nieruchomości w Melbourne, audyt jakości danych i braków informacyjnych, walidacja reguł dziedzinowych oraz segmentacja ofert na podstawie cech cenowych, metrażowych i lokalizacyjnych.

---

## 👥 Zespół Projektowy
- **Piotr Czarnecki** – Lider Projektu / Analiza Opisowa, Walidacja Reguł i Modelowanie
- **Mikołaj Grubba** – Inżynieria Danych / Git Workflow, Czyszczenie Danych i Audyt Braków
- **Błażej Kujawski** – Wizualizacja Danych / Segmentacja i Dokumentacja Techniczna

---

## 📊 Charakterystyka Zbioru Danych
Badanie opiera się na zbiorze **Melbourne Housing Market** (`melbourne_housing.csv`), obejmującym **34 857 obserwacji** oraz **21 zmiennych** opisujących ceny transakcyjne, parametry fizyczne obiektów oraz uwarunkowania lokalizacyjne:
- **Zmienne kategoryczne, identyfikacyjne i czasowe:** `Suburb`, `Address`, `Type`, `Method`, `SellerG`, `Date`, `Postcode`, `CouncilArea`, `Regionname`.
- **Zmienne ciągłe i dyskretne:** `Price`, `Rooms`, `Bedroom2`, `Bathroom`, `Car`, `Landsize`, `BuildingArea`, `YearBuilt`, `Distance`, `Lattitude`, `Longtitude` (standaryzowane do `longitude`), `Propertycount`.

---

## 🔍 Zakres Analizy i Metodologia
1. **Audyt braków danych i anomalii:** zestawienie liczebności i udziałów procentowych braków (`NaN`) w poszczególnych kolumnach, wizualizacja struktury braków oraz weryfikacja reguł biznesowych i logicznych (m.in. zakres `YearBuilt`, dodatniość i sensowność `Rooms`, `Price`, `BuildingArea`, `Landsize` względem typu nieruchomości oraz wartości odstające na bazie rozstępu ćwiartkowego `IQR`).
2. **Data wrangling i standaryzacja:** ujednolicenie nazw kolumn, konwersja dat (`Date` $\rightarrow$ `YearSold`), usuwanie duplikatów, bezpieczne przekształcanie naruszeń reguł na wartości brakujące oraz imputacja wybranych cech numerycznych medianą bez zniekształcania rozkładu cen.
3. **Statystyki opisowe i agregacje:** wyznaczenie miar tendencji centralnej i rozproszenia (średnia, odchylenie standardowe, kwantyle, mediana oraz `IQR` dla oceny asymetrii i leptokurtyczności) oraz agregacje w przekroju regionów (`Regionname`) i typów nieruchomości (`Type`).
4. **Analiza skupień (*K-Means*):** standaryzacja cech za pomocą `StandardScaler`, wyznaczenie wewnątrzklastrowej sumy kwadratów odległości (`WCSS` / inercja) metodą łokcia (*Elbow Method*) oraz weryfikacja stabilności i profili klastrów.

---

## 📂 Struktura Repozytorium
- `main.py` – główny skrypt realizujący wczytanie danych, walidację reguł, czyszczenie, statystyki opisowe, agregacje oraz wizualizacje.
- `melbourne_housing.csv` – główny zbiór danych wejściowych (34 857 rekordów).
- `projekt-24.11.2026_i_01.12.2026.ipynb` – notatnik Jupyter z analizą braków danych, regułami wykrywania anomalii oraz eksperymentami EDA.
- `wykres łokcia.py` – skrypt wyznaczający inercję `WCSS` i rysujący wykres metody łokcia dla algorytmu *K-Means*.
- `README.md` – dokumentacja projektu, opis metodyki oraz struktury repozytorium.
