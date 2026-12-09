.PHONY: start run help status logs stop

start:
	@./scripts/dev-start.sh

run: start

help:
	@printf '%s\n' 'make start  Start missing Compose services, wait for readiness, then run the API and web app.' 'make run    Alias for make start.' 'make status Show Compose service status.' 'make logs   Follow MongoDB and Qdrant logs.' 'make stop   Stop MongoDB and Qdrant without removing containers or volumes.'

status:
	@docker compose ps mongodb qdrant

logs:
	@docker compose logs -f mongodb qdrant

stop:
	@docker compose stop mongodb qdrant
