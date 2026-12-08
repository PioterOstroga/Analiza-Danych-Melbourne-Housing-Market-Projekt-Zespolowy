
`python

`

1 rozdzia?? wprowadzenie.
cel projektu
o danych, co to , sk??d wzi??te
czego si?? spodziewam


# 2. Porz??dkowanie i czyszczenie danych
## 2.1 Braki danych

import pandas as pd
import numpy as np
import missingno as msno

`python
import pandas as pd
import numpy as np
import missingno as msno

`

from pathlib import Path
import pandas as pd

BASE_RAW = "https://raw.githubusercontent.com/PiotrOstroga/Analiza-Danych-Melbourne-Housing-Market-Projekt-Zespolowy/main"
BASE_LOCAL = Path().resolve()

def wczytaj_zrodlo(nazwa_pliku: str) -> pd.DataFrame:
    url = f"{BASE_RAW}/{nazwa_pliku}"
    try:
        return pd.read_csv(url)
    except Exception:
        for lokalny in [BASE_LOCAL / nazwa_pliku, BASE_LOCAL / "data" / nazwa_pliku]:
            if lokalny.exists():
                return pd.read_csv(lokalny) if lokalny.suffix == ".csv" else pd.read_excel(lokalny)
        raise FileNotFoundError(f"Nie znaleziono pliku {nazwa_pliku}")

dane = wczytaj_zrodlo("melbourne_housing.csv")
dane2 = wczytaj_zrodlo("dataset.csv")
`python
from pathlib import Path
import pandas as pd

BASE_RAW = "https://raw.githubusercontent.com/PiotrOstroga/Analiza-Danych-Melbourne-Housing-Market-Projekt-Zespolowy/main"
BASE_LOCAL = Path().resolve()

def wczytaj_zrodlo(nazwa_pliku: str) -> pd.DataFrame:
    url = f"{BASE_RAW}/{nazwa_pliku}"
    try:
        return pd.read_csv(url)
    except Exception:
        for lokalny in [BASE_LOCAL / nazwa_pliku, BASE_LOCAL / "data" / nazwa_pliku]:
            if lokalny.exists():
                return pd.read_csv(lokalny) if lokalny.suffix == ".csv" else pd.read_excel(lokalny)
        raise FileNotFoundError(f"Nie znaleziono pliku {nazwa_pliku}")

dane = wczytaj_zrodlo("melbourne_housing.csv")
dane2 = wczytaj_zrodlo("dataset.csv")
`

duplikaty = dane.duplicated(subset=["Address", "Landsize"])
duplikaty.sum()
duplikaty.shape

`python
duplikaty = dane.duplicated(subset=["Address", "Landsize"])
duplikaty.sum()
duplikaty.shape

`

dane = dane.drop_duplicates(subset=["Address", "Landsize"], keep='first')
dane.shape
dane.isna().sum()
`python
dane = dane.drop_duplicates(subset=["Address", "Landsize"], keep='first')
dane.shape
dane.isna().sum()
`

msno.matrix(dane)



`python
msno.matrix(dane)



`

msno.dendrogram(dane)
`python
msno.dendrogram(dane)
`

def znajdz_dziwne_dane(df):
    # granice dla ceny odstaj??cej (metoda IQR)
    q1, q3 = df["Price"].quantile([0.25, 0.75])
    iqr = q3 - q1

    reguly = pd.DataFrame({
        "rok_budowy_niemozliwy":       (df["YearBuilt"] < 1840) | (df["YearBuilt"] > 2018),
        "pow_budynku_0":               df["BuildingArea"] == 0,
        "pow_budynku_ponizej_20m2":    (df["BuildingArea"] > 0) & (df["BuildingArea"] < 20),
        "dom_bez_dzialki":             (df["Type"] == "h") & (df["Landsize"] == 0),
        "brak_lazienki":               df["Bathroom"] == 0,
        "brak_sypialni":               df["Bedroom2"] == 0,
        "sypialni_wiecej_niz_pokoi":   df["Bedroom2"] > df["Rooms"] + 2,
        "budynek_wiekszy_niz_dzialka": (df["Type"] == "h") & (df["Landsize"] > 0)
                                       & (df["BuildingArea"] > df["Landsize"]),
        "cena_odstajaca_IQR":          (df["Price"] < q1 - 1.5 * iqr) | (df["Price"] > q3 + 1.5 * iqr),
        "duplikat":                    df.duplicated(),
    })
    return reguly

