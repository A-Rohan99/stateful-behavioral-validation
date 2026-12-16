# T2: Historical llama.cpp regressions

**Owner:** Shiva · **Branch:** `docs/regression-catalogue`

## Goal

Find documented llama.cpp bugs where output went wrong because of accumulated state, and
show which can still be built. The paper needs at least 5 reproducible regressions from at
least 2 kinds of state; this task shows whether that is achievable.

## Build

1. **Laptop setup.** Follow `SETUP.md` and build llama.cpp `v1.1.1` for CPU, CUDA and
   Vulkan with `SBV_JOBS=2`.
2. **Catalogue.** Write `docs/regressions.md` with at least 8 candidates from the llama.cpp
   issues, pull requests and commit history. Cover KV-cache reuse, slot save/restore,
   context shift, prompt or prefix cache, parallel slots and flash attention.
3. **Each candidate records:** issue link; fixing PR link; fixing commit (40-character
   hash); buggy commit (the fix's parent, or the documented introducing commit); kind of
   state; symptom in your own words; backend, model and flags; steps to reproduce; and
   confidence (`confirmed by maintainers`, `reported only` or `unclear`).
4. **Build script.** Extend `scripts/build_at_commit.sh` to older commits, whose options,
   target name (`server` before `llama-server`) and layout differ. Keep its arguments and
   output path, and keep `v1.1.1` working.
5. **Build trials.** Build the buggy and fixed commit for at least 2 candidates, CPU first.
   Record every attempt, including failures, with the exact error.

## What counts as a candidate

- Output is wrong or different because of earlier state. A bug visible on the first prompt
  in a fresh server does not count.
- Wrong output is preferred; at most 2 of the 8 may be crash-only.
- It runs on CPU or 6 GB of VRAM with a model of about 1.5B parameters or less. List others
  as "not runnable here".

## Acceptance criteria

- [ ] At least 8 candidates from at least 3 kinds of state, every field filled or marked
      `unverified`
- [ ] Every link was opened and every hash checked with `git show <hash>`
- [ ] At least 2 buggy/fixed pairs attempted, with a table of results and error text
- [ ] `build-info.json` contents pasted in the PR for each pair that builds
- [ ] `scripts/build_at_commit.sh v1.1.1 cpu` still works
- [ ] `shellcheck` and CI pass
- [ ] The PR ends with the 5 best candidates, ranked, with one reason each

If fewer than 8 exist, submit what you found and list the searches you ran. Never pad the
table.

## Not in this task

Reproducing the wrong output, writing probes, or changing anything under `src/`.
