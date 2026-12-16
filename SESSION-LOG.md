# SESSION-LOG.md

Newest entry first. Add one entry per session and name the agent that did the work.

## 2026-12-16 — Repository foundation — *Claude (chat)*

**Done**
- Package skeleton, CI, pull request template, project documents, engine build script.

**Decided**
- Pin llama.cpp `v1.1.1`, because a named release is easier to cite than a nightly build.
- TOML configuration, because `tomllib` avoids a YAML dependency.

**Not tested**
- CUDA and Vulkan engine builds. Only the CPU build was run.

<!-- Template

## YYYY-MM-DD — goal — *agent*

**Done** · **Decided** (with the reason) · **Hit** (problems) · **Incomplete**
-->
