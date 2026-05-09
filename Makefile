.PHONY: help test install clean run-example

help:
	@echo "Dedu - Deduplication Tool"
	@echo ""
	@echo "Available targets:"
	@echo "  make test           - Run test suite"
	@echo "  make install        - Install dedu in development mode"
	@echo "  make clean          - Remove generated files and caches"
	@echo "  make run-example    - Run example usage"
	@echo "  make help           - Show this help message"

test:
	python tests.py

install:
	pip install -e .

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf build/ dist/ *.egg-info/
	rm -rf .pytest_cache/ .coverage htmlcov/

run-example:
	@echo "Example 1: Display help"
	python dedu.py --help
	@echo ""
	@echo "Example 2: Creating test files..."
	mkdir -p example_data
	echo "line1\nline2\nline1\nline3" > example_data/test.txt
	echo "Same content" > example_data/file1.txt
	echo "Same content" > example_data/file2.txt
	echo "Different content" > example_data/file3.txt
	@echo ""
	@echo "Example 3: Remove duplicate lines"
	python dedu.py remove-lines example_data/test.txt
	@echo ""
	@echo "Example 4: Find duplicate files"
	python dedu.py find-files example_data --detailed
	@echo ""
	@echo "Cleaning up example data..."
	rm -rf example_data/
