# AI Travel Planner

Comprehensive README for the AI-Powered Travel Planner. This project is a Streamlit app that integrates flight search (SerpAPI) and AI agents (agno) to produce personalized itineraries.

**Status**: Modularized — the original single-file app (`termp.py`) was split into focused modules while preserving the Streamlit UI and behavior.

**Contents**
- `termp.py` — Streamlit UI entrypoint (unchanged UI; orchestration updated to import modules)
- `config.py` — environment and configuration helpers (loads `.env` and exposes `get_serpapi_key()` / `get_google_api_key()`)
- `utils.py` — pure helpers (datetime formatting, packing list, IATA validation)
- `flights.py` — SerpAPI wrappers: `build_search_params()`, `safe_search_get()`, `fetch_flights()`, `extract_cheapest_flights()`, `get_booking_link()`
- `agents.py` — AGNO Agent constructors and `run_agent()` wrapper for safe agent execution
- `.env.example` — example environment variables file (copy to `.env` and populate keys)
- `pyproject.toml` — project metadata and dependencies

**Architecture Overview**

The project follows a separation-of-concerns modular structure:

- UI Layer (`termp.py`)
  - Responsible only for user interaction: page layout, inputs, sidebars, CSS and result rendering.
  - Delegates network and agent tasks to service modules under the hood so the UI remains identical to the original app.

- Service Layer
  - `flights.py`: encapsulates all interaction with SerpAPI (Google Flights). Provides a safe, retrying wrapper around the HTTP calls and helpers to extract/format flight options and build booking links.
  - `agents.py`: builds AGNO `Agent` instances (Researcher, Planner, Hotel & Restaurant Finder) and exposes `run_agent()` for controlled execution with error-handling.

- Utility & Config
  - `utils.py`: helpers for formatting and validation used by the UI.
  - `config.py`: central place for API keys and constants (`DEFAULT_CURRENCY`). Uses `python-dotenv` to load environment variables from `.env`.

Textual Diagram

User (Browser) -> Streamlit UI (`termp.py`) -> [flights.py, agents.py, utils.py, config.py] -> External APIs (SerpAPI, AGNO/Gemini)

Security & Keys
- Do NOT commit real API keys. Remove or rotate keys if committed.
- Use `.env` (copy from `.env.example`) and set `SERPAPI_KEY` and `GOOGLE_API_KEY` there.
- `config.py` reads these keys via `python-dotenv` and exposes accessors.

Setup & Run

1. Create `.env` from `.env.example` and populate keys:

```env
SERPAPI_KEY=your_serpapi_key_here
GOOGLE_API_KEY=your_google_api_key_here
```

2. Install dependencies (recommended in a virtual environment):

```bash
python -m pip install -r requirements.txt
# Or via pyproject.toml tooling / pip:
python -m pip install python-dotenv serpapi streamlit agno
```

3. Run the Streamlit app (UI preserved in `termp.py`):

```bash
streamlit run termp.py
```

Notes about dependencies
- See `pyproject.toml` for the initial dependency list. Ensure `agno` (the agent package used) is installed and matches the version compatible with the project's AGNO API.
- If you use Poetry or pip-tools, adapt the install commands accordingly.

Development notes
- The UI code in `termp.py` was kept intact so that user experience remains unchanged. All heavy-lifting was moved into modules.
- Network calls and agent invocations are wrapping exceptions and include mild retry behavior in `flights.py` and `agents.py`.
- If you need background execution (to avoid blocking Streamlit UI for very long agent calls), consider offloading agent work to a background worker (Celery, RQ) or using `st.experimental_singleton`/`st.cache_data` patterns to cache results.

Testing
- Unit test suggestions:
  - `flights.py`: test `build_search_params()` and `extract_cheapest_flights()` with sample fixtures.
  - `agents.py`: mock `Agent.run()` responses to test `run_agent()` wrapper behavior.
  - `utils.py`: test `format_datetime()` and `validate_iata()`.

Next steps & TODOs
- Add `requirements.txt` or update `pyproject.toml` with pinned versions for reproducible installs.
- Add CI checks to ensure no API keys are committed and to run unit tests.
- Consider moving the Streamlit entry to `app.py` and leaving `termp.py` as a compatibility shim if desired.

Contact / Maintainers
- Project maintained locally in this workspace (`c:\Users\innov\Desktop\Project\travel_planner`).
- Uses uv for package management and Agno for agent orchestration.

---

If you want, I can also:
- Add `requirements.txt` with pinned versions.
- Move the Streamlit entrypoint to a new `app.py` while keeping `termp.py` as a thin launcher.
- Add a simple test harness and a Makefile.