dziwne = znajdz_dziwne_dane(dane)

# True/False dla pierwszych wierszy
display(dziwne.head(10))

# ile True w ka??dej regule
podsumowanie = dziwne.sum().sort_values(ascending=False).rename("liczba_True")
display(podsumowanie)

# wiersze, kt??re ??ami?? cho?? jedn?? regu????
dane["czy_podejrzany"] = dziwne.any(axis=1)
print("Podejrzanych wierszy:", dane["czy_podejrzany"].sum())

# podgl??d przyk??adowej regu??y
display(dane.loc[dziwne["rok_budowy_niemozliwy"], ["Suburb", "Type", "YearBuilt", "Price"]])
`python
def znajdz_dziwne_dane(df):
    # granice dla ceny odstaj??cej (metoda IQR)
    q1, q3 = df["Price"].quantile([0.25, 0.75])
    iqr = q3 - q1

    reguly = pd.DataFrame({
        "rok_budowy_niemozliwy":       (df["YearBuilt"] < 1840) | (df["YearBuilt"] > 2018),
        "pow_budynku_0":               df["BuildingArea"] == 0,
        "pow_budynku_ponizej_20m2":    (df["BuildingArea"] > 0) & (df["BuildingArea"] < 20),
        "dom_bez_dzialki":             (df["Type"] == "h") & (df["Landsize"] == 0),
        "brak_lazienki":               df["Bathroom"] == 0,
        "brak_sypialni":               df["Bedroom2"] == 0,
        "sypialni_wiecej_niz_pokoi":   df["Bedroom2"] > df["Rooms"] + 2,
        "budynek_wiekszy_niz_dzialka": (df["Type"] == "h") & (df["Landsize"] > 0)
                                       & (df["BuildingArea"] > df["Landsize"]),
        "cena_odstajaca_IQR":          (df["Price"] < q1 - 1.5 * iqr) | (df["Price"] > q3 + 1.5 * iqr),
        "duplikat":                    df.duplicated(),
    })
    return reguly

dziwne = znajdz_dziwne_dane(dane)

# True/False dla pierwszych wierszy
display(dziwne.head(10))

# ile True w ka??dej regule
podsumowanie = dziwne.sum().sort_values(ascending=False).rename("liczba_True")
display(podsumowanie)

# wiersze, kt??re ??ami?? cho?? jedn?? regu????
dane["czy_podejrzany"] = dziwne.any(axis=1)
print("Podejrzanych wierszy:", dane["czy_podejrzany"].sum())

# podgl??d przyk??adowej regu??y
display(dane.loc[dziwne["rok_budowy_niemozliwy"], ["Suburb", "Type", "YearBuilt", "Price"]])
`

do 50 b????d??w usuwamy wiersze
ceny odstaj??ce zostawiamyy
>50 brak??w wstawiam na

import numpy as np
import pandas as pd

