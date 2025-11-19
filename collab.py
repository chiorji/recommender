from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from scipy.sparse import csr_matrix

class ItemCFModel:
    def __init__(self):
        self.item_sim = None

    def fit(self, X: csr_matrix):
        self.item_sim = cosine_similarity(X.T)

    def scores_for_user(self, user_vector: np.ndarray) -> np.ndarray:
        return user_vector @ self.item_sim