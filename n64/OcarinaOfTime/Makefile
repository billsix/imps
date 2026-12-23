SHELL  := /bin/bash
CONTAINER_CMD ?= $(shell command -v podman >/dev/null 2>&1 && echo podman || echo docker)
IMAGE  := soh-builder:latest
# Repo part of IMAGE (drops the ":tag"), used for the export tarball filename.
IMAGE_BASE := $(firstword $(subst :, ,$(IMAGE)))
# The imps-managed upstream checkout (created by fetch.sh, patched by apply.sh).
# `make build` compiles whatever state the checkout is in — normally the pin
# with the patch series applied.
SRC    := $(CURDIR)/Shipwright
OUT    := $(CURDIR)/out
# Working directory for `make run` — the same runDir/ the host run.sh uses, so
# saves/config/oot.o2r are shared; `make clean` does NOT wipe it.
RUN_DIR := $(CURDIR)/runDir
NPROC  := $(shell nproc)

# Extra flags for every container `run`. Auto-set when running nested inside a
# runClaudeInContainer/runCrushInContainer sandbox (which exports
# NESTED_PODMAN=1); empty — and byte-identical behavior — on a normal host.
# Only where the cgroup tree is read-only (an older host stack); elsewhere a nested run keeps
# its cgroup, so --memory, --cpus, --pids-limit and podman stats work.
PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),$(if $(shell test -w /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))

# --userns=keep-id maps your host UID into the container so bind-mounted files
# stay writable under rootless podman. Inside the nested sandbox
# (NESTED_PODMAN=1) there are no subordinate IDs for keep-id to build its user
# namespace from — and the inner root already matches the mount owner — so the
# flag is omitted there. On a normal host: keep-id, byte-identical to before.
USERNS_FLAG ?= $(if $(filter 1,$(NESTED_PODMAN)),,--userns=keep-id)

# The mount/flag block shared by every container run, `shell` and `shell-exec`
# included, so the interactive and batch paths cannot drift.
# :z relabels the bind mount for SELinux (Fedora). Harmless without SELinux.
SHELL_RUN_FLAGS = --rm $(PODMAN_RUN_FLAGS) \
        -v $(SRC):/src:z \
        -v $(OUT):/out:z \
        $(USERNS_FLAG) \
        -e HOME=/tmp \
        $(IMAGE)
PODMAN_RUN = $(CONTAINER_CMD) run $(SHELL_RUN_FLAGS)

# The payload `shell-exec` hands bash: cwd pinned to the checkout, then CMD or
# SCRIPT (a path under the checkout).
SHELL_EXEC_ARGS = -c 'cd /src && $(if $(CMD),$(CMD),exec bash $(SCRIPT))'

# First line of a target that runs in the image and must not build it: say what
# to run when the image is absent.
REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(IMAGE) || \
	{ echo "no '$(IMAGE)' image: run 'make image' first"; exit 2; }

.PHONY: help image image-export image-import build appimage run shell shell-exec clean distclean

help:
	@echo "Targets:"
	@echo "  make image     - build the Podman image (ubuntu 22.04 CI mirror)"
	@echo "  make image-export - save the built image to a timestamped tar here"
	@echo "  make image-import - load an image tar: make image-import FILE=foo.tar"
	@echo "  make build     - compile soh inside the container (incl. soh.o2r)"
	@echo "  make appimage  - produce out/soh.appimage"
	@echo "  make run       - run out/soh.appimage from runDir/"
	@echo "  make shell     - interactive shell in the build container"
	@echo "  make shell-exec CMD=... | SCRIPT=... - the same, batch (no TTY)"
	@echo "  make clean     - wipe the container build dir and out/"
	@echo "  make distclean - clean + remove the Podman image"

# The build CONTEXT is the checkout, because the Dockerfile bind-mounts
# linux-build-deps/apt.txt out of it (context-relative path).  Fetch first if
# the checkout is missing.
image:
	@[ -d $(SRC) ] || ./fetch.sh
	$(CONTAINER_CMD) build -t $(IMAGE) -f Dockerfile $(SRC)

# Archive the built image to a timestamped tar / reload it without a rebuild.
# `save`/`load` start no container, so they run fine nested with no flags.
image-export:
	$(CONTAINER_CMD) save $(IMAGE) -o $(IMAGE_BASE)-$(shell date +%m-%d-%Y_%H-%M-%S).tar

image-import:
	@test -n "$(FILE)" || { echo 'usage: make image-import FILE=foo.tar' >&2; exit 1; }
	$(CONTAINER_CMD) load -i $(FILE)

$(OUT):
	mkdir -p $(OUT)

# Container build dir is build-cmake/ INSIDE the checkout (/src/build-cmake) —
# separate from the sibling build-cmake/ the host-side build.sh uses.
# GenerateSohOtr builds soh.o2r in-tree (CI does it in a separate job and
# downloads the artifact; same result).  Build flags mirror CI: Release +
# BUILD_REMOTE_CONTROL=1.
build: image | $(OUT)
	$(PODMAN_RUN) bash -c '\
		set -euxo pipefail; \
		cmake --no-warn-unused-cli -S /src -B /src/build-cmake -GNinja \
		      -DCMAKE_BUILD_TYPE:STRING=Release -DBUILD_REMOTE_CONTROL=1; \
		cmake --build /src/build-cmake --target GenerateSohOtr -j$(NPROC); \
		cmake --build /src/build-cmake -j$(NPROC); \
	'

appimage: build
	$(PODMAN_RUN) bash -c '\
		set -euxo pipefail; \
		cd /src/build-cmake && cpack -G External; \
		shopt -s nullglob; \
		artifacts=(/src/build-cmake/*.appimage /src/_packages/*.appimage); \
		if [ $${#artifacts[@]} -eq 0 ]; then \
		  echo "ERROR: no .appimage produced" >&2; exit 1; \
		fi; \
		cp "$${artifacts[0]}" /out/soh.appimage; \
		chmod +x /out/soh.appimage; \
	'
	@echo "==> AppImage: $(OUT)/soh.appimage"

# Run the built AppImage on the HOST — it needs a display / GPU / audio.
# cd into runDir/ first (soh stores saves/config/oot.o2r in the cwd).
run:
	@test -x $(OUT)/soh.appimage || { echo "no AppImage at $(OUT)/soh.appimage -- run 'make appimage' first" >&2; exit 1; }
	@mkdir -p $(RUN_DIR)
	cd $(RUN_DIR) && ../out/soh.appimage $(ARGS)

shell: image | $(OUT)
	$(CONTAINER_CMD) run -it $(SHELL_RUN_FLAGS) bash

# Batch twin of `shell`: run CMD or SCRIPT in the same env, no TTY. No
# prerequisites, so a runner never rebuilds the image as a side effect;
# REQUIRE_IMAGE names the command to run when the image is absent. out/ is
# created here because the run mounts it.
shell-exec:
	$(if $(strip $(SCRIPT)$(CMD)),,$(error usage: make shell-exec CMD='...' | SCRIPT=<path under the checkout>))
	$(REQUIRE_IMAGE)
	@mkdir -p $(OUT)
	$(CONTAINER_CMD) run $(SHELL_RUN_FLAGS) bash $(SHELL_EXEC_ARGS)

clean:
	rm -rf $(SRC)/build-cmake $(SRC)/_packages $(OUT)

distclean: clean
	-$(CONTAINER_CMD) rmi -f $(IMAGE)
