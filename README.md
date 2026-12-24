# Skincare Analyzer

A REST API, built with FastAPI, that analyzes skincare products by their ingredients. For a given product, it returns each ingredient's function, potential benefits, and category, and flags ingredients that are potential irritants.

> **Disclaimer:** This project is for informational purposes only and is not medical advice. Irritation depends on concentration, formulation, and individual skin, so reactions vary from person to person. Consult a dermatologist for skin concerns.

## Features

- Look up a product by name and get a full ingredient breakdown
- Flag potential irritants using a risk level (`low`, `moderate`, `high`) with explanatory notes
- Report ingredients that aren't in the database as `unknown_ingredients` instead of silently dropping them
- Case- and whitespace-insensitive matching (`"  skin1004   CENTELLA ampoule "` finds the same product)
- Input validation and automatic interactive docs via FastAPI and Pydantic
- Automated tests with `pytest`

## Tech Stack

- Python
- [FastAPI](https://fastapi.tiangolo.com/) and [Pydantic](https://docs.pydantic.dev/) for the API and data models
- [Uvicorn](https://www.uvicorn.org/) as the ASGI server
- [pytest](https://docs.pytest.org/) and `httpx` for testing

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/tonysoutha/skincare-analyzer.git
cd skincare-analyzer
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Run the server

```bash
uvicorn main:app --reload
```

The API runs at `http://127.0.0.1:8000`. Open `http://127.0.0.1:8000/docs` for the interactive Swagger UI, where you can try the endpoints directly.

## API

### `GET /`

Returns a welcome message.

### `POST /analyze`

Analyzes a product by name.

**Request body**

```json
{
  "name": "Skin1004 Centella Ampoule"
}
```

**Example response** (`200 OK`)

```json
{
  "product": "Skin1004 Centella Ampoule",
  "ingredients": {
    "Centella Asiatica Extract": {
      "ingredient_functions": [
        "botanical extract",
        "skin soothing and conditioning agent"
      ],
      "potential_benefits": [
        "soothing",
        "supports the skin barrier",
        "may reduce the appearance of redness/irritation"
      ],
      "category": "botanical",
      "irritant_risk": "low",
      "irritant_notes": null
    },
    "Glycerin": {
      "ingredient_functions": ["humectant"],
      "potential_benefits": ["hydration", "helps maintain skin barrier"],
      "category": "humectant",
      "irritant_risk": "low",
      "irritant_notes": null
    },
    "Fragrance": {
      "ingredient_functions": ["fragrance"],
      "potential_benefits": [],
      "category": "fragrance",
      "irritant_risk": "moderate",
      "irritant_notes": "A common trigger for contact sensitivity; reactions vary by person."
    }
  },
  "unknown_ingredients": [],
  "potential_irritants": ["Fragrance"],
  "category": "Soothing",
  "description": "A lightweight hydrating serum focused on calming irritation."
}
```

**Error responses**

| Status | When |
| ------ | ---- |
| `404`  | The product isn't in the database (`{"detail": "Product not found"}`) |
| `422`  | The request body is invalid, for example a missing `name` field |

**Example with curl** (macOS/Linux; on Windows, the `/docs` page is the easiest way to try it)

```bash
curl -X POST http://127.0.0.1:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"name": "Skin1004 Centella Ampoule"}'
```

## Running Tests

```bash
pytest -v
```

The tests use FastAPI's `TestClient` and cover:

- A known product and its ingredient breakdown
- Name normalization (casing and extra whitespace)
- Irritant flagging
- Unknown ingredient reporting
- `404` for unknown products and `422` for invalid requests

## Project Structure

```
skincare-analyzer/
├── main.py            # FastAPI app, data models, and in-memory ingredient/product data
├── test_main.py       # pytest test suite
├── requirements.txt   # Python dependencies
└── README.md
```

## Data

The ingredient and product data is currently a small, hand-written set stored in memory in `main.py`, intended for demonstration. Ingredient descriptions and irritant ratings are simplified summaries and have not been clinically verified.

## Roadmap

- [ ] `POST /analyze-list` endpoint to analyze a pasted ingredient list (preserving INCI order)
- [ ] Ingredient synonyms and aliases (for example, Aqua/Water, Parfum/Fragrance)
- [ ] Move data out of code into JSON or SQLite
- [ ] Expand the ingredient database and document data sources
- [ ] Optional LLM-assisted parsing of messy ingredient lists, with the curated database remaining the source of truth
- [ ] Docker support

## License

Add a license of your choice (for example, MIT) and update this section.
