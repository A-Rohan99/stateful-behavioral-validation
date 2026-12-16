#!/usr/bin/env bash
# Build llama-server from one llama.cpp commit for one backend.
#
# Usage:  scripts/build_at_commit.sh <commit|tag> <cpu|cuda|vulkan>
# Output: engines/<sha12>/<backend>/bin/llama-server
#         engines/<sha12>/<backend>/build-info.json
# Env:    SBV_JOBS        parallel compile jobs (default 4; each can use 1-2 GB RAM)
#         SBV_CMAKE_ARGS  extra CMake arguments, space separated
set -euo pipefail

readonly LLAMA_REPO="https://github.com/ggml-org/llama.cpp"

die() {
  echo "error: $*" >&2
  exit 1
}

[[ $# -eq 2 ]] || die "usage: $0 <commit|tag> <cpu|cuda|vulkan>"
readonly ref="$1" backend="$2"

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly root
readonly clone="$root/engines/llama.cpp"

backend_args=()
case "$backend" in
  cpu) backend_args=(-DGGML_CUDA=OFF -DGGML_VULKAN=OFF) ;;
  cuda) backend_args=(-DGGML_CUDA=ON -DGGML_VULKAN=OFF) ;;
  vulkan) backend_args=(-DGGML_CUDA=OFF -DGGML_VULKAN=ON) ;;
  *) die "unknown backend '$backend' (expected cpu, cuda or vulkan)" ;;
esac

extra_args=()
read -r -a extra_args <<<"${SBV_CMAKE_ARGS:-}"

if [[ ! -d "$clone/.git" ]]; then
  git clone --filter=blob:none --no-checkout "$LLAMA_REPO" "$clone"
fi
git -C "$clone" rev-parse --verify --quiet "$ref^{commit}" >/dev/null ||
  git -C "$clone" fetch --tags origin
sha="$(git -C "$clone" rev-parse --verify "$ref^{commit}")" || die "commit '$ref' not found"
readonly sha

readonly out="$root/engines/${sha:0:12}/$backend"
readonly source_dir="$root/engines/${sha:0:12}/src"
readonly build_dir="$out/cmake"

[[ -d "$source_dir" ]] || git -C "$clone" worktree add --detach "$source_dir" "$sha"
mkdir -p "$out/bin"

# Static libraries keep each binary independent of every other build.
cmake -S "$source_dir" -B "$build_dir" \
  -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_SHARED_LIBS=OFF \
  -DLLAMA_BUILD_TESTS=OFF \
  -DLLAMA_USE_PREBUILT_UI=OFF \
  -DLLAMA_OPENSSL=OFF \
  "${backend_args[@]}" "${extra_args[@]}"
cmake --build "$build_dir" --target llama-server -j "${SBV_JOBS:-4}"

install -m 755 "$build_dir/bin/llama-server" "$out/bin/llama-server"
cat >"$out/build-info.json" <<JSON
{
  "commit": "$sha",
  "backend": "$backend",
  "compiler": "$("${CXX:-c++}" --version | head -n 1)",
  "cmake_args": "${backend_args[*]} ${extra_args[*]}",
  "binary_sha256": "$(sha256sum "$out/bin/llama-server" | cut -d ' ' -f 1)"
}
JSON
echo "built: $out/bin/llama-server"
