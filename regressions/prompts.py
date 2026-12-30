"""Prompt-file helpers for `--prompts`, copied from PR #17.

Every definition below is an exact copy from `regressions/common.py` on PR #17 (Shiva's
branch `feat/regression-eval`), which is not on main yet. `common.py` on main must not be
edited here, so they live in this file. Once PR #17 merges, import them from
`regressions.common` instead and delete this file.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from regressions.common import sha256_file, write_record
from sbv.client import Completion

VALID_PROMPT_GROUPS = frozenset({"fitting", "held_out"})
PROMPT_GROUP_CHOICES = ("all", "fitting", "held_out")
NATURAL_EOS_STOP_TYPES = frozenset({"eos"})
_PROMPT_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


@dataclass(frozen=True)
class PromptCase:
    prompt_id: str
    prompt_group: str
    fields: Mapping[str, str]


@dataclass(frozen=True)
class PromptDataset:
    prompts_file: str
    prompts_sha256: str
    cases: tuple[PromptCase, ...]


def prompt_half_for_id(prompt_id: str) -> str:
    """Classify prompt ID into T4 'fitting' (even) or 'held_out' (odd) SHA-256 half."""
    first_nibble = int(hashlib.sha256(prompt_id.encode("utf-8")).hexdigest()[0], 16)
    return "fitting" if first_nibble % 2 == 0 else "held_out"


def _repo_relative_path(path: Path) -> str:
    repo_root = Path(__file__).resolve().parent.parent
    try:
        return path.resolve().relative_to(repo_root).as_posix()
    except ValueError:
        return path.name


def _parse_prompt_line(
    raw_line: str,
    *,
    path: Path,
    line_no: int,
    required_fields: Sequence[str],
    seen_ids: set[str],
) -> PromptCase:
    try:
        obj = json.loads(raw_line)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
    if not isinstance(obj, dict):
        raise ValueError(f"{path}:{line_no}: expected JSON object")

    raw_id = obj.get("id")
    if not isinstance(raw_id, str) or not raw_id or raw_id != raw_id.strip():
        raise ValueError(f"{path}:{line_no}: 'id' must be a non-empty trimmed string")
    if not _PROMPT_ID_RE.fullmatch(raw_id):
        raise ValueError(f"{path}:{line_no}: unsafe prompt id {raw_id!r}")
    if raw_id in seen_ids:
        raise ValueError(f"{path}:{line_no}: duplicate prompt id {raw_id!r}")
    seen_ids.add(raw_id)

    raw_group = obj.get("group")
    if not isinstance(raw_group, str) or raw_group not in VALID_PROMPT_GROUPS:
        raise ValueError(f"{path}:{line_no}: 'group' must be 'fitting' or 'held_out'")
    expected_group = prompt_half_for_id(raw_id)
    if raw_group != expected_group:
        raise ValueError(
            f"{path}:{line_no}: group {raw_group!r} mismatches T4 SHA-256 half "
            f"{expected_group!r} for id {raw_id!r}"
        )

    fields: dict[str, str] = {}
    for key in required_fields:
        val = obj.get(key)
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"{path}:{line_no}: missing or empty field {key!r}")
        fields[key] = val
    return PromptCase(prompt_id=raw_id, prompt_group=raw_group, fields=fields)


def filter_prompt_dataset(dataset: PromptDataset, group: str) -> PromptDataset:
    """Filter a validated PromptDataset to 'all', 'fitting', or 'held_out'."""
    if group not in PROMPT_GROUP_CHOICES:
        raise ValueError(f"invalid prompt group {group!r}; expected one of {PROMPT_GROUP_CHOICES}")
    if group == "all":
        return dataset
    filtered = tuple(case for case in dataset.cases if case.prompt_group == group)
    if not filtered:
        raise ValueError(
            f"prompts file {dataset.prompts_file!r} contains no entries for group {group!r}"
        )
    return PromptDataset(
        prompts_file=dataset.prompts_file,
        prompts_sha256=dataset.prompts_sha256,
        cases=filtered,
    )


def load_prompt_dataset(
    path: Path,
    *,
    required_fields: Sequence[str],
    group: str = "all",
    limit: int | None = None,
) -> PromptDataset:
    """Load and validate a full JSONL prompt file, then optionally filter by group and limit."""
    if not path.is_file():
        raise FileNotFoundError(f"prompts file not found: {path}")
    if group not in PROMPT_GROUP_CHOICES:
        raise ValueError(f"invalid prompt group {group!r}; expected one of {PROMPT_GROUP_CHOICES}")
    if limit is not None and limit < 1:
        raise ValueError(f"--limit must be >= 1, got {limit}")
    cases: list[PromptCase] = []
    seen_ids: set[str] = set()
    for line_no, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue
        cases.append(
            _parse_prompt_line(
                stripped,
                path=path,
                line_no=line_no,
                required_fields=required_fields,
                seen_ids=seen_ids,
            )
        )
    if not cases:
        raise ValueError(f"prompts file contains no entries: {path}")
    dataset = PromptDataset(
        prompts_file=_repo_relative_path(path),
        prompts_sha256=sha256_file(path),
        cases=tuple(cases),
    )
    dataset = filter_prompt_dataset(dataset, group)
    selected = dataset.cases[:limit] if limit is not None else dataset.cases
    return PromptDataset(
        prompts_file=dataset.prompts_file,
        prompts_sha256=dataset.prompts_sha256,
        cases=selected,
    )


def prompt_metadata(dataset: PromptDataset, case: PromptCase) -> dict[str, str]:
    return {
        "prompts_file": dataset.prompts_file,
        "prompts_sha256": dataset.prompts_sha256,
        "prompt_id": case.prompt_id,
        "prompt_group": case.prompt_group,
    }


def resolve_prompt_out_paths(
    out_path: Path, prompt_id: str, run_index: int, total_runs: int
) -> tuple[Path, Path]:
    out_dir = out_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = out_path.stem
    suffix = out_path.suffix or ".json"
    out_json = (
        out_dir / f"{stem}-{prompt_id}{suffix}"
        if total_runs == 1
        else out_dir / f"{stem}-{prompt_id}-run{run_index}{suffix}"
    )
    log_prefix = out_dir / f"{stem}-{prompt_id}-run{run_index}"
    return out_json, log_prefix


def check_short_generation(
    generated_count: int,
    stop_type: str,
    expected_n_predict: int,
    label: str,
) -> dict[str, Any] | None:
    """Return structured early_eos metadata on natural EOS short stop, else raise."""
    if generated_count >= expected_n_predict:
        return None
    if stop_type in NATURAL_EOS_STOP_TYPES:
        return {
            "label": label,
            "stop_type": stop_type,
            "generated_count": generated_count,
            "expected_n_predict": expected_n_predict,
            "reason": "early_eos",
        }
    raise RuntimeError(
        f"{label}: expected >= {expected_n_predict} generated tokens, "
        f"got {generated_count} (stop_type={stop_type!r})"
    )


def check_early_eos(
    completion: Completion,
    expected_n_predict: int,
    label: str,
) -> dict[str, Any] | None:
    """Return early_eos dict if generation stopped naturally before expected_n_predict."""
    return check_short_generation(
        len(completion.generated_token_ids),
        completion.stop_type,
        expected_n_predict,
        label,
    )


def log_early_eos(context_label: str, side_info: Mapping[str, Any]) -> None:
    """Emit a concise stderr diagnostic when a side stops early on natural EOS."""
    print(
        f"early_eos: {context_label} side={side_info['label']} "
        f"got={side_info['generated_count']}/{side_info['expected_n_predict']} "
        f"stop_type={side_info['stop_type']!r}",
        file=sys.stderr,
        flush=True,
    )


def summarize_eligibility(ineligible_sides: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Build per-record eligibility metadata from collected short-EOS side reports."""
    sides = [dict(side) for side in ineligible_sides]
    eligible = len(sides) == 0
    return {
        "eligible": eligible,
        "ineligible_reason": None if eligible else "early_eos",
        "ineligible_sides": sides,
    }


