"""Core audit logic.

Rules are plain JSON so a marketing team can maintain them without code:
{
  "allowed_domains": ["example.com"],
  "required_terms": ["example.com"],
  "forbidden_terms": ["guaranteed returns"],
  "required_patterns": {"invite_code": "INVITE-[A-Z0-9]{6}"},
  "forbidden_patterns": {"old_code": "OLD-[0-9]+"}
}
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

URL_RE = re.compile(r"https?://[^\s)\"'<>]+|(?<![\w.-])(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/[^\s)\"'<>]*)?", re.I)


@dataclass
class Finding:
    severity: str  # "error" | "warning"
    rule: str
    message: str


@dataclass
class Report:
    source: str
    findings: list[Finding] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not any(f.severity == "error" for f in self.findings)


def load_rules(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _host_of(match: str) -> str:
    text = match.strip().rstrip(".,;:!?")
    if "://" not in text:
        text = "https://" + text
    return (urlparse(text).hostname or "").lower()


def audit_text(text: str, rules: dict, source: str = "<text>") -> Report:
    report = Report(source=source)
    lower = text.lower()

    allowed = [d.lower() for d in rules.get("allowed_domains", [])]
    if allowed:
        for match in URL_RE.findall(text):
            host = _host_of(match)
            if host and not any(host == d or host.endswith("." + d) for d in allowed):
                report.findings.append(Finding(
                    "error", "allowed_domains",
                    f"domain not in allowlist: {host} (in {match.strip()})"))

    for term in rules.get("required_terms", []):
        if term.lower() not in lower:
            report.findings.append(Finding(
                "error", "required_terms", f"missing required term: {term!r}"))

    for term in rules.get("forbidden_terms", []):
        if term.lower() in lower:
            report.findings.append(Finding(
                "error", "forbidden_terms", f"forbidden term present: {term!r}"))

    for name, pattern in rules.get("required_patterns", {}).items():
        if not re.search(pattern, text):
            report.findings.append(Finding(
                "error", "required_patterns",
                f"required pattern {name!r} not found: /{pattern}/"))

    for name, pattern in rules.get("forbidden_patterns", {}).items():
        hit = re.search(pattern, text)
        if hit:
            report.findings.append(Finding(
                "error", "forbidden_patterns",
                f"forbidden pattern {name!r} matched: {hit.group(0)!r}"))

    for term in rules.get("warn_terms", []):
        if term.lower() in lower:
            report.findings.append(Finding(
                "warning", "warn_terms", f"review term present: {term!r}"))

    return report


def audit_file(path: str | Path, rules: dict) -> Report:
    p = Path(path)
    return audit_text(p.read_text(encoding="utf-8", errors="replace"), rules, str(p))
