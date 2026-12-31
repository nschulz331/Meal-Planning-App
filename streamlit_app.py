import json
from pathlib import Path

import streamlit as st
from ai_service import meal_recipes_generation
from pydantic import ValidationError
from ui_var import (
    render_allergy_settings,
    render_dietary_preferences,
    render_main_ui,
    render_meal_count_setting,
    render_meal_notes,
    render_pantry_ui,
    render_sidebar_header,
)
from recipe_cards import render_recipe_cards

# Configure the browser tab and use the wide layout for the recipe board.
st.set_page_config(page_title="Meal Planner App", layout="wide")

# Render the shared header and controls before collecting settings below.
render_main_ui()

render_sidebar_header()
meal_amount_requested = render_meal_count_setting()
user_allergies = render_allergy_settings()
user_dietary_preferences = render_dietary_preferences()
pantry = render_pantry_ui()
user_meal_notes = render_meal_notes()


# Summarize the user's selections so they can confirm them before generating.
st.subheader("Your settings")
st.write(f"Meals planned: {meal_amount_requested}")
allergy_summary = ", ".join(user_allergies) if user_allergies else "None selected"
st.write(f"Allergies: {allergy_summary}")
dietary_preferences_summary = (
    ", ".join(user_dietary_preferences)
    if user_dietary_preferences
    else "None selected"
)
st.write(f"Dietary preferences: {dietary_preferences_summary}")
st.write(f"Additional notes: {user_meal_notes or 'None'}")
st.divider()
# Show the pantry values back to the user in the same units selected above.
if pantry:
    col1, col2 = st.columns(2)
    col1.write("Ingredients in your pantry")

    for ingredient, details in pantry.items():
        col2.write(f"{ingredient}: {details['quantity']:g} {details['unit']}")
else:
    st.write("No ingredients selected in your pantry yet.")

if st.button("Generate meals", type="primary"):
    if meal_amount_requested < 1:
        st.warning("Choose at least one meal before generating.")
    else:
        try:
            with st.spinner("Generating recipes..."):
                response = meal_recipes_generation(
                    meal_count=meal_amount_requested,
                    allergies=user_allergies,
                    dietary_preferences=user_dietary_preferences,
                    pantry=pantry,
                    meal_notes=user_meal_notes,
                )
            st.session_state["generated_recipes"] = [
                recipe.model_dump() for recipe in response.recipes
            ]
        except (ValueError, ValidationError) as error:
            st.error(f"Could not generate recipes: {error}")

st.subheader("Recipe cards")
if st.session_state.get("generated_recipes"):
    st.caption("Drag cards by their headers. These recipes were generated for your settings.")
    render_recipe_cards(st.session_state["generated_recipes"])
else:
    st.caption("Drag cards by their headers. Showing sample recipes until you generate meals.")
    recipe_catalog_path = Path(__file__).with_name("recipe_catalog.json")
    with recipe_catalog_path.open(encoding="utf-8") as recipe_catalog_file:
        recipe_catalog = json.load(recipe_catalog_file)
    render_recipe_cards(recipe_catalog)

