.PHONY: install demo run-live dashboard build-fixtures clean cache-clear test help

help:
	@echo "Targets:"
	@echo "  install         create venv + install deps"
	@echo "  demo            load pre-built fixtures into SQLite (no API key needed)"
	@echo "  run-live        run live pipeline against the seed list (requires ANTHROPIC_API_KEY)"
	@echo "  dashboard       launch Streamlit dashboard"
	@echo "  build-fixtures  regenerate the hand-curated fixtures from scripts/"
	@echo "  test            run pytest"
	@echo "  clean           remove SQLite + CSV outputs"
	@echo "  cache-clear     wipe the agent cache"

install:
	python3 -m venv .venv && \
	. .venv/bin/activate && \
	pip install -r requirements.txt

demo:
	@echo "Loading pre-built fixtures (no Anthropic API key needed)..."
	@. .venv/bin/activate && \
	PYTHONPATH=src python -m curri_icp.cli load-fixtures

run-live:
	@echo "Running live pipeline — requires ANTHROPIC_API_KEY in .env"
	@. .venv/bin/activate && \
	PYTHONPATH=src python -m curri_icp.cli run --limit 30

dashboard:
	@. .venv/bin/activate && \
	PYTHONPATH=src streamlit run streamlit_app.py

build-fixtures:
	@. .venv/bin/activate && \
	PYTHONPATH=src python scripts/build_fixtures.py

clean:
	rm -f data/accounts.db data/accounts.csv

cache-clear:
	rm -rf data/cache/

test:
	@. .venv/bin/activate && \
	PYTHONPATH=src python -m pytest tests/ -v
