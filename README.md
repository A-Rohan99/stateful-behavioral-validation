# Stateful Behavioral Validation

`sbv` runs one quantized GGUF model through several llama.cpp configurations and
conversation states, then reports output divergence that floating-point noise does not
explain. It needs no full-precision reference model and never modifies the engine.

**Status:** early development. The package currently has only its command-line skeleton;
there are no results yet.

## Method

1. **Null baseline.** Repeat each configuration against itself, and run every compared pair
   on stateless prompts, to measure how much they normally differ.
2. **Stateful probes.** Exercise KV-cache reuse, context growth, flash attention, KV-cache
   quantization and session save/restore.
3. **Discrimination.** Compare probe divergence with the baseline and locate the first
   divergent token.

A `CONSISTENT` verdict means the compared paths agreed. It does not mean the model is
correct or safe.

## Development setup

Linux or WSL Ubuntu, with [uv](https://docs.astral.sh/uv/) installed.

```bash
uv sync
uv run sbv --version
uv run pytest
```

Build the pinned engine (CPU shown; `cuda` and `vulkan` need their own SDKs):

```bash
scripts/build_at_commit.sh v1.1.1 cpu
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for the design and [AGENTS.md](AGENTS.md) for the
contribution rules.

## License

MIT