def wyczysc_dane(df, reguly, prog=50):
    df_clean = df.copy()
    
    # Mapowanie regu?? na kolumny, w kt??rych nale??y wstawi?? NaN (gdy b????d??w > pr??g)
    regula_do_kolumny = {
        "rok_budowy_niemozliwy":       "YearBuilt",
        "pow_budynku_0":               "BuildingArea",
        "pow_budynku_ponizej_20m2":    "BuildingArea",
        "dom_bez_dzialki":             "Landsize",
        "brak_lazienki":               "Bathroom",
        "brak_sypialni":               "Bedroom2",
        "sypialni_wiecej_niz_pokoi":   "Bedroom2",
        "budynek_wiekszy_niz_dzialka": "BuildingArea",
    }

    wiersze_do_usuniecia = pd.Series(False, index=df_clean.index)

    for regula in reguly.columns:
        # 1. Ceny odstaj??ce zostawiamy bez zmian
        if regula == "cena_odstajaca_IQR":
            continue

        maska = reguly[regula]
        liczba_bledow = maska.sum()

        # 2. Duplikaty zawsze usuwamy (nie da si?? ich zamieni?? na NaN)
        if regula == "duplikat":
            wiersze_do_usuniecia |= maska
            continue

        # 3. Decyzja na podstawie progu 50 b????d??w
        if liczba_bledow <= prog:
            wiersze_do_usuniecia |= maska
        else:
            kolumna = regula_do_kolumny[regula]
            df_clean.loc[maska, kolumna] = np.nan

    # Usuni??cie zakwalifikowanych wierszy i zresetowanie indeksu
    df_clean = df_clean.loc[~wiersze_do_usuniecia].reset_index(drop=True)
    
    # Usuwamy pomocnicz?? kolumn??, je??li by??a wcze??niej dodana
    df_clean = df_clean.drop(columns=["czy_podejrzany"], errors="ignore")
    
    return df_clean

# U??ycie funkcji:
dane_czyste = wyczysc_dane(dane, dziwne, prog=50)

print(f"Liczba wierszy przed czyszczeniem: {len(dane)}")
print(f"Liczba wierszy po czyszczeniu:    {len(dane_czyste)}")
display(dane_czyste.isna().sum())
`python
import numpy as np
import pandas as pd

def wyczysc_dane(df, reguly, prog=50):
    df_clean = df.copy()
    
    # Mapowanie regu?? na kolumny, w kt??rych nale??y wstawi?? NaN (gdy b????d??w > pr??g)
    regula_do_kolumny = {
        "rok_budowy_niemozliwy":       "YearBuilt",
        "pow_budynku_0":               "BuildingArea",
        "pow_budynku_ponizej_20m2":    "BuildingArea",
        "dom_bez_dzialki":             "Landsize",
        "brak_lazienki":               "Bathroom",
        "brak_sypialni":               "Bedroom2",
        "sypialni_wiecej_niz_pokoi":   "Bedroom2",
        "budynek_wiekszy_niz_dzialka": "BuildingArea",
    }

    wiersze_do_usuniecia = pd.Series(False, index=df_clean.index)

    for regula in reguly.columns:
        # 1. Ceny odstaj??ce zostawiamy bez zmian
        if regula == "cena_odstajaca_IQR":
            continue

        maska = reguly[regula]
        liczba_bledow = maska.sum()

        # 2. Duplikaty zawsze usuwamy (nie da si?? ich zamieni?? na NaN)
        if regula == "duplikat":
            wiersze_do_usuniecia |= maska
            continue

        # 3. Decyzja na podstawie progu 50 b????d??w
        if liczba_bledow <= prog:
            wiersze_do_usuniecia |= maska
        else:
            kolumna = regula_do_kolumny[regula]
            df_clean.loc[maska, kolumna] = np.nan

    # Usuni??cie zakwalifikowanych wierszy i zresetowanie indeksu
    df_clean = df_clean.loc[~wiersze_do_usuniecia].reset_index(drop=True)
    
    # Usuwamy pomocnicz?? kolumn??, je??li by??a wcze??niej dodana
    df_clean = df_clean.drop(columns=["czy_podejrzany"], errors="ignore")
    
    return df_clean

# U??ycie funkcji:
dane_czyste = wyczysc_dane(dane, dziwne, prog=50)

print(f"Liczba wierszy przed czyszczeniem: {len(dane)}")
print(f"Liczba wierszy po czyszczeniu:    {len(dane_czyste)}")
display(dane_czyste.isna().sum())
`

