import pandas as pd
import numpy as np 
from recommender.matrix import matrix, product_to_idx ,idx_to_product,user_to_idx
from scipy.sparse.linalg import norm

col_norms = norm(matrix , axis = 0)


matrix_norm = matrix.multiply(1/col_norms).tocsc()


def similar_items(product_id, k):
    j = product_to_idx[product_id]
    v = matrix_norm[:, j]

    sims = (matrix_norm.T @ v).toarray().ravel()
    sims[j]=0

    top = np.argsort(- sims)[:k]

    return idx_to_product[top] , sims[top]


def item_cf_scores(user_id):                        
    if user_id not in user_to_idx.index:
        return None                                 
    user_idx = user_to_idx[ user_id]
    r = matrix[user_idx].T
    num = (matrix_norm.T @ (matrix_norm @ r)).toarray().ravel()
    b = ( r > 0 ).astype(float)
    den = (matrix_norm.T @ (matrix_norm @ b)).toarray().ravel()
    den[den == 0] = 1
    scores = num / den
    scores[matrix[user_idx].indices] = 0
    return scores                                

def recommend_item_cf(user_id, k):                 
    scores = item_cf_scores(user_id)                
    if scores is None:                              
        return []                                   
    top = np.argsort(- scores )[:k ]

    return idx_to_product[top].tolist()


