import json
from difflib import get_close_matches
from pathlib import Path

import streamlit as st
from master_ingredient_list import MASTER_INGREDIENTS
#defaults
AVAILABLE_UNITS = ["Kilograms (kg)", "Grams (g)"]
MAX_ALLERGY_LENGTH = 80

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


#renders and config for the left sidebar ui 
def render_side_bar():
    """Render sidebar settings for meal count and default pantry units."""
    st.sidebar.header("Your Profile and Settings")

    # --------------------number of meals-----------------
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

    # Choose the default weight unit used for new pantry items
    default_unit = st.sidebar.selectbox(
        "Default pantry unit",
        options=AVAILABLE_UNITS,
        key="default_pantry_unit",
    )


    # ---------------------------------Allergies------------------------



#--------------------expander - headbar allergies -----------------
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

    allergy_expander.caption("Selected allergies")
    if allergies:
        for index, allergy in enumerate(list(allergies)):
            if allergy_expander.button(
                f"Remove {allergy}",
                key=f"remove_allergy_{index}",
            ):
                allergies.remove(allergy)
    else:
        allergy_expander.caption("None added.")

    #-----------------return values back to st_app.py so the rest of the app can use them.-------------------------
    return meal_count, default_unit, allergies


def render_pantry_ui(default_unit):
    """Show selected pantry items and the full ingredient list in separate sections."""
    pantry_expander = st.sidebar.expander("Pantry", icon=":material/info:")
    pantry_expander.subheader("Pantry ingredients")

    # ------------Ensure default_unit is valid------------- 
    # fall back to "Kilograms (kg)" if unexpected
    if default_unit not in AVAILABLE_UNITS:
        default_unit = "Kilograms (kg)"

    default_unit_index = AVAILABLE_UNITS.index(default_unit)
    pantry = {}

    #only show details for ingredients checked in the list below.
    for ingredient in MASTER_INGREDIENTS:
        if not st.session_state.get(f"pantry_owned_{ingredient}", False):
            continue

        ingredient_expander = pantry_expander.expander(ingredient)
        quantity = ingredient_expander.number_input(
            label=f"{ingredient} quantity",
            min_value=0.0,
            max_value=9999.0,
            value=0.0,
            step=0.1,
            key=f"pantry_qty_{ingredient}",
        )

        unit = ingredient_expander.selectbox(
            label=f"{ingredient} unit",
            options=AVAILABLE_UNITS,
            index=default_unit_index,
            key=f"pantry_unit_{ingredient}",
        )

        pantry[ingredient] = {
            "quantity": quantity,
            "unit": unit,
        }

    if not pantry:
        pantry_expander.caption("No ingredients selected yet.")

    # list of ingredients tucked until the user wants to add one. 
    additional_expander = st.sidebar.expander(
        "Pantry Ingredients",
        icon=":material/add:",
    )
    additional_expander.caption("Select ingredients to add them to your pantry.")
    for ingredient in MASTER_INGREDIENTS:
        additional_expander.checkbox(
            label=ingredient,
            key=f"pantry_owned_{ingredient}",
        )
#--------returns the pantry dictionary back to streamlit_app.py.-------------
    return pantry