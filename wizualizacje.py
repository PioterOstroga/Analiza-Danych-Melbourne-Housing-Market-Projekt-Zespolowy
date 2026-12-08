"""
Wizualizacje – Melbourne Housing Market
Autor sekcji: Błażej Kujawski

Uruchomienie:  python wizualizacje.py   -> wykresy zapisują się w folderze wykresy/
W notatniku:   from wizualizacje import *   i potem np. wykres_typ(dane_czyste)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

FOLDER = Path("wykresy")
FOLDER.mkdir(exist_ok=True)

NIEBIESKI = "#2a78d6"
plt.rcParams.update({
    "figure.figsize": (9, 5),
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "#e6e6e6",
})


def zapisz(nazwa):
    plt.tight_layout()
    plt.savefig(FOLDER / f"{nazwa}.png", dpi=200)
    plt.show()
    plt.close()


def podpisz_slupki(ax, wartosci, format_tekstu):
    """Wpisuje wartość na końcu każdego poziomego słupka."""
    for i, v in enumerate(wartosci):
        ax.text(v, i, " " + format_tekstu(v), va="center", fontsize=10)


# 1. Braki danych ------------------------------------------------------------
def wykres_brakow(df):
    braki = (df.isna().mean() * 100).sort_values()
    braki = braki[braki > 0]

    fig, ax = plt.subplots()
    ax.barh(braki.index, braki.values, color=NIEBIESKI)
    podpisz_slupki(ax, braki.values, lambda v: f"{v:.0f}%")
    ax.set_xlim(0, 100)
    ax.set_xlabel("Brakujące wartości [%]")
    ax.set_title("Braki danych w zmiennych")
    ax.grid(axis="y", visible=False)
    zapisz("01_braki_danych")


# 2. Rozkład cen -------------------------------------------------------------
def wykres_ceny(df):
    ceny = df["Price"].dropna() / 1e6          # w mln AUD
    ceny = ceny[ceny <= ceny.quantile(0.99)]  # bez 1% najdroższych, żeby było czytelnie

    fig, ax = plt.subplots()
    ax.hist(ceny, bins=50, color=NIEBIESKI, edgecolor="white")
    ax.axvline(ceny.median(), color="black", linestyle="--")
    ax.text(ceny.median(), ax.get_ylim()[1] * 0.93, f"  mediana: {ceny.median():.2f} mln")
    ax.set_xlabel("Cena [mln AUD]")
    ax.set_ylabel("Liczba transakcji")
    ax.set_title("Rozkład cen nieruchomości")
    zapisz("02_rozklad_cen")


# 3. Cena wg typu ------------------------------------------------------------
def wykres_typ(df):
    nazwy = {"h": "Dom", "t": "Szeregowiec", "u": "Mieszkanie"}
    mediany = (df.groupby("Type")["Price"].median() / 1e6).rename(nazwy).sort_values()

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(mediany.index, mediany.values, color=NIEBIESKI, height=0.6)
    podpisz_slupki(ax, mediany.values, lambda v: f"{v:.2f} mln")
    ax.set_xlim(0, mediany.max() * 1.2)
    ax.set_xlabel("Mediana ceny [mln AUD]")
    ax.set_title("Mediana ceny wg typu nieruchomości")
    ax.grid(axis="y", visible=False)
    zapisz("03_cena_wg_typu")


# 4. Cena wg regionu ---------------------------------------------------------
def wykres_region(df):
    mediany = (df.groupby("Regionname")["Price"].median() / 1e6).sort_values()

    fig, ax = plt.subplots()
    ax.barh(mediany.index, mediany.values, color=NIEBIESKI)
    podpisz_slupki(ax, mediany.values, lambda v: f"{v:.2f} mln")
    ax.set_xlim(0, mediany.max() * 1.2)
    ax.set_xlabel("Mediana ceny [mln AUD]")
    ax.set_title("Mediana ceny wg regionu")
    ax.grid(axis="y", visible=False)
    zapisz("04_cena_wg_regionu")


# 5. Cena a odległość od centrum ---------------------------------------------
def wykres_odleglosc(df):
    przedzialy = [0, 5, 10, 15, 20, 30, 50]
    etykiety = ["0–5", "5–10", "10–15", "15–20", "20–30", "30+"]
    strefa = pd.cut(df["Distance"], bins=przedzialy, labels=etykiety, include_lowest=True)
    mediany = df.groupby(strefa, observed=True)["Price"].median() / 1e6

    fig, ax = plt.subplots()
    ax.bar(mediany.index.astype(str), mediany.values, color=NIEBIESKI, width=0.6)
    for i, v in enumerate(mediany.values):
        ax.text(i, v, f"{v:.2f}", ha="center", va="bottom", fontsize=10)
    ax.set_xlabel("Odległość od centrum Melbourne [km]")
    ax.set_ylabel("Mediana ceny [mln AUD]")
    ax.set_title("Im dalej od centrum, tym taniej")
    ax.grid(axis="x", visible=False)
    zapisz("05_cena_vs_odleglosc")


# 6. Mapa cen ----------------------------------------------------------------
def mapa_cen(df):
    d = df.dropna(subset=["Price", "Lattitude", "Longtitude"]).sort_values("Price")
    cena = (d["Price"] / 1e6).clip(upper=2.5)  # powyżej 2,5 mln ten sam (najciemniejszy) kolor

    fig, ax = plt.subplots(figsize=(8, 7))
    punkty = ax.scatter(d["Longtitude"], d["Lattitude"], c=cena, cmap="Blues", s=4)
    fig.colorbar(punkty, ax=ax, label="Cena [mln AUD]  (2,5 = 2,5 mln i więcej)", shrink=0.8)
    ax.plot(144.9631, -37.8136, marker="*", markersize=16, color="#c2417a", markeredgecolor="white")
    ax.text(144.975, -37.80, "Centrum", fontweight="bold")
    ax.set_xlabel("Długość geograficzna")
    ax.set_ylabel("Szerokość geograficzna")
    ax.set_title("Mapa cen nieruchomości")
    ax.grid(False)
    zapisz("06_mapa_cen")


# 7. Segmentacja K-Means -----------------------------------------------------
CECHY = ["Price", "Rooms", "Bathroom", "Landsize", "Distance"]


def przygotuj_X(d):
    """Cena i działka są bardzo skośne (pojedyncze ogromne wartości),
    więc logarytmujemy je, żeby jedna działka nie tworzyła osobnego segmentu."""
    X = d[CECHY].copy()
    X["Price"] = np.log1p(X["Price"])
    X["Landsize"] = np.log1p(X["Landsize"])
    return StandardScaler().fit_transform(X)


def wykres_lokcia(df):
    X = przygotuj_X(df.dropna(subset=CECHY))
    k_lista = range(1, 11)
    wcss = [KMeans(n_clusters=k, n_init=10, random_state=42).fit(X).inertia_ for k in k_lista]

    fig, ax = plt.subplots()
    ax.plot(k_lista, wcss, marker="o", color=NIEBIESKI, linewidth=2)
    ax.set_xticks(list(k_lista))
    ax.set_xlabel("Liczba segmentów (k)")
    ax.set_ylabel("WCSS (inercja)")
    ax.set_title("Metoda łokcia")
    zapisz("07_metoda_lokcia")


def segmentacja(df, k=4):
    d = df.dropna(subset=CECHY).copy()
    X = przygotuj_X(d)
    d["Segment"] = KMeans(n_clusters=k, n_init=10, random_state=42).fit_predict(X)

    # numerujemy segmenty od najtańszego (1) do najdroższego (k)
    kolejnosc = d.groupby("Segment")["Price"].median().sort_values().index
    d["Segment"] = d["Segment"].map({s: i + 1 for i, s in enumerate(kolejnosc)})

    profil = d.groupby("Segment").agg(
        liczba_ofert=("Price", "size"),
        mediana_ceny_mln=("Price", lambda s: round(s.median() / 1e6, 2)),
        pokoje=("Rooms", "median"),
        lazienki=("Bathroom", "median"),
        dzialka_m2=("Landsize", "median"),
        odleglosc_km=("Distance", "median"),
    )

    fig, ax = plt.subplots(figsize=(8, 4))
    nazwy = [f"Segment {s}" for s in profil.index]
    ax.barh(nazwy, profil["mediana_ceny_mln"], color=NIEBIESKI, height=0.6)
    for i, (cena, n) in enumerate(zip(profil["mediana_ceny_mln"], profil["liczba_ofert"])):
        ax.text(cena, i, f" {cena:.2f} mln  ({n} ofert)", va="center", fontsize=10)
    ax.set_xlim(0, profil["mediana_ceny_mln"].max() * 1.45)
    ax.set_xlabel("Mediana ceny [mln AUD]")
    ax.set_title(f"Segmenty rynku (K-Means, k={k})")
    ax.grid(axis="y", visible=False)
    zapisz("08_segmenty")
    return profil


if __name__ == "__main__":
    dane = pd.read_csv("melbourne_housing.csv")
    wykres_brakow(dane)
    dane = dane.drop_duplicates(subset=["Address", "Landsize"])
    wykres_ceny(dane)
    wykres_typ(dane)
    wykres_region(dane)
    wykres_odleglosc(dane)
    mapa_cen(dane)
    wykres_lokcia(dane)
    print(segmentacja(dane))
