"""LLM integration for the recipe generator app.

This mirrors the ``generate_recipe`` function from ``calling_LLM.ipynb`` while
making it importable from Streamlit.
"""

from __future__ import annotations

import os
from collections.abc import Sequence

from dotenv import load_dotenv
from google import genai


MODEL_NAME = "gemini-helium"


def generate_recipe(
    ingredients: Sequence[str],
    cuisine: str,
    diet: str,
) -> str:
    """Generate one recipe using the supplied ingredients and preferences."""

    clean_ingredients = [item.strip() for item in ingredients if item.strip()]
    if not clean_ingredients:
        raise ValueError("Add at least one ingredient before generating a recipe.")

    load_dotenv()
    if not os.getenv("GOOGLE_API_KEY"):
        raise RuntimeError(
            "GOOGLE_API_KEY is missing. Add it to the project's .env file "
            "before generating a recipe."
        )

    prompt = f"""
Generate one practical food recipe using these ingredients: {", ".join(clean_ingredients)}
Keep the recipe under 100 words.
Cuisine: {cuisine}
Diet: {diet}

Format the response with:
1. A recipe title
2. An Ingredients list with quantities where possible
3. Numbered Instructions
Do not invent an ingredient that is not reasonably available as a basic pantry
staple, and mention any important substitutions briefly.
"""

    client = genai.Client()
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    recipe = (response.text or "").strip()
    if not recipe:
        raise RuntimeError("The model returned an empty recipe. Please try again.")
    return recipe
