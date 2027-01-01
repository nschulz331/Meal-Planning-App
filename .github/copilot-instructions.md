# GitHub Copilot Instructions

## Repository scope

- This repository is a Python 3.14 Streamlit meal-planning app.
- The current UI entry point is `streamlit_app.py`.
- Gemini integration belongs in `ai_service.py`.
- Sidebar controls and session-state helpers belong in `ui_var.py`.
- Keep changes focused on the task requested. Do not bundle unrelated
  features or future roadmap work into one change.

## Planned technical roadmap

Treat these as future phases, not current implementation. Implement one
phase per explicit task and avoid combining multiple phases.

- v0.45: improve Gemini API error handling and logging; remove unused constants,
  stale comments, and prototype leftovers; keep secrets ignored.
- v0.5: strengthen prompts for complete, varied meals and add allergy-safe
  missing-ingredient shopping lists.
- v0.6: plan Google OAuth with Streamlit authentication and Supabase-backed
  persistent profiles for allergies, dietary preferences, pantry items, and
  favorites.
- v0.7: design a shared Supabase recipe pool and cache validated Gemini
  recipes for zero-token reuse on safe matching requests.
- v0.8: build a hybrid recommendation path that ranks cached recipes by
  checked pantry ingredients while strictly excluding selected allergens.
- v0.9: use `ThreadPoolExecutor` only for pure background generation or
  persistence work, then merge results into `st.session_state` on the main
  Streamlit thread. Never call Streamlit UI methods from worker threads.
- v1.0: add a meal-focus stepper backed by `st.session_state`, individual
  regeneration, favorites, and preloaded full instructions.

### Future architecture rules

- Supabase public keys may be used only in approved client configuration;
  never expose a service-role key or database credential to the browser.
- OAuth and profile persistence require explicit schema, RLS, migration,
  privacy, and logout/error-state decisions before implementation.
- Recipe caching is allowed only after Pydantic validation and hard allergy
  checks pass.
- Cached recipe ranking must never override allergy exclusions.
- Background workers must not directly mutate Streamlit widgets or session
  state. Return plain data or futures and update state in the main thread.
- Prompt and UI changes should preserve the existing recipe JSON shape unless
  a separate task explicitly approves a schema migration.
- Do not add future roadmap features to v0.45 cleanup.

## v0.45 guardrails

- Prioritize precise cleanup and bug fixes over new architecture.
- Do not implement Supabase, OAuth, persistent profiles, shared recipe
  caching, background preloading, meal steppers, or shopping-list features
  unless the user explicitly requests that feature in a separate task.
- Do not add `ThreadPoolExecutor` or other background work unless it is
  explicitly requested and designed with Streamlit's main-thread UI rules.
- Keep Streamlit UI calls in the main Streamlit execution thread.
- Keep secrets out of source, logs, documentation examples, and commits.
- Read `GEMINI_API_KEY` from the environment or Streamlit secrets.
- Preserve allergy safety: generated or cached recipes must never contain
  allergens explicitly selected by the user.

## Code and validation

- Preserve Pydantic validation and the existing recipe JSON shape.
- Prefer small, explicit helpers over large rewrites.
- Add comments only where behavior or intent is not obvious.
- Update directly related documentation when setup or behavior changes.
- Run the smallest relevant syntax or test check after editing.
