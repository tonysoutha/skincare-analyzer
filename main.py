from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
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

class IngredientListRequest(BaseModel):
    ingredients: str = Field(min_length=1)

class AnalyzedIngredient(BaseModel):
    position: int
    name: str
    details: Ingredient

class ListAnalysis(BaseModel):
    ingredients: list[AnalyzedIngredient]
    unknown_ingredients: list[str]
    potential_irritants: list[str]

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
    ),
    "Water": Ingredient(
        ingredient_functions=["solvent"],
        potential_benefits=["base for the formula"],
        category="solvent"
    ),
    "Niacinamide": Ingredient(
        ingredient_functions=["skin conditioning agent"],
        potential_benefits=["supports the skin barrier", "may improve the look of uneven tone"],
        category="vitamin derivative",
        irritant_notes="Generally well tolerated, though some people notice flushing or irritation at higher concentrations."
    ),
    "Sodium Hyaluronate": Ingredient(
        ingredient_functions=["humectant"],
        potential_benefits=["hydration"],
        category="humectant"
    ),
    "Panthenol": Ingredient(
        ingredient_functions=["humectant", "skin conditioning agent"],
        potential_benefits=["hydration", "soothing"],
        category="humectant"
    ),
    "Squalane": Ingredient(
        ingredient_functions=["emollient"],
        potential_benefits=["softening", "helps reduce moisture loss"],
        category="emollient"
    ),
    "Tocopherol": Ingredient(
        ingredient_functions=["antioxidant"],
        potential_benefits=["helps protect the formula from oxidation"],
        category="antioxidant"
    ),
    "Phenoxyethanol": Ingredient(
        ingredient_functions=["preservative"],
        potential_benefits=["keeps the product from spoiling"],
        category="preservative",
        irritant_notes="Usually well tolerated at permitted levels; rare sensitivity is possible."
    ),
    "Alcohol Denat.": Ingredient(
        ingredient_functions=["solvent", "astringent"],
        potential_benefits=["helps products dry quickly"],
        category="solvent",
        irritant_risk=IrritantRisk.moderate,
        irritant_notes="Can be drying or irritating for some people, especially with dry or sensitive skin."
    ),
    "Retinol": Ingredient(
        ingredient_functions=["skin conditioning agent"],
        potential_benefits=["may improve the look of fine lines and uneven texture"],
        category="retinoid",
        irritant_risk=IrritantRisk.moderate,
        irritant_notes="Dryness, redness, and peeling are common when starting; many people build up use gradually."
    ),
    "Salicylic Acid": Ingredient(
        ingredient_functions=["exfoliant", "keratolytic"],
        potential_benefits=["helps unclog pores", "may reduce the look of blemishes"],
        category="exfoliant (BHA)",
        irritant_risk=IrritantRisk.moderate,
        irritant_notes="Can cause dryness or stinging, particularly with frequent use."
    ),
    "Glycolic Acid": Ingredient(
        ingredient_functions=["exfoliant"],
        potential_benefits=["may improve the look of rough texture and dullness"],
        category="exfoliant (AHA)",
        irritant_risk=IrritantRisk.moderate,
        irritant_notes="Can irritate and may increase sun sensitivity; sunscreen is commonly recommended."
    ),
    "Limonene": Ingredient(
        ingredient_functions=["fragrance component"],
        potential_benefits=[],
        category="fragrance allergen",
        irritant_risk=IrritantRisk.moderate,
        irritant_notes="A listed fragrance allergen that can trigger contact sensitivity in some people."
    ),
    "Linalool": Ingredient(
        ingredient_functions=["fragrance component"],
        potential_benefits=[],
        category="fragrance allergen",
        irritant_risk=IrritantRisk.moderate,
        irritant_notes="A listed fragrance allergen that can trigger contact sensitivity in some people."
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

INGREDIENT_ALIASES = {
    "Aqua": "Water",
    "Eau": "Water",
    "Parfum": "Fragrance",
    "Denatured Alcohol": "Alcohol Denat.",
    "Alcohol Denat": "Alcohol Denat.",
    "Vitamin E": "Tocopherol",
    "Provitamin B5": "Panthenol",
}

for alias, canonical in INGREDIENT_ALIASES.items():
    INGREDIENT_LOOKUP[normalize(alias)] = INGREDIENT_LOOKUP[normalize(canonical)]

PRODUCT_LOOKUP = {
    normalize(name): (name, data) for name, data in PRODUCT_DB.items()
}

def parse_ingredient_list(text: str) -> list[str]:
    seen = set()
    names = []
    for part in text.replace("\n", ",").replace(";", ",").split(","):
        name = " ".join(part.split())
        key = normalize(name)
        if name and key not in seen:
            seen.add(key)
            names.append(name)
    return names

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

@app.post("/analyze-list", response_model=ListAnalysis)
def analyze_list(request: IngredientListRequest):
    names = parse_ingredient_list(request.ingredients)

    if not names:
        raise HTTPException(status_code=422, detail="No ingredients found in the list")

    analyzed = []
    unknown_ingredients = []
    seen_names = set()

    for position, raw_name in enumerate(names, start=1):
        entry = INGREDIENT_LOOKUP.get(normalize(raw_name))

        if entry is None:
            unknown_ingredients.append(raw_name)
        else:
            display_name, data = entry
            if display_name in seen_names:
                continue
            seen_names.add(display_name)
            analyzed.append(
                AnalyzedIngredient(position=position, name=display_name, details=data)
            )

    potential_irritants = [
        item.name for item in analyzed
        if item.details.irritant_risk != IrritantRisk.low
    ]

    return {
        "ingredients": analyzed,
        "unknown_ingredients": unknown_ingredients,
        "potential_irritants": potential_irritants,
    }