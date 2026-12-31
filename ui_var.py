import json
from difflib import get_close_matches
from pathlib import Path
import streamlit as st
from master_ingredient_list import INGREDIENT_UNITS, MASTER_INGREDIENTS
#defaults
MAX_ALLERGY_LENGTH = 80
MAX_DIET_LENGTH = 100
COMMON_DIETARY_PREFERENCES = [
    "Minimal sugar intake",
    "High protein",
    "Low sodium",
    "Low carbohydrate",
    "Vegetarian",
    "Vegan",
    "Pescatarian",
    "Gluten-free",
    "Dairy-free",
]
#read allergy names and their alternate spellings from the JSON file beside this file.
ALLERGEN_CATALOG = json.loads(
    Path(__file__).with_name("allergen_catalog.json").read_text(encoding="utf-8")
)
def _normalize_allergen(value):
    #ignore grammer comparing allergy names.
    return "".join(character for character in value.casefold() if character.isalnum())
# make a quick lookup table, so names points to its standard predefined name.
ALLERGEN_ALIASES = {
    _normalize_allergen(alias): canonical
    for canonical, aliases in ALLERGEN_CATALOG.items()
    for alias in aliases
}
def _suggest_allergen(value):
    # check for an exact name first, then look for a close spelling. (in "allergen_catalogue.json")
    normalized = _normalize_allergen(value)
    if normalized in ALLERGEN_ALIASES:
        return ALLERGEN_ALIASES[normalized]

    matches = get_close_matches(
        normalized,
        ALLERGEN_ALIASES.keys(),
        n=1,
        cutoff=0.78,
    )
    return ALLERGEN_ALIASES[matches[0]] if matches else None
#----------------------------------render headers----------------------------------
def render_main_ui(): 
    """Render the main page header and primary workspace area."""
    st.title("Meal Planning App")
def render_sidebar_header():
    """Render the sidebar title."""
    st.sidebar.header("Your Profile and Settings")
def render_meal_count_setting():
    """Render and return the requested number of meals."""
    input_mode = st.sidebar.selectbox(
        "How do you want to choose meal count?",
        ["Slider", "Number Value"],
        key="meal_count_input_mode",
    )

    # This is the starting value of meals chosen by default, note: could probably move this later to a general default values folder?
    meal_count = 0

    # Show either a slider or a number box, based on the user's choice.
    if input_mode == "Slider": #-----------------slider mode
        meal_count = st.sidebar.slider(
            "Choose how many meals are planned",
            min_value=0,
            max_value=20,
            value=0,
            key="meal_count_slider",
        ) #--------------------------------------number imput  mode
    elif input_mode == "Number Value":
        meal_count = st.sidebar.number_input(
            "Choose how many meals are planned",
            min_value=0,
            max_value=20,
            value=0,
            step=1,
            key="meal_count_number",
        )
    else:
        st.sidebar.warning("Please choose how many meals you want.") #----no mode if it breaks smh

    return meal_count
def render_allergy_settings():
    """Render allergy controls and return the selected allergies."""
    allergy_expander = st.sidebar.expander("Allergies") 
    allergy_expander.caption(
        "Suggestions standardize names; always verify recipes and ingredient labels."
    )
    

    #-------------------- Session state remembering things on refresh  ------------------
    allergies = st.session_state.setdefault("user_allergies", [])
    allergy_input = allergy_expander.text_input(
        "Enter one allergy at a time",
        max_chars=MAX_ALLERGY_LENGTH,
        key="allergy_input",
        placeholder="Example: peanut butter",
    )

    # save the suggestion while waiting for the user to confirm or cancel it.
    if allergy_expander.button("Check allergy", key="check_allergy"):
        if allergy_input.strip():
            cleaned_allergy = allergy_input.strip()
            if len(cleaned_allergy) > MAX_ALLERGY_LENGTH:
                allergy_expander.warning(
                    f"Allergy names must be {MAX_ALLERGY_LENGTH} characters or fewer."
                )
            else:
                st.session_state["pending_allergy"] = {
                    "input": cleaned_allergy,
                    "suggestion": _suggest_allergen(cleaned_allergy),
                }
        else:
            allergy_expander.warning("Enter an allergy first.")

    #---------------------------unconfirmed allergies and st session_states-----------------------------------
 
    pending_allergy = st.session_state.get("pending_allergy")
    if pending_allergy:
        suggestion = pending_allergy["suggestion"]
        if suggestion:
            allergy_expander.write(f"Did you mean **{suggestion}**?")
            add_label = "Confirm allergy"
        else:
            allergy_expander.write("No close match found. Add your text as a custom allergy?")
            add_label = "Add as custom allergy"

        if allergy_expander.button(add_label, key="confirm_allergy"):
            confirmed_allergy = suggestion or pending_allergy["input"]
            #compare without caring about capital letters, so the list has no duplicates.
            if confirmed_allergy.casefold() not in {
                allergy.casefold() for allergy in allergies
            }:
                allergies.append(confirmed_allergy)
            del st.session_state["pending_allergy"]

        if allergy_expander.button("Cancel", key="cancel_allergy"):
            del st.session_state["pending_allergy"]
    #adds a delete button for the allergies,
    allergy_expander.caption("Selected allergies")
    if allergies:
        for index, allergy in enumerate(list(allergies)):
            if allergy_expander.button(
                f"Remove {allergy}",
                key=f"remove_allergy_{index}",
            ):
                allergies.remove(allergy)
                st.rerun() #reruns to update the list, without this it wont show its deleted
    else:
        allergy_expander.caption("None added.")

    return allergies
