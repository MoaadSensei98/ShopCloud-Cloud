from fastapi import Depends, FastAPI, HTTPException

from app.core.config import settings

from app.db.dependencies import get_db

from app.schemas.product import ProductCreate, ProductUpdate


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Backend API for ShopCloud ecommerce",
    debug=settings.debug
)


@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.app_name}",
        "environment": settings.environment,
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.app_name,
        "version": settings.app_version
    }


@app.get("/products")
def get_products(conn = Depends(get_db)):
    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT id, name, price, stock FROM products ORDER BY id"
        )

        rows = cursor.fetchall()

    return [
        {
            "id": row[0],
            "name": row[1],
            "price": float(row[2]),
            "stock": row[3]
        }
        for row in rows
    ]

@app.get("/products/{product_id}")
def get_product(product_id: int, conn = Depends(get_db)):
    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT id, name, price, stock FROM products WHERE id = %s",
            (product_id,)
        )

        row = cursor.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return {
        "id": row[0],
        "name": row[1],
        "price": float(row[2]),
        "stock": row[3]
    }

@app.post("/products", status_code=201)
def create_product(product: ProductCreate, conn = Depends(get_db)):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO products (name, price, stock)
            VALUES (%s, %s, %s)
            RETURNING id, name, price, stock
            """,
            (product.name, product.price, product.stock)
        )

        row = cursor.fetchone()

    if row is None:
        raise HTTPException(
            status_code=500,
            detail="Product could not be created"
        )

    return {
        "id": row[0],
        "name": row[1],
        "price": float(row[2]),
        "stock": row[3]
    }

@app.put("/products/{product_id}")
def update_product(
    product_id: int,
    product: ProductUpdate,
    conn = Depends(get_db)
):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE products
            SET name = %s, price = %s, stock = %s
            WHERE id = %s
            RETURNING id, name, price, stock
            """,
            (product.name, product.price, product.stock, product_id)
        )

        row = cursor.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return {
        "id": row[0],
        "name": row[1],
        "price": float(row[2]),
        "stock": row[3]
    }

@app.delete("/products/{product_id}")
def delete_product(product_id: int, conn = Depends(get_db)):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            DELETE FROM products
            WHERE id = %s
            RETURNING id
            """,
            (product_id,)
        )

        row = cursor.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return {
        "message": "Product deleted successfully",
        "product_id": row[0]
    }