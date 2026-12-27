import pandas as pd                                  
import sqlite3
conn = sqlite3.connect("data/shop.db")
products = pd.read_csv("data/processed/products.csv")
products.to_sql("products", conn, if_exists="replace", index=False)
events = pd.read_csv("data/processed/events.csv")
events = events[[ "user_id", "product_id", "event_type", "event_time" ]]
conn.execute("DROP TABLE IF EXISTS events ")
conn.execute("CREATE TABLE events (id INTEGER PRIMARY KEY, user_id INTEGER, product_id INTEGER, event_type TEXT, event_time TEXT)")
events.to_sql("events", conn, if_exists="append", index=False)
conn.close()