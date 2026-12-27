import sqlite3


def bought_products(user_id):
    conn = sqlite3.connect("data/shop.db")
    rows = conn.execute(
        "SELECT product_id FROM events WHERE user_id = ? AND event_type = 'purchase'",
        (user_id,),
    ).fetchall()
    conn.close()
    return {row[0] for row in rows}


def apply_rules(candidates, products, user_id, category=None, min_price=None, max_price=None):
    bought = bought_products(user_id)
    result = []
    for product_id in candidates:
        if product_id in bought:
            continue
        product = products.loc[product_id]
        if category is not None and not product["category_code"].startswith(category):
            continue
        if min_price is not None and product["price"] < min_price:
            continue
        if max_price is not None and product["price"] > max_price:
            continue
        result.append(product_id)
    return result