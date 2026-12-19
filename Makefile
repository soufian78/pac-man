name = pac-man.py
config_file = ./config.json
src_dir = ./src


install:
	@if [ ! -d ".venv" ]; then \
		echo "Creating virtual environment (.venv)..."; \
		python3 -m venv .venv; \
	fi
	@if ls mazegenerator-00001/mazegenerator*.whl 1> /dev/null 2>&1; then \
		echo "Found maze generator wheel. Installing package..."; \
		.venv/bin/pip install mazegenerator-00001/*.whl; \
	else \
		echo "Error: No maze generator .whl file found inside mazegenerator-00001/"; \
		echo "Please place your assigned .whl file in the mazegenerator-00001/ directory before running 'make install'."; \
		exit 1; \
	fi
	# install other dependencies
	.venv/bin/pip install -r requirements.txt

run:
	.venv/bin/python3 $(name) $(config_file)

debug:
	.venv/bin/python3 -m pdb $(name) $(config_file)

clean:
	rm -rf .venv
	rm -rf .pytest_cache
	rm -f *.pyc
	rm -rf __pycache__/
	rm -rf .mypy_cache/
	rm -rf ${src_dir}/__pycache__/
	rm -rf ${src_dir}/.mypy_cache/
	rm -rf build

lint:
	python3 -m flake8 .
	python3 -m mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports \
	 --disallow-untyped-defs --check-untyped-defs

lint-strict:
	python3 -m flake8 .
	python3 -m mypy . --strict

package:
	.venv/bin/python3 -m pip install pyinstaller
	.venv/bin/pyinstaller pac-man.spec
	cp pac-man.sh dist/pac-man/pac-man.sh
	cp config.json dist/pac-man/config.json
	cp PLAYER_README.txt dist/pac-man/README.txt


.PHONY: install run debug clean lint lint-strict package
