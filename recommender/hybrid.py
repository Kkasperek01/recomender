import numpy as np
from recommender.item_cf import item_cf_scores , idx_to_product
from recommender.content import content_scores , content_idx , products
from recommender.popularity import recommend_popular
from recommender.matrix import interactions

def recommend_hybrid(user_id, k, alpha = 0.25):
    cb = content_scores(user_id)
    if cb is None :
         return recommend_popular(user_id, k)
    n_hist = (interactions["user_id"] == user_id).sum()

    if n_hist <= 2:
         alpha = 0.2

    cf = item_cf_scores(user_id)
    cf_full = np.zeros(len(products))
    cf_full[content_idx[idx_to_product].values] = cf
    if cf_full.max() > 0:
        cf_full = cf_full / cf_full.max()
    if cb.max() > 0:
        cb = cb / cb.max()
    score = alpha * cf_full + (1 - alpha) * cb   
    top = np.argsort(- score)[:k]
    return products["product_id"].values[top].tolist()

