.PHONY: help setup server-build server-up server-inspect server-down client-run

UV = uv

.DEFAULT_GOAL := help

help:
	@echo "Available commands:"
	@echo ""
	@echo "Environment:"
	@echo "  make setup           Install development environment (uv, dependencies, pre-commit)"
	@echo ""
	@echo "Server:"
	@echo "  make server-build    Build the MCP server Docker image"
	@echo "  make server-up       Build (if needed) and start the MCP server containers"
	@echo "  make server-inspect  Stream MCP server logs for debugging"
	@echo "  make server-down     Stop and remove MCP server containers"
	@echo ""
	@echo "Client:"
	@echo "  make client-run      Run the MCP test client"
	@echo ""

setup:
	@command -v uv >/dev/null 2>&1 || { \
		pipx --version >/dev/null 2>&1 || pip install pipx; \
		pipx install uv; \
	}
	@$(UV) sync --extra dev
	@command -v pre-commit >/dev/null 2>&1 || $(UV) tool install pre-commit --with pre-commit-uv

server-build:
	@docker compose build

server-up:
	@docker compose up -d --build

server-inspect:
	@docker compose logs -f

server-down:
	@docker compose down

client-run:
	@$(UV) run python scripts/client.py
