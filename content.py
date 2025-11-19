from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
import numpy as np

class ContentModel:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=5000)
        self.item_vectors = None
        self.item_index = None
        self.sim = None

    def fit(self, items: pd.DataFrame):
        self.item_index = items["StockCode"].tolist()
        corpus = items["Description"].fillna("").tolist()
        self.item_vectors = self.vectorizer.fit_transform(corpus)
        self.sim = cosine_similarity(self.item_vectors)

    def scores_for_items(self, liked_indices: np.ndarray) -> np.ndarray:
        if liked_indices.size == 0:
            return np.zeros(self.sim.shape[0])
        s = self.sim[liked_indices].sum(axis=0)
        return np.asarray(s).ravel()