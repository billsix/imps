SHELL          := /bin/bash
CONTAINER_CMD  ?= $(shell command -v podman >/dev/null 2>&1 && echo podman || echo docker)
CONTAINER_NAME := ripgrep-doc-builder
IMAGE          := $(CONTAINER_NAME):latest
# The carrier dir (this repo folder) is mounted here; the checkout, patches and
# scripts all live under it, so fetch/apply/build/check all resolve.
REPO_MOUNT     := /ripgrep

.DEFAULT_GOAL := help

# Extra flags for every container `run` (never `build`). Auto-set when running
# nested inside a runClaudeInContainer/runCrushInContainer sandbox (which
# exports NESTED_PODMAN=1); empty — and byte-identical behavior — on a host.
# Only where the cgroup tree is read-only (an older host stack); elsewhere a nested run keeps
# its cgroup, so --memory, --cpus, --pids-limit and podman stats work.
PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),$(if $(shell test -w /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))

# The whole mount/flag block shared by `shell` and `shell-exec` so the two
# cannot drift. :z relabels the bind mount for SELinux (harmless without it).
SHELL_RUN_FLAGS = --rm $(PODMAN_RUN_FLAGS) \
        -v $(CURDIR):$(REPO_MOUNT):z \
        -e HOME=/tmp \
        $(IMAGE)

# The payload `shell-exec` hands bash: cwd pinned to the mount, then CMD or SCRIPT.
SHELL_EXEC_ARGS = -c 'cd $(REPO_MOUNT) && $(if $(CMD),$(CMD),exec bash $(SCRIPT))'

# First line of a target that runs in the image and must not build it: say what
# to run when the image is absent.
REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(IMAGE) || \
	{ echo "no '$(IMAGE)' image: run 'make image' first"; exit 2; }

.PHONY: help fetch apply image build check-comment-only shell shell-exec \
        image-export image-import clean

# Lists each target whose line carries a "## description" comment, such as
# "image: ## Build the image". The pattern matches a target name (letters, digits,
# "_", "-") and a colon, then "## " and the text; awk splits each match at
# ":...## " into the name and the description.
help:  ## Show this help.
	@grep --extended-regexp '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

fetch:  ## Clone ripgrep into checkout/ and detach at the pinned tag (host).
	./fetch.sh

apply:  ## git am the comment-only patch streams onto the checkout (host).
	./apply.sh

image:  ## Build the Fedora-45 + Rust builder image.
	$(CONTAINER_CMD) build -t $(IMAGE) -f Dockerfile .

# Compile the checkout inside the container, OFFLINE against the Cargo registry
# cache baked into the image at build time (see the Dockerfile warm step).
# --offline forces cargo to resolve only from the baked CARGO_HOME (=/opt/cargo-
# cache, from the image ENV), so this proves the exported image is
# offline-self-contained: a cache miss fails loudly instead of silently reaching
# crates.io. Only ripgrep's own source is (re)built here, from the bind mount.
build: image  ## cargo build the checkout in the container, OFFLINE (baked deps).
	@[ -d checkout ] || ./fetch.sh
	$(CONTAINER_CMD) run $(SHELL_RUN_FLAGS) \
	    bash -c 'cd $(REPO_MOUNT)/checkout && cargo build --offline'

# The docs-only family gate, via the SHARED, family-agnostic entry point at the
# repo root. It discovers this project, reads patches/LANG (ripgrep → rust) and
# dispatches to tools/prove_comment_only_strip.py --lang rust (the Rust-aware
# comment stripper). Pure git + python3 — runs on the HOST, no container: the
# shared tools/ live above this carrier and are not mounted into the builder
# image. (`make build` is the separate "still compiles" check.)
check-comment-only:  ## Prove the docs stream is comment-only (host: git + python3).
	@[ -d checkout ] || { ./fetch.sh && ./apply.sh; }
	../../tools/check_comment_only_streams.sh ripgrep

shell: image  ## Interactive shell in the builder container (repo at /ripgrep).
	$(CONTAINER_CMD) run -it $(SHELL_RUN_FLAGS) bash

# Batch twin of `shell`: run a repo-relative SCRIPT or an inline CMD in the same
# container environment, no TTY. No prerequisites, so a runner never rebuilds
# the image or rewrites the tree as a side effect; REQUIRE_IMAGE names the
# command to run when the image is absent.
shell-exec:  ## Run SCRIPT=<path> or CMD='...' in the container, no TTY.
	$(if $(strip $(SCRIPT)$(CMD)),,$(error usage: make shell-exec SCRIPT=<repo-relative path> | CMD='...'))
	$(REQUIRE_IMAGE)
	$(CONTAINER_CMD) run $(SHELL_RUN_FLAGS) bash $(SHELL_EXEC_ARGS)

image-export:  ## Save the builder image to a timestamped tar here.
	$(CONTAINER_CMD) save $(CONTAINER_NAME) -o $(CONTAINER_NAME)-$(shell date +%m-%d-%Y_%H-%M-%S).tar

image-import:  ## Load an image tar: make image-import FILE=foo.tar
	@test -n "$(FILE)" || { echo 'usage: make image-import FILE=foo.tar' >&2; exit 1; }
	$(CONTAINER_CMD) load -i $(FILE)

clean:  ## Remove the checkout's build output (keeps the checkout + patches).
	rm -rf checkout/target