dziwne2 = znajdz_dziwne_dane(dane_czyste)

# True/False dla pierwszych wierszy
display(dziwne2.head(10))

# ile True w ka??dej regule
podsumowanie = dziwne2.sum().sort_values(ascending=False).rename("liczba_True")
display(podsumowanie)

# wiersze, kt??re ??ami?? cho?? jedn?? regu????
dane_czyste["czy_podejrzany"] = dziwne2.any(axis=1)
print("Podejrzanych wierszy:", dane_czyste["czy_podejrzany"].sum())
`python
dziwne2 = znajdz_dziwne_dane(dane_czyste)

# True/False dla pierwszych wierszy
display(dziwne2.head(10))

# ile True w ka??dej regule
podsumowanie = dziwne2.sum().sort_values(ascending=False).rename("liczba_True")
display(podsumowanie)

# wiersze, kt??re ??ami?? cho?? jedn?? regu????
dane_czyste["czy_podejrzany"] = dziwne2.any(axis=1)
print("Podejrzanych wierszy:", dane_czyste["czy_podejrzany"].sum())
`


# Daty w tym zbiorze s?? w formacie dzie??/miesi??c/rok
daty = pd.to_datetime(dane["Date"], dayfirst=True, errors="coerce").dropna()

if daty.empty:
    raise ValueError("Kolumna 'Date' nie zawiera poprawnych dat.")

idx_najnowszy = daty.idxmax()
idx_najstarszy = daty.idxmin()

najnowszy = dane.loc[idx_najnowszy]
najstarszy = dane.loc[idx_najstarszy]
roznica = daty.loc[idx_najnowszy] - daty.loc[idx_najstarszy]

print("Najnowszy rekord:")
print(najnowszy)
print("\nNajstarszy rekord:")
print(najstarszy)
print(f"\nR????nica: {roznica} ({roznica.days} dni)")
`python

# Daty w tym zbiorze s?? w formacie dzie??/miesi??c/rok
daty = pd.to_datetime(dane["Date"], dayfirst=True, errors="coerce").dropna()

if daty.empty:
    raise ValueError("Kolumna 'Date' nie zawiera poprawnych dat.")

idx_najnowszy = daty.idxmax()
idx_najstarszy = daty.idxmin()

najnowszy = dane.loc[idx_najnowszy]
najstarszy = dane.loc[idx_najstarszy]
roznica = daty.loc[idx_najnowszy] - daty.loc[idx_najstarszy]

print("Najnowszy rekord:")
print(najnowszy)
print("\nNajstarszy rekord:")
print(najstarszy)
print(f"\nR????nica: {roznica} ({roznica.days} dni)")
`

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# 1. Przygotowanie danych z df
# Wybieramy tylko kolumny liczbowe i usuwamy wiersze z brakami (NaN), bo K-Means ich nie obs??uguje
X = dane.select_dtypes(include=['number']).dropna()

# Je??li wolisz wskaza?? konkretne kolumny r??cznie, u??yj zamiast powy??szego:
# X = df[['kolumna_1', 'kolumna_2', 'kolumna_3']].dropna()

# 2. Skalowanie danych (niezb??dne, gdy kolumny maj?? r????ne jednostki, np. wiek i zarobki)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 3. Obliczanie inercji (WCSS) dla k od 1 do 10
wcss = []
k_range = range(1, 11)

for k in k_range:
    kmeans = KMeans(n_clusters=k, init='k-means++', random_state=42, n_init='auto')
    kmeans.fit(X_scaled)
    wcss.append(kmeans.inertia_)

