.DEFAULT_GOAL := help
CONTAINER_CMD ?= $(shell command -v podman >/dev/null 2>&1 && echo podman || echo docker)
CONTAINER_NAME = gzdoombook

# Auto-set when running nested inside a runClaudeInContainer/runCrushInContainer
# sandbox (which exports NESTED_PODMAN=1); empty on a normal host.
# Only where the cgroup tree is read-only (an older host stack); elsewhere a nested run keeps
# its cgroup, so --memory, --cpus, --pids-limit and podman stats work.
PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),$(if $(shell test -w /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))

# The book's docs `literalinclude` ../checkout/gzdoom source, so we mount the
# whole games/gzdoom dir (parent) — both book/ and checkout/ must be visible
# under one root for the relative paths to resolve.
PARENT := $(shell cd .. && pwd)
SHELL_RUN_FLAGS = --rm $(PODMAN_RUN_FLAGS) -v $(PARENT):/work:Z -w /work/book

# The payload `shell-exec` hands shell.sh: cwd pinned to book/, then CMD or SCRIPT.
SHELL_EXEC_ARGS = -c 'cd /work/book && $(if $(CMD),$(CMD),exec bash $(SCRIPT))'

# First line of a target that runs in the image and must not build it: say what
# to run when the image is absent.
REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(CONTAINER_NAME) || \
	{ echo "no '$(CONTAINER_NAME)' image: run 'make image' first"; exit 2; }

image: ## Build the podman image for the book toolchain
	$(CONTAINER_CMD) build -t $(CONTAINER_NAME) .

html: image ## Build HTML into output/html
	$(CONTAINER_CMD) run $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /usr/local/bin/build.sh html

epub: image ## Build EPUB into output/epub
	$(CONTAINER_CMD) run $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /usr/local/bin/build.sh epub

pdf: image ## Build PDF (LuaLaTeX) into output/latex
	$(CONTAINER_CMD) run $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /usr/local/bin/build.sh pdf

all: html epub pdf ## Build all three formats

shell: image ## Interactive shell in the book build env
	$(CONTAINER_CMD) run -it $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /usr/local/bin/shell.sh

# No prerequisites, so a runner never rebuilds the image as a side effect;
# REQUIRE_IMAGE names the command to run when the image is absent.
shell-exec: ## Batch: make shell-exec CMD='...' | SCRIPT=<path under book/>  (no TTY)
	$(if $(strip $(CMD)$(SCRIPT)),,$(error usage: make shell-exec CMD='...' | SCRIPT=<path under book/>))
	$(REQUIRE_IMAGE)
	$(CONTAINER_CMD) run $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /usr/local/bin/shell.sh $(SHELL_EXEC_ARGS)

clean: ## Remove built output
	rm -rf output docs/_build

# Lists each target whose line carries a "## description" comment, such as
# "image: ## Build the image". The pattern matches a target name (letters, digits,
# "_", "-") and a colon, then "## " and the text; awk splits each match at
# ":...## " into the name and the description.
help:
	@grep --extended-regexp '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-16s\033[0m %s\n", $$1, $$2}'

.PHONY: image html epub pdf all shell shell-exec clean help
