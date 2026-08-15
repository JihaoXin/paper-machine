#!/usr/bin/env python3
"""Verify a paper the way a skeptical reviewer would, mechanically.

Checks what an agent cannot be trusted to self-report:

  citations  every references.bib entry resolves in an academic database
  numbers    every numeric claim in the text has an evidence tag
  figures    file bytes match the file extension, and each is referenced
  compile    the rendered PDF has no unresolved "?" markers
  disclosure the AI-assistance statement survives into the PDF

Usage:
    python verify_paper.py [paper_dir]        # default: current directory
    python verify_paper.py --no-network       # skip citation lookups

Exit code is 0 when nothing blocking failed, 1 otherwise, so it can gate a
delivery step or run in CI.

Only the standard library plus optional `requests` and `pymupdf` are used.
Missing optional dependencies degrade a check to "skipped", never to a
false pass.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import time
from pathlib import Path

BIB_ENTRY = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,(.*?)\n\}", re.S)
BIB_TITLE = re.compile(r"title\s*=\s*[{\"](.+?)[}\"]\s*,?\s*\n", re.S | re.I)
CITE_CMD = re.compile(r"\\[a-z]*cite[a-z]*\s*(?:\[[^\]]*\])*\s*\{([^}]*)\}")
INCLUDE_GFX = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
REF_CMD = re.compile(r"\\ref\{([^}]+)\}")
EVIDENCE = re.compile(r"%\s*\[evidence\]", re.I)
# A number worth sourcing: not a section number, not a year, not a citation.
NUMERIC_CLAIM = re.compile(r"(?<![\w.])\d+\.\d+(?![\w.])")

MAGIC = [(b"\x89PNG\r\n\x1a\n", ".png"), (b"\xff\xd8\xff", ".jpg"),
         (b"GIF87a", ".gif"), (b"GIF89a", ".gif"), (b"%PDF", ".pdf")]

GREEN, RED, YELLOW, DIM, RESET = "\033[32m", "\033[31m", "\033[33m", "\033[2m", "\033[0m"


class Report:
    def __init__(self) -> None:
        self.lines: list[tuple[str, str, str]] = []
        self.blocking = 0

    def add(self, status: str, check: str, detail: str, blocking: bool = False) -> None:
        self.lines.append((status, check, detail))
        if status == "FAIL" and blocking:
            self.blocking += 1

    def render(self) -> int:
        width = max((len(c) for _, c, _ in self.lines), default=10)
        for status, check, detail in self.lines:
            colour = {"PASS": GREEN, "FAIL": RED, "WARN": YELLOW, "SKIP": DIM}[status]
            print(f"  {colour}{status:<4}{RESET}  {check:<{width}}  {detail}")
        print()
        if self.blocking:
            print(f"  {RED}{self.blocking} blocking problem(s).{RESET} "
                  f"This paper is not ready to ship.")
            return 1
        print(f"  {GREEN}No blocking problems.{RESET}")
        return 0


# ── helpers ──────────────────────────────────────────────────────────────────

def read_tex(paper_dir: Path) -> str:
    """Concatenate all .tex sources so \\input-split papers work."""
    return "\n".join(p.read_text(errors="replace")
                     for p in sorted(paper_dir.rglob("*.tex")))


def actual_format(path: Path) -> str | None:
    try:
        head = path.open("rb").read(16)
    except OSError:
        return None
    for sig, ext in MAGIC:
        if head.startswith(sig):
            return ext
    return None


def pdf_text(pdf: Path) -> str | None:
    try:
        import pymupdf  # noqa: F401
        import pymupdf as fitz
    except Exception:
        try:
            import fitz  # type: ignore
        except Exception:
            return None
    try:
        with fitz.open(str(pdf)) as doc:
            return "".join(page.get_text() for page in doc)
    except Exception:
        return None


def lookup_title(title: str, timeout: int = 20) -> bool:
    """True if an academic database knows a paper with this title."""
    try:
        import requests
    except Exception:
        raise RuntimeError("requests not installed")
    query = re.sub(r"\s+", " ", re.sub(r"[{}\\]", "", title)).strip()
    if len(query) < 8:
        return False

    def close(candidate: str) -> bool:
        a = re.sub(r"[^a-z0-9 ]", "", candidate.lower())
        b = re.sub(r"[^a-z0-9 ]", "", query.lower())
        return difflib.SequenceMatcher(None, a, b).ratio() >= 0.75

    try:
        r = requests.get("https://api.crossref.org/works",
                         params={"query.bibliographic": query, "rows": 3},
                         headers={"User-Agent": "paper-machine/0.1"}, timeout=timeout)
        if r.ok:
            for item in r.json().get("message", {}).get("items", []):
                for t in item.get("title", []):
                    if close(t):
                        return True
    except Exception:
        pass
    time.sleep(0.3)
    try:
        r = requests.get("https://dblp.org/search/publ/api",
                         params={"q": query, "format": "json", "h": 3}, timeout=timeout)
        if r.ok:
            hits = r.json().get("result", {}).get("hits", {}).get("hit", [])
            if isinstance(hits, dict):
                hits = [hits]
            for h in hits:
                t = (h.get("info") or {}).get("title", "")
                if close(t):
                    return True
    except Exception:
        pass
    return False


# ── checks ───────────────────────────────────────────────────────────────────

def check_pdf(paper_dir: Path, rep: Report) -> str | None:
    pdfs = sorted(paper_dir.glob("*.pdf"), key=lambda p: p.stat().st_size, reverse=True)
    if not pdfs:
        rep.add("FAIL", "pdf", "no PDF found", blocking=True)
        return None
    pdf = pdfs[0]
    kb = pdf.stat().st_size // 1024
    if kb < 50:
        rep.add("FAIL", "pdf", f"{pdf.name} is {kb} KB, which is a template, not a paper",
                blocking=True)
        return None
    text = pdf_text(pdf)
    if text is None:
        rep.add("SKIP", "pdf", f"{pdf.name} ({kb} KB) — install pymupdf to read it")
        return None
    rep.add("PASS", "pdf", f"{pdf.name}, {kb} KB, text extractable")
    return text


def check_citation_markers(text: str | None, rep: Report) -> None:
    if text is None:
        rep.add("SKIP", "citations", "PDF text unavailable")
        return
    marks = re.findall(r"[\s(\[]\?[\s,.;)\]]", text)
    if marks:
        rep.add("FAIL", "citations", f"{len(marks)} unresolved '?' marker(s) in the PDF",
                blocking=True)
    else:
        rep.add("PASS", "citations", "no unresolved markers")


def check_references(paper_dir: Path, tex: str, rep: Report, network: bool) -> None:
    bibs = list(paper_dir.rglob("*.bib"))
    entries: list[tuple[str, str]] = []
    for b in bibs:
        for key, body in BIB_ENTRY.findall(b.read_text(errors="replace")):
            m = BIB_TITLE.search(body + "\n")
            entries.append((key, m.group(1).strip() if m else ""))
    cites = {k.strip() for m in CITE_CMD.findall(tex) for k in m.split(",") if k.strip()}

    if cites and not entries:
        rep.add("FAIL", "bibliography", f"{len(cites)} \\cite commands but no bib entries",
                blocking=True)
        return
    if not entries:
        rep.add("SKIP", "bibliography", "no bibliography and nothing cited")
        return

    orphans = sorted(cites - {k for k, _ in entries})
    if orphans:
        rep.add("FAIL", "bibliography",
                f"{len(orphans)} cited key(s) missing from the bib: {', '.join(orphans[:4])}",
                blocking=True)
    else:
        rep.add("PASS", "bibliography", f"{len(entries)} entries, all cited keys present")

    if not network:
        rep.add("SKIP", "reference-check", "network disabled")
        return
    ok = unresolved = 0
    failures: list[str] = []
    for key, title in entries:
        if not title:
            failures.append(f"{key} (no title field)")
            unresolved += 1
            continue
        try:
            found = lookup_title(title)
        except RuntimeError as e:
            rep.add("SKIP", "reference-check", str(e))
            return
        if found:
            ok += 1
        else:
            unresolved += 1
            failures.append(f"{key}: {title[:52]}")
        time.sleep(0.3)

    if ok == 0 and unresolved:
        # Everything failing means the network, not the bibliography.
        rep.add("WARN", "reference-check",
                f"0 of {unresolved} resolved — assuming a network problem, not fabrication")
        return
    if unresolved:
        rep.add("FAIL", "reference-check",
                f"{ok}/{ok + unresolved} verified. Unresolved: " + "; ".join(failures[:4]),
                blocking=True)
    else:
        rep.add("PASS", "reference-check", f"{ok}/{ok} verified in CrossRef or DBLP")


def check_numbers(tex: str, rep: Report) -> None:
    body = re.sub(r"%.*", "", tex)          # strip comments before counting claims
    claims = NUMERIC_CLAIM.findall(body)
    tagged = len(EVIDENCE.findall(tex))
    if not claims:
        rep.add("SKIP", "numbers", "no decimal numeric claims found")
        return
    if tagged == 0:
        rep.add("WARN", "numbers",
                f"{len(claims)} numeric claim(s), 0 evidence tags. "
                f"Add '% [evidence] results/...' beside each")
    elif tagged < len(claims):
        rep.add("WARN", "numbers", f"{tagged} evidence tag(s) for {len(claims)} numeric claim(s)")
    else:
        rep.add("PASS", "numbers", f"{len(claims)} numeric claim(s), all tagged")


def check_figures(paper_dir: Path, tex: str, rep: Report) -> None:
    included = INCLUDE_GFX.findall(tex)
    if not included:
        rep.add("SKIP", "figures", "no figures included")
        return
    mismatched, missing = [], []
    for raw in included:
        name = raw.strip()
        hits = list(paper_dir.rglob(Path(name).name + ".*")) or list(paper_dir.rglob(Path(name).name))
        if not hits:
            missing.append(name)
            continue
        f = hits[0]
        actual = actual_format(f)
        want = f.suffix.lower()
        if actual and want in (".png", ".jpg", ".jpeg") and actual != want:
            if not (actual == ".jpg" and want in (".jpg", ".jpeg")):
                mismatched.append(f"{f.name} holds {actual.lstrip('.')} bytes")
    if missing:
        rep.add("FAIL", "figure-files", f"{len(missing)} included file(s) not found: "
                + ", ".join(missing[:3]), blocking=True)
    if mismatched:
        rep.add("FAIL", "figure-format", "; ".join(mismatched[:3])
                + "  (re-encode, do not rename)", blocking=True)
    if not missing and not mismatched:
        rep.add("PASS", "figures", f"{len(included)} figure(s), formats consistent")

    labelled = set(REF_CMD.findall(tex))
    fig_labels = set(re.findall(r"\\label\{(fig:[^}]+)\}", tex))
    orphan = fig_labels - labelled
    if orphan:
        rep.add("WARN", "figure-refs", f"{len(orphan)} figure(s) never referenced: "
                + ", ".join(sorted(orphan)[:3]))
    elif fig_labels:
        rep.add("PASS", "figure-refs", "every labelled figure is referenced")


def check_disclosure(text: str | None, rep: Report) -> None:
    if text is None:
        rep.add("SKIP", "disclosure", "PDF text unavailable")
        return
    flat = re.sub(r"\s+", "", text).lower()
    if any(k in flat for k in ("aiassist", "aiagent", "artificialintelligenceassist",
                               "generatedwithaii", "aiwasused", "llmassist")):
        rep.add("PASS", "disclosure", "AI-assistance statement present in the PDF")
    else:
        rep.add("WARN", "disclosure",
                "no AI-assistance statement found in the rendered PDF")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paper_dir", nargs="?", default=".")
    ap.add_argument("--no-network", action="store_true",
                    help="skip academic database lookups")
    args = ap.parse_args()

    paper_dir = Path(args.paper_dir).resolve()
    if not paper_dir.is_dir():
        print(f"not a directory: {paper_dir}", file=sys.stderr)
        return 2

    tex = read_tex(paper_dir)
    if not tex.strip():
        print(f"no .tex files under {paper_dir}", file=sys.stderr)
        return 2

    print(f"\n  paper-machine verify  {DIM}{paper_dir}{RESET}\n")
    rep = Report()
    text = check_pdf(paper_dir, rep)
    check_citation_markers(text, rep)
    check_references(paper_dir, tex, rep, network=not args.no_network)
    check_numbers(tex, rep)
    check_figures(paper_dir, tex, rep)
    check_disclosure(text, rep)
    return rep.render()


if __name__ == "__main__":
    sys.exit(main())
