#!/usr/bin/env bash
# Runs this project's tests inside another Linux distribution's container image, for the
# [[test.container]] entries in wrought.toml (spec section 3.1).
#
# Nothing is installed in the image. The program and its tests are built here as static
# programs, which need nothing from the system they run on; each test program is then
# started inside the image, with this folder at the same path. So the tests see the
# distribution as its users do, and even an image without a shell works.
#
# Not run here: documentation examples (lint-and-test runs those). A test that needs
# another tool, such as curl, only finds it if the image has it.
#
# Usage:   scripts/container-test.sh <image>      for example fedora:43
# Needs:   Docker, on an Intel/AMD Linux machine.
set -euo pipefail

# --- Inside "cargo test": cargo calls this script once per test program ---------------

if [[ -n "${WROUGHT_CONTAINER_IMAGE:-}" ]]; then
    program="$1"
    shift
    echo "$program" >>"$WROUGHT_CONTAINER_LOG"
    # An ordinary user, not root: root ignores file permissions, which would hide bugs.
    exec docker run --rm --init \
        --user "$(id -u):$(id -g)" --env HOME=/tmp \
        --mount "type=bind,source=$WROUGHT_CONTAINER_ROOT,target=$WROUGHT_CONTAINER_ROOT" \
        --workdir "$PWD" --entrypoint "$program" \
        "$WROUGHT_CONTAINER_IMAGE" "$@"
fi

# --- Started by a person or by CI -----------------------------------------------------

if [[ $# -ne 1 || -z "$1" || "$1" == -* ]]; then
    echo "usage: scripts/container-test.sh <image>" >&2
    exit 2
fi
IMAGE="$1"
TARGET="x86_64-unknown-linux-musl"

SELF="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)/$(basename "${BASH_SOURCE[0]}")"
ROOT="$(dirname "$(dirname "$SELF")")"
cd "$ROOT"

WORK="$(mktemp -d)"
trap 'rm -rf -- "$WORK"' EXIT

echo "==> Fetching $IMAGE"
docker pull --quiet "$IMAGE"

echo "==> The image says it is:"
container="$(docker create --entrypoint /none "$IMAGE")"
docker cp --follow-link "$container:/etc/os-release" "$WORK/os-release" >/dev/null 2>&1 || true
docker rm "$container" >/dev/null
sed -n 's/^PRETTY_NAME=//p' "$WORK/os-release" 2>/dev/null || echo "(it doesn't say)"

export WROUGHT_CONTAINER_LOG="$WORK/ran" WROUGHT_CONTAINER_ROOT="$ROOT"
: >"$WROUGHT_CONTAINER_LOG"

# test_in_image ARGUMENT...: "cargo test", with every test program started in the image.
test_in_image() {
    echo "==> cargo test $* (in $IMAGE)"
    WROUGHT_CONTAINER_IMAGE="$IMAGE" cargo test --locked --all-features \
        --target "$TARGET" --target-dir "$ROOT/target" \
        --config "target.$TARGET.runner=['$SELF']" "$@"
}

test_in_image --tests
# Again, printing the name of every acceptance case, as lint-and-test does.
test_in_image --test acceptance -- --nocapture

# If cargo ever ignored the setting above, the tests would run outside the image and
# still pass. So make sure they went through it.
ran="$(sort -u "$WROUGHT_CONTAINER_LOG" | wc -l)"
if [[ "$ran" -eq 0 ]]; then
    echo "error: no test ran inside $IMAGE, so this proves nothing about it." >&2
    exit 1
fi
echo "==> $ran test programs ran inside $IMAGE."
