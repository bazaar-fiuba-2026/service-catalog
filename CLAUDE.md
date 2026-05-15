# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

All commands run inside Docker via `make`:

```bash
make up            # Build and start app + PostgreSQL (API at http://localhost:8080)
make down          # Stop and remove containers and volumes
make test          # Run unit + integration tests
make format        # Auto-format with Ruff
make format-check  # Check formatting without modifying files
```

To run a single test:
```bash
docker compose run --rm --build -e PYTHONPATH=/app app pytest src/test/integration_tests/test_products_integration.py::TestProductsIntegration::test_name -v
```

## Environment

Copy `.env-example` to `.env` before first run. The app expects a PostgreSQL instance (configured via `DATABASE_*` vars). In Docker Compose, the `postgres` service handles this automatically.

## Architecture

This is a FastAPI microservice for product catalog management (eCommerce). It follows a strict **package-by-layer** structure:

```
src/main/
  app.py                     # FastAPI app init, middleware, exception handlers
  controller/                # HTTP request handlers (FastAPI routes + Depends injection)
  service/                   # Business logic; service/model/ holds the domain model
  repository/                # Raw SQL via psycopg2; no ORM
  repository/queries/product/ # .sql files loaded at runtime
  errors_middleware/         # RFC 7807-compliant error responses
  validations_middleware/    # RequireJsonContentTypeMiddleware for POST/PUT
  utils/                     # Logger (loguru), constants, round_up_2() price helper
```

**Key patterns:**
- **DTOs**: Separate Pydantic models for request, response, and domain layers. Response DTOs have static `from_()` methods to construct from domain models.
- **No ORM**: SQL queries live in `.sql` files under `repository/queries/`, loaded at runtime via `db_utils`.
- **Dependency injection**: `ProductsService` injected into controller via FastAPI `Depends()`.
- **Error handling**: Custom exceptions (`BadRequestException`, `NotFoundError`) caught by middleware and returned as RFC 7807 problem details.

## Testing

- **Unit tests** (`src/test/unit_tests/`): Test `ProductsService` with mocked repository via `pytest-mock`.
- **Integration tests** (`src/test/integration_tests/`): Full HTTP stack using `httpx.TestClient`; run against a separate `sandbox` PostgreSQL database. A `clean_database` autouse fixture truncates tables before each test.

## Business Rules

- `price` must be > 0 and is rounded up to 2 decimal places via `round_up_2()`.
- `seller_id` must be a non-empty string (booleans and bare numbers are rejected by validators).
- `title` and `description` cannot be empty strings.
- On create, the product has no images (`images: []` until the first upload). Images are added via `PATCH /products/{id}/image` (multipart: one or more `files`), stored in Supabase and recorded in `product_images` with a `display_order` (non-negative integer; `0` is the catalog cover). New uploads are appended after the current last position. Reorder all images with `PATCH /products/{id}/images/reorder` (JSON body `image_ids`: full permutation). Total images per product are capped by `MAX_PRODUCT_IMAGES` (default 5). You cannot remove the last image, nor delete the image at `display_order` 0 without reordering first so another image becomes `0`.

## CI/CD

GitHub Actions (`.github/workflows/tests.yml`) runs on push/PR to `main` and `develop`:
- `lint`: Ruff format check
- `test`: pytest with coverage; badge pushed to gist on `main`
