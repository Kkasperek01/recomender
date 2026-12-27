import sqlite3
import pandas as pd
from recommender import data

conn = sqlite3.connect("data/shop.db")
events = pd.read_sql("SELECT user_id, product_id, event_type, event_time FROM events", conn)
conn.close()

events.to_csv("data/processed/shop_train.csv", index=False)
print("Zdarzenia do treningu:", len(events))