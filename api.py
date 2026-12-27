import os
from recommender import data

if os.path.exists("data/processed/shop_train.csv"):
    data.TRAIN_PATH = "data/processed/shop_train.csv"
    
import sqlite3
import pandas as pd
from fastapi import FastAPI, HTTPException
from recommender.popularity import recommend_popular
from recommender.item_cf import recommend_item_cf , similar_items
from recommender.content import recommend_content , similar_items_content
from recommender.hybrid import recommend_hybrid
from recommender.svd_baseline import recommend_svd
from pydantic import BaseModel
from typing import Literal
from datetime import datetime, timezone
from recommender.rules import apply_rules
from recommender.history import user_history


app = FastAPI()

class Event(BaseModel):
    user_id: int
    product_id: int
    event_type: Literal["view", "cart", "purchase"]

algorithms = {
    "popular": recommend_popular,
    "item_cf": recommend_item_cf,
    "content": recommend_content,
    "hybrid": recommend_hybrid,
    "svd": recommend_svd,
}

conn = sqlite3.connect("data/shop.db")
products = pd.read_sql("SELECT product_id, category_code, brand, price FROM products", conn)
conn.close()
products = products.fillna("").set_index("product_id")

@app.get("/recommendations/{user_id}")
def recommendations(user_id: int, algorithm: str = "hybrid", k: int = 10,
                    category: str | None = None,
                    min_price: float | None = None,
                    max_price: float | None = None):
    if algorithm not in algorithms:
        raise HTTPException(status_code=404, detail="Nieznany algorytm")
    if algorithm in ["content", "hybrid"]:
        history = user_history(user_id)
        candidates = algorithms[algorithm](user_id, k * 20, history=history)
    else:
        candidates = algorithms[algorithm](user_id, k * 20)
    filtered = apply_rules(candidates, products, user_id, category, min_price, max_price)
    recs = filtered[:k]
    rec_table = products.loc[recs].reset_index()
    return {"user_id": user_id, "algorithm": algorithm, "recommendations": rec_table.to_dict(orient="records")}

@app.post("/events")
def add_event(event: Event):
    if event.product_id not in products.index:
        raise HTTPException(status_code=404, detail="Nieznany produkt")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S+00:00")
    conn = sqlite3.connect("data/shop.db")
    cur = conn.execute(
        "INSERT INTO events (user_id, product_id, event_type, event_time) VALUES (?, ?, ?, ?)",
        (event.user_id, event.product_id, event.event_type, now),
    )
    conn.commit()
    conn.close()
    return {"id": cur.lastrowid, "event_time": now}



@app.get("/history/{user_id}")
def get_history(user_id: int):
    conn = sqlite3.connect("data/shop.db")
    events = pd.read_sql(
        """SELECT events.product_id, category_code, brand, price, event_type
           FROM events JOIN products ON events.product_id = products.product_id
           WHERE user_id = ? ORDER BY events.id DESC LIMIT 20""",
        conn,
        params=(user_id,),
    )
    conn.close()
    return {"user_id": user_id, "history": events.fillna("").to_dict(orient="records")}



@app.get("/products")
def get_products(category: str | None = None, limit: int = 50):
    popular = recommend_popular(0, len(products))
    shop = products.loc[popular]
    if category is not None:
        shop = shop[shop["category_code"].str.startswith(category)]
    return {"products": shop.head(limit).reset_index().to_dict(orient="records")}


similar_algorithms = {"item_cf": similar_items, "content": similar_items_content}


@app.get("/similar/{product_id}")
def similar(product_id: int, algorithm: str = "item_cf", k: int = 10):
    if algorithm not in similar_algorithms:
        raise HTTPException(status_code=404, detail="Nieznany algorytm")
    if product_id not in products.index:
        raise HTTPException(status_code=404, detail="Nieznany produkt")
    try:
        ids, sims = similar_algorithms[algorithm](product_id, k)
    except KeyError:
        ids = []
    return {"similar": products.loc[list(ids)].reset_index().to_dict(orient="records")}


conn = sqlite3.connect("data/shop.db")
rows = conn.execute(
    "SELECT user_id FROM events GROUP BY user_id HAVING COUNT(*) BETWEEN 5 AND 50 ORDER BY user_id DESC LIMIT 50"
).fetchall()
conn.close()
sample_users = [row[0] for row in rows]


@app.get("/users")
def users():
    return {"users": sample_users}

conn = sqlite3.connect("data/shop.db")
conn.execute(
    "CREATE TABLE IF NOT EXISTS cart (user_id INTEGER, product_id INTEGER, quantity INTEGER, PRIMARY KEY (user_id, product_id))"
)
conn.commit()
conn.close()


@app.get("/cart/{user_id}")
def get_cart(user_id: int):
    conn = sqlite3.connect("data/shop.db")
    cart = pd.read_sql(
        """SELECT cart.product_id, category_code, brand, price, quantity
           FROM cart JOIN products ON cart.product_id = products.product_id
           WHERE user_id = ? ORDER BY cart.rowid""",
        conn,
        params=(user_id,),
    )
    conn.close()
    return {"user_id": user_id, "cart": cart.fillna("").to_dict(orient="records")}


@app.put("/cart/{user_id}/{product_id}")
def set_cart_quantity(user_id: int, product_id: int, quantity: int):
    if product_id not in products.index:
        raise HTTPException(status_code=404, detail="Nieznany produkt")
    conn = sqlite3.connect("data/shop.db")
    if quantity <= 0:
        conn.execute("DELETE FROM cart WHERE user_id = ? AND product_id = ?", (user_id, product_id))
    else:
        conn.execute(
            """INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, ?)
               ON CONFLICT (user_id, product_id) DO UPDATE SET quantity = excluded.quantity""",
            (user_id, product_id, quantity),
        )
    conn.commit()
    conn.close()
    return {"product_id": product_id, "quantity": max(quantity, 0)}


@app.post("/cart/{user_id}/buy")
def buy_cart(user_id: int):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S+00:00")
    conn = sqlite3.connect("data/shop.db")
    rows = conn.execute("SELECT product_id FROM cart WHERE user_id = ?", (user_id,)).fetchall()
    for row in rows:
        conn.execute(
            "INSERT INTO events (user_id, product_id, event_type, event_time) VALUES (?, ?, 'purchase', ?)",
            (user_id, row[0], now),
        )
    conn.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()
    return {"bought": len(rows)}