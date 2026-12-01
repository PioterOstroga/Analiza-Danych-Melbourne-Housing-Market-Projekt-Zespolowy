import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# 1. Przygotowanie danych z df
# Wybieramy tylko kolumny liczbowe i usuwamy wiersze z brakami (NaN), bo K-Means ich nie obsługuje
X = df.select_dtypes(include=['number']).dropna()

# Jeśli wolisz wskazać konkretne kolumny ręcznie, użyj zamiast powyższego:
# X = df[['kolumna_1', 'kolumna_2', 'kolumna_3']].dropna()

# 2. Skalowanie danych (niezbędne, gdy kolumny mają różne jednostki, np. wiek i zarobki)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 3. Obliczanie inercji (WCSS) dla k od 1 do 10
wcss = []
k_range = range(1, 11)

for k in k_range:
    kmeans = KMeans(n_clusters=k, init='k-means++', random_state=42, n_init='auto')
    kmeans.fit(X_scaled)
    wcss.append(kmeans.inertia_)

# 4. Rysowanie wykresu łokcia
plt.figure(figsize=(8, 5))
plt.plot(k_range, wcss, marker='o', linestyle='--', color='b')
plt.title('Metoda łokcia (Elbow Method)')
plt.xlabel('Liczba klastrów (k)')
plt.ylabel('Inercja (WCSS)')
plt.xticks(k_range)
plt.grid(True, linestyle=':', alpha=0.7)
plt.show()