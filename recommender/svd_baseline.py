import numpy as np
from sklearn.decomposition import TruncatedSVD
from recommender.matrix import matrix, user_to_idx, idx_to_product

svd = TruncatedSVD(n_components=50, random_state=42)
user_factors = svd.fit_transform(matrix)
item_factors = svd.components_


def recommend_svd(user_id, k):
    if user_id not in user_to_idx.index:          
        return []
    u = user_to_idx[user_id]
    scores = user_factors[u] @ item_factors
    scores[matrix[u].indices] = -np.inf         
    top = np.argsort(-scores)[:k]               
    return idx_to_product[top].tolist()

