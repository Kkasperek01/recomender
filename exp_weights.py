import pandas as pd
from recommender.metrics import evaluate
from recommender.item_cf import recommend_item_cf
from recommender.hybrid import recommend_hybrid

results = {}
results["Item-CF (wagi równe)"] = evaluate(recommend_item_cf)
results["Hybryda (wagi równe)"] = evaluate(recommend_hybrid)

table = pd.DataFrame(results).T
table.to_csv("results/wagi_rowne.csv")
print(table)