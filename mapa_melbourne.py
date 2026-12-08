

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from matplotlib.colors import LinearSegmentedColormap

FOLDER = Path("wykresy")
FOLDER.mkdir(exist_ok=True)
PLIK_GRANICY = Path("melbourne_granica.json")


def pobierz_granice():
    """Zwraca kształt granicy Melbourne (GeoJSON). Pobiera z OpenStreetMap tylko za pierwszym razem."""
    if PLIK_GRANICY.exists():
        return json.loads(PLIK_GRANICY.read_text(encoding="utf-8"))

    odp = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": "Melbourne, Victoria, Australia", "format": "json",
                "polygon_geojson": 1, "limit": 5},
        headers={"User-Agent": "projekt-studencki-melbourne-housing"},
        timeout=30,
    )
    odp.raise_for_status()
    for wynik in odp.json():
        if wynik["geojson"]["type"] in ("Polygon", "MultiPolygon"):
            PLIK_GRANICY.write_text(json.dumps(wynik["geojson"]), encoding="utf-8")
            print("Pobrano granicę:", wynik["display_name"])
            return wynik["geojson"]
    raise ValueError("Nie znaleziono granicy Melbourne w OpenStreetMap")


def rysuj_granice(ax, geojson):
    """Rysuje obrys granicy (obsługuje Polygon i MultiPolygon)."""
    wielokaty = [geojson["coordinates"]] if geojson["type"] == "Polygon" else geojson["coordinates"]
    wszystkie = np.vstack([np.array(w[0]) for w in wielokaty])
    for i, wielokat in enumerate(wielokaty):
        zewnetrzny = np.array(wielokat[0])  # zewnętrzny obrys
        ax.fill(zewnetrzny[:, 0], zewnetrzny[:, 1], color="#f2f2f2", zorder=0)
        ax.plot(zewnetrzny[:, 0], zewnetrzny[:, 1], color="#444444", linewidth=1.2, zorder=1,
                label="Granica Melbourne" if i == 0 else None)
    return wszystkie  # współrzędne granicy – do ustawienia kadru


# --- Dane ---
dane = pd.read_csv("melbourne_housing.csv")
dane = dane.drop_duplicates(subset=["Address", "Landsize"])
d = dane.dropna(subset=["Price", "Lattitude", "Longtitude"]).sort_values("Price")
cena = (d["Price"] / 1e6).clip(upper=2.5)  # powyżej 2,5 mln ten sam (najciemniejszy) kolor

# skala niebieska bez najjaśniejszych odcieni – żeby punkty były widoczne
niebieskie = LinearSegmentedColormap.from_list("niebieskie", plt.cm.Blues(np.linspace(0.3, 1, 256)))

# --- Wykres ---
fig, ax = plt.subplots(figsize=(9, 9))

granica = None
try:
    granica = rysuj_granice(ax, pobierz_granice())
except Exception as blad:
    print("Nie udało się pobrać granicy miasta (brak internetu?):", blad)

punkty = ax.scatter(d["Longtitude"], d["Lattitude"], c=cena, cmap=niebieskie,
                    s=4, alpha=0.8, zorder=2)
fig.colorbar(punkty, ax=ax, label="Cena [mln AUD]  (2,5 = 2,5 mln i więcej)", shrink=0.7)

ax.plot(144.9631, -37.8136, marker="*", markersize=18, color="#c2417a",
        markeredgecolor="white", zorder=3)
ax.text(144.975, -37.80, "Centrum", fontweight="bold", zorder=3)

# kadr: cała granica miasta i wszystkie oferty (z małym marginesem), proporcje jak na mapie
x = d["Longtitude"].to_numpy()
y = d["Lattitude"].to_numpy()
if granica is not None:
    x = np.concatenate([x, granica[:, 0]])
    y = np.concatenate([y, granica[:, 1]])
ax.set_xlim(x.min() - 0.05, x.max() + 0.05)
ax.set_ylim(y.min() - 0.05, y.max() + 0.05)
ax.set_aspect(1 / np.cos(np.radians(37.8)))

ax.set_xlabel("Długość geograficzna")
ax.set_ylabel("Szerokość geograficzna")
ax.set_title("Mapa cen nieruchomości w Melbourne", fontsize=14, fontweight="bold")
ax.legend(loc="lower left")

plt.tight_layout()
plt.savefig(FOLDER / "06_mapa_cen.png", dpi=200)
plt.show()