import os
import json
from flask import Flask, render_template
import pandas as pd
import plotly.express as px
import numpy as np
import joblib
from flask import request

app = Flask(__name__)

@app.route("/")
def dashboard():

    # Locate project root
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    # Path to payload
    payload_path = os.path.join(project_root, "artifacts", "dashboard", "dashboard_payload.json")

    # Load payload
    with open(payload_path, "r") as f:
        payload = json.load(f)

    return render_template("dashboard.html", payload=payload)

@app.route("/analytics")
def analytics():
    corporate_colors = [
    "#1f3c88",  # deep blue
    "#2980b9",  # blue
    "#4a69bd",  # soft blue
    "#6a89cc",  # lighter
    "#82ccdd"   # accent
]
    # Locate project root
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    data_path = os.path.join(project_root, "data", "BigBasket_Products_clean.csv")
    # Load data
    df = pd.read_csv(data_path)

    # Basic cleaning / typing
    for col in ["sale_price", "market_price", "rating"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Discount %
    df["discount_pct"] = ((df["market_price"] - df["sale_price"]) / df["market_price"]) * 100
    df.loc[df["market_price"].isna() | (df["market_price"] <= 0), "discount_pct"] = 0.0
    df["discount_pct"] = df["discount_pct"].clip(lower=0)

    # =========================
    # Chart 1: Top 10 Categories by SKU Count (bar)
    # =========================
    cat_counts = df["category"].value_counts().head(10).reset_index()
    cat_counts.columns = ["category", "sku_count"]

    fig1 = px.bar(
        cat_counts,
        x="category",
        y="sku_count",
        title="Top 10 Categories by SKU Count",
        text="sku_count",
        color_discrete_sequence=corporate_colors
    )
    fig1.update_layout(
    template="plotly_white",  # base clean template
    paper_bgcolor="rgba(0,0,0,0)",  # transparent outer background
    plot_bgcolor="rgba(0,0,0,0)",   # transparent chart area
    font=dict(
        family="Segoe UI",
        size=13,
        color="#2c3e50"
    ),
    title=dict(
        font=dict(size=18, family="Segoe UI", color="#1f3c88"),
        x=0.02
    ),
    margin=dict(l=40, r=20, t=60, b=40),
    coloraxis_colorbar=dict(
        thickness=12
    )
)

    # =========================
    # Chart 2: Discount % Distribution (histogram)
    # =========================
    fig2 = px.histogram(
        df,
        x="discount_pct",
        nbins=40,
        title="Discount % Distribution",
        color_discrete_sequence=["#2980b9"]
    )
    fig2.update_layout(
    template="plotly_white",  # base clean template
    paper_bgcolor="rgba(0,0,0,0)",  # transparent outer background
    plot_bgcolor="rgba(0,0,0,0)",   # transparent chart area
    font=dict(
        family="Segoe UI",
        size=13,
        color="#2c3e50"
    ),
    title=dict(
        font=dict(size=18, family="Segoe UI", color="#1f3c88"),
        x=0.02
    ),
    margin=dict(l=40, r=20, t=60, b=40),
    coloraxis_colorbar=dict(
        thickness=12
    )
)

    # =========================
    # Chart 3: Top 10 Categories by Avg Discount % (bar)
    # =========================
    cat_avg_disc = (
        df.groupby("category", as_index=False)
          .agg(avg_discount_pct=("discount_pct", "mean"), sku_count=("category", "size"))
          .sort_values("avg_discount_pct", ascending=False)
          .head(10)
    )

    fig3 = px.bar(
        cat_avg_disc,
        x="category",
        y="avg_discount_pct",
        title="Top 10 Categories by Avg Discount %",
        text=cat_avg_disc["avg_discount_pct"].round(2),
        color_discrete_sequence=["#e67e22"]
    )
    fig3.update_layout(
    template="plotly_white",  # base clean template
    paper_bgcolor="rgba(0,0,0,0)",  # transparent outer background
    plot_bgcolor="rgba(0,0,0,0)",   # transparent chart area
    font=dict(
        family="Segoe UI",
        size=13,
        color="#2c3e50"
    ),
    title=dict(
        font=dict(size=18, family="Segoe UI", color="#1f3c88"),
        x=0.02
    ),
    margin=dict(l=40, r=20, t=60, b=40),
    coloraxis_colorbar=dict(
        thickness=12
    )
)
    fig3.update_yaxes(ticksuffix="%")

    # =========================
    # Chart 4: Brand Discount Dependence (Top 10) (bar)
    # Metric: % of SKUs discounted (discount_pct > 0)
    # Filter brands with >= N SKUs
    # =========================
    N = 20  # you can tune this
    df["is_discounted"] = df["discount_pct"] > 0

    brand_stats = (
        df.groupby("brand", as_index=False)
          .agg(
              sku_count=("brand", "size"),
              pct_discounted=("is_discounted", lambda s: float(s.mean() * 100)),
              avg_discount_pct=("discount_pct", "mean")
          )
    )

    brand_stats = brand_stats[brand_stats["sku_count"] >= N]
    top_brand_dependence = brand_stats.sort_values("pct_discounted", ascending=False).head(10)

    fig4 = px.bar(
        top_brand_dependence,
        x="brand",
        y="pct_discounted",
        title=f"Top 10 Brands by Discount Dependence (min {N} SKUs)",
        text=top_brand_dependence["pct_discounted"].round(1),
        color_discrete_sequence=["#c0392b"]
    )
    fig4.update_layout(
    template="plotly_white",  # base clean template
    paper_bgcolor="rgba(0,0,0,0)",  # transparent outer background
    plot_bgcolor="rgba(0,0,0,0)",   # transparent chart area
    font=dict(
        family="Segoe UI",
        size=13,
        color="#2c3e50"
    ),
    title=dict(
        font=dict(size=18, family="Segoe UI", color="#1f3c88"),
        x=0.02
    ),
    margin=dict(l=40, r=20, t=60, b=40),
    coloraxis_colorbar=dict(
        thickness=12
    )
)
    fig4.update_yaxes(ticksuffix="%")

    # =========================
    # Chart 5: Sale Price vs Discount % (scatter)
    # colored by price band (more readable than category for large catalogs)
    # =========================
    # Create price bands by quantiles (Budget/Mid/Premium)
    price_series = df["sale_price"].dropna()
    if len(price_series) > 0:
        q1, q2 = price_series.quantile([0.33, 0.66]).tolist()
        def band(p):
            if pd.isna(p):
                return "Unknown"
            if p <= q1:
                return "Budget"
            elif p <= q2:
                return "Mid"
            return "Premium"

        df["price_band"] = df["sale_price"].apply(band)
    else:
        df["price_band"] = "Unknown"

    # Sample if too many points (Plotly can get heavy)
    plot_df = df.dropna(subset=["sale_price", "discount_pct"]).copy()
    if len(plot_df) > 8000:
        plot_df = plot_df.sample(8000, random_state=42)

    fig5 = px.scatter(
        plot_df,
        x="sale_price",
        y="discount_pct",
        color="price_band",
        hover_data=["product", "category", "brand"],
        title="Sale Price vs Discount % (colored by Price Band)",

    )
    fig5.update_layout(
    template="plotly_white",  # base clean template
    paper_bgcolor="rgba(0,0,0,0)",  # transparent outer background
    plot_bgcolor="rgba(0,0,0,0)",   # transparent chart area
    font=dict(
        family="Segoe UI",
        size=13,
        color="#2c3e50"
    ),
    title=dict(
        font=dict(size=18, family="Segoe UI", color="#1f3c88"),
        x=0.02
    ),
    margin=dict(l=40, r=20, t=60, b=40),
    coloraxis_colorbar=dict(
        thickness=12
    )
)
    fig5.update_yaxes(ticksuffix="%")

    # Convert all figures to embeddable HTML
    charts = {
        "fig1": fig1.to_html(full_html=False, include_plotlyjs="cdn"),
        "fig2": fig2.to_html(full_html=False, include_plotlyjs=False),
        "fig3": fig3.to_html(full_html=False, include_plotlyjs=False),
        "fig4": fig4.to_html(full_html=False, include_plotlyjs=False),
        "fig5": fig5.to_html(full_html=False, include_plotlyjs=False),
    }

    return render_template("analytics.html", charts=charts)

@app.route("/risk", methods=["GET", "POST"])
def risk():
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    # Load dataset
    data_path = os.path.join(project_root, "data", "BigBasket_Products_clean.csv")
    df = pd.read_csv(data_path)

    # numeric conversion
    for col in ["sale_price", "market_price", "rating"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # discount %
    df["discount_pct"] = ((df["market_price"] - df["sale_price"]) / df["market_price"]) * 100
    df.loc[df["market_price"].isna() | (df["market_price"] <= 0), "discount_pct"] = 0.0
    df["discount_pct"] = df["discount_pct"].clip(lower=0)

    # category & brand baselines (for features + explanations)
    df["category_avg_discount"] = df.groupby("category")["discount_pct"].transform("mean")
    df["category_median_price"] = df.groupby("category")["sale_price"].transform("median")
    df["is_discounted"] = df["discount_pct"] > 0
    df["brand_discount_dependence"] = df.groupby("brand")["is_discounted"].transform("mean") * 100
    df["rating_missing"] = df["rating"].isna().astype(int)

    feature_cols = [
        "sale_price", "market_price", "discount_pct",
        "category_avg_discount", "category_median_price",
        "brand_discount_dependence", "rating", "rating_missing"
    ]
    X = df[feature_cols].copy()

    # Load model
    model_path = os.path.join(project_root, "artifacts", "models", "isoforest_anomaly.pkl")
    pipe = joblib.load(model_path)

    # Scores + flags
    # decision_function: higher = more normal, lower (negative) = more anomalous
    df["anomaly_score"] = pipe.decision_function(X)
    df["is_anomaly"] = (pipe.predict(X) == -1)

    # KPIs
    anomalies_detected = int(df["is_anomaly"].sum())
    pct_flagged = float(df["is_anomaly"].mean() * 100)
    worst_anomaly_score = float(df["anomaly_score"].min())

    most_affected_category = "N/A"
    if anomalies_detected > 0:
        most_affected_category = (
            df[df["is_anomaly"]]
            .groupby("category").size()
            .sort_values(ascending=False)
            .index[0]
        )

    # Top 20 anomalies table
    top20 = (
        df[df["is_anomaly"]]
        .sort_values("anomaly_score", ascending=True)
        .head(20)
        .copy()
    )

    # Simple severity flag (based on score rank)
    if len(top20) > 0:
        cutoff = top20["anomaly_score"].quantile(0.5)
        top20["flag"] = np.where(top20["anomaly_score"] <= cutoff, "High", "Medium")
    else:
        top20["flag"] = []

    # Dropdown options (use index + product name)
    # NOTE: product column name in your dataset must match; adjust if different
    if "product" not in df.columns:
        df["product"] = df.index.astype(str)

    options = [
        {"idx": int(i), "label": f"{i} — {p[:80]}"}
        for i, p in zip(df.index.tolist(), df["product"].astype(str).tolist())
    ]

    # SKU checker output
    result = None
    if request.method == "POST":
        idx = int(request.form.get("sku_idx"))
        row = df.loc[idx]

        status = "🚨 Anomalous" if bool(row["is_anomaly"]) else "✅ Normal"
        score = float(row["anomaly_score"])

        # Explainability (rule-based highlights)
        reasons = []

        # 1) discount vs category avg
        cat_avg = float(row["category_avg_discount"]) if pd.notna(row["category_avg_discount"]) else 0.0
        if cat_avg > 0:
            ratio = float(row["discount_pct"]) / cat_avg
            if ratio >= 1.8:
                reasons.append(f"Discount is {ratio:.1f}× category average")

        # 2) premium priced but high discount
        med = float(row["category_median_price"]) if pd.notna(row["category_median_price"]) else np.nan
        if pd.notna(med) and pd.notna(row["sale_price"]):
            if row["sale_price"] > 1.2 * med and row["discount_pct"] >= 25:
                reasons.append("Price is in premium range but discount is high")

        # 3) low rating with high discount (or missing rating)
        if int(row["rating_missing"]) == 1:
            reasons.append("Rating is missing (uncertain demand signal)")
        else:
            if pd.notna(row["rating"]) and row["rating"] <= 3.6 and row["discount_pct"] >= 25:
                reasons.append("Rating is low given discount level")

        if not reasons:
            reasons = ["No major rule-based red flags; model flagged pattern anomaly."]

        result = {
            "product": str(row["product"]),
            "category": str(row.get("category", "")),
            "brand": str(row.get("brand", "")),
            "sale_price": float(row["sale_price"]) if pd.notna(row["sale_price"]) else None,
            "discount_pct": float(row["discount_pct"]) if pd.notna(row["discount_pct"]) else None,
            "rating": float(row["rating"]) if pd.notna(row["rating"]) else None,
            "status": status,
            "score": score,
            "reasons": reasons
        }

    # Prepare table rows (dicts) for template
    table_rows = []
    for _, r in top20.iterrows():
        table_rows.append({
            "product": str(r["product"]),
            "category": str(r.get("category", "")),
            "brand": str(r.get("brand", "")),
            "sale_price": None if pd.isna(r["sale_price"]) else float(r["sale_price"]),
            "discount_pct": None if pd.isna(r["discount_pct"]) else float(r["discount_pct"]),
            "rating": None if pd.isna(r["rating"]) else float(r["rating"]),
            "score": float(r["anomaly_score"]),
            "flag": str(r["flag"]) if "flag" in r else ""
        })

    kpis = {
        "anomalies_detected": anomalies_detected,
        "pct_flagged": pct_flagged,
        "worst_anomaly_score": worst_anomaly_score,
        "most_affected_category": most_affected_category
    }

    return render_template(
        "risk.html",
        kpis=kpis,
        options=options,
        result=result,
        table_rows=table_rows
    )


if __name__ == "__main__":
    app.run(debug=True)
