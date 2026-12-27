import numpy as np
from recommender.item_cf import item_cf_scores , idx_to_product
from recommender.content import content_scores , content_idx , products
from recommender.popularity import recommend_popular
from recommender.matrix import interactions

def recommend_hybrid(user_id, k, alpha=0.25, history=None):
    if history is None:
        history = interactions[interactions["user_id"] == user_id]

    cb = content_scores(user_id, history)
    if cb is None:
        return recommend_popular(user_id, k)

    if len(history) <= 2:
        alpha = 0.2

    cf_full = np.zeros(len(products))
    cf = item_cf_scores(user_id)
    if cf is not None:
        cf_full[content_idx[idx_to_product].values] = cf
    if cf_full.max() > 0:
        cf_full = cf_full / cf_full.max()
    if cb.max() > 0:
        cb = cb / cb.max()

    score = alpha * cf_full + (1 - alpha) * cb
    score[content_idx[history["product_id"]].values] = 0
    top = np.argsort(-score)[:k]
    return products["product_id"].values[top].tolist()
