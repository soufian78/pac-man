<<<<<<< HEAD

install:
	@if [ ! -d ".venv" ]; then \
		echo "Creating virtual environment (.venv)..."; \
		python3 -m venv .venv; \
	fi
	@if ls mazegenerator/mazegenerator*.whl 1> /dev/null 2>&1; then \
		echo "Found maze generator wheel. Installing package..."; \
		.venv/bin/pip install mazegenerator/*.whl; \
	else \
		echo "Error: No maze generator .whl file found inside mazegenerator/"; \
		echo "Please place your assigned .whl file in the mazegenerator/ directory before running 'make install'."; \
		exit 1; \
	fi
	# install other dependencies
	.venv/bin/pip install -r requirements.txt

clean:
	rm -rf .venv
	rm -f *.pyc
	rm -rf __pycache__/
	rm -rf .mypy_cache/
	rm -rf ${src_dir}/__pycache__/
	rm -rf ${src_dir}/.mypy_cache/

lint:
	python3 -m flake8 .
	python3 -m mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports \
	 --disallow-untyped-defs --check-untyped-defs

lint-strict:
	python3 -m flake8 .
	python3 -m mypy . --strict

.PHONY: install run debug clean lint lint-strict
=======
install:
	@if [ ! -d ".venv" ]; then \
		echo "Creating virtual environment (.venv)..."; \
		python3 -m venv .venv; \
	fi
	@if ls mazegenerator/mazegenerator*.whl 1> /dev/null 2>&1; then \
		echo "Found maze generator wheel. Installing package..."; \
		.venv/bin/pip install mazegenerator/*.whl; \
	else \
		echo "Error: No maze generator .whl file found inside mazegenerator/"; \
		echo "Please place your assigned .whl file in the mazegenerator/ directory before running 'make install'."; \
		exit 1; \
	fi
	# install other dependencies
	.venv/bin/pip install -r requirements.txt

clean:
	rm -rf .venv
	rm -f *.pyc
	rm -rf __pycache__/
	rm -rf .mypy_cache/
	rm -rf ${src_dir}/__pycache__/
	rm -rf ${src_dir}/.mypy_cache/

lint:
	python3 -m flake8 .
	python3 -m mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports \
	 --disallow-untyped-defs --check-untyped-defs

lint-strict:
	python3 -m flake8 .
	python3 -m mypy . --strict

.PHONY: install run debug clean lint lint-strict
>>>>>>> origin/main
