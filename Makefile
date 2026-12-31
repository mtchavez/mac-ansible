all_dirs = $(shell echo "roles/$(role)/{defaults,files,handlers,library,meta,tasks,templates,vars}")
main_dirs = $(shell echo "roles/$(role)/{defaults,handlers,meta,tasks,vars}")
PLAYBOOK_ARGS?="--diff"

all:
	@./setup

role:
	@if [ "$($@)" = "" ]; then echo "Role is not defined. Pass role=rolename"; exit 1; fi
	@mkdir -p $(all_dirs)
	@touch $(main_dirs)/main.yml
	@for dirname in defaults handlers meta tasks vars; do \
		echo "---\n# $(role) $$dirname\n" > ./roles/$(role)/$$dirname/main.yml ;\
	done

drift:
	@command -v uv >/dev/null || { echo "uv is missing: run ./setup first (or brew install uv)" >&2; exit 1; }
	@uv run --locked --no-dev python drift.py

.PHONY: all, role, drift