# 4. Rysowanie wykresu ??okcia
plt.figure(figsize=(8, 5))
plt.plot(k_range, wcss, marker='o', linestyle='--', color='b')
plt.title('Metoda ??okcia (Elbow Method)')
plt.xlabel('Liczba klastr??w (k)')
plt.ylabel('Inercja (WCSS)')
plt.xticks(k_range)
plt.grid(True, linestyle=':', alpha=0.7)
plt.show()
`python
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# 1. Przygotowanie danych z df
# Wybieramy tylko kolumny liczbowe i usuwamy wiersze z brakami (NaN), bo K-Means ich nie obs??uguje
X = dane.select_dtypes(include=['number']).dropna()

# Je??li wolisz wskaza?? konkretne kolumny r??cznie, u??yj zamiast powy??szego:
# X = df[['kolumna_1', 'kolumna_2', 'kolumna_3']].dropna()

# 2. Skalowanie danych (niezb??dne, gdy kolumny maj?? r????ne jednostki, np. wiek i zarobki)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 3. Obliczanie inercji (WCSS) dla k od 1 do 10
wcss = []
k_range = range(1, 11)

for k in k_range:
    kmeans = KMeans(n_clusters=k, init='k-means++', random_state=42, n_init='auto')
    kmeans.fit(X_scaled)
    wcss.append(kmeans.inertia_)

# 4. Rysowanie wykresu ??okcia
plt.figure(figsize=(8, 5))
plt.plot(k_range, wcss, marker='o', linestyle='--', color='b')
plt.title('Metoda ??okcia (Elbow Method)')
plt.xlabel('Liczba klastr??w (k)')
plt.ylabel('Inercja (WCSS)')
plt.xticks(k_range)
plt.grid(True, linestyle=':', alpha=0.7)
plt.show()
`

zdecydowawano na wyb??r metody hot deck ze wzgl??du na charaktertyke danyc. S?? to dane w du??ej mierze skokowe. Wyb??r innej metody, takiej jak mice m??g??by spowodowa?? niemo??liwe warto??ci zmiennych, np. 2,5 ??azienki.

zmienne_z_brakami = dane_czyste.columns[dane_czyste.isna().any()].tolist()

print("Zmienne z brakami:", zmienne_z_brakami)
`python
zmienne_z_brakami = dane_czyste.columns[dane_czyste.isna().any()].tolist()

print("Zmienne z brakami:", zmienne_z_brakami)
`

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
dane_hotdeck = dane_czyste.copy()

zmienne_z_brakami = [
    'Price', 'Distance', 'Postcode', 'Bedroom2', 'Bathroom', 'Car',
    'Landsize', 'BuildingArea', 'YearBuilt', 'CouncilArea',
    'Lattitude', 'Longtitude', 'Regionname', 'Propertycount'
]

for kol in zmienne_z_brakami:
    if kol in dane_hotdeck.columns and dane_hotdeck[kol].isna().any():
        # Krok 1: Losowanie dawcy z tej samej dzielnicy (Suburb), typu (Type) i liczby pokoi (Rooms)
        dane_hotdeck[kol] = dane_hotdeck.groupby(["Suburb", "Type", "Rooms"], observed=False)[kol].transform(
            lambda s: s.fillna(pd.Series(rng.choice(s.dropna(), size=len(s)), index=s.index))
            if s.notna().any() else s
        )
        
        # Krok 2 (awaryjny): Je??li w jakiej?? grupie nie by??o ??adnego dawcy, losuj z ca??ej kolumny
        braki = dane_hotdeck[kol].isna()
        if braki.any():
            dawcy = dane_hotdeck[kol].dropna().values
            dane_hotdeck.loc[braki, kol] = rng.choice(dawcy, size=braki.sum(), replace=True)

