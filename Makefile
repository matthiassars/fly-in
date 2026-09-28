APP_DIR	:=	fly_in
APP		:=	fly_in.py

install:
	uv add manim
	uv add webcolors

run:
	uv run $(APP)

debug:

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf .mypy_cache
	rm -rf .pytest_cache
	rm -rf .venv
	rm -rf media

lint:
	-flake8 $(APP_DIR)/*.py
	mypy $(APP_DIR)/*.py --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	-flake8 $(APP_DIR)/*.py
	mypy $(APP_DIR)/*.py --strict

.PHONY: install run debug package clean lint lint-strict
