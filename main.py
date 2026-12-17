from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from enum import Enum

app = FastAPI()

class IrritantRisk(str, Enum):
    low = "low"
    moderate = "moderate"
    high = "high"

class Product(BaseModel):
    name: str

class Ingredient(BaseModel):
    ingredient_functions: list[str]
    potential_benefits: list[str]
    category: str
    irritant_risk: IrritantRisk = IrritantRisk.low
    irritant_notes: str | None = None

class ProductData(BaseModel):
    ingredients: list[str]
    category: str
    description: str

class ProductAnalysis(BaseModel):
    product: str
    ingredients: dict[str, Ingredient]
    unknown_ingredients: list[str]
    potential_irritants: list[str]
    category: str
    description: str

INGREDIENT_DB = {
    "Centella Asiatica Extract": Ingredient(
        ingredient_functions=[
            "botanical extract",
            "skin soothing and conditioning agent"
        ],
        potential_benefits=[
            "soothing",
            "supports the skin barrier",
            "may reduce the appearance of redness/irritation"
        ],
        category="botanical"
    ),
    "Glycerin": Ingredient(
        ingredient_functions=["humectant"],
        potential_benefits=[
            "hydration",
            "helps maintain skin barrier"
        ],
        category="humectant"
    ),
    "Fragrance": Ingredient(
        ingredient_functions=["fragrance"],
        potential_benefits=[],
        category="fragrance",
        irritant_risk=IrritantRisk.moderate,
        irritant_notes="A common trigger for contact sensitivity; reactions vary by person."
    )
}

PRODUCT_DB = {
    "Skin1004 Centella Ampoule": ProductData(
        ingredients=[
            "Centella Asiatica Extract",
            "Glycerin",
            "Fragrance"
        ],
        category="Soothing",
        description="A lightweight hydrating serum focused on calming irritation."
    )
}

def normalize(name: str) -> str:
    return " ".join(name.lower().split())

INGREDIENT_LOOKUP = {
    normalize(name): (name, data) for name, data in INGREDIENT_DB.items()
}

PRODUCT_LOOKUP = {
    normalize(name): (name, data) for name, data in PRODUCT_DB.items()
}

@app.get("/")
def home():
    return {
        "message": "Welcome to the Skincare Analyzer!"
    }


@app.post("/analyze", response_model=ProductAnalysis)
def analyze(product: Product):

    product_entry = PRODUCT_LOOKUP.get(normalize(product.name))

    if product_entry is None:
        raise HTTPException(status_code=404, detail="Product not found")

    product_name, product_data = product_entry

    ingredient_analysis = {}
    unknown_ingredients = []

    for raw_name in product_data.ingredients:
        ingredient_entry = INGREDIENT_LOOKUP.get(normalize(raw_name))

        if ingredient_entry is None:
            unknown_ingredients.append(raw_name)
        else:
            display_name, ingredient_data = ingredient_entry
            ingredient_analysis[display_name] = ingredient_data

    potential_irritants = [
        name for name, ing in ingredient_analysis.items()
        if ing.irritant_risk != IrritantRisk.low
    ]

    return {
        "product": product_name,
        "ingredients": ingredient_analysis,
        "unknown_ingredients": unknown_ingredients,
        "potential_irritants": potential_irritants,
        "category": product_data.category,
        "description": product_data.description
    }