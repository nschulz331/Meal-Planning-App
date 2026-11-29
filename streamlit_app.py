import streamlit as st
from ui_var import render_main_ui, render_pantry_ui, render_side_bar

# sets the page name on browser
st.set_page_config(page_title="Meal Planner App", layout="wide")

#runs def from ui_var
render_main_ui()

#these are the variables being called from render_side_bar
meal_amount_requested, units_for_food_ingredients, user_allergies = render_side_bar()
pantry = render_pantry_ui(units_for_food_ingredients)

#middle text ui (clarifying to user the valeus being used)
st.subheader("Your settings")
st.write(f"Meals planned: {meal_amount_requested}")
st.write(f"Default pantry unit: {units_for_food_ingredients}")
allergy_summary = ", ".join(user_allergies) if user_allergies else "None selected"
st.write(f"Allergies: {allergy_summary}")

#writes the pantry from the user to show confirmation in main bar
if pantry:
    col1, col2 = st.columns(2)
    col1.write("Ingredients in your pantry")

    for ingredient, details in pantry.items():
        col2.write(f"{ingredient}: {details['quantity']:g} {details['unit']}")
else:
    st.write("No ingredients selected in your pantry yet.")


#for dev for json viewing, delete later
#st.write("Pantry ingredients raw json:", pantry)
