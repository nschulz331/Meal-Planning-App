# Generative Meal Planner & Pantry-Diffing Grocery List

A structured meal planning and grocery optimization app built with Python, Streamlit, Pydantic, and the Google Gemini API.

Generates tailored meal plans in controlled batches, tracks pantry inventory from a standardized ingredient catalog to cut redundant grocery purchases, and lays the groundwork for allergy-safe recipe caching, persistent user profiles, and thread-safe background generation.

## Live Demo & Quick Access

- **Hosted App:** [Meal Planning App](https://meal-planning-app-q6u2wi483wf.streamlit.app/)

*(Note: QR code will be added once `v1.0` is deployed.)*

---

## The Problem & Engineering Approach

Most AI recipe tools suffer from three issues: unstructured text outputs that break UI rendering, duplicate suggestions across follow-up requests, and wasted tokens from recalculating ingredients or pricing before the user finalizes their meals.

This project addresses those problems through a structured pipeline:

1. **Strict Schema Validation (Pydantic):** Gemini responses are validated against strict Pydantic schemas (title, description, metadata, ingredients, and instructions) so the UI receives reliable JSON instead of free-form or truncated text.
2. **Controlled Batch Generation & Anti-Duplicate Context:** Requesting meals in smaller batches (e.g., 3 to 5 per call) reduces malformed JSON errors, avoids output-length cutoffs, and limits unnecessary token spend. Follow-up requests can pass existing meal names back into context to avoid duplicate suggestions.
3. **Standardized Pantry Presets & Zero-Parse Diffing:** Users log pre-owned ingredients using a searchable master catalog, preset unit selectors, and quantity inputs rather than free text. Sharing standardized names and units between user inventory and Gemini's Pydantic schemas allows local subtraction without fragile string parsing.
4. **Unique IDs & Safe State Mutations (Planned):** Recipes are tracked by unique identifiers rather than meal names, enabling targeted updates, visibility toggles, and safe deletion guards across Streamlit reruns.
5. **Two-Stage Pricing Separation (Exploratory, `v2.0`):** Location lookup and local store pricing run in a separate pass (`Context 2`) only *after* the user confirms their final meal list, avoiding wasted tokens on discarded recipes.

---

## System Architecture

```text
Current Flow (v0.4)
───────────────────
[User Preferences & Pantry Stock]
              │
              ▼
[Gemini API (ai_service.py)] ──► Pydantic Schema Validation
              │
              ▼
[st.session_state]           ──► Draggable Recipe Cards (recipe_cards.py)


Target Architecture (v0.5 – v1.0)
─────────────────────────────────
[Google OAuth (Streamlit)]   ──► Supabase Profiles (RLS: Allergies, Pantry, Favorites)
              │
              ▼
[Hybrid Planner]             ──► Hard Allergy Filter + Pantry-Match Ranking
    ├── Cache Hit            ──► Shared Supabase Recipe Pool (Zero-Token Reuse)
    └── Cache Miss           ──► Gemini API + Pydantic Validation + Allergy Check
              │
              ▼
[ThreadPoolExecutor]         ──► Pure Background I/O (Returns Futures / Plain Data)
              │
              ▼
[Main Streamlit Thread]      ──► Merges into st.session_state + Shopping List / Focus UI
```

---

## Current Features (`v0.4`)

- Sidebar controls for meal count, dietary preferences, allergies, and optional meal-planning notes
- Searchable preset pantry catalog with quantities and ingredient-specific unit selectors
- Google Gemini API recipe generation with Pydantic JSON validation
- Draggable recipe cards with persistent layout stored in `st.session_state`

## Tech Stack

- **Current (`v0.1 – v0.4`):** Python, Streamlit, Pydantic, Google Gemini API
- **Planned (`v0.6 – v1.0`):** Streamlit built-in Google OAuth (`st.login`), Supabase (PostgreSQL, Row Level Security, recipe caching), `concurrent.futures.ThreadPoolExecutor`

## Project Structure

- `streamlit_app.py`: Streamlit application entry point
- `ai_service.py`: Gemini prompt construction, Pydantic schemas, API calls, and response handling
- `ui_var.py`: Sidebar controls and session-state helpers
- `recipe_cards.py`: Draggable recipe card rendering
- `master_ingredient_list.py`: Preset pantry catalog and ingredient-specific unit options
- `allergen_catalog.json`: Allergen reference catalog
- `recipe_catalog.json`: Editable sample recipe data from the `v0.3` prototype
- `pyproject.toml` / `uv.lock` / `requirements.txt`: Python dependency manifests

---

## Progress & Planned Technical Roadmap

> Each milestone below is scoped as an independent, shippable phase so existing functionality remains stable while new layers are added.

### Completed (`v0.0.1 – v0.4`)

- [x] **v0.0.1:** Repository setup and initial `README.md` architecture documentation.
- [x] **v0.1:** Streamlit layout, `st.session_state` setup, and sidebar controls (meal count, diet, allergies, notes).
- [x] **v0.2:** Searchable preset ingredient catalog (`master_ingredient_list.py`), unit selectors, and pre-owned pantry inventory UI.
- [x] **v0.3:** Draggable recipe cards with persistent layout and sample data (`recipe_catalog.json`).
- [x] **v0.4:** Gemini API integration, Pydantic-validated recipe JSON, and dynamic card population from `ai_service.py`.

### Planned Technical Roadmap (`v0.4.1 – v1.0`)

- [ ] **v0.4.1:** Improve Gemini API error handling and logging; remove unused constants, stale comments, and prototype leftovers; ensure secrets stay ignored in version control.
- [ ] **v0.5:** Strengthen prompts for complete, varied meals and add allergy-safe missing-ingredient shopping lists.
- [ ] **v0.6:** Implement Google OAuth via Streamlit authentication and Supabase-backed persistent profiles for allergies, dietary preferences, pantry items, and favorites.
- [ ] **v0.7:** Design a shared Supabase recipe pool and cache validated Gemini recipes for zero-token reuse on safe matching requests.
- [ ] **v0.8:** Build a hybrid recommendation path that ranks cached recipes by checked pantry ingredients while strictly excluding selected allergens.
- [ ] **v0.9:** Use `ThreadPoolExecutor` strictly for pure background generation or persistence work, returning plain data or futures and merging results into `st.session_state` on the main Streamlit thread (never calling Streamlit UI methods from worker threads).
- [ ] **v1.0:** Add a meal-focus stepper backed by `st.session_state`, individual recipe regeneration, favorites, and preloaded full instructions, followed by end-to-end polish and QR code integration.

### Longer-Term Roadmap: Pricing & Budget Optimization (`v1.1 – v2.0`, Exploratory)

- [ ] **v1.1 – v1.4:** Location/store inputs, confirmed meal-list snapshot serializer (JSON), pricing Pydantic schema, and separate `Context 2` pricing pass.
- [ ] **v1.5 – v1.8:** Re-pricing diff rules, budget cap alerts, store grouping dropdowns, and base unit conversions (e.g., `g` ↔ `kg`, `ml` ↔ `L`).
- [ ] **v1.9 – v2.0:** Local pricing checks, bug fixes, and full release polish.

---

## Architecture & Security Guardrails

These rules govern upcoming roadmap phases before implementation:

- **Key Isolation:** Supabase public/publishable keys (`sb_publishable_...` / legacy `anon`) may be used only in approved client configuration; never expose a secret/service-role key (`sb_secret_...` / legacy `service_role`) or database credential to the browser or git history.
- **Auth & Data Governance:** OAuth and profile persistence require explicit schema, Row Level Security (RLS), migration, privacy, and logout/error-state decisions before implementation.
- **Safe Caching Gate:** Recipes may be written to the shared cache only after both Pydantic validation and hard allergy checks pass.
- **Allergy Enforcement Priority:** Cached recipe ranking by pantry overlap must never override allergen exclusions.
- **Streamlit Thread Safety:** Background workers must never directly mutate Streamlit widgets or `st.session_state`; workers return plain data or futures, and state updates occur exclusively on the main thread.
- **Schema Stability:** Prompt and UI changes preserve the existing recipe JSON shape unless a separate task explicitly approves a schema migration.

---

## Dev Notes: Progress

- **v0.1:** Sidebar controls are live for meal count, dietary preferences, allergies, and optional meal-planning notes (initially display-only).
- **v0.2:** Added pantry selection, quantities, ingredient-specific units, and case-insensitive ingredient search. The preset catalog is currently compact.
- **v0.3 (prototype):** Draggable recipe cards loaded editable sample data from `recipe_catalog.json` with positions persisted in `st.session_state`.
- **v0.4:** Connected the Generate Meals button to Gemini using meal count, allergies, dietary preferences, pantry items, and notes. Responses are validated with Pydantic before replacing sample cards; API keys are read from Streamlit secrets or environment variables.

---

## Local Setup & Installation

1. **Clone the repository:**

   ```bash
   git clone https://github.com/nschulz331/Meal-Planning-App.git
   cd Meal-Planning-App
   ```

2. **Create and activate a virtual environment:**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**

   Create a `.streamlit/secrets.toml` file (or `.env`) in the root directory and add your key:

   ```toml
   GEMINI_API_KEY = "your_api_key_here"
   ```

   *(Alternatively, export `GEMINI_API_KEY` directly in your shell for a one-time local test. Ensure `.streamlit/secrets.toml` and `.env` remain in `.gitignore`.)*

5. **Run the application:**

   ```bash
   streamlit run streamlit_app.py
   ```

## License

Copyright (c) 2026 Nolan Schulz. All rights reserved.  
This is a solo portfolio project—feel free to view the code, but copying, modifying, or redistributing it is not permitted without permission.
