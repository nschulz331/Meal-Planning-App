from collections.abc import Mapping, Sequence
from typing import TypedDict

import streamlit as st
from streamlit_elements import dashboard, elements, mui


class RecipeCard(TypedDict):
    id: str
    title: str
    prep: str
    ingredients: list[str]
    steps: str


def _layout_item_id(item: object) -> str | None:
    if isinstance(item, Mapping):
        identifier = item.get("i")
    else:
        identifier = getattr(item, "i", None)
    return identifier if isinstance(identifier, str) else None


def _get_recipe_layout(recipes: Sequence[RecipeCard]) -> list[object]:
    recipe_ids = {recipe["id"] for recipe in recipes}
    layout = list(st.session_state.get("recipe_card_layout", []))
    layout = [item for item in layout if _layout_item_id(item) in recipe_ids]
    existing_ids = {_layout_item_id(item) for item in layout}

    for index, recipe in enumerate(recipes):
        if recipe["id"] not in existing_ids:
            layout.append(
                dashboard.Item(
                    recipe["id"],
                    (index % 3) * 4,
                    (index // 3) * 4,
                    4,
                    4,
                    minW=3,
                    minH=3,
                )
            )

    st.session_state["recipe_card_layout"] = layout
    return layout


def _save_recipe_layout(updated_layout: list[dict[str, object]]) -> None:
    st.session_state["recipe_card_layout"] = updated_layout


def render_recipe_cards(recipes: Sequence[RecipeCard]) -> None:
    """Render draggable recipe cards from JSON-shaped recipe data."""
    if not recipes:
        st.info("No recipes to display yet.")
        return

    with elements("recipe_board"):
        with dashboard.Grid(
            _get_recipe_layout(recipes),
            onLayoutChange=_save_recipe_layout,
            draggableHandle=".drag-handle",
            cols={"lg": 12, "md": 10, "sm": 6, "xs": 4, "xxs": 2},
            rowHeight=100,
        ):
            for recipe in recipes:
                with mui.Card(
                    key=recipe["id"],
                    sx={
                        "display": "flex",
                        "flexDirection": "column",
                        "height": "100%",
                        "overflow": "hidden",
                        "backgroundColor": "#fffdf8",
                        "border": "1px solid #e6e2d8",
                        "borderRadius": 3,
                        "boxShadow": "0 5px 16px rgba(40, 52, 42, 0.09)",
                        "color": "#2e3931",
                        "transition": "transform 150ms ease, box-shadow 150ms ease",
                        "&:hover": {
                            "transform": "translateY(-2px)",
                            "boxShadow": "0 9px 22px rgba(40, 52, 42, 0.14)",
                        },
                    },
                ):
                    mui.CardHeader(
                        title=recipe["title"],
                        subheader=f"Prep time: {recipe['prep']}",
                        className="drag-handle",
                        titleTypographyProps={
                            "variant": "h6",
                            "sx": {
                                "fontWeight": 700,
                                "lineHeight": 1.2,
                                "color": "#263b2d",
                            },
                        },
                        subheaderTypographyProps={
                            "sx": {
                                "color": "#68766b",
                                "fontSize": "0.8rem",
                                "mt": 0.5,
                            },
                        },
                        sx={
                            "cursor": "grab",
                            "backgroundColor": "#eef3e9",
                            "borderBottom": "1px solid #e0e8dc",
                            "px": 2,
                            "py": 1.75,
                        },
                    )

                    with mui.CardContent(
                        sx={"flex": 1, "overflowY": "auto", "p": 2}
                    ):
                        mui.Typography(
                            "Ingredients",
                            variant="overline",
                            sx={
                                "fontWeight": 700,
                                "letterSpacing": "0.08em",
                                "color": "#55704f",
                                "lineHeight": 1.4,
                            },
                        )
                        with mui.Box(
                            component="ul",
                            sx={
                                "listStyle": "none",
                                "pl": 0,
                                "mt": 0.75,
                                "mb": 2,
                            },
                        ):
                            for ingredient in recipe["ingredients"]:
                                mui.Typography(
                                    ingredient,
                                    component="li",
                                    variant="body2",
                                    sx={
                                        "py": 0.45,
                                        "borderBottom": "1px solid #f0eee8",
                                        "color": "#3e4941",
                                        "lineHeight": 1.35,
                                    },
                                )

                        mui.Typography(
                            "Instructions",
                            variant="overline",
                            sx={
                                "fontWeight": 700,
                                "letterSpacing": "0.08em",
                                "color": "#55704f",
                                "lineHeight": 1.4,
                            },
                        )
                        with mui.Box(
                            sx={
                                "mt": 0.75,
                                "p": 1.25,
                                "borderRadius": 2,
                                "backgroundColor": "#f7f5ee",
                            }
                        ):
                            mui.Typography(
                                recipe["steps"],
                                variant="body2",
                                sx={
                                    "color": "#465148",
                                    "lineHeight": 1.55,
                                },
                            )
