import streamlit as st
import pandas as pd
from recommender.popularity import recommend_popular, popularity
from recommender.item_cf import recommend_item_cf        
from recommender.content import recommend_content         
from recommender.hybrid import recommend_hybrid     
from recommender.svd_baseline import recommend_svd
from recommender.metrics import relevant_by_user
from recommender.item_cf import similar_items
from recommender.content import similar_items_content 

algorithms = {
    "Popularność": recommend_popular,
    "Item-CF": recommend_item_cf ,
    "Content-based": recommend_content,
    "Hybryda": recommend_hybrid ,
    "SVD (scikit-learn)": recommend_svd
}

@st.cache_resource
def load_products():
    return pd.read_csv("data/processed/products.csv")

@st.cache_resource
def load_train():
    return pd.read_csv("data/processed/train.csv")

@st.cache_resource
def load_results():
    comparison = pd.read_csv("results/porownanie.csv", index_col=0)
    alpha = pd.read_csv("results/alpha.csv", index_col=0 )
    groups = pd.read_csv("results/grupy.csv", index_col=0 )
    return comparison, alpha, groups

st.title("System rekomendacji produktów")
products = load_products()
train = load_train()
comparison, alpha, groups = load_results()
sample_users= list(relevant_by_user.index[:50]) 
sample_products = list(popularity.index[:50])

view = st.sidebar.radio("Widok" ,["Polecane dla ciebie", "Podobne produkty", "Porównanie algorytmów"])

if view  == "Polecane dla ciebie":
    st.header("Rekomendacje dla wybranego użytkownika")
    user_choice = st.selectbox("Użytkownik",["Nowy użytkownik"] + sample_users)
    algo_name = st.selectbox("Algorytm", list(algorithms.keys()))
    k = st.slider("Liczba rekomendacji" ,1 , 20 , 10 )
    if user_choice == "Nowy użytkownik":
        recs = recommend_popular(0, k)
        st.info("Nowy użytkownik nie ma historii, dlatego system poleca najpopularniejsze produkty (zimny start), niezależnie od wybranego algorytmu.")
    else :
        recs = algorithms[algo_name](user_choice,k)
    col1, col2 = st.columns(2) 

    with col1:      
         st.subheader("Historia")
         history = train[train["user_id"] == user_choice]
         st.dataframe(history[["product_id", "category_code" , "brand" , "price", "event_type"]])

    with col2: 
        st.subheader("Rekomendacje")
        rec_table = products.set_index("product_id").loc[recs]
        st.dataframe(rec_table[["category_code", "brand" , "price"]])

elif view == "Podobne produkty":
    st.header("Podobne produkty")
    product_choice = st.selectbox("Produkt",sample_products)
    k = st.slider("Liczba rekomendacji", 1, 20, 10)

    cf_ids, cf_sims = similar_items(product_choice , k)
    cb_ids, cb_sims = similar_items_content(product_choice , k)
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Item-CF: inni klienci oglądali też")
        rec_table = products.set_index("product_id").loc[cf_ids]
        st.dataframe(rec_table[["category_code", "brand" , "price"]])        

    with col2:
        st.subheader("Content-based: podobne cechy")
        rec_table = products.set_index("product_id").loc[cb_ids]
        st.dataframe(rec_table[["category_code", "brand" , "price"]])        

else:
    st.header("Porównanie algorytmów")
    st.subheader("Porównanie 5 algorytmów (K = 10)")
    st.dataframe(comparison[["precision", "recall", "hit_rate" , "coverage" , "time"]])
    st.bar_chart(comparison[["precision" ,"recall"]], stack=False)
    st.subheader("Wpływ α na hybrydę")
    st.line_chart (alpha[["precision", "hit_rate"]])
    st.subheader("HitRate@10 w grupach aktywności")
    st.bar_chart(groups.loc[["1-2", "3-9", "10+"]], stack = False)
    st.subheader("Wnioski")
    st.markdown("Popularność osiągnęła najwyższą trafność rekomendacji, natomiast hybryda stanowi dobry kompromis pomiędzy trafnością a różnorodnością.")
    st.markdown("SVD wyraźnie poprawia wyniki wraz ze wzrostem liczby interakcji użytkownika, podczas gdy Item-CF traci skuteczność.")
    st.markdown("Najlepszą wartością parametru α dla hybrydy okazało się 0,25.")