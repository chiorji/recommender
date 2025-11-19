import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, jsonify
from pathlib import Path
from service import RecommendationService

app = Flask(__name__)
app.config['TEMPLATES_AUTO_RELOAD'] = True
rec_service = RecommendationService(dataset_path=str(Path(__file__).resolve().parent / 'undergrad-research-dataset.csv'))

@app.route("/")
def index():
    items = get_items().head(12)
    items_list = [{"stock_code": r["StockCode"], "description": r["Description"], "unit_price": float(r["UnitPrice"]) if pd.notnull(r["UnitPrice"]) else None} for _, r in items.iterrows()]
    return render_template("index.html", items=items_list)

@app.route("/recommended")
def recommended():
    customer_id = request.args.get("customer_id", type=int)
    k = request.args.get("k", default=4, type=int)
    items = []
    if customer_id is not None:
        try:
            items = rec_service.recommend_for_customer(customer_id=customer_id, k=k) or []
        except Exception:
            items = []
    return render_template("recommended.html", items=items, customer_id=customer_id, k=k)

ITEMS_CACHE = None

def get_items():
    global ITEMS_CACHE
    if ITEMS_CACHE is None:
        p = Path(__file__).resolve().parent / "undergrad-research-dataset.csv"
        import pandas as pd
        df = pd.read_csv(p, encoding='windows-1252')
        df = df.dropna(subset=["Description","StockCode"]).copy()
        ITEMS_CACHE = (
            df.groupby("StockCode")
              .agg(Description=("Description","first"), UnitPrice=("UnitPrice","median"))
              .reset_index()
        )
    return ITEMS_CACHE

@app.route("/api/search")
def api_search():
    q = request.args.get("q", type=str)
    page = request.args.get("page", default=1, type=int)
    page_size = request.args.get("page_size", default=12, type=int)
    if not q:
        return jsonify({"error": "q is required"}), 400
    items = get_items()
    mask = items["Description"].str.contains(q, case=False, na=False)
    filtered = items[mask]
    total = len(filtered)
    start = max(0, (page - 1) * page_size)
    end = min(total, start + page_size)
    paged = filtered.iloc[start:end]
    return jsonify({
        "items": [{"stock_code": r["StockCode"], "description": r["Description"], "unit_price": float(r["UnitPrice"]) if pd.notnull(r["UnitPrice"]) else None} for _, r in paged.iterrows()],
        "page": page,
        "page_size": page_size,
        "total": int(total),
        "has_prev": start > 0,
        "has_next": end < total
    }), 200

@app.route("/api/products")
def api_products():
    page = request.args.get("page", default=1, type=int)
    page_size = request.args.get("page_size", default=12, type=int)
    items = get_items()
    total = len(items)
    start = max(0, (page - 1) * page_size)
    end = min(total, start + page_size)
    paged = items.iloc[start:end]
    return jsonify({
        "items": [{"stock_code": r["StockCode"], "description": r["Description"], "unit_price": float(r["UnitPrice"]) if pd.notnull(r["UnitPrice"]) else None} for _, r in paged.iterrows()],
        "page": page,
        "page_size": page_size,
        "total": int(total),
        "has_prev": start > 0,
        "has_next": end < total
    }), 200

@app.route("/products")
def products():
    q = request.args.get("q", type=str)
    df = get_items()
    if q:
        mask = (df["Description"].str.contains(q, case=False, na=False)) | (df["StockCode"].astype(str) == q)
        df = df[mask]
    items = df.head(12)
    items_list = [{"stock_code": r["StockCode"], "description": r["Description"], "unit_price": float(r["UnitPrice"]) if pd.notnull(r["UnitPrice"]) else None} for _, r in items.iterrows()]
    return render_template("products.html", items=items_list)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)