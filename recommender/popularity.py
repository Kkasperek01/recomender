import pandas as pd
from recommender import data 


def build_popularity(interactions):
    popularity = interactions.groupby("product_id")["score"].sum().sort_values(ascending=False)
    return popularity

train = pd.read_csv("data/processed/train.csv")
df_weighted = data.add_weights(train)
interactions = data.build_interactions(df_weighted)
popularity = build_popularity(interactions)


def recommend_popular(user_id, k):    
    bought = train[(train["user_id"] == user_id) & (train["event_type"] == "purchase")]
    candidates = popularity.drop(bought["product_id"])
    top=candidates.head(k)
    return top.index.tolist() 