print("Pozosta??e braki po Hot Deck:")
display(dane_hotdeck[zmienne_z_brakami].isna().sum())
`python
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
dane_hotdeck = dane_czyste.copy()

zmienne_z_brakami = [
    'Price', 'Distance', 'Postcode', 'Bedroom2', 'Bathroom', 'Car',
    'Landsize', 'BuildingArea', 'YearBuilt', 'CouncilArea',
    'Lattitude', 'Longtitude', 'Regionname', 'Propertycount'
]

for kol in zmienne_z_brakami:
    if kol in dane_hotdeck.columns and dane_hotdeck[kol].isna().any():
        # Krok 1: Losowanie dawcy z tej samej dzielnicy (Suburb), typu (Type) i liczby pokoi (Rooms)
        dane_hotdeck[kol] = dane_hotdeck.groupby(["Suburb", "Type", "Rooms"], observed=False)[kol].transform(
            lambda s: s.fillna(pd.Series(rng.choice(s.dropna(), size=len(s)), index=s.index))
            if s.notna().any() else s
        )
        
        # Krok 2 (awaryjny): Je??li w jakiej?? grupie nie by??o ??adnego dawcy, losuj z ca??ej kolumny
        braki = dane_hotdeck[kol].isna()
        if braki.any():
            dawcy = dane_hotdeck[kol].dropna().values
            dane_hotdeck.loc[braki, kol] = rng.choice(dawcy, size=braki.sum(), replace=True)

print("Pozosta??e braki po Hot Deck:")
display(dane_hotdeck[zmienne_z_brakami].isna().sum())
`

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Wyb??r zmiennych do wizualizacji (przyk??adowe ilo??ciowe i jako??ciowe z Twojej listy)
zmienne_ilosciowe = ['Price', 'BuildingArea', 'YearBuilt', 'Landsize', 'Bedroom2', 'Bathroom', 'Car', 'Distance']
zmienne_jakosciowe = ['CouncilArea', 'Regionname']

# --- 1. WYKRESY DLA ZMIENNYCH ILO??CIOWYCH (Por??wnanie rozk??adu g??sto??ci) ---
fig, axes = plt.subplots(nrows=4, ncols=2, figsize=(14, 16))
axes = axes.flatten()

for i, kol in enumerate(zmienne_ilosciowe):
    ax = axes[i]
    
    # Dane przed imputacj?? (bez brak??w)
    przed = dane_czyste[kol].dropna()
    # Dane po imputacji
    po = dane_hotdeck[kol].dropna()
    
    # Dla mocno sko??nych zmiennych (jak Landsize czy BuildingArea) przycinamy o?? X do 99. percentyla, 
    # aby pojedyncze skrajne warto??ci nie sp??aszcza??y ca??ego wykresu
    gorny_limit = np.percentile(po, 99)
    
    sns.kdeplot(przed[przed <= gorny_limit], ax=ax, label='Przed imputacj??', color='#1f77b4', linewidth=2.5)
    sns.kdeplot(po[po <= gorny_limit], ax=ax, label='Po imputacji (Hot Deck)', color='#ff7f0e', linestyle='--', linewidth=2)
    
    ax.set_title(f'Rozk??ad: {kol} (brak??w przed: {dane_czyste[kol].isna().sum()})', fontsize=11, fontweight='bold')
    ax.set_xlabel('')
    ax.set_ylabel('G??sto????')
    ax.legend()
    ax.grid(alpha=0.3)

plt.tight_layout()
plt.suptitle('Por??wnanie rozk??ad??w zmiennych ilo??ciowych przed i po imputacji Hot Deck', fontsize=14, fontweight='bold', y=1.02)
plt.show()


# --- 2. WYKRESY DLA ZMIENNYCH JAKO??CIOWYCH (Por??wnanie liczebno??ci kategorii) ---
fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(14, 10))

