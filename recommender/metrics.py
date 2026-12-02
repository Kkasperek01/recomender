import pandas as pd
import time
from recommender.matrix import user_to_idx

test = pd.read_csv("data/processed/test.csv")
known = test[ test["user_id"].isin(user_to_idx.index) ]
relevant_by_user = known.groupby("user_id")["product_id"].apply(set)
n_products = len(pd.read_csv("data/processed/products.csv"))



def precision_at_k(recommended, relevant, k):
    hits = len( set (recommended[:k]) & set(relevant) )
    return hits / k


def recall_at_k(recommended, relevant, k):
    hits = len( set(relevant) & set(recommended[:k]) )
    return hits / len(relevant)


def hit_rate_at_k(recommended, relevant, k):
    hits = len( set(recommended[:k]) & set(relevant) )
    return int(hits > 0)



def evaluate(algorithm , k=10, data=None):
    if data is None:
        data = relevant_by_user
    
    start = time.time()
    precisions = []
    recalls = []
    hit_rates = []
    recommended_all = set()

    for user_id, relevant in data.items():
        recs = algorithm(user_id , k)
        precisions.append(precision_at_k(recs,relevant, k ))
        recalls.append(recall_at_k(recs,relevant,k))
        hit_rates.append(hit_rate_at_k (recs,relevant,k))
        recommended_all.update(recs)

    return{
        "precision": sum(precisions) / len(precisions),
        "recall":    sum(recalls) / len(recalls),                  
        "hit_rate":  sum(hit_rates) / len(hit_rates),                 
        "coverage":  len(recommended_all) / n_products,              
        "time":      time.time() - start,      
    }
