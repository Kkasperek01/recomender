
# System rekomendacji produktów
System rekomenduje produkty w sklepie internetowym z elektroniką na podstawie zachowań użytkowników (wyświetlenia, dodania do koszyka, zakupy). Projekt porównuje pięć algorytmów: popularność, item-based CF, content-based, hybrydę oraz SVD jako punkt odniesienia, a wyniki prezentuje w aplikacji Streamlit.

## Wymagania
Projekt wymaga Pythona w wersji 3.14.6. Najpierw utwórz środowisko wirtualne i zainstaluj biblioteki:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Dane
Dane pochodzą z serwisu Kaggle: https://www.kaggle.com/datasets/mkechinov/ecommerce-events-history-in-electronics-store
Pobrany plik należy zapisać jako `data/raw/events.csv`.

## Uruchomienie
Polecenia uruchamiamy w tej kolejności (w folderze projektu, z aktywnym .venv):

1. `python3 prepare_data.py` – czyści dane i tworzy pliki train.csv, test.csv oraz products.csv (ok. 1 min).

2. `python3 eda.py` - generuje 3 wykresy EDA i oblicza rzadkość danych (kilkanaście sekund).

3. `python3 run_experiments.py` - uruchamia wszystkie eksperymenty i zapisuje wyniki w folderze results/ (kilka minut).

4. `streamlit run app.py` - uruchamia aplikację Streamlit (kilkanaście sekund).


## Struktura projektu
- `prepare_data.py` – czyści i przygotowuje dane, dzieli je czasowo na zbiór treningowy (train.csv) i testowy (test.csv) oraz zapisuje informacje o produktach (products.csv).
- `eda.py` – przeprowadza eksploracyjną analizę danych (EDA), generuje wykresy i oblicza rzadkość danych.
- `run_experiments.py` – uruchamia eksperymenty porównujące algorytmy rekomendacji (porównanie główne, wpływ α, grupy aktywności) i zapisuje wyniki.
- `app.py` – aplikacja Streamlit z trzema widokami: „Polecane dla Ciebie”, „Podobne produkty” i „Porównanie algorytmów”.
- `plots.py` – tworzy wykres porównania algorytmów (Precision@10 i Recall@10).
- `example.py` – przykład jakościowy: rekomendacje pięciu algorytmów dla jednego użytkownika.
- `recommender/data.py` – wczytywanie, czyszczenie, wagi zdarzeń (view = 1, cart = 3, purchase = 5), interakcje i podział train/test.
- `recommender/matrix.py` – tworzy rzadką macierz użytkownik–produkt (scipy CSR) i mapowanie identyfikatorów.
- `recommender/popularity.py` – algorytm popularności (suma wag zdarzeń produktu); rozwiązanie problemu zimnego startu.
- `recommender/item_cf.py` – filtrowanie kolaboracyjne oparte na podobieństwie cosinusowym produktów (item-based CF).
- `recommender/content.py` – rekomendacje oparte na cechach produktów: kategoria, marka i przedział cenowy (content-based).
- `recommender/hybrid.py` – hybryda łącząca item-CF i content-based z wagą α (domyślnie 0,25); dla nowych użytkowników zwraca popularność.
- `recommender/svd_baseline.py` – faktoryzacja macierzy TruncatedSVD z biblioteki scikit-learn, użyta jako punkt odniesienia.
- `recommender/metrics.py` – metryki Precision@K, Recall@K, HitRate@K i Coverage oraz funkcja `evaluate()` oceniająca każdy algorytm w ten sam sposób.
- `results/` – wyniki eksperymentów (pliki CSV) i wykresy (PNG).

## Uwagi
- `exp_weights.py` – eksperyment porównujący wagi 1/3/5 z wagami równymi. Wymaga tymczasowej zmiany `EVENT_WEIGHTS` w `recommender/data.py` na równe wagi; nie uruchamiać przy standardowych wagach, bo nadpisze plik `results/wagi_rowne.csv`.

