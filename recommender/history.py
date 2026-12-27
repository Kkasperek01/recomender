import sqlite3
import pandas as pd
from recommender import data


def user_history(user_id):
    conn = sqlite3.connect("data/shop.db")
    events = pd.read_sql(
        "SELECT user_id, product_id, event_type FROM events WHERE user_id = ?",
        conn,
        params=(user_id,),
    )
    conn.close()
    events = data.add_weights(events)
    return data.build_interactions(events)