PYTHON ?= python

SOURCE ?= ./llama.cpp
BUILD_DIR ?= ./output

.PHONY: help
help:
	@echo "Targets:"
	@echo "  build      Build llama.cpp with auto detection"
	@echo "  clean      Remove build output"
	@echo "  rebuild    Clean and build"
	@echo "  test       Run unit tests"
	@echo "  lint       Run Ruff"
	@echo "  format     Format source code"

.PHONY: build
build:
	$(PYTHON) build.py \
		--source $(SOURCE) \
		--build-dir $(BUILD_DIR)

.PHONY: clean
clean:
	rm -rf $(BUILD_DIR)

.PHONY: rebuild
rebuild: clean build

.PHONY: test
test:
	pytest

.PHONY: lint
lint:
	ruff check .

.PHONY: format
format:
	ruff format .