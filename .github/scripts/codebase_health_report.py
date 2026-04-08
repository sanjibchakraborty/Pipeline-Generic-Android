#!/usr/bin/env python3
"""Aggregate detekt XML + tech-debt + security reports into a single health summary."""

from __future__ import annotations

import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path


def count_kotlin_loc(root: Path) -> tuple[int, int]:
    skip = {".git", ".gradle", ".idea", "build", "generated"}
    files = 0
    loc = 0
    src = root / "app" / "src"
    if not src.is_dir():
        return 0, 0
    for path in src.rglob("*.kt"):
        if not path.is_file():
            continue
        try:
            rel = path.relative_to(root)
        except ValueError:
            continue
        if any(part in skip for part in rel.parts):
            continue
        files += 1
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        loc += sum(1 for line in text.splitlines() if line.strip())
    return files, loc


def detekt_summary(detekt_xml: Path) -> tuple[str, Counter[str]]:
    if not detekt_xml.is_file():
        return "Detekt XML report not found (run detekt first).", Counter()
    try:
        tree = ET.parse(detekt_xml)
    except (ET.ParseError, OSError):
        return "Detekt XML missing or invalid.", Counter()
    root_el = tree.getroot()
    severities: Counter[str] = Counter()
    for err in root_el.iter("error"):
        sev = err.get("severity") or "unknown"
        severities[str(sev).lower()] += 1
    total = sum(severities.values())
    parts = [f"Detekt findings: **{total}**"]
    for key in ("error", "warning", "info"):
        if severities[key]:
            parts.append(f"- {key}: {severities[key]}")
    if severities:
        parts.append(
            f"- Other / unknown: {sum(v for k, v in severities.items() if k not in ('error', 'warning', 'info'))}"
        )
    return "\n".join(parts), severities


def count_markdown_table_priorities(md_path: Path) -> Counter[str]:
    counts: Counter[str] = Counter()
    if not md_path.is_file():
        return counts
    text = md_path.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        match_prio = re.match(r"^\|\s*(P[123])\b", line)
        if match_prio:
            counts[match_prio.group(1)] += 1
    return counts


def main() -> int:
    root = Path.cwd()
    reports = root / "Reports"
    reports.mkdir(parents=True, exist_ok=True)
    out_path = reports / "codebase-health-summary.md"

    sha = os.environ.get("GITHUB_SHA", "local")
    ref = os.environ.get("GITHUB_REF", "local")
    run_id = os.environ.get("GITHUB_RUN_ID", "n/a")

    kt_files, kt_loc = count_kotlin_loc(root)
    detekt_text, detekt_sev = detekt_summary(reports / "detekt.xml")

    td_path = reports / "tech-debt.md"
    sec_path = reports / "security-findings.md"
    td_counts = count_markdown_table_priorities(td_path)
    sec_counts = count_markdown_table_priorities(sec_path)

    health_score = 100
    health_score -= min(40, detekt_sev.get("error", 0) * 5)
    health_score -= min(30, detekt_sev.get("warning", 0) * 2)
    health_score -= min(15, td_counts.get("P1", 0) * 3)
    health_score -= min(10, sec_counts.get("P1", 0) * 5)
    health_score = max(0, health_score)

    lines = [
        "# Codebase health check",
        "",
        f"- **Commit / ref:** `{sha[:7] if len(sha) > 7 else sha}` on `{ref}`",
        f"- **Workflow run:** `{run_id}`",
        "",
        "## Snapshot",
        "",
        "| Metric | Value |",
        "|--------|-------|",
        f"| Kotlin files (app/src) | {kt_files} |",
        f"| Kotlin non-blank LOC (approx) | {kt_loc} |",
        "",
        "## Heuristic health score",
        "",
        f"**{health_score} / 100** — derived from detekt severities, P1 tech-debt markers, and P1 security heuristics.",
        "",
        "## detekt",
        "",
        detekt_text,
        "",
        "## Tech debt (marker counts by priority)",
        "",
        f"- P1: {td_counts.get('P1', 0)}",
        f"- P2: {td_counts.get('P2', 0)}",
        f"- P3: {td_counts.get('P3', 0)}",
        "",
        "Details: see `tech-debt.md` in the same artifact bundle.",
        "",
        "## Security heuristics (by priority)",
        "",
        f"- P1: {sec_counts.get('P1', 0)}",
        f"- P2: {sec_counts.get('P2', 0)}",
        f"- P3: {sec_counts.get('P3', 0)}",
        "",
        "Details: see `security-findings.md`. Consider **CodeQL** and **Dependabot** for deeper coverage.",
        "",
        "## Artifacts",
        "",
        "Download the **android-code-health-reports** artifact for markdown and `detekt.xml`.",
        "",
    ]

    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