def summarize_index_eligibility(entries: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Summarize eligible/ineligible prompt counts across a --prompts index."""
    eligible_count = 0
    ineligible_count = 0
    by_group = {"fitting": 0, "held_out": 0}
    seen_ineligible_ids: set[str] = set()
    ineligible_prompt_ids: list[str] = []
    for entry in entries:
        if entry.get("eligible", True):
            eligible_count += 1
            continue
        ineligible_count += 1
        group = str(entry.get("prompt_group", ""))
        if group in by_group:
            by_group[group] += 1
        pid = str(entry.get("prompt_id", ""))
        if pid and pid not in seen_ineligible_ids:
            seen_ineligible_ids.add(pid)
            ineligible_prompt_ids.append(pid)
    return {
        "eligible_count": eligible_count,
        "ineligible_count": ineligible_count,
        "ineligible_by_group": by_group,
        "ineligible_prompt_ids": ineligible_prompt_ids,
    }


def write_prompts_index(
    out_path: Path,
    *,
    candidate: int,
    dataset: PromptDataset,
    runs_per_prompt: int,
    entries: Sequence[Mapping[str, Any]],
) -> None:
    elig = summarize_index_eligibility(entries)
    write_record(
        out_path,
        {
            "candidate": candidate,
            "prompts_file": dataset.prompts_file,
            "prompts_sha256": dataset.prompts_sha256,
            "prompt_count": len(dataset.cases),
            "runs_per_prompt": runs_per_prompt,
            **elig,
            "entries": list(entries),
        },
    )
    by_group = elig["ineligible_by_group"]
    print(
        f"eligible={elig['eligible_count']} ineligible={elig['ineligible_count']} "
        f"(fitting={by_group['fitting']}, held_out={by_group['held_out']})",
        file=sys.stderr,
        flush=True,
    )
