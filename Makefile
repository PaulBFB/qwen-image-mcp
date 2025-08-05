# Makefile for Qwen Image MCP

.PHONY: install test format mypy clean help

help: ## Show this help message
	@echo "Qwen Image MCP Development Commands"
	@echo "======================================"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install project in editable mode with dev dependencies
	uv pip install -e ".[dev]"
	uv run pre-commit install

test: ## Run tests with coverage reporting
	uv run pytest tests/ \
		--cov=qwen_image_mcp \
		--cov-report=html:htmlcov \
		--cov-report=term \
		--cov-fail-under=80

test-watch: ## Run tests in watch mode
	uv run pytest-watch tests/ -- -v

format: ## Format code using ruff
	uv run ruff format .
	uv run ruff check . --fix

lint: ## Check code quality without fixing
	uv run ruff check .
	uv run mypy .

mypy: ## Run type checking
	uv run mypy .

clean: ## Clean build artifacts and cache
	rm -rf build/ dist/ .eggs/ *.egg-info/ .coverage htmlcov/ .pytest_cache/ .mypy_cache/ .ruff_cache/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete

build: ## Build distribution packages
	uv build
