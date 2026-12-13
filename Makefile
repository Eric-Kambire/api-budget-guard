# Common project tasks. Run `make help` to list targets.
# contrib-pipeline:makefile

.PHONY: help test lint build clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-10s %s\n", $$1, $$2}'

test: ## Run the test suite
	@echo "TODO: add test command"

lint: ## Run linters
	@echo "TODO: add lint command"

build: ## Build the project
	@echo "TODO: add build command"

clean: ## Remove build artifacts
	rm -rf build dist
