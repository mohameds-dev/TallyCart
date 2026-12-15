# TallyCart

Receipt analysis, product price tracking, and shopping cart optimization backend.

## Project Structure

- `logic/` — plain Python business logic with no Django dependency:
  - `agent_runner/` — lightweight bounded-concurrency CLI subprocess adapter (`claude`, `agy`) using `asyncio.create_subprocess_exec` + `asyncio.Semaphore` + process-group cleanup.
  - `receipt_parsing/` — Pydantic receipt schema, context/prompt builder, JSON extraction, accuracy scoring, and agentic receipt pipeline.
  - `image_tools/` — OpenCV image enhancement helpers (`enhance_text`, `enhance_receipt_file`).
  - `catalog_pricing/` — CSV price normalization.
  - `geo/`, `product_matching/`, `cart_optimizer/` — cart optimization logic.
- `server/` — thin Django + DRF persistence and API layer (`products`, `shops`, `receipts`, `orders`, `cart`, `core`).
- `scripts/` — CLI helpers (`enhance_text.py`, `run_agent_pipeline.py`, `score_against_ground_truth.py`).

## Local Development

Requires [uv](https://docs.astral.sh/uv/) and Python 3.11.

```bash
uv run paver setup       # uv sync + migrate
uv run paver runserver   # start the Django dev server
uv run paver test        # run Django tests and logic/ pytest suite
uv run paver clean       # remove coverage files and Python/test caches
uv run paver --help      # list all available tasks
```