for i, kol in enumerate(zmienne_jakosciowe):
    ax = axes[i]
    
    # Zliczamy top 10 najcz??stszych kategorii przed i po
    licznosc_przed = dane_czyste[kol].value_counts().head(10)
    licznosc_po = dane_hotdeck[kol].value_counts().reindex(licznosc_przed.index)
    
    df_wykres = pd.DataFrame({
        'Przed imputacj??': licznosc_przed,
        'Po imputacji': licznosc_po
    })
    
    df_wykres.plot(kind='bar', ax=ax, color=['#1f77b4', '#ff7f0e'], width=0.8)
    
    ax.set_title(f'Top 10 kategorii: {kol} (brak??w przed: {dane_czyste[kol].isna().sum()})', fontsize=11, fontweight='bold')
    ax.set_ylabel('Liczba wyst??pie??')
    ax.set_xlabel('')
    ax.tick_params(axis='x', rotation=35)
    ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.show()
`python
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Wyb??r zmiennych do wizualizacji (przyk??adowe ilo??ciowe i jako??ciowe z Twojej listy)
zmienne_ilosciowe = ['Price', 'BuildingArea', 'YearBuilt', 'Landsize', 'Bedroom2', 'Bathroom', 'Car', 'Distance']
zmienne_jakosciowe = ['CouncilArea', 'Regionname']

# --- 1. WYKRESY DLA ZMIENNYCH ILO??CIOWYCH (Por??wnanie rozk??adu g??sto??ci) ---
fig, axes = plt.subplots(nrows=4, ncols=2, figsize=(14, 16))
axes = axes.flatten()

for i, kol in enumerate(zmienne_ilosciowe):
    ax = axes[i]
    
    # Dane przed imputacj?? (bez brak??w)
    przed = dane_czyste[kol].dropna()
    # Dane po imputacji
    po = dane_hotdeck[kol].dropna()
    
    # Dla mocno sko??nych zmiennych (jak Landsize czy BuildingArea) przycinamy o?? X do 99. percentyla, 
    # aby pojedyncze skrajne warto??ci nie sp??aszcza??y ca??ego wykresu
    gorny_limit = np.percentile(po, 99)
    
    sns.kdeplot(przed[przed <= gorny_limit], ax=ax, label='Przed imputacj??', color='#1f77b4', linewidth=2.5)
    sns.kdeplot(po[po <= gorny_limit], ax=ax, label='Po imputacji (Hot Deck)', color='#ff7f0e', linestyle='--', linewidth=2)
    
    ax.set_title(f'Rozk??ad: {kol} (brak??w przed: {dane_czyste[kol].isna().sum()})', fontsize=11, fontweight='bold')
    ax.set_xlabel('')
    ax.set_ylabel('G??sto????')
    ax.legend()
    ax.grid(alpha=0.3)

plt.tight_layout()
plt.suptitle('Por??wnanie rozk??ad??w zmiennych ilo??ciowych przed i po imputacji Hot Deck', fontsize=14, fontweight='bold', y=1.02)
plt.show()


# --- 2. WYKRESY DLA ZMIENNYCH JAKO??CIOWYCH (Por??wnanie liczebno??ci kategorii) ---
fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(14, 10))

for i, kol in enumerate(zmienne_jakosciowe):
    ax = axes[i]
    
    # Zliczamy top 10 najcz??stszych kategorii przed i po
    licznosc_przed = dane_czyste[kol].value_counts().head(10)
    licznosc_po = dane_hotdeck[kol].value_counts().reindex(licznosc_przed.index)
    
    df_wykres = pd.DataFrame({
        'Przed imputacj??': licznosc_przed,
        'Po imputacji': licznosc_po
    })
    
    df_wykres.plot(kind='bar', ax=ax, color=['#1f77b4', '#ff7f0e'], width=0.8)
    
    ax.set_title(f'Top 10 kategorii: {kol} (brak??w przed: {dane_czyste[kol].isna().sum()})', fontsize=11, fontweight='bold')
    ax.set_ylabel('Liczba wyst??pie??')
    ax.set_xlabel('')
    ax.tick_params(axis='x', rotation=35)
    ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.show()
`