def render_pantry_ui():
    """Show pantry settings and return each item with its quantity and unit."""
    pantry_expander = st.sidebar.expander("Pantry", icon=":material/info:")
    pantry_expander.subheader("Pantry ingredients")

    selected_ingredients = [
        ingredient
        for ingredient in MASTER_INGREDIENTS
        if st.session_state.get(f"pantry_owned_{ingredient}", False)
    ]
    pantry_details = st.session_state.setdefault("pantry_details", {})
    for ingredient in selected_ingredients:
        details = pantry_details.setdefault(ingredient, {})
        quantity_key = f"pantry_qty_{ingredient}"
        unit_key = f"pantry_unit_{ingredient}"
        if quantity_key in st.session_state:
            details["quantity"] = st.session_state[quantity_key]
        if unit_key in st.session_state:
            details["unit"] = st.session_state[unit_key]

    selected_search = ""
    if selected_ingredients:
        selected_search = pantry_expander.text_input(
            "Search selected ingredients",
            key="pantry_selected_search",
            placeholder="Example: chicken",
        )

    matching_ingredients = {
        ingredient
        for ingredient in selected_ingredients
        if selected_search.casefold() in ingredient.casefold()
    }
    pantry = {}

    for ingredient in selected_ingredients:
        details = pantry_details[ingredient]
        if ingredient in matching_ingredients:
            quantity_key = f"pantry_qty_{ingredient}"
            unit_key = f"pantry_unit_{ingredient}"
            if quantity_key not in st.session_state:
                st.session_state[quantity_key] = details.get("quantity", 0.0)
            unit_options = INGREDIENT_UNITS[ingredient]
            saved_unit = details.get("unit")
            if st.session_state.get(unit_key) not in unit_options:
                st.session_state[unit_key] = (
                    saved_unit if saved_unit in unit_options else unit_options[0]
                )

            ingredient_expander = pantry_expander.expander(ingredient)
            quantity = ingredient_expander.number_input(
                label=f"{ingredient} quantity",
                min_value=0.0,
                max_value=9999.0,
                step=0.1,
                key=quantity_key,
            )
            unit = ingredient_expander.selectbox(
                label=f"{ingredient} unit",
                options=unit_options,
                key=unit_key,
            )
            details["quantity"] = quantity
            details["unit"] = unit
        else:
            quantity = details.get("quantity", 0.0)
            unit_options = INGREDIENT_UNITS[ingredient]
            unit = details.get("unit")
            if unit not in unit_options:
                unit = unit_options[0]

        pantry[ingredient] = {"quantity": quantity, "unit": unit}

    if not selected_ingredients:
        pantry_expander.caption("No ingredients selected yet.")
    elif selected_search and not matching_ingredients:
        pantry_expander.caption("No selected ingredients match that search.")

    # list of ingredients tucked until the user wants to add one. 
    additional_expander = pantry_expander.expander(
        "Pantry Ingredients",
        icon=":material/add:",
    )
    additional_expander.caption("Select ingredients to add them to your pantry.")
    ingredient_search = additional_expander.text_input(
        "Search ingredients",
        key="pantry_ingredient_search",
        placeholder="Example: rice",
    )
    filtered_ingredients = [
        ingredient
        for ingredient in MASTER_INGREDIENTS
        if ingredient_search.casefold() in ingredient.casefold()
    ]
    for ingredient in filtered_ingredients:
        additional_expander.checkbox(
            label=ingredient,
            key=f"pantry_owned_{ingredient}",
        )
    if ingredient_search and not filtered_ingredients:
        additional_expander.caption("No ingredients match that search.")
#--------returns the pantry dictionary back to streamlit_app.py.-------------
    return pantry
def render_dietary_preferences():
    """render dietary preference controls and return selected preferences."""
    diet_expander = st.sidebar.expander("Dietary preferences")
    diet = st.session_state.setdefault("user_diet", [])
    diet_expander.caption("Add preferences you want the meal planner to consider.")
    common_preference = diet_expander.selectbox(
        "Common preferences",
        options=COMMON_DIETARY_PREFERENCES,
        key="common_diet_preference",
    )
    if diet_expander.button("Add common preference", key="add_common_diet_preference"):
        if common_preference.casefold() not in {
            preference.casefold() for preference in diet
        }:
            diet.append(common_preference)

    custom_preference_expander = diet_expander.expander("Add custom preference")
    diet_input = custom_preference_expander.text_input(
        "Enter one preference at a time",
        max_chars=MAX_DIET_LENGTH,
        key="diet_input",
        placeholder="Example: minimal sugar intake",
    )

    if custom_preference_expander.button("Add preference", key="add_diet_preference"):
        cleaned_preference = diet_input.strip()
        if not cleaned_preference:
            custom_preference_expander.warning("Enter a dietary preference first.")
        elif cleaned_preference.casefold() not in {
            preference.casefold() for preference in diet
        }:
            diet.append(cleaned_preference)

    diet_expander.caption("Selected dietary preferences")
    if diet:
        for index, preference in enumerate(list(diet)):
            if diet_expander.button(
                f"Remove {preference}",
                key=f"remove_diet_preference_{index}",
            ):
                diet.remove(preference)
                st.rerun()
    else:
        diet_expander.caption("None added.")

    return diet
def render_meal_notes():

    """Render and return optional meal-planning notes."""
    return st.sidebar.text_area(

        "Additional meal-planning notes",
        max_chars=100,
        key="user_meal_notes",
        placeholder="For example: quick meals or avoid spicy food",
    )