#!/usr/bin/env python3
"""
Heuristic security pattern scan for Kotlin / Android sources (static, not a SAST replacement).
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    priority: str
    category: str
    path: str
    line_no: int
    line: str
    note: str


RULES: list[tuple[str, str, re.Pattern[str], str]] = [
    (
        "P1",
        "Cleartext traffic (manifest)",
        re.compile(r'android:usesCleartextTraffic\s*=\s*"true"', re.I),
        "Cleartext HTTP enabled — prefer HTTPS and network security config exceptions per domain.",
    ),
    (
        "P1",
        "Hardcoded secret (suspected)",
        re.compile(
            r'(?i)(api[_-]?key|secret|password|token|bearer)\s*[=:]\s*["\'][^"\']{8,}["\']'
        ),
        "Possible hardcoded credential — use BuildConfig fields from CI secrets or a secrets backend.",
    ),
    (
        "P2",
        "Android Log with sensitive keyword",
        re.compile(
            r"\bLog\.[iwed]\s*\([^)]*(password|secret|token|apiKey)", re.I
        ),
        "Avoid logging values near sensitive keywords; use conditional logging or redaction.",
    ),
    (
        "P2",
        "Insecure URL in code",
        re.compile(r'["\']http://[^"\']+["\']'),
        "Plain HTTP URL — prefer https:// unless explicitly required and documented.",
    ),
    (
        "P3",
        "Unsafe OkHttp / trust configuration",
        re.compile(r"checkServerHostname|hostnameVerifier\s*\{|TrustAllCerts|ALLOW_ALL", re.I),
        "Review TLS trust configuration — avoid disabling hostname or certificate checks.",
    ),
]

SKIP_DIRS = {".git", ".gradle", ".idea", "build", "generated"}


def should_skip(path: Path, root: Path) -> bool:
    try:
        rel = path.relative_to(root)
    except ValueError:
        return True
    return any(part in SKIP_DIRS for part in rel.parts)


def scan_file(path: Path, root: Path) -> list[Finding]:
    findings: list[Finding] = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return findings
    for line_no, line in enumerate(text.splitlines(), start=1):
        for priority, category, pattern, note in RULES:
            if pattern.search(line):
                findings.append(
                    Finding(
                        priority=priority,
                        category=category,
                        path=str(path.relative_to(root)),
                        line_no=line_no,
                        line=line.strip()[:200],
                        note=note,
                    )
                )
    return findings


def main() -> int:
    root = Path.cwd()
    out_dir = root / "Reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "security-findings.md"

    src_root = root / "app" / "src"
    kt_files = [
        p
        for p in src_root.rglob("*.kt")
        if p.is_file() and not should_skip(p, root)
    ]
    manifest = root / "app" / "src" / "main" / "AndroidManifest.xml"
    manifest_files = [manifest] if manifest.is_file() else []

    all_findings: list[Finding] = []
    for kt_path in sorted(kt_files):
        all_findings.extend(scan_file(kt_path, root))
    for m_path in manifest_files:
        all_findings.extend(scan_file(m_path, root))

    priority_order = {"P1": 0, "P2": 1, "P3": 2}
    all_findings.sort(
        key=lambda f: (priority_order.get(f.priority, 9), f.path, f.line_no)
    )

    lines = [
        "# Security pattern scan (heuristic)",
        "",
        "_This is static pattern matching, not a full SAST or dependency audit._",
        "",
        f"Kotlin files scanned: **{len(kt_files)}**",
        f"AndroidManifest.xml scanned: **{len(manifest_files)}**",
        f"Findings: **{len(all_findings)}**",
        "",
        "| Priority | Meaning |",
        "|----------|---------|",
        "| **P1** | Address before release — cleartext traffic, suspected secrets |",
        "| **P2** | Review soon — logging, HTTP |",
        "| **P3** | Hardening — custom TLS trust |",
        "",
    ]

    if not all_findings:
        lines.append("_No heuristic security patterns matched._")
    else:
        lines.extend(
            [
                "| Priority | Category | Location | Snippet | Guidance |",
                "|------------|----------|----------|---------|----------|",
            ]
        )
        for f in all_findings:
            loc = f"{f.path}:{f.line_no}"
            snippet = f.line.replace("|", "\\|")
            note = f.note.replace("|", "\\|")
            lines.append(
                f"| {f.priority} | {f.category} | `{loc}` | {snippet} | {note} |"
            )

    lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
