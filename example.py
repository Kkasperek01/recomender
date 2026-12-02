from recommender.matrix import interactions
from recommender.popularity import recommend_popular
from recommender.item_cf import recommend_item_cf
from recommender.content import recommend_content
from recommender.hybrid import recommend_hybrid
from recommender.svd_baseline import recommend_svd

user = 1515915625353230683
print("Historia:", interactions[interactions["user_id"] == user]["product_id"].tolist())

for name, algorithm in [("Popularność", recommend_popular), ("Item-CF", recommend_item_cf),("Content-based", recommend_content), ("Hybryda", recommend_hybrid), ("SVD", recommend_svd)]:
    print(name,algorithm(user, 5))