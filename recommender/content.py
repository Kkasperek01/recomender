import pandas as pd
import numpy as np
from scipy.sparse import csr_matrix
from recommender.matrix import interactions

products = pd.read_csv("data/processed/products.csv")
products["price_bin"] = pd.qcut(products["price"], 5 , labels=False)


features = pd.get_dummies(products[["category_id" , "price_bin", "brand"]].astype(str), sparse=True)


feature_matrix = features.sparse.to_coo().tocsr().astype(float)


content_idx = pd.Series(range(len(products)), index=products["product_id"])

def content_scores(user_id, history=None):
    if history is None:
        history = interactions[interactions["user_id"] == user_id]
    if len(history) == 0:
        return None

    positions = content_idx[history["product_id"]].values
    weights = history["score"].values
    profile = (weights @ feature_matrix[positions]) / weights.sum()
    sims = (feature_matrix @ profile) / (np.sqrt(3) * np.linalg.norm(profile))
    sims[positions] = 0
    return sims


def recommend_content(user_id, k, history=None):
    sims = content_scores(user_id, history)
    if sims is None:
        return []
    top = np.argsort(-sims)[:k]
    return products["product_id"].values[top].tolist()


def similar_items_content(product_id, k):
   i = content_idx[product_id]
   sims = (feature_matrix @ feature_matrix[i].T).toarray().ravel() / 3
   sims[i] = 0
   top = np.argsort(- sims)[:k]
   return products["product_id"].values[top], sims[top]

