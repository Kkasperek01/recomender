import pandas as pd 
import matplotlib.pyplot as plt
from recommender import data

# 1. Wczytaj surowe dane
df = data.load_raw()

# 2. Wyczyść zdarzenia
df_clean = data.clean_events(df)

# 1 wykres
event_counts = df_clean["event_type"].value_counts()
print(event_counts)
event_counts.plot(kind="bar", rot=0)
plt.title("Liczba zdarzeń według typu")
plt.ylabel("Liczba zdarzeń")
plt.tight_layout()
plt.savefig("results/event_count.png") 
plt.close()

# 2 wykres
events_by_product = df_clean["product_id"].value_counts()
print(events_by_product)
events_by_product.plot(kind="line", use_index=False)
plt.title ("Popularność produktów")
plt.xlabel("Pozycja produktu w rankingu")
plt.ylabel("Liczba zdarzeń")
plt.tight_layout()
plt.savefig("results/events_by_product.png") 
plt.close()



# 3 wykres 
df_weighted = data.add_weights(df_clean)
interactions = data.build_interactions(df_weighted)
print(len(interactions))
interactions_per_user = interactions["user_id"].value_counts()
print(interactions_per_user)
interactions_per_user.plot(kind="hist", bins=50 , logy=True)
plt.title ("Interakcje użytkowników")
plt.xlabel("Liczba interakcji (produktów)")
plt.ylabel("Liczba użytkowników (skala log.)")
plt.tight_layout()
plt.savefig("results/interactions_per_user.png") 
plt.close()

# rzadkość macierzy
n_pairs = len(interactions)
n_users = interactions["user_id"].nunique()
n_products = interactions["product_id"].nunique()
sparsity = 1 - n_pairs / (n_users * n_products)
print(sparsity)