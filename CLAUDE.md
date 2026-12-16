# CLAUDE.md — Stateful Behavioral Validation

A Python CLI that detects state-dependent output corruption in llama.cpp. Its first users
are inference-engine maintainers; its results go into a research paper.

**Stack:** Python 3.11, uv, llama.cpp `llama-server` over local HTTP
**Run:** `uv run sbv` · **Test:** `uv run pytest` · **Typecheck:** `uv run mypy`

`AGENTS.md` holds the rules for every agent. Read it first; this file adds only what is
specific to Claude Code.

## Gotchas

- `llama-server` picks several settings by itself. Any setting left on auto makes a run
  incomparable. `AGENTS.md` lists the ones that must always be set explicitly.
- WSL CUDA uses the Windows NVIDIA driver. Never install a Linux NVIDIA driver.
- Vulkan in WSL can silently use `llvmpipe`, a CPU renderer. Check the device name before
  trusting a Vulkan result.
- 6 GB of VRAM does not fit a 3B model at F16.

## Skills

`engineering-standards` for structure and reviews, `genai-project` for pipeline layout.
Where they conflict with `AGENTS.md`, `AGENTS.md` wins.

## Session start

Read `AGENTS.md`, `SESSION-LOG.md`, `TODO.md` and `ARCHITECTURE.md`, then state the plan
before writing code.

## Session end

Run the full check from `AGENTS.md`, then update `SESSION-LOG.md` and `TODO.md`, naming
the agent that did the work.
