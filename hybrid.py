import numpy as np

def blend_scores(cf_scores: np.ndarray, content_scores: np.ndarray, alpha: float = 0.6) -> np.ndarray:
    if cf_scores is None and content_scores is None:
        return None
    if cf_scores is None:
        return content_scores
    if content_scores is None:
        return cf_scores
    return alpha * cf_scores + (1 - alpha) * content_scores