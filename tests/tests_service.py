import numpy as np
from pathlib import Path
from service import RecommendationService

def test_service_loads_dataset():
    p = str(Path(__file__).resolve().parents[1] / "undergrad-research-dataset.csv")
    s = RecommendationService(dataset_path=p)
    assert s.X.shape[0] > 0
    assert s.X.shape[1] > 0

def test_hybrid_recommendations_for_known_user():
    p = str(Path(__file__).resolve().parents[1] / "undergrad-research-dataset.csv")
    s = RecommendationService(dataset_path=p)
    known = s.users[0]
    recs = s.recommend_for_customer(customer_id=int(known), k=5)
    assert isinstance(recs, list)
    assert len(recs) <= 5

def test_cold_start_returns_popular():
    p = str(Path(__file__).resolve().parents[1] / "undergrad-research-dataset.csv")
    s = RecommendationService(dataset_path=p)
    recs = s.recommend_for_customer(customer_id=999999, k=5)
    assert isinstance(recs, list)
    assert len(recs) == 5