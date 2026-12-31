from google import genai
from google.genai import types
import json
import os
import streamlit as st
from pydantic import BaseModel


class Recipe(BaseModel):
    id: str
    title: str
    prep: str
    ingredients: list[str]
    steps: str


class RecipeResponse(BaseModel):
    recipes: list[Recipe]

RECIPE_RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "recipes": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},
                    "title": {"type": "STRING"},
                    "prep": {"type": "STRING"},
                    "ingredients": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                    },
                    "steps": {"type": "STRING"},
                },
                "required": ["id", "title", "prep", "ingredients", "steps"],
            },
        }
    },
    "required": ["recipes"],
}


def meal_recipes_generation(
    meal_count,
    allergies,
    dietary_preferences,
    pantry,
    meal_notes,
    ):
    """Generate recipes in the shape used by recipe_cards.py."""
    meal_context = json.dumps(
        {
            "allergies": allergies,
            "dietary_preferences": dietary_preferences,
            "pantry": pantry,
            "notes": meal_notes,
        },
        ensure_ascii=False,
    )
    full_prompt = (
        f"Create exactly {meal_count} distinct, practical recipes. "
        "Respect allergies strictly and prefer available pantry items. "
        "Return only JSON matching the provided schema; use concise prep time, "
        "ingredient strings with quantities and units, and clear steps. "
        "If a recipe title names an herb or seasoning, include that ingredient "
        "in the ingredients list. "
        f"User context: {meal_context}"
    )

    api_key = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured.")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=full_prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=RECIPE_RESPONSE_SCHEMA,
        ),
    )
    parsed_response = RecipeResponse.model_validate_json(response.text)
    return parsed_response
