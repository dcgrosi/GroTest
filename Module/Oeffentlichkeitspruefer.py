#!/usr/bin/env python3
"""Read-only scanner for accidental public disclosures.

Scans local text files and, optionally, added lines in reachable Git history.
Never prints matched values. No network access, no writes to scanned trees.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

MAX_FILE_BYTES = 2_000_000
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".mypy_cache",
             ".pytest_cache", "dist", "build", "vendor"}
TEXT_SUFFIXES = {
    ".py", ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".html", ".htm", ".css", ".scss",
    ".json", ".jsonl", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf",
    ".env", ".md", ".txt", ".xml", ".csv", ".sql", ".sh", ".bat", ".ps1",
    ".gro", ".lean", ".java", ".kt", ".go", ".rs", ".php", ".rb", ".swift",
    ".properties", ".gradle", ".dockerfile",
}
RULES = [
    ("PRIVATE_KEY_BLOCK", "critical", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("GITHUB_TOKEN", "critical", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("AWS_ACCESS_KEY", "critical", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GOOGLE_API_KEY", "critical", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("SLACK_TOKEN", "critical", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{15,}\b")),
    ("GENERIC_SECRET_ASSIGNMENT", "high", re.compile(
        r"""(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|client[_-]?secret)\b"""
        r"""\s*[:=]\s*["']([^"'\s]{8,})["']"""
    )),
    ("EMAIL_ADDRESS", "review", re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)),
    ("GERMAN_PHONE", "review", re.compile(r"(?<!\w)(?:\+49|0049|0)\s?(?:\(?\d{2,5}\)?[\s./-]?)\d{3,}(?:[\s./-]?\d{2,}){0,3}(?!\w)")),
    ("PERSONAL_HOME_PATH", "review", re.compile(r"(?i)(?:[A-Z]:\\Users\\[^\\\s]+|/home/[^/\s]+|/Users/[^/\s]+)")),
]

def fingerprint(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", "replace")).hexdigest()[:12]

def scan_line(text: str, path: str, line: int, source: str = "working-tree",
              commit: str | None = None) -> list[dict]:
    found = []
    for rule, severity, pattern in RULES:
        for match in pattern.finditer(text):
            value = match.group(1) if rule == "GENERIC_SECRET_ASSIGNMENT" else match.group(0)
            found.append({
                "rule": rule, "severity": severity, "path": path,
                "line": line, "source": source, "commit": commit,
                "fingerprint": fingerprint(value), "value": "[REDACTED]",
            })
    return found

def is_text_candidate(path: Path) -> bool:
    return path.suffix.lower() in TEXT_SUFFIXES or path.name in {
        "Dockerfile", "Makefile", ".gitignore", ".gitattributes"
    } or path.name.startswith(".env")

def walk_files(root: Path):
    for path in root.rglob("*"):
        try:
            if path.is_symlink() or not path.is_file():
                continue
            rel = path.relative_to(root)
            if any(part in SKIP_DIRS for part in rel.parts):
                continue
            if not is_text_candidate(path) or path.stat().st_size > MAX_FILE_BYTES:
                continue
            yield path
        except (OSError, ValueError):
            continue

def scan_tree(root: Path) -> list[dict]:
    results = []
    for path in walk_files(root):
        try:
            raw = path.read_bytes()
            if b"\x00" in raw:
                continue
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        rel = path.relative_to(root).as_posix()
        for number, line in enumerate(text.splitlines(), 1):
            results.extend(scan_line(line, rel, number))
    return results

def scan_history(root: Path) -> list[dict]:
    """Scan added lines in all reachable commits; no checkout and no mutation."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "log", "--all", "--format=__COMMIT__%H", "--no-ext-diff", "--unified=0", "-p"],
            check=False, capture_output=True, text=True, errors="replace", timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired):
        return [{"rule": "HISTORY_SCAN_UNAVAILABLE", "severity": "review",
                 "path": ".", "line": None, "source": "git-history",
                 "commit": None, "fingerprint": None, "value": "[NOT SCANNED]"}]
    if proc.returncode != 0:
        return [{"rule": "HISTORY_SCAN_UNAVAILABLE", "severity": "review",
                 "path": ".", "line": None, "source": "git-history",
                 "commit": None, "fingerprint": None, "value": "[NOT SCANNED]"}]
    findings, commit, current_path, new_line = [], None, ".", None
    for line in proc.stdout.splitlines():
        if line.startswith("__COMMIT__"):
            commit = line[len("__COMMIT__"):][:12]
            current_path, new_line = ".", None
        elif line.startswith("+++ b/"):
            current_path = line[6:]
        elif line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            new_line = int(m.group(1)) if m else None
        elif line.startswith("+") and not line.startswith("+++"):
            findings.extend(scan_line(line[1:], current_path, new_line or 0,
                                      source="git-history", commit=commit))
            if new_line is not None:
                new_line += 1
        elif line.startswith(" ") and new_line is not None:
            new_line += 1
    return findings

def scan(root: Path, history: bool = False) -> dict:
    root = root.resolve()
    findings = scan_tree(root)
    if history:
        findings.extend(scan_history(root))
    unique = {}
    for item in findings:
        key = (item["rule"], item["path"], item["line"], item["source"],
               item["commit"], item["fingerprint"])
        unique[key] = item
    items = sorted(unique.values(), key=lambda x: (
        {"critical": 0, "high": 1, "review": 2}.get(x["severity"], 3),
        x["path"], x["line"] or 0, x["rule"]
    ))
    return {
        "scanner": "GroTeck-Oeffentlichkeitspruefer",
        "version": "0.1",
        "root": str(root),
        "mode": "working-tree+git-history" if history else "working-tree",
        "read_only": True,
        "network_used": False,
        "findings": items,
        "counts": {
            "total": len(items),
            "critical": sum(x["severity"] == "critical" for x in items),
            "high": sum(x["severity"] == "high" for x in items),
            "review": sum(x["severity"] == "review" for x in items),
        },
        "limits": [
            "Pattern matching only; no semantic proof that a file is safe or intentionally public.",
            "Git history covers commits reachable from refs fetched into this local clone.",
            "Email, phone and home-path matches are review hints, not proof of personal data exposure.",
            "No network requests, permission changes, file edits or automatic remediation.",
        ],
    }

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Local repository or directory to scan")
    parser.add_argument("--history", action="store_true", help="Also scan added lines in reachable Git history")
    parser.add_argument("--output", type=Path, help="Optional JSON report path outside the scanned tree")
    args = parser.parse_args(argv)
    report = scan(args.root, args.history)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 1 if report["counts"]["critical"] or report["counts"]["high"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
