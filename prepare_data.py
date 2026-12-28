import os
os.makedirs("data/processed", exist_ok=True)
import pandas as pd                                  
from recommender import data   

# 1. Wczytaj surowe dane
df = data.load_raw()

# 2. Wyczyść zdarzenia
df_clean = data.clean_events(df)
df_sorted = data.sort_events_by_time(df_clean)

# 3. Zbuduj tabelę produktów
products = data.build_products(df_clean)
split_date, train, test = data.split_train_test(df_sorted)

# 4. Zapisz obie tabele
df_clean.to_csv("data/processed/events.csv", index=False)
products.to_csv("data/processed/products.csv", index=False)
train.to_csv("data/processed/train.csv", index=False)
test.to_csv("data/processed/test.csv", index=False)

# 5. Sprawdź liczby
print(len(df_clean))
print(len(products))
print(split_date)
print(len(train))
print(len(test))
print(train["user_id"].nunique())
print(test["user_id"].nunique())
common = set(train["user_id"]) & set(test["user_id"])
print(len(common))
print(test["user_id"].nunique() - len(common))