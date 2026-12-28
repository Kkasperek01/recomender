# System rekomendacji produktów
System rekomenduje produkty w sklepie internetowym z elektroniką na podstawie zachowań użytkowników (wyświetlenia, dodania do koszyka, zakupy). Projekt porównuje pięć algorytmów: popularność, item-based CF, content-based, hybrydę oraz SVD jako punkt odniesienia.
 
Aplikacja składa się z czterech części: interfejsu w Streamlit, API w FastAPI, algorytmów w folderze `recommender/` i bazy SQLite.
 
## Architektura
![Schemat architektury](docs/architektura.png)
 
- Streamlit pobiera dane sklepu i rekomendacje tylko przez API. Wyjątkiem są wyniki eksperymentów, które czyta z folderu `results/`.
- API wywołuje algorytmy, filtruje rekomendacje i zapisuje zdarzenia oraz koszyk w bazie.
- Nowe zdarzenia od razu wpływają na content-based i na część content-based w hybrydzie. Popularność, item-CF i SVD uwzględniają je dopiero po uruchomieniu `retrain.py` i restarcie API.
- Eksperymenty korzystają z plików `train.csv` i `test.csv`, a nie z bazy, żeby uniknąć wycieku danych.
 
### Baza danych
![Schemat tabel](docs/tabele.png)
 
## Wymagania
Projekt wymaga Pythona w wersji 3.14.6. Najpierw utwórz środowisko wirtualne i zainstaluj biblioteki:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
 
## Dane
Dane pochodzą z serwisu Kaggle: https://www.kaggle.com/datasets/mkechinov/ecommerce-events-history-in-electronics-store
 
Pobrany plik należy zapisać jako `data/raw/events.csv`. Folderu `data/` nie ma w repozytorium, więc trzeba go utworzyć: `mkdir -p data/raw`.
 
## Uruchomienie
Polecenia uruchamiamy w folderze projektu, z aktywnym `.venv`.
 
### 1. Przygotowanie (jednorazowo)
1. `python3 prepare_data.py`: czyści dane i tworzy w `data/processed/` pliki events.csv, products.csv, train.csv i test.csv.
2. `python3 init_db.py`: tworzy bazę `data/shop.db` z tabelami products i events. Ponowne uruchomienie przywraca zdarzenia ze zbioru danych i **usuwa zdarzenia dodane w aplikacji**.
3. `python3 run_experiments.py`: uruchamia eksperymenty i zapisuje wyniki w `results/` (kilka minut). Krok można pominąć, bo wyniki są już w repozytorium.
 
Opcjonalnie: `python3 eda.py` tworzy wykresy analizy danych, a `python3 plots.py` wykres porównania algorytmów.
 
### 2. Aplikacja (dwa terminale)
W pierwszym terminalu API:
```
uvicorn api:app --reload
```
Po komunikacie `Application startup complete` w drugim terminalu (też z aktywnym `.venv`) interfejs:
```
streamlit run app.py
```
 
- Aplikacja: http://localhost:8501
- Dokumentacja API: http://127.0.0.1:8000/docs
 
### 3. Odświeżenie modeli (opcjonalnie)
`python3 retrain.py` zapisuje zdarzenia z bazy do `data/processed/shop_train.csv`. Po restarcie API popularność, item-CF i SVD uczą się z tego pliku. Żeby wrócić do `train.csv`, usuń `shop_train.csv` i uruchom API ponownie.
 
## Endpointy API
 
