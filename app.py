from flask import Flask, render_template, request
import numpy as np
import pandas as pd

app = Flask(__name__)

def load_data():
    df = pd.read_excel("datakami.xlsx")
    data = df[['Product Name', 'Sale Price', 'Rating', 'Reviews', 'Brand']].copy()
    data['Sale Price'] = pd.to_numeric(
        data['Sale Price']
        .astype(str)
        .str.replace(r'[^0-9.]', '', regex=True),
        errors='coerce'
    )
    data['Rating'] = pd.to_numeric(data['Rating'], errors='coerce')
    data['Reviews'] = pd.to_numeric(data['Reviews'], errors='coerce')
    return data.dropna()

def _standardize(features):
    means = features.mean(axis=0)
    stds = features.std(axis=0)
    stds = np.where(stds == 0, 1.0, stds)
    return (features - means) / stds, means, stds

def kmeans_cluster(data, k=3, max_iter=100, tol=1e-4, seed=42):
    features = data[['Sale Price', 'Rating', 'Reviews']].to_numpy(dtype=float)
    standardized, means, stds = _standardize(features)

    rng = np.random.default_rng(seed)
    if len(standardized) < k:
        k = max(1, len(standardized))
    if len(standardized) == 0:
        return np.array([], dtype=int), np.zeros((0, 3)), means, stds

    centroids = standardized[rng.choice(len(standardized), size=k, replace=False)]
    labels = np.zeros(len(standardized), dtype=int)

    for _ in range(max_iter):
        distances = np.linalg.norm(
            standardized[:, None, :] - centroids[None, :, :],
            axis=2
        )
        new_labels = distances.argmin(axis=1)

        new_centroids = []
        for idx in range(k):
            members = standardized[new_labels == idx]
            if len(members) == 0:
                new_centroids.append(centroids[idx])
            else:
                new_centroids.append(members.mean(axis=0))
        new_centroids = np.vstack(new_centroids)

        shift = np.linalg.norm(new_centroids - centroids)
        centroids = new_centroids
        labels = new_labels
        if shift < tol:
            break

    return labels, centroids, means, stds

def assign_cluster(sample, centroids, means, stds):
    standardized = (sample - means) / stds
    distances = np.linalg.norm(standardized - centroids, axis=1)
    label = int(distances.argmin())
    return label, float(distances[label])

def apply_clustering(data):
    clustered = data.copy()
    labels, centroids, means, stds = kmeans_cluster(clustered)
    clustered['Cluster'] = labels

    price_means = (
        clustered.groupby('Cluster')['Sale Price']
        .mean()
        .sort_values()
    )
    cluster_order = price_means.index.tolist()
    if len(cluster_order) < 3:
        clustered['Cluster Key'] = 'sepadan'
        clustered['Cluster Name'] = 'Sepadan'
        return clustered, {0: ('sepadan', 'Sepadan')}, centroids, means, stds

    label_map = {
        cluster_order[0]: ('murah', 'Murah'),
        cluster_order[1]: ('sepadan', 'Sepadan'),
        cluster_order[2]: ('mahal', 'Mahal'),
    }

    clustered['Cluster Key'] = clustered['Cluster'].map(
        lambda c: label_map[c][0]
    )
    clustered['Cluster Name'] = clustered['Cluster'].map(
        lambda c: label_map[c][1]
    )
    return clustered, label_map, centroids, means, stds

def parse_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

@app.route("/", methods=["GET", "POST"])
def index():
    data = load_data()
    clustered, label_map, centroids, means, stds = apply_clustering(data)

    selected_brand = request.args.get("brand", "all")
    selected_cluster = request.args.get("cluster", "all").lower()

    filtered = clustered.copy()
    if selected_brand != "all":
        filtered = filtered[filtered['Brand'] == selected_brand]
    if selected_cluster != "all":
        filtered = filtered[filtered['Cluster Key'] == selected_cluster]

    brands = sorted(clustered['Brand'].unique())

    total_count = len(clustered)
    avg_price = clustered['Sale Price'].mean()
    avg_rating = clustered['Rating'].mean()
    avg_reviews = clustered['Reviews'].mean()

    cluster_stats = (
        clustered.groupby(['Cluster Key', 'Cluster Name'])
        .agg(
            count=('Product Name', 'count'),
            avg_price=('Sale Price', 'mean'),
            avg_rating=('Rating', 'mean'),
            avg_reviews=('Reviews', 'mean'),
        )
        .reset_index()
        .sort_values('avg_price')
        .to_dict(orient="records")
    )

    hasil = (
        filtered.sort_values('Sale Price', ascending=True)
        .head(24)
        .to_dict(orient="records")
    )

    check_result = None
    check_error = False
    check_input = {
        "price": request.form.get("price", ""),
        "rating": request.form.get("rating", ""),
        "reviews": request.form.get("reviews", ""),
    }
    if request.method == "POST":
        price = parse_float(check_input["price"])
        rating = parse_float(check_input["rating"])
        reviews = parse_float(check_input["reviews"])
        if price is not None and rating is not None and reviews is not None and len(centroids) > 0:
            sample = np.array([price, rating, reviews], dtype=float)
            label, distance = assign_cluster(sample, centroids, means, stds)
            key, name = label_map.get(label, ("sepadan", "Sepadan"))
            check_result = {
                "label": name,
                "key": key,
                "distance": distance,
            }
        else:
            check_error = True

    return render_template(
        "index.html",
        brands=brands,
        hasil=hasil,
        selected_brand=selected_brand,
        selected_cluster=selected_cluster,
        total_count=total_count,
        avg_price=avg_price,
        avg_rating=avg_rating,
        avg_reviews=avg_reviews,
        cluster_stats=cluster_stats,
        check_result=check_result,
        check_input=check_input,
        check_error=check_error
    )

if __name__ == "__main__":
    app.run(debug=True)
