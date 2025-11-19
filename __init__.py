__version__ = "0.1.0"

__all__ = [
    "RecommendationService",
    "ContentModel",
    "ItemCFModel",
    "blend_scores",
    "load_transactions",
    "build_item_table",
    "build_popularity",
    "build_interactions",
]

def __getattr__(name):
    if name == "RecommendationService":
        from .service import RecommendationService
        return RecommendationService
    if name == "ContentModel":
        from .content import ContentModel
        return ContentModel
    if name == "ItemCFModel":
        from .collab import ItemCFModel
        return ItemCFModel
    if name == "blend_scores":
        from .hybrid import blend_scores
        return blend_scores
    if name == "load_transactions":
        from .data import load_transactions
        return load_transactions
    if name == "build_item_table":
        from .data import build_item_table
        return build_item_table
    if name == "build_popularity":
        from .data import build_popularity
        return build_popularity
    if name == "build_interactions":
        from .data import build_interactions
        return build_interactions
    raise AttributeError(name)