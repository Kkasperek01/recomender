import pandas as pd
from recommender.metrics import evaluate
from recommender.popularity import recommend_popular
from recommender.item_cf import recommend_item_cf        
from recommender.content import recommend_content         
from recommender.hybrid import recommend_hybrid     
from recommender.svd_baseline import recommend_svd
import matplotlib.pyplot as plt
from recommender.matrix import interactions
from recommender.metrics import relevant_by_user

algorithms = {
    "Popularność": recommend_popular,
    "Item-CF": recommend_item_cf ,
    "Content-based": recommend_content,
    "Hybryda": recommend_hybrid ,
    "SVD (scikit-learn)": recommend_svd
}

results = {}
for name, algorithm in algorithms.items():
    print("Liczę:", name)
    results[name] = evaluate(algorithm)

table = pd.DataFrame(results).T
table.to_csv("results/porownanie.csv")
print(table)

alphas = [0, 0.25, 0.5, 0.75, 1]
alpha_results = {}
for a in alphas:
    print("alfa:", a)
    alpha_results[a] = evaluate( lambda user_id, k: recommend_hybrid(user_id, k, alpha = a) )

alpha_table = pd.DataFrame(alpha_results).T
alpha_table.to_csv("results/alpha.csv")
print(alpha_table)\

alpha_table[["precision", "hit_rate"]].plot(marker="o")
plt.title("Wpływ α na trafność hybrydy")
plt.xlabel("α (waga CF)")
plt.ylabel("wartość metryki")
plt.tight_layout()
plt.savefig("results/alpha.png")
plt.close()

history = interactions.groupby("user_id").size()
known_history = history[relevant_by_user.index]
groups = pd.cut(known_history, bins=[0, 2, 9, 1000000], labels=["1-2", "3-9", "10+"])
print(groups.value_counts())

group_results = {}
for group_name in ["1-2", "3-9", "10+"]:
    users = groups[groups == group_name].index
    group_data = relevant_by_user[users]
    group_results[group_name] = {}
    for name, algorithm in algorithms.items():
        print(group_name, name)
        group_results[group_name][name] = evaluate(algorithm, data=group_data)["hit_rate"]

group_table = pd.DataFrame(group_results).T
group_table.to_csv("results/grupy.csv")
print(group_table)

group_table.plot(kind="bar", rot=0)
plt.title("HitRate@10 według długości historii")
plt.xlabel("liczba interakcji w train")
plt.ylabel("HitRate@10")
plt.tight_layout()
plt.savefig("results/grupy.png")
plt.close()