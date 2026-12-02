import pandas as pd
from recommender import data 
from scipy.sparse import csr_matrix

train = pd.read_csv("data/processed/train.csv")
df_weighted = data.add_weights(train)
interactions = data.build_interactions(df_weighted)

idx_to_product = interactions["product_id"].unique()

product_to_idx = pd.Series(range(len(idx_to_product)) , index = idx_to_product)

idx_to_user = interactions["user_id"].unique()
user_to_idx = pd.Series(range(len(idx_to_user)) , index = idx_to_user)

rows = interactions["user_id"].map(user_to_idx)

cols = interactions["product_id"].map(product_to_idx)

matrix = csr_matrix((interactions["score"], (rows, cols)), shape = (len(idx_to_user), len(idx_to_product)))

