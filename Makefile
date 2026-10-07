PKG	=	fly_in
MAP	?=

install:
	uv sync

run:
	uv run -m $(PKG) $(MAP)

debug:
	uv run -m pdb -m $(PKG) $(MAP)

clean:
	rm -rf	.venv .mypy_cache .pytest_cache video/*/
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +

clean-all: clean
	rm -rf video

lint:
	-uv run flake8 $(PKG)
	uv run mypy $(PKG) --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	-uv run flake8 $(PKG)
	uv run mypy $(PKG) --strict

.PHONY: install run debug clean lint lint-strict
