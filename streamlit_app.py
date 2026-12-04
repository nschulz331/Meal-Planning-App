import json
from pathlib import Path

import streamlit as st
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

# sets the page name on browser
st.set_page_config(page_title="Meal Planner App", layout="wide")

#runs def from ui_var
render_main_ui()

render_sidebar_header()
meal_amount_requested = render_meal_count_setting()
user_allergies = render_allergy_settings()
user_dietary_preferences = render_dietary_preferences()
pantry, units_for_food_ingredients = render_pantry_ui()
user_meal_notes = render_meal_notes()


#middle text ui (clarifying to user the valeus being used)
st.subheader("Your settings")
st.write(f"Meals planned: {meal_amount_requested}")
st.write(f"Default pantry unit: {units_for_food_ingredients}")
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
#writes the pantry from the user to show confirmation in main
if pantry:
    col1, col2 = st.columns(2)
    col1.write("Ingredients in your pantry")

    for ingredient, details in pantry.items():
        col2.write(f"{ingredient}: {details['quantity']:g} {details['unit']}")
else:
    st.write("No ingredients selected in your pantry yet.")

st.subheader("Recipe cards (prototype)")
st.caption("Drag cards by their headers. Recipe data is currently sample content.")
recipe_catalog_path = Path(__file__).with_name("recipe_catalog.json")
with recipe_catalog_path.open(encoding="utf-8") as recipe_catalog_file:
    recipe_catalog = json.load(recipe_catalog_file)
render_recipe_cards(recipe_catalog)

#for dev for json viewing, delete later
#st.write("Pantry ingredients raw json:", pantry)
