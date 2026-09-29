PKG	=	fly_in
MAP	?=

install:
	uv sync

run:
	uv run -m $(PKG) $(MAP)

debug:
	uv run -m pdb -m $(PKG) $(MAP)

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf	.venv .mypy_cache .pytest_cache media/*/

lint:
	-flake8 $(PKG)
	mypy $(PKG) --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	-flake8 $(PKG)
	mypy $(PKG) --strict

.PHONY: install run debug clean lint lint-strict
