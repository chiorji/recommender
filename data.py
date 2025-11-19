import pandas as pd
import numpy as np

def load_transactions(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path, encoding='windows-1252')
    df = df.dropna(subset=["CustomerID"])
    df["CustomerID"] = df["CustomerID"].astype(int)
    df = df[df["Quantity"] > 0]
    df = df[df["UnitPrice"] > 0]
    df["StockCode"] = df["StockCode"].astype(str)
    df["Description"] = df["Description"].astype(str)
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df = df.dropna(subset=["InvoiceDate"])
    return df

def build_item_table(df: pd.DataFrame) -> pd.DataFrame:
    agg = (
        df.groupby("StockCode")
          .agg(Description=("Description", "first"), UnitPrice=("UnitPrice", "median"))
          .reset_index()
    )
    return agg

def build_popularity(df: pd.DataFrame) -> pd.Series:
    pop = df.groupby("StockCode")["Quantity"].sum().sort_values(ascending=False)
    return pop

def build_interactions(df: pd.DataFrame):
    users = np.sort(df["CustomerID"].unique())
    items = np.sort(df["StockCode"].unique())
    user_to_idx = {u: i for i, u in enumerate(users)}
    item_to_idx = {it: i for i, it in enumerate(items)}
    rows = df["CustomerID"].map(user_to_idx)
    cols = df["StockCode"].map(item_to_idx)
    vals = df["Quantity"].astype(float)
    from scipy.sparse import coo_matrix
    X = coo_matrix((vals, (rows, cols)), shape=(len(users), len(items))).tocsr()
    return X, users, items, user_to_idx, item_to_idx