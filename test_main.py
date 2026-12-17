from fastapi.testclient import TestClient

import main
from main import app, ProductData

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert "Skincare Analyzer" in response.json()["message"]


def test_analyze_known_product():
    response = client.post("/analyze", json={"name": "Skin1004 Centella Ampoule"})
    assert response.status_code == 200

    data = response.json()
    assert data["product"] == "Skin1004 Centella Ampoule"
    assert set(data["ingredients"]) == {
        "Centella Asiatica Extract",
        "Glycerin",
        "Fragrance",
    }
    assert data["unknown_ingredients"] == []


def test_analyze_normalizes_name():
    response = client.post("/analyze", json={"name": "  skin1004   CENTELLA ampoule "})
    assert response.status_code == 200
    # Response should use the canonical name, not what the user typed
    assert response.json()["product"] == "Skin1004 Centella Ampoule"


def test_analyze_flags_irritants():
    response = client.post("/analyze", json={"name": "Skin1004 Centella Ampoule"})
    assert response.json()["potential_irritants"] == ["Fragrance"]


def test_analyze_product_not_found():
    response = client.post("/analyze", json={"name": "Nonexistent Product"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


def test_analyze_missing_name_returns_422():
    response = client.post("/analyze", json={})
    assert response.status_code == 422


def test_analyze_reports_unknown_ingredients(monkeypatch):
    fake_product = ProductData(
        ingredients=["Glycerin", "Mystery Ingredient"],
        category="Test",
        description="A product with one unknown ingredient.",
    )
    monkeypatch.setitem(
        main.PRODUCT_LOOKUP, "test product", ("Test Product", fake_product)
    )

    response = client.post("/analyze", json={"name": "Test Product"})
    assert response.status_code == 200

    data = response.json()
    assert data["unknown_ingredients"] == ["Mystery Ingredient"]
    assert list(data["ingredients"]) == ["Glycerin"]