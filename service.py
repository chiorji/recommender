from pathlib import Path
import numpy as np
import pandas as pd
from data import load_transactions, build_item_table, build_popularity, build_interactions
from content import ContentModel
from collab import ItemCFModel
from hybrid import blend_scores

class RecommendationService:
    def __init__(self, dataset_path: str):
        self.dataset_path = dataset_path
        self.df = load_transactions(dataset_path)
        self.items_df = build_item_table(self.df)
        self.popularity = build_popularity(self.df)
        self.price_map = dict(zip(self.items_df["StockCode"], self.items_df["UnitPrice"]))
        self.X, self.users, self.items, self.user_to_idx, self.item_to_idx = build_interactions(self.df)
        self.content = ContentModel()
        self.content.fit(self.items_df)
        self.collab = ItemCFModel()
        self.collab.fit(self.X)

    def recommend_for_customer(self, customer_id: int, k: int = 10):
        if customer_id not in self.user_to_idx:
            top_items = self.popularity.index[:k].tolist()
            return self._format_items(top_items)
        uidx = self.user_to_idx[customer_id]
        user_vec = self.X.getrow(uidx).toarray().ravel()
        liked_item_indices = np.where(user_vec > 0)[0]
        cf_scores = self.collab.scores_for_user(user_vec)
        content_item_order = [self.item_to_idx[c] for c in self.items if c in self.content.item_index]
        if len(content_item_order) == len(self.items):
            content_scores = self.content.scores_for_items(liked_item_indices)
        else:
            content_scores = None
        scores = blend_scores(cf_scores, content_scores, alpha=0.6)
        scores[liked_item_indices] = -np.inf
        top_indices = np.argsort(-scores)[:k]
        top_stockcodes = [self.items[i] for i in top_indices]
        return self._format_items(top_stockcodes)

    def _format_items(self, stockcodes):
        desc_map = dict(zip(self.items_df["StockCode"], self.items_df["Description"]))
        items = [
            {
                "stock_code": sc,
                "description": desc_map.get(sc, ""),
                "unit_price": float(self.price_map.get(sc)) if sc in self.price_map else None,
                "score": None,
            }
            for sc in stockcodes
        ]
        return items