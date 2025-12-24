from flask import Flask, render_template, request
import pandas as pd
import re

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

def parse_number(value):
    if not value:
        return None
    cleaned = re.sub(r'[^0-9.]', '', str(value))
    if not cleaned:
        return None
    return float(cleaned)

@app.route("/", methods=["GET", "POST"])
def index():
    data = load_data()

    brands = sorted(data['Brand'].unique())

    filtered = data.copy()
    brand = "all"
    min_price = None
    max_price = None
    min_rating = None
    discount_percent = 0.0

    if request.method == "POST":
        brand = request.form.get("brand") or "all"
        min_price = parse_number(request.form.get("min_price"))
        max_price = parse_number(request.form.get("max_price"))
        min_rating = parse_number(request.form.get("min_rating"))
        discount_percent = parse_number(request.form.get("discount_percent")) or 0.0
        if discount_percent < 0:
            discount_percent = 0.0
        if discount_percent > 100:
            discount_percent = 100.0

        if brand and brand != "all":
            filtered = filtered[filtered['Brand'] == brand]

        if min_price is not None:
            filtered = filtered[filtered['Sale Price'] >= min_price]

        if max_price is not None:
            filtered = filtered[filtered['Sale Price'] <= max_price]

        if min_rating is not None:
            filtered = filtered[filtered['Rating'] >= float(min_rating)]

    if discount_percent > 0:
        discount_factor = 1 - (discount_percent / 100)
        filtered = filtered.copy()
        filtered['Discount Price'] = (filtered['Sale Price'] * discount_factor).round(2)

    hasil = filtered.sort_values('Sale Price', ascending=True).head(10)

    return render_template(
        "index.html",
        brands=brands,
        hasil=hasil.to_dict(orient="records"),
        selected_brand=brand,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        discount_percent=discount_percent
    )

if __name__ == "__main__":
    app.run(debug=True)
