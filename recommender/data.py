import pandas as pd 
from recommender import data

TRAIN_PATH = "data/processed/train.csv"

def load_raw():
    df= pd.read_csv("data/raw/events.csv")
    return df

def clean_events(df):
    df_clean = df.drop_duplicates()
    df_clean["event_time"] = pd.to_datetime(df_clean["event_time"])
    return df_clean 

def build_products(df_clean):
    products = df_clean[[ "product_id", "category_id", "category_code", "brand", "price" ]].drop_duplicates()
    products = products.fillna("unknown")
    return products

EVENT_WEIGHTS = {"view": 1, "cart": 3, "purchase": 5 }
#EVENT_WEIGHTS = {"view": 1, "cart": 1, "purchase": 1 }

def add_weights(df):
    df["weight"] = df["event_type"].map(EVENT_WEIGHTS)
    return df

def build_interactions(df):
    interactions = df.groupby(["user_id","product_id" ])["weight"].sum().reset_index(name="score")
    return interactions

def sort_events_by_time(df_clean):
    df_clean["event_time"] = pd.to_datetime(df_clean["event_time"])
    df_clean = df_clean.sort_values(by="event_time")
    return df_clean

def split_train_test(df_sorted):
    split_index = int(len(df_sorted) * 0.80)
    split_date = df_sorted["event_time"].iloc[split_index]
    train = df_sorted[df_sorted["event_time"] < split_date]
    test = df_sorted[df_sorted["event_time"] >= split_date]
    return split_date,train,test 