| Endpoint | Opis |
|---|---|
| `GET /recommendations/{user_id}` | rekomendacje dla użytkownika; parametry: `algorithm` (`hybrid`, `content`, `item_cf`, `svd`, `popular`), `k`, `category`, `min_price`, `max_price` |
| `POST /events` | zapisuje zdarzenie: `user_id`, `product_id`, `event_type` (`view`, `cart`, `purchase`) |
| `GET /history/{user_id}` | 20 ostatnich zdarzeń użytkownika |
| `GET /products` | produkty od najpopularniejszych; parametry: `category`, `limit` |
| `GET /similar/{product_id}` | podobne produkty; parametry: `algorithm` (`item_cf`, `content`), `k` |
| `GET /users` | do 50 przykładowych użytkowników |
| `GET /cart/{user_id}` | zawartość koszyka |
| `PUT /cart/{user_id}/{product_id}` | ustawia liczbę sztuk (`quantity`); 0 usuwa produkt z koszyka |
| `POST /cart/{user_id}/buy` | kupuje cały koszyk: zapisuje zdarzenia `purchase` i opróżnia koszyk |
 
Kody błędów: 404 oznacza nieznany produkt lub algorytm, a 422 nieprawidłowe dane w zapytaniu.
 
## Widoki aplikacji
- **Sklep:** lista produktów, rekomendacje hybrydy, koszyk i ostatnie zdarzenia klienta. Przyciski „Zobacz”, „Do koszyka” i „Kup” zapisują zdarzenia i odświeżają rekomendacje.
- **Polecane dla ciebie:** rekomendacje wybranego algorytmu z filtrem kategorii i ceny.
- **Podobne produkty:** porównanie item-CF i content-based dla jednego produktu.
- **Porównanie algorytmów:** rekomendacje pięciu algorytmów dla jednej osoby oraz wyniki eksperymentów.
 
## Struktura projektu
**Aplikacja**
- `app.py`: interfejs Streamlit.
- `rysunki.py`: rysunki kategorii produktów.
- `api.py`: API w FastAPI.
- `style.css`, `.streamlit/config.toml`: wygląd aplikacji.
 
**Skrypty**
- `prepare_data.py`: czyści dane i dzieli je czasowo na zbiór treningowy i testowy.
- `init_db.py`: tworzy bazę SQLite.
- `retrain.py`: zapisuje zdarzenia z bazy do pliku treningowego dla API.
- `run_experiments.py`: porównanie główne, wpływ α i grupy aktywności.
- `eda.py`: eksploracyjna analiza danych i rzadkość macierzy.
- `plots.py`: wykres porównania algorytmów (Precision@10 i Recall@10).
- `example.py`: rekomendacje pięciu algorytmów dla jednego użytkownika.
- `exp_weights.py`: eksperyment z równymi wagami (patrz „Uwagi”).
 
**Folder `recommender/`**
- `data.py`: wczytywanie, czyszczenie, wagi zdarzeń (view = 1, cart = 3, purchase = 5), interakcje i podział train/test.
- `matrix.py`: rzadka macierz użytkownik–produkt (scipy CSR).
- `popularity.py`: popularność (suma wag zdarzeń produktu), używana też przy zimnym starcie.
- `item_cf.py`: item-based CF oparty na podobieństwie cosinusowym produktów.
- `content.py`: content-based oparty na kategorii, marce i przedziale cenowym.
- `hybrid.py`: hybryda item-CF i content-based z wagą α (domyślnie 0,25); dla nowych użytkowników zwraca popularność.
- `svd_baseline.py`: TruncatedSVD ze scikit-learn jako punkt odniesienia.
- `history.py`: historia użytkownika z bazy, używana w rekomendacjach na bieżąco.
- `rules.py`: filtr reguł biznesowych: kupione produkty, kategoria i cena.
- `metrics.py`: Precision@K, Recall@K, HitRate@K, Coverage i funkcja `evaluate()`.
 
**Pozostałe foldery**
- `results/`: wyniki eksperymentów (CSV) i wykresy (PNG).
- `docs/`: schemat architektury i schemat tabel.
 
## Uwagi
- `exp_weights.py` wymaga tymczasowej zmiany `EVENT_WEIGHTS` w `recommender/data.py` na równe wagi. Nie uruchamiać przy standardowych wagach, bo nadpisze plik `results/wagi_rowne.csv`.
 