from fastapi import FastAPI, Query, Path, HTTPException
from typing import Optional

app = FastAPI()

sample_products = [
    {"product_id": 123, "name": "Smartphone", "category": "Electronics", "price": 599.99},
    {"product_id": 456, "name": "Phone Case", "category": "Accessories", "price": 19.99},
    {"product_id": 789, "name": "Iphone", "category": "Electronics", "price": 1299.99},
    {"product_id": 101, "name": "Headphones", "category": "Accessories", "price": 99.99},
    {"product_id": 202, "name": "Smartwatch", "category": "Electronics", "price": 299.99},
]


@app.get("/product/{product_id}")
async def get_product(product_id: int = Path(..., ge=1)):
    for p in sample_products:
        if p["product_id"] == product_id:
            return p

    raise HTTPException(status_code=404, detail="Product not found")


@app.get("/products/search")
async def search_products(
    keyword: str = Query(..., min_length=1),
    category: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=50),
):
    result = []
    kw_lower = keyword.lower()

    for p in sample_products:
        if kw_lower in p["name"].lower():

            if category and p["category"] != category:
                continue

            result.append(p)

            if len(result) >= limit:
                break

    return result