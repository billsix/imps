SHELL  := /bin/bash
CONTAINER_CMD ?= $(shell command -v podman >/dev/null 2>&1 && echo podman || echo docker)
IMAGE  := dash-builder:latest
# Repo part of IMAGE (drops ":tag"), for the export tarball name.
IMAGE_BASE := $(firstword $(subst :, ,$(IMAGE)))
# The imps-managed upstream checkout (created by fetch.sh, patched by apply.sh).
# `make build` compiles whatever state the checkout is in — normally the pin
# with the comment-only doc series applied.
SRC    := $(CURDIR)/checkout
NPROC  := $(shell nproc)

# Extra flags for every container `run` (never `build`). Auto-set when running
# nested inside a runClaudeInContainer/runCrushInContainer sandbox (which
# exports NESTED_PODMAN=1); empty — and byte-identical behavior — on a host.
# Only where the cgroup tree is read-only (an older host stack); elsewhere a nested run keeps
# its cgroup, so --memory, --cpus, --pids-limit and podman stats work.
PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),$(if $(shell test -w /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))

# --userns=keep-id maps the host UID in so bind-mounted files stay writable
# under rootless podman; omitted nested (no subordinate IDs there).
USERNS_FLAG ?= $(if $(filter 1,$(NESTED_PODMAN)),,--userns=keep-id)

# Shared run block for `shell`/`shell-exec` so they cannot diverge. :z relabels
# the bind mount for SELinux (harmless without it).
SHELL_RUN_FLAGS = --rm $(PODMAN_RUN_FLAGS) \
        -v $(SRC):/src:z \
        $(USERNS_FLAG) \
        -e HOME=/tmp \
        $(IMAGE)

# The payload `shell-exec` hands bash: cwd pinned to the mount, then CMD or SCRIPT.
SHELL_EXEC_ARGS = -c 'cd /src && $(if $(CMD),$(CMD),exec bash $(SCRIPT))'

# First line of a target that runs in the image and must not build it: say what
# to run when the image is absent.
REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(IMAGE) || \
	{ echo "no '$(IMAGE)' image: run 'make image' first"; exit 2; }

.PHONY: help fetch apply image image-export image-import build check-comment-only \
        shell shell-exec clean distclean

# Lists each target whose line carries a "## description" comment, such as
# "image: ## Build the image". The pattern matches a target name (letters, digits,
# "_", "-") and a colon, then "## " and the text; awk splits each match at
# ":...## " into the name and the description.
help:  ## Show this help
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

fetch:  ## Clone dash into checkout/ and detach at the pin
	./fetch.sh

apply:  ## git am the comment-only doc streams onto the pinned checkout
	./apply.sh

image:  ## Build the Fedora-45 dash build-toolchain image
	$(CONTAINER_CMD) build -t $(IMAGE) -f Dockerfile .

image-export:  ## Save the built image to a timestamped tar here
	$(CONTAINER_CMD) save $(IMAGE) -o $(IMAGE_BASE)-$(shell date +%m-%d-%Y_%H-%M-%S).tar

image-import:  ## Load an image tar: make image-import FILE=foo.tar
	@test -n "$(FILE)" || { echo 'usage: make image-import FILE=foo.tar' >&2; exit 1; }
	$(CONTAINER_CMD) load -i $(FILE)

# Compile the checkout in-tree (autotools: autogen → configure → make). Fetches
# first if the checkout is missing. Proves the source (pinned, or with the doc
# series applied) still builds.
build: image  ## Compile the dash checkout in the container (autotools)
	@[ -d $(SRC) ] || ./fetch.sh
	$(CONTAINER_CMD) run $(SHELL_RUN_FLAGS) bash -c '\
		set -euxo pipefail; \
		cd /src; \
		./autogen.sh; \
		./configure; \
		make -j$(NPROC); \
		./src/dash -c "echo dash built: \$$0 works"; \
	'

# Prove the doc-comment / doc-region streams change nothing the compiler sees,
# via the SHARED, family-agnostic gate at the repo root. It discovers this
# project, reads patches/LANG (dash → c) and dispatches to tools/
# prove_comment_only.sh (gcc -fpreprocessed). Pure git + gcc — runs on the host,
# needs no build/container, so no `image` prerequisite. (The local
# ./check_comment_only.sh is a thin shim to the same entry point.)
check-comment-only:  ## Prove patches/docs + patches/book are comment-only (host)
	../../tools/check_comment_only_streams.sh dash

shell: image  ## Interactive shell in the build container
	$(CONTAINER_CMD) run -it $(SHELL_RUN_FLAGS) bash

# Batch twin of `shell`: run a command/script in the same env and exit. It runs
# in /src (the checkout), so SCRIPT is a path under it.
#   make shell-exec CMD='./configure'
#   make shell-exec SCRIPT=some/script.sh
# No prerequisites, so a runner never rebuilds the image as a side effect;
# REQUIRE_IMAGE names the command to run when the image is absent.
shell-exec:  ## Run CMD=... or SCRIPT=... in the build container, non-interactively
	$(if $(strip $(SCRIPT)$(CMD)),,$(error usage: make shell-exec CMD='...' | SCRIPT=<path under checkout/>))
	$(REQUIRE_IMAGE)
	$(CONTAINER_CMD) run $(SHELL_RUN_FLAGS) bash $(SHELL_EXEC_ARGS)

clean:  ## Remove the autotools build artifacts from the checkout
	-@[ -d $(SRC) ] && $(MAKE) -C $(SRC) distclean 2>/dev/null || true
	-rm -f $(SRC)/configure $(SRC)/config.status $(SRC)/config.log

distclean: clean  ## clean + remove the podman image
	-$(CONTAINER_CMD) rmi -f $(IMAGE)
