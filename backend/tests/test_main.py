from fastapi.testclient import TestClient

from app.db.dependencies import get_db, get_test_db
from app.main import app


app.dependency_overrides[get_db] = get_test_db

client = TestClient(app)


def test_root_returns_welcome_message():
    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Welcome to ShopCloud API"
    assert data["environment"] == "development"
    assert data["status"] == "running"


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["application"] == "ShopCloud API"
    assert data["version"] == "0.1.0"

def test_get_products_returns_empty_list():
    response = client.get("/products")

    assert response.status_code == 200
    assert response.json() == []

def test_create_product():
    product = {
        "name": "Test Keyboard",
        "price": 49.99,
        "stock": 10
    }

    response = client.post("/products", json=product)

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Test Keyboard"
    assert data["price"] == 49.99
    assert data["stock"] == 10
    assert "id" in data

def test_get_product_by_id():
    product = {
        "name": "Test Mouse",
        "price": 29.99,
        "stock": 15
    }

    create_response = client.post("/products", json=product)

    product_id = create_response.json()["id"]

    response = client.get(f"/products/{product_id}")

    assert response.status_code == 200
    assert response.json()["id"] == product_id
    assert response.json()["name"] == "Test Mouse"

def test_update_product():
    product = {
        "name": "Original Keyboard",
        "price": 49.99,
        "stock": 10
    }

    create_response = client.post("/products", json=product)
    product_id = create_response.json()["id"]

    updated_product = {
        "name": "Updated Keyboard",
        "price": 79.99,
        "stock": 20
    }

    response = client.put(
        f"/products/{product_id}",
        json=updated_product
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == product_id
    assert data["name"] == "Updated Keyboard"
    assert data["price"] == 79.99
    assert data["stock"] == 20

def test_delete_product():
    product = {
        "name": "Delete Keyboard",
        "price": 39.99,
        "stock": 5
    }

    create_response = client.post("/products", json=product)
    product_id = create_response.json()["id"]

    response = client.delete(f"/products/{product_id}")

    assert response.status_code == 200
    assert response.json()["product_id"] == product_id

    get_response = client.get(f"/products/{product_id}")

    assert get_response.status_code == 404

def test_get_product_not_found():
    response = client.get("/products/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


def test_update_product_not_found():
    product = {
        "name": "Nonexistent Product",
        "price": 10.00,
        "stock": 5
    }

    response = client.put("/products/99999", json=product)

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


def test_delete_product_not_found():
    response = client.delete("/products/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


def test_create_product_without_name():
    product = {
        "price": 49.99,
        "stock": 10
    }

    response = client.post("/products", json=product)

    assert response.status_code == 422


def test_create_product_with_negative_price():
    product = {
        "name": "Invalid Product",
        "price": -10,
        "stock": 5
    }

    response = client.post("/products", json=product)

    assert response.status_code == 422