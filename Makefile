SHELL := /bin/bash
PWD := $(shell pwd)

default: up

all:

up:
	docker compose up --build
.PHONY: up

down:
	docker compose stop
	docker compose down -v
.PHONY: down

test:
	docker compose run --rm --build -e PYTHONPATH=/app app pytest src/test/unit_tests src/test/integration_tests -v
.PHONY: test

test-cov:
	docker compose run --rm --build -e PYTHONPATH=/app app pytest src/test/unit_tests -v --cov=src/main --cov-report=term-missing
.PHONY: test-cov

format:
	docker compose run --rm --build -e PYTHONPATH=/app app ruff format src
.PHONY: format

format-check:
	docker compose run --rm --build -e PYTHONPATH=/app app ruff format --check src
.PHONY: format-check

format-diff:
	-docker compose run --rm --build -e PYTHONPATH=/app app ruff format --check --diff src
.PHONY: format-diff
