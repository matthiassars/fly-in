PYTHON			:=	python3
PYTHON_FILES	:=	fly-in.py

APP				:=	fly-in.py

install:

run:
	$(PYTHON) $(APP) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(APP) $(CONFIG)

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache build mazegen.egg-info

lint:
	-flake8 $(PYTHON_FILES)
	mypy $(PYTHON_FILES) --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	-flake8 $(PYTHON_FILES)
	mypy $(PYTHON_FILES) --strict

.PHONY: install run debug package clean lint lint-strict
