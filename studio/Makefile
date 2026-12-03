# studio: rebuild the showcase and run checks. Network steps (fetch) need the sandbox off.
.PHONY: setup fetch showcase test all

setup:
	uv sync

fetch:
	bash scripts/fetch-soundfont.sh --all
	bash scripts/fetch-sources.sh

showcase:
	uv run studio gallery showcase/showcase.jsonl --site showcase/site.json --out out/showcase/index.html

test:
	uv run pytest -q

all: setup fetch showcase test
