import pandas as pd
import matplotlib.pyplot as plt

group_table = pd.read_csv("results/porownanie.csv", index_col=0)

group_table[[ "precision", "recall" ]].plot(kind="bar", rot=20)
plt.title("Porównanie algorytmów: Precision@10 i Recall@10")
plt.xlabel("algorytm")
plt.ylabel("wartość metryki")
plt.tight_layout()
plt.savefig("results/porownanie.png")
plt.close